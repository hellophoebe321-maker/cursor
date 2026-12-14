
import os
import sys
import re
import argparse
import requests
import time
import json
from dotenv import load_dotenv

# Try importing PIL for image highlighting
try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("Warning: Pillow library not found. Image highlighting will be skipped.")
    print("To enable highlighting, run: pip install Pillow")

# Load env from local directory (relative to this script)
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, ".env")
load_dotenv(env_path, override=True)

FIGMA_TOKEN = os.getenv("FIGMA_ACCESS_TOKEN")

def parse_figma_url(url):
    """Extract file key and node ID from Figma URL"""
    node_match = re.search(r"node-id=([0-9]+-[0-9]+)", url)
    node_id = node_match.group(1) if node_match else None
    
    file_match = re.search(r"figma\.com/(?:file|design)/([a-zA-Z0-9]+)", url)
    file_key = file_match.group(1) if file_match else None
    
    return file_key, node_id

def get_headers():
    if not FIGMA_TOKEN:
        print("Error: FIGMA_ACCESS_TOKEN not found in .env")
        sys.exit(1)
    return {"X-Figma-Token": FIGMA_TOKEN}

def fetch_node_data(file_key, node_id):
    """Fetch data for a specific node (and its children)"""
    print(f"Fetching node {node_id} from file {file_key}...")
    # Using 'nodes' endpoint to get specific node tree
    # Fetching geometry as well to filter by size
    url = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={node_id.replace('-', ':')}&geometry=paths&depth=2"
    resp = requests.get(url, headers=get_headers())
    if resp.status_code != 200:
        print(f"Error: {resp.status_code}, {resp.text}")
        return None
    return resp.json()

def extract_exportable_nodes_from_root(root_node, relevant_ids=None):
    """
    Recursively finds frames to export.
    If relevant_ids is provided, it specifically searches for those IDs deeper in the tree.
    Returns a list of dicts with id, name, width, height.
    """
    targets = []
    
    node_type = root_node.get("type")
    node_id = root_node.get("id")
    node_name = root_node.get("name")
    
    # 1. Check if current node is a target
    is_target = False
    
    # Condition A: It is explicitly in the relevant_ids list (Strict Mode)
    if relevant_ids and node_id in relevant_ids:
        is_target = True
    # Condition B: It looks like a top-level screen (Discovery Mode)
    elif not relevant_ids and node_type in ["FRAME", "SECTION", "COMPONENT", "COMPONENT_SET", "INSTANCE"]:
         # Basic check, filtering happens later
         is_target = True
         
    if is_target:
        bbox = root_node.get("absoluteBoundingBox", {})
        targets.append({
            "id": node_id,
            "name": node_name,
            "type": node_type,
            "width": bbox.get("width", 0) if bbox else 0,
            "height": bbox.get("height", 0) if bbox else 0,
            "page_name": node_name
        })
    
    # 2. Recursively check children
    children = root_node.get("children", [])
    for child in children:
        # Optimization: Don't dive into basic vector nodes, only containers
        if child.get("children") or child.get("type") in ["FRAME", "GROUP", "SECTION", "COMPONENT", "INSTANCE"]:
             targets.extend(extract_exportable_nodes_from_root(child, relevant_ids))
            
    return targets

def get_image_urls(file_key, node_ids):
    """
    Get download URLs for the given node IDs.
    """
    if not node_ids:
        return {}
        
    print(f"Requesting render for {len(node_ids)} nodes...")
    
    # Reduced chunk size to avoid timeouts (Figma limit is tight for complex nodes)
    chunk_size = 10 
    node_id_chunks = [node_ids[i:i + chunk_size] for i in range(0, len(node_ids), chunk_size)]
    
    image_map = {}
    
    for i, chunk in enumerate(node_id_chunks):
        print(f"  - Requesting batch {i+1}/{len(node_id_chunks)} ({len(chunk)} nodes)...")
        ids_str = ",".join(chunk)
        # Use scale=2 for better quality (Retina)
        url = f"https://api.figma.com/v1/images/{file_key}?ids={ids_str}&format=png&scale=2"
        
        # Retry logic
        max_retries = 3
        for attempt in range(max_retries):
            try:
                resp = requests.get(url, headers=get_headers())
                if resp.status_code == 200:
                    data = resp.json()
                    if not data.get("err"):
                        image_map.update(data.get("images", {}))
                        break # Success
                    else:
                        print(f"    Error from Figma: {data['err']}")
                elif resp.status_code == 429:
                     print(f"    Rate limit hit. Waiting 10s...")
                     time.sleep(10)
                     continue
                else:
                    print(f"    Failed to get images: {resp.text}")
            except Exception as e:
                print(f"    Request error: {e}")
            
            if attempt < max_retries - 1:
                print(f"    Retrying batch {i+1} (Attempt {attempt+2})...")
                time.sleep(2)
        
        # Pause between chunks
        time.sleep(1)
            
    return image_map

