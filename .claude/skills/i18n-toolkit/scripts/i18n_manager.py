
import os
import sys
import json
import re
import argparse
import requests
import pandas as pd
import difflib
import time
from dotenv import load_dotenv
from openai import OpenAI

# Load env from local directory (relative to this script)
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, ".env")
print(f"Loading .env from: {env_path}") # Debug print
load_dotenv(env_path, override=True) # Force override system env vars

FIGMA_TOKEN = os.getenv("FIGMA_ACCESS_TOKEN")
# if FIGMA_TOKEN:
#     print(f"DEBUG: Token Length: {len(FIGMA_TOKEN)}")
#     print(f"DEBUG: Token Repr: {repr(FIGMA_TOKEN)}")
# else:
#     print("DEBUG: Token is None")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

client = None
model_name = "gpt-4o" # Default

if DEEPSEEK_API_KEY:
    client = OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url="https://api.deepseek.com"
    )
    model_name = "deepseek-chat"
    print("Using DeepSeek API")
elif GOOGLE_API_KEY:
    client = OpenAI(
        api_key=GOOGLE_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    model_name = "gemini-2.0-flash"
    print(f"Using Google Gemini API ({model_name})")

def parse_figma_url(url):
    """Extract file key and node ID from Figma URL"""
    node_match = re.search(r"node-id=([0-9]+-[0-9]+)", url)
    node_id = node_match.group(1) if node_match else None
    
    file_match = re.search(r"figma\.com/(?:file|design)/([a-zA-Z0-9]+)", url)
    file_key = file_match.group(1) if file_match else None
    
    return file_key, node_id

def fetch_figma_data(file_key, node_id=None):
    if not FIGMA_TOKEN:
        print("Error: FIGMA_ACCESS_TOKEN not found in environment variables.")
        print("Please check your .env file.")
        sys.exit(1)

    headers = {"X-Figma-Token": FIGMA_TOKEN}
    
    if node_id:
        print(f"Fetching specific node {node_id} from file {file_key}...")
        url = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={node_id.replace('-', ':')}"
    else:
        print(f"Fetching entire file {file_key} (depth=2)...")
        url = f"https://api.figma.com/v1/files/{file_key}?depth=2"

    resp = requests.get(url, headers=headers)
    if resp.status_code != 200:
        if resp.status_code == 404:
            print(f"Error: Figma file not found (404).")
            print(f"  - Check if the URL is correct.")
            print(f"  - Check if the file Key '{file_key}' is valid.")
        elif resp.status_code == 403:
             print(f"Error: Access denied (403). Check your FIGMA_ACCESS_TOKEN.")
        else:
             print(f"Error fetching Figma data: {resp.status_code}, {resp.text}")
        return None
    return resp.json()

def extract_text_nodes(node, path=[], parent_frame="Root", parent_width=0, root_id=None, root_dims=None, root_bbox=None):
    texts = []
    
    node_type = node.get("type")
    node_name = node.get("name")
    new_path = path + [node_name]
    
    # Identify "Top-Level Frame" (Root ID)
    current_root_id = root_id
    current_root_dims = root_dims
    current_root_bbox = root_bbox
    
    # Heuristic: If this node is a FRAME/COMPONENT and it has a decent size, treat it as a potential "Screen"
    is_potential_screen = node_type in ["FRAME", "COMPONENT", "COMPONENT_SET", "macbook", "desktop", "phone"] 
    
    if is_potential_screen:
         bbox = node.get("absoluteBoundingBox") or {}
         w, h = bbox.get("width", 0), bbox.get("height", 0)
         # Filter out small UI elements (buttons, icons) from being "Root"
         if w > 200 and h > 200:
             current_root_id = node.get("id")
             current_root_dims = (w, h)
             current_root_bbox = bbox
    
    # If we still don't have a root_id (e.g. top level Group), try to use current node if it's a container
    if not current_root_id and node_type in ["SECTION", "GROUP", "INSTANCE"]:
         current_root_id = node.get("id")
         bbox = node.get("absoluteBoundingBox") or {}
         current_root_dims = (bbox.get("width", 0), bbox.get("height", 0))
         current_root_bbox = bbox
    
    # Update parent frame/width for certain container types
    current_width = parent_width
    if node_type in ["FRAME", "CANVAS", "COMPONENT", "SECTION", "COMPONENT_SET", "INSTANCE"]:
        parent_frame = node_name
        bbox = node.get("absoluteBoundingBox", {})
        if bbox and bbox.get("width"):
            current_width = bbox.get("width")
        
    if node_type == "TEXT":
        content = node.get("characters", "").strip()
        if content:
            # Extract geometry for max_length calculation
            bbox = node.get("absoluteBoundingBox", {})
            style = node.get("style", {})
            
            # Calculate relative coordinates if we have a root bbox
            rel_bbox = None
            if current_root_bbox and bbox:
                rel_bbox = {
                    "x": bbox.get("x", 0) - current_root_bbox.get("x", 0),
                    "y": bbox.get("y", 0) - current_root_bbox.get("y", 0),
                    "width": bbox.get("width", 0),
                    "height": bbox.get("height", 0)
                }

            # Check for Auto Width resizing
            text_auto_resize = style.get("textAutoResize", "NONE")
            final_width = bbox.get("width", 0)
            
            # Case 1: Auto Width -> Use parent width heuristic
            if text_auto_resize == "WIDTH_AND_HEIGHT" and parent_width > 0:
                 final_width = parent_width * 0.9
            
            # Case 2: Fixed Width but looks like a full-width container in a small parent
            elif parent_width > 0 and final_width > (parent_width * 0.85):
                 final_width = parent_width * 0.95

            texts.append({
                "content": content,
                "id": node.get("id"),
                "path": " > ".join(new_path),
                "frame": parent_frame,
                "width": final_width,
                "height": bbox.get("height", 0),
                "font_size": style.get("fontSize", 14),
                "node_name": node_name,
                "root_id": current_root_id, # Store the root frame ID
                "root_width": current_root_dims[0] if current_root_dims else 0,
                "root_height": current_root_dims[1] if current_root_dims else 0,
                "relative_bbox": rel_bbox
            })
            
    if "children" in node:
        for child in node["children"]:
            texts.extend(extract_text_nodes(child, new_path, parent_frame, current_width, current_root_id, current_root_dims, current_root_bbox))
            
    return texts

def find_best_match(target_text, figma_texts):
    if not target_text or not isinstance(target_text, str):
        return None
        
    # Helper to calculate area
    def get_root_area(item):
        return item.get("root_width", 0) * item.get("root_height", 0)

    # 1. Exact match (case sensitive)
    matches = [ft for ft in figma_texts if ft["content"] == target_text]
    if matches:
        # Sort by root area descending (Largest context first)
        matches.sort(key=get_root_area, reverse=True)
        return matches[0]
            
    # 2. Exact match (case insensitive)
    matches = [ft for ft in figma_texts if ft["content"].lower() == target_text.lower()]
    if matches:
        matches.sort(key=get_root_area, reverse=True)
        return matches[0]
            
    # 3. Fuzzy match
    all_contents = [ft["content"] for ft in figma_texts]
    matches = difflib.get_close_matches(target_text, all_contents, n=1, cutoff=0.85)
    
    if matches:
        best_content = matches[0]
        # Find all nodes with this content
        content_matches = [ft for ft in figma_texts if ft["content"] == best_content]
        content_matches.sort(key=get_root_area, reverse=True)
        return content_matches[0]
    return None

def calculate_max_length_heuristic(width, font_size):
    """
    Estimate max characters based on box width and font size.
    Assumption: Average char width is ~0.6 * fontSize.
    """
    if not width or not font_size:
        return ""
    
    # If width is huge (likely full width container), assume 0 (unlimited)
    if width > 800: 
        return ""
    
    # Use 0.45 factor for better i18n safety (wider characters like in Russian/German)
    avg_char_width = font_size * 0.45
    estimated_chars = int(width / avg_char_width)
    
    # Cap the limit if it seems unreasonably high for a single line text, 
    # but don't cap it too low. 
    # For multiline text (height > 2 * fontSize), we should probably allow more.
    # But this function only knows width. 
    
    # Heuristic adjustment for common UI elements:
    # If estimated chars is > 60, it's likely a paragraph or full width line, 
    # in many i18n contexts, we might not want to enforce a strict limit unless it's a short label.
    if estimated_chars > 100:
        return ""

    # Round to nearest 5
    return round(estimated_chars / 5) * 5

def parse_txt_input(file_path):
    """
    Parses a text file with lines like 'key value' or 'key \t value'.
    Returns a DataFrame with 'key' and 'english' columns.
    """
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Split by first whitespace (tab or space)
                # Regex: first word (key) then whitespace then rest (english)
                match = re.match(r'^([a-zA-Z0-9-_.]+)\s+(.+)$', line)
                if match:
                    data.append({"key": match.group(1), "english": match.group(2).strip()})
                else:
                    # Fallback: Split by comma if it looks like simple csv line without quotes
                    if ',' in line:
                         parts = line.split(',', 1)
                         data.append({"key": parts[0].strip(), "english": parts[1].strip()})
                    else:
                         print(f"Warning: Could not parse line: {line}")
        
        return pd.DataFrame(data)
    except Exception as e:
        print(f"Error reading TXT file: {e}")
        return None

def infer_context_from_siblings(data):
    """
    Infers context for items that weren't found in Figma by looking at:
    1. Key similarity (prefix matching)
    2. List proximity (previous/next items in the CSV)
    """
    # Create a lookup for found items
    found_map = {item["key"]: item for item in data if item["found_in_figma"]}
    
    # Create a list of English texts from found items for similarity checking
    found_english_texts = [item["english"] for item in found_map.values() if item["english"]]

    for i, item in enumerate(data):
        if item["found_in_figma"]:
            continue
            
        key = item["key"]
        english = item["english"]
        best_match = None
        inference_reason = ""
        
        # Strategy 1: Prefix Match (e.g. 'delete-item-confirm' -> 'delete-item')
        # Try to find the longest matching prefix key that exists in found_map
        parts = key.split('-')
        while len(parts) > 1:
            prefix_key = "-".join(parts[:-1])
            if prefix_key in found_map:
                best_match = found_map[prefix_key]
                inference_reason = f"(Inferred from prefix: {prefix_key})"
                break
            parts = parts[:-1]
            
        # Strategy 2: Sibling Proximity (Look at previous item)
        # If current item is orphan, but previous item was found and has similar prefix
        if not best_match and i > 0:
            prev_item = data[i-1]
            if prev_item["found_in_figma"]:
                # Check if they share a common prefix (at least 1 word)
                common_prefix = os.path.commonprefix([key, prev_item["key"]])
                if len(common_prefix) > 3 and '-' in common_prefix:
                    best_match = prev_item
                    inference_reason = f"(Inferred from neighbor: {prev_item['key']})"
        
        # Strategy 3: English Text Similarity
        # Look for similar English text among items that WERE found in Figma
        if not best_match and english:
            # Use a looser cutoff (0.6) to find conceptually similar texts
            matches = difflib.get_close_matches(english, found_english_texts, n=1, cutoff=0.6)
            if matches:
                similar_english = matches[0]
                # Find the item that owns this english text
                for f_item in found_map.values():
                    if f_item["english"] == similar_english:
                        best_match = f_item
                        inference_reason = f"(Inferred from similar text: {similar_english[:20]}...)"
                        break

        if best_match:
            item["context_path"] = best_match["context_path"] + " " + inference_reason
            item["parent_frame"] = best_match["parent_frame"]
            item["visual_type"] = best_match["visual_type"]
            # We don't infer max_length because that's specific to the text content
            
    return data

# Cache file path - REMOVED

def generate_instruction_with_ai_batch(items, template_path):
    """
    Calls Gemini API to generate instructions for a batch of items.
    """
    if not client:
        return []
        
    try:
        # Read template
        if not hasattr(generate_instruction_with_ai_batch, "template_content"):
             with open(template_path, 'r', encoding='utf-8') as f:
                 generate_instruction_with_ai_batch.template_content = f.read()
        
        system_prompt = """
You are an i18n expert. Generate narrative instruction strings for a list of translation keys grouped by context.
For each item, follow this format: "This string appears in [Component] as part of [User Journey] to [Outcome]. zh-CN Suggestion: [Simplified Chinese Translation] [Terms: Term1, Term2]"

Requirements:
1. Component: Infer from 'type' and 'context'.
2. User Journey: Infer from key name and 'context'.
3. Outcome: What happens?
4. Terms: Identify specific nouns/jargon (e.g. Dev, CA, Handle) and list them.
5. Return a JSON Object where keys are the input 'key' and values are the instruction string.

Input JSON (Grouped by Context):
{input_json}
        """
        
        # Prepare optimized batch data (Group by context to save tokens)
        grouped_data = {}
        for item in items:
            # Simplify path: Remove project name (first segment) to save tokens
            path_parts = item["context_path"].split(" > ")
            if len(path_parts) > 1:
                short_path = " > ".join(path_parts[1:]) # Remove filename/root
            else:
                short_path = item["context_path"]
            
            # Group key: Parent Frame + Short Path
            group_key = f"{short_path} (Frame: {item['parent_frame']})"
            
            if group_key not in grouped_data:
                grouped_data[group_key] = []
            
            grouped_data[group_key].append({
                "key": item["key"],
                "english": item["english"],
                "type": item["visual_type"]
            })
        
        # Convert to list for JSON
        optimized_input = []
        for context, group_items in grouped_data.items():
            optimized_input.append({
                "context": context,
                "items": group_items
            })
        
        formatted_prompt = system_prompt.replace("{input_json}", json.dumps(optimized_input, indent=2))
        
        response = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful assistant. Return valid JSON only."},
                {"role": "user", "content": formatted_prompt}
            ],
            stream=False,
            response_format={"type": "json_object"}
        )
        
        content = response.choices[0].message.content.strip()
        # Parse JSON response
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback if markdown block is present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
                return json.loads(content)
            return {}
        
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            print("Rate limit hit. Waiting 30 seconds before retry...")
            time.sleep(30)
            # Simple retry logic (recursive call, once)
            # To avoid infinite loop, we could pass a retry count, but for simplicity let's just try once more
            # Actually, to do it properly we should modify the function signature or handle it in the loop
            # Let's return None to signal the caller to retry or handle it
            return None 
            
        print(f"AI Batch Generation Error: {e}")
        return {}