def generate_html_index(targets, output_dir):
    """Generates a simple HTML gallery for the screenshots."""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>i18n Context Gallery</title>
        <style>
            body { font-family: sans-serif; padding: 20px; background: #f0f0f0; }
            .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
            .card { background: white; padding: 10px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
            .card img { max-width: 100%; border: 1px solid #ddd; border-radius: 4px; }
            .title { font-weight: bold; margin-top: 10px; word-break: break-all; }
            .meta { font-size: 0.8em; color: #666; }
            .tag { display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 0.7em; margin-right: 5px; }
            .tag.screen { background: #e3f2fd; color: #1565c0; }
            .tag.component { background: #fff3e0; color: #ef6c00; }
        </style>
    </head>
    <body>
        <h1>i18n Context Gallery</h1>
        <div class="gallery">
    """
    
    # Sort targets: Large screens first, then components
    sorted_targets = sorted(targets, key=lambda t: t['width'] * t['height'], reverse=True)
    
    for t in sorted_targets:
        if not t.get("filename"):
            continue
            
        is_screen = t['width'] > 300 and t['height'] > 300
        tag_class = "screen" if is_screen else "component"
        tag_text = "Screen/Page" if is_screen else "Component/Element"
        
        html_content += f"""
            <div class="card">
                <div class="tag {tag_class}">{tag_text}</div>
                <a href="{t['filename']}" target="_blank">
                    <img src="{t['filename']}" loading="lazy" alt="{t['name']}">
                </a>
                <div class="title">{t['name']}</div>
                <div class="meta">{int(t['width'])}x{int(t['height'])} • {t['type']}</div>
            </div>
        """
        
    html_content += """
        </div>
    </body>
    </html>
    """
    
    with open(os.path.join(output_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Generated gallery at {os.path.join(output_dir, 'index.html')}")

def download_images(image_map, targets, output_dir, relevant_ids=None, file_prefix=""):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"Downloading images to {output_dir}/ ...")
    
    # Handle relevant_ids (can be list or dict)
    relevant_ids_list = None
    highlights_map = {}
    
    if relevant_ids:
        if isinstance(relevant_ids, dict):
            relevant_ids_list = list(relevant_ids.keys())
            highlights_map = relevant_ids
        else:
            relevant_ids_list = list(relevant_ids)
    
    if relevant_ids_list:
        print(f"Prioritizing {len(relevant_ids_list)} frames containing translation keys...")
    
    success_count = 0
    target_lookup = {t["id"]: t for t in targets}
    
    # Update targets with filenames for manifest
    for t in targets:
        t["filename"] = None

    for node_id, url in image_map.items():
        if not url:
            continue
            
        target = target_lookup.get(node_id)
        if not target:
            continue
            
        # Smart Filter Logic:
        # 1. Strict Mode (when relevant_ids is provided): ONLY download frames that contain keys.
        # 2. Discovery Mode (when relevant_ids is None): Download any "large enough" frame (>500px) as potential context.
        
        if relevant_ids_list is not None:
            # Strict Mode: precise filtering
            if node_id not in relevant_ids_list:
                continue
        else:
            # Discovery Mode: loose filtering (increased threshold to 500px to reduce noise)
            is_large_enough = target['width'] >= 500 and target['height'] >= 500
            if not is_large_enough:
                continue

        # Sanitize filenames
        safe_name = re.sub(r'[\\/*?:"<>|]', "_", target["name"])
        safe_prefix = re.sub(r'[\\/*?:"<>|\s]+', "_", file_prefix).strip("_")
        base_name = f"{safe_prefix}_{safe_name}" if safe_prefix else safe_name
        filename = f"{base_name}.png"

        # Check for duplicates in this batch
        if os.path.exists(os.path.join(output_dir, filename)):
             filename = f"{base_name}_{node_id.replace(':','-')}.png"

        filepath = os.path.join(output_dir, filename)
        
        try:
            img_resp = requests.get(url)
            if img_resp.status_code == 200:
                with open(filepath, "wb") as f:
                    f.write(img_resp.content)
                
                # Draw Highlights if available
                if HAS_PIL and node_id in highlights_map:
                    try:
                        with Image.open(filepath) as img:
                            draw = ImageDraw.Draw(img)
                            frames_highlights = highlights_map[node_id]
                            
                            # Figma export scale (usually 2x as per API call)
                            # We can infer scale from image size vs logical size
                            # logical: target['width'], image: img.width
                            scale_x = img.width / target['width'] if target['width'] > 0 else 2
                            scale_y = img.height / target['height'] if target['height'] > 0 else 2
                            
                            for hl in frames_highlights:
                                bbox = hl.get("bbox")
                                if bbox:
                                    # Convert logical coords to image coords
                                    x = bbox["x"] * scale_x
                                    y = bbox["y"] * scale_y
                                    w = bbox["width"] * scale_x
                                    h = bbox["height"] * scale_y
                                    
                                    # Add Padding to avoid covering text
                                    # 10px padding at 1x scale, scaled up
                                    padding = 8 * scale_x 
                                    
                                    x1 = x - padding
                                    y1 = y - padding
                                    x2 = x + w + padding
                                    y2 = y + h + padding
                                    
                                    # Ensure we don't draw outside image
                                    x1 = max(0, x1)
                                    y1 = max(0, y1)
                                    x2 = min(img.width - 1, x2)
                                    y2 = min(img.height - 1, y2)

                                    # Draw red rectangle (thick outline)
                                    draw.rectangle([x1, y1, x2, y2], outline="red", width=int(3 * scale_x))
                                    
                            img.save(filepath)
                            print(f"Saved: {filename} (with {len(frames_highlights)} highlights)")
                    except Exception as e:
                        print(f"Saved: {filename} (Highlighting failed: {e})")
                else:
                    print(f"Saved: {filename}")
                    
                target["filename"] = filename
                success_count += 1
            else:
                print(f"Failed to download {url}")
        except Exception as e:
            print(f"Error downloading {filename}: {e}")
            
    print(f"\nDone! Successfully downloaded {success_count} screenshots.")
    
    # Save manifest
    manifest_path = os.path.join(output_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(targets, f, indent=2)
    print(f"Saved manifest to {manifest_path}")
    
    # Generate HTML Index (Disabled per user request)
    # generate_html_index(targets, output_dir)


def run_screenshot_process(figma_url, output_dir, relevant_ids=None, file_prefix=""):
    file_key, node_id = parse_figma_url(figma_url)
    if not file_key:
        print("Error: Could not parse file key from URL")
        return
        
    if not node_id:
        print("Error: URL must contain 'node-id' to specify which page/frame to export.")
        print("Tip: Click on a Page or Frame in Figma and copy the link.")
        return

    # 1. Get Node Data
    data = fetch_node_data(file_key, node_id)
    if not data:
        return

    # 2. Identify Nodes (Root of the selection or its immediate children)
    # The API returns keys like "123:456", we need to find the root in the response
    nodes_map = data.get("nodes", {})
    target_node_key = node_id.replace("-", ":")
    root_node = nodes_map.get(target_node_key, {}).get("document")
    
    if not root_node:
        print("Error: Could not find node data in response.")
        return

    targets = extract_exportable_nodes_from_root(root_node, relevant_ids)
    print(f"Found {len(targets)} frames/elements to export.")
    
    if not targets:
        print("No content found to export.")
        return

    # 3. Get Image URLs
    node_ids = [t["id"] for t in targets]
    image_map = get_image_urls(file_key, node_ids)
    
    # 4. Download
    download_images(image_map, targets, output_dir, relevant_ids, file_prefix)

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_output = os.path.join(script_dir, "screenshots")
    
    parser = argparse.ArgumentParser(description="Export screenshots of specific Figma node/page.")
    parser.add_argument("figma_url", help="Figma URL (must contain node-id for specific scope)")
    parser.add_argument("--output", "-o", default=default_output, help="Output directory")
    
    args = parser.parse_args()
    
    run_screenshot_process(args.figma_url, args.output)

if __name__ == "__main__":
    main()