def run_i18n_process(input_path, figma_url, output_prefix="", output_dir=None):
    print(f"=== Starting i18n Context Extraction ===")
    print(f"Input File: {input_path}")
    print(f"Figma URL: {figma_url}")

    # Resolve output directory (default: ~/Downloads)
    if output_dir is None:
        output_dir = os.path.expanduser("~/Downloads")
    os.makedirs(output_dir, exist_ok=True)

    # 1. Fetch Figma Data
    file_key, node_id = parse_figma_url(figma_url)
    if not file_key:
        print("Error: Invalid Figma URL")
        return
    
    figma_data = fetch_figma_data(file_key, node_id)
    if not figma_data:
        return None

    # 2. Extract Nodes
    if node_id:
        nodes_map = figma_data.get("nodes", {})
        target_id = node_id.replace("-", ":")
        root_doc = nodes_map.get(target_id, {}).get("document")
        # Fallback if structure is different
        if not root_doc and nodes_map:
            root_doc = list(nodes_map.values())[0]["document"]
        all_texts = extract_text_nodes(root_doc) if root_doc else []
    else:
        all_texts = extract_text_nodes(figma_data["document"])
        
    print(f"Found {len(all_texts)} text nodes in Figma.")

    # 3. Process Input File (CSV or TXT)
    if input_path.lower().endswith('.txt'):
        df = parse_txt_input(input_path)
    else:
        try:
            df = pd.read_csv(input_path)
            # Normalize columns
            df.columns = [c.strip().lower() for c in df.columns]
        except Exception as e:
            print(f"Error reading CSV: {e}")
            return None

    if df is None or df.empty:
        print("Error: No data found in input file.")
        return None

    # Normalize column names for flexibility
    # We want to support both 'key'/'english' and 'key_(variant)'/'string_content'
    df.columns = [c.strip().lower() for c in df.columns]
    
    # Map 'key_(variant)' to 'key' if present
    if 'key_(variant)' in df.columns:
        df['key'] = df['key_(variant)']
    
    # Map 'string_content' to 'english' if present
    # Handle cases where CSV has weird quoting like '" ""string_content"""'
    english_col = None
    for col in df.columns:
        if 'string_content' in col or 'english' in col:
            english_col = col
            break
            
    if english_col:
        df['english'] = df[english_col]

    if 'key' not in df.columns or 'english' not in df.columns:
        print(f"Error: Input must contain 'key' and 'english' columns. Found: {df.columns.tolist()}")
        return None
    
    context_data = []
    
    # Set to collect relevant root frames (Screens) and their highlight areas
    relevant_frames = {}
    
    for idx, row in df.iterrows():
        key = row['key']
        english = row['english']
        
        match = find_best_match(english, all_texts)
        
        item = {
            "key": key,
            "english": english,
            "found_in_figma": False,
            "context_path": "",
            "parent_frame": "",
            "visual_type": "Unknown", # Heuristic based on font/name
            "suggested_max_length": ""
        }
        
        if match:
            item["found_in_figma"] = True
            item["context_path"] = match['path']
            item["parent_frame"] = match['frame']
            
            # Collect Root ID and Coordinates for screenshot filtering & highlighting
            if match.get("root_id"):
                rid = match["root_id"]
                if rid not in relevant_frames:
                    relevant_frames[rid] = []
                
                # Add highlight info if available
                if match.get("relative_bbox"):
                    relevant_frames[rid].append({
                        "key": key,
                        "bbox": match["relative_bbox"]
                    })
            
            # Simple heuristic for visual type
            font_size = match['font_size']
            if font_size > 20:
                item["visual_type"] = "Title/Header"
            elif font_size < 12:
                item["visual_type"] = "Helper/Tooltip"
            else:
                item["visual_type"] = "Body/Label"
                
            # Calculate Max Length
            item["suggested_max_length"] = calculate_max_length_heuristic(match['width'], match['font_size'])
            
        context_data.append(item)
    
    # Run Inference Step
    print("Running context inference for missing items...")
    context_data = infer_context_from_siblings(context_data)
        
    # 4. Save CSV Output
    csv_name = f"{output_prefix}_i18n_context_export.csv" if output_prefix else "i18n_context_export.csv"
    output_csv_path = os.path.join(output_dir, csv_name)
    
    # Create DataFrame from context_data
    result_df = pd.DataFrame(context_data)
    
    # Map to template column names
    # Template: "key_(variant)", "string_content", "instruction", "max_length", "support_type", "placeholder_name"
    
    # 1. key -> key_(variant)
    result_df["key_(variant)"] = result_df["key"]
    
    # 2. english -> string_content
    result_df["string_content"] = result_df["english"]
    
    # 3. instruction (Combine context info)
    # Format: [Path] | [Type: VisualType]
    def format_instruction(row):
        # Always return a string, even if empty
        parts = []
        if row.get("context_path"):
            parts.append(f"{row['context_path']}")
        if row.get("visual_type") and row["visual_type"] != "Unknown":
            parts.append(f"Type: {row['visual_type']}")
        
        # If no context found, return a default string or empty string as required
        if not parts:
            return "" # Or "No context available" if you prefer
            
        return " | ".join(parts)
        
    # AI Enrichment Step
    if client:
        print(f"Generating AI instructions using {model_name} in batches...")
        template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "AI_PROMPT_TEMPLATE.md")
        
        instructions = [""] * len(context_data)
        
        # Batch size (Gemini can handle decent context, maybe 20-30 items per call)
        # Reduced to 10 to be safer with Free Tier
        BATCH_SIZE = 10 
        
        for i in range(0, len(context_data), BATCH_SIZE):
            batch_items = context_data[i : i + BATCH_SIZE]
            
            print(f"Processing batch {i//BATCH_SIZE + 1} ({len(batch_items)} items)...")
            
            ai_results = {}
            
            # Retry loop for rate limits
            max_retries = 3
            
            for attempt in range(max_retries):
                result = generate_instruction_with_ai_batch(batch_items, template_path)
                if result is None: # Signal for rate limit
                    if attempt < max_retries - 1:
                        print(f"Retrying batch {i//BATCH_SIZE + 1} (Attempt {attempt+2}/{max_retries})...")
                        time.sleep(2) # Short sleep before retry
                        continue
                    else:
                        print(f"Failed to process batch {i//BATCH_SIZE + 1} after retries.")
                else:
                    ai_results = result
                    break
            
            # Rate limit pause between successful API calls
            time.sleep(2)

            # Map results back to correct index
            for j, item in enumerate(batch_items):
                global_idx = i + j
                key = item["key"]
                
                if key in ai_results:
                    instructions[global_idx] = ai_results[key]
                else:
                    instructions[global_idx] = format_instruction(item)
            
        result_df["instruction"] = instructions
    else:
        print("AI generation skipped (DEEPSEEK_API_KEY not found). Using basic formatting.")
        result_df["instruction"] = result_df.apply(lambda r: format_instruction(context_data[r.name]), axis=1)
    
    # 4. suggested_max_length -> max_length
    result_df["max_length"] = result_df["suggested_max_length"]
    
    # 5. support_type (Empty)
    result_df["support_type"] = ""
    
    # 6. placeholder_name (Empty)
    result_df["placeholder_name"] = ""
    
    # Select and order final columns
    final_cols = ["key_(variant)", "string_content", "instruction", "max_length", "support_type", "placeholder_name"]
    final_df = result_df[final_cols]
    
    final_df.to_csv(output_csv_path, index=False, encoding='utf-8-sig')
        
    print(f"\nSuccess! Context CSV saved to: {output_csv_path}")
    
    # Save JSON as backup (optional)
    json_name = f"{output_prefix}_i18n_intermediate.json" if output_prefix else "i18n_intermediate.json"
    json_path = os.path.join(output_dir, json_name)
    with open(json_path, "w") as f:
        json.dump(context_data, f, indent=2)
        
    return relevant_frames

def main():
    parser = argparse.ArgumentParser(description="Extract Figma context for i18n workflow.")
    parser.add_argument("input_path", help="Path to input file (.csv or .txt)")
    parser.add_argument("figma_url", help="Figma URL (file or specific node)")
    
    args = parser.parse_args()
    
    run_i18n_process(args.input_path, args.figma_url)

if __name__ == "__main__":
    main()
