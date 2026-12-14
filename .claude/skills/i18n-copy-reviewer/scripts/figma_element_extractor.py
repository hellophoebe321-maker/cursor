#!/usr/bin/env python3
"""
Figma Element Extractor
从 Figma 设计稿中提取功能性元素，用于 PRD-Figma 一致性检查
"""

import os
import re
import json
import requests
from dotenv import load_dotenv

# Load env
script_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(script_dir, ".env")
if os.path.exists(env_path):
    load_dotenv(env_path, override=True)
else:
    # Try parent directory's .env
    parent_env = os.path.join(os.path.dirname(script_dir), ".env")
    if os.path.exists(parent_env):
        load_dotenv(parent_env, override=True)

FIGMA_TOKEN = os.getenv("FIGMA_ACCESS_TOKEN")

# 功能性元素的关键词映射
INTERACTION_KEYWORDS = {
    "button": ["btn", "button", "cta", "submit", "confirm", "cancel", "close", "save", "delete", "edit", "add", "remove"],
    "input": ["input", "textfield", "textarea", "search", "filter", "form"],
    "dropdown": ["dropdown", "select", "picker", "combobox", "menu"],
    "toggle": ["toggle", "switch", "checkbox", "radio"],
    "tab": ["tab", "segment", "pill"],
    "modal": ["modal", "dialog", "popup", "overlay", "drawer", "sheet", "alert"],
    "toast": ["toast", "snackbar", "notification", "banner"],
    "loading": ["loading", "spinner", "skeleton", "shimmer"],
    "empty": ["empty", "no data", "no result", "placeholder"],
    "error": ["error", "fail", "invalid", "warning"],
    "disabled": ["disabled", "inactive", "locked"],
    "hover": ["hover", "pressed", "active", "focused", "selected"],
}

STATE_KEYWORDS = ["default", "hover", "pressed", "disabled", "active", "error", "success", "loading", "empty", "selected"]

def parse_figma_url(url):
    """Extract file key and node ID from Figma URL"""
    node_match = re.search(r"node-id=([0-9]+-[0-9]+)", url)
    node_id = node_match.group(1) if node_match else None

    file_match = re.search(r"figma\.com/(?:file|design)/([a-zA-Z0-9]+)", url)
    file_key = file_match.group(1) if file_match else None

    return file_key, node_id

def fetch_figma_data(file_key, node_id=None):
    """Fetch Figma file data"""
    if not FIGMA_TOKEN:
        print("Error: FIGMA_ACCESS_TOKEN not found")
        return None

    headers = {"X-Figma-Token": FIGMA_TOKEN}

    if node_id:
        url = f"https://api.figma.com/v1/files/{file_key}/nodes?ids={node_id.replace('-', ':')}"
    else:
        url = f"https://api.figma.com/v1/files/{file_key}?depth=3"

    resp = requests.get(url, headers=headers)
    if resp.status_code != 200:
        print(f"Error: {resp.status_code}, {resp.text}")
        return None
    return resp.json()

def classify_element(node_name, node_type):
    """Classify element by name and type"""
    name_lower = node_name.lower()

    classifications = []

    # Check interaction keywords
    for category, keywords in INTERACTION_KEYWORDS.items():
        for kw in keywords:
            if kw in name_lower:
                classifications.append(category)
                break

    # Check state keywords
    for state in STATE_KEYWORDS:
        if state in name_lower:
            classifications.append(f"state:{state}")

    # Check by node type
    if node_type == "INSTANCE":
        classifications.append("component_instance")
    elif node_type == "COMPONENT":
        classifications.append("component_definition")

    return list(set(classifications))

def extract_functional_elements(node, path=[], depth=0, max_depth=10):
    """Recursively extract functional elements from Figma node tree"""
    if depth > max_depth:
        return []

    elements = []

    node_type = node.get("type", "")
    node_name = node.get("name", "")
    node_id = node.get("id", "")

    current_path = path + [node_name]
    path_str = " > ".join(current_path)

    # Classify this element
    classifications = classify_element(node_name, node_type)

    # Extract text content if TEXT node
    text_content = ""
    if node_type == "TEXT":
        text_content = node.get("characters", "").strip()

    # Add to results if it has functional significance
    if classifications or node_type in ["INSTANCE", "COMPONENT", "FRAME"] and any(kw in node_name.lower() for kw in sum(INTERACTION_KEYWORDS.values(), [])):
        elements.append({
            "id": node_id,
            "name": node_name,
            "type": node_type,
            "path": path_str,
            "classifications": classifications,
            "text": text_content,
            "depth": depth
        })

    # Recurse into children
    for child in node.get("children", []):
        elements.extend(extract_functional_elements(child, current_path, depth + 1, max_depth))

    return elements

def extract_all_texts(node, path=[]):
    """Extract all text nodes for content analysis"""
    texts = []

    node_type = node.get("type", "")
    node_name = node.get("name", "")

    current_path = path + [node_name]

    if node_type == "TEXT":
        content = node.get("characters", "").strip()
        if content:
            texts.append({
                "content": content,
                "path": " > ".join(current_path),
                "name": node_name
            })

    for child in node.get("children", []):
        texts.extend(extract_all_texts(child, current_path))

    return texts

def extract_pages_and_frames(node, path=[]):
    """Extract page/frame structure"""
    frames = []

    node_type = node.get("type", "")
    node_name = node.get("name", "")
    node_id = node.get("id", "")

    current_path = path + [node_name]

    # Identify significant containers
    if node_type in ["FRAME", "COMPONENT", "COMPONENT_SET", "SECTION"]:
        bbox = node.get("absoluteBoundingBox", {})
        width = bbox.get("width", 0) if bbox else 0
        height = bbox.get("height", 0) if bbox else 0

        # Filter out tiny elements
        if width > 100 and height > 100:
            frames.append({
                "id": node_id,
                "name": node_name,
                "type": node_type,
                "path": " > ".join(current_path),
                "size": f"{int(width)}x{int(height)}"
            })

    for child in node.get("children", []):
        frames.extend(extract_pages_and_frames(child, current_path))

    return frames

def analyze_figma(figma_url):
    """Main function to analyze Figma file"""
    file_key, node_id = parse_figma_url(figma_url)

    if not file_key:
        return {"error": "Invalid Figma URL"}

    print(f"Fetching Figma data for file {file_key}...")
    data = fetch_figma_data(file_key, node_id)

    if not data:
        return {"error": "Failed to fetch Figma data"}

    # Get root node
    if node_id:
        nodes_map = data.get("nodes", {})
        target_id = node_id.replace("-", ":")
        root_node = nodes_map.get(target_id, {}).get("document")
    else:
        root_node = data.get("document")

    if not root_node:
        return {"error": "No document found"}

    # Extract various elements
    functional_elements = extract_functional_elements(root_node)
    all_texts = extract_all_texts(root_node)
    frames = extract_pages_and_frames(root_node)

    # Categorize elements
    categorized = {
        "interactions": [],  # buttons, links, clickable
        "inputs": [],        # form fields, search, filter
        "states": [],        # empty, error, loading, disabled
        "modals": [],        # dialogs, overlays, drawers
        "navigation": [],    # tabs, menus, breadcrumbs
        "feedback": [],      # toast, banner, notification
        "other": []
    }

    for elem in functional_elements:
        classifications = elem.get("classifications", [])

        if any(c in ["button", "link"] for c in classifications):
            categorized["interactions"].append(elem)
        elif any(c in ["input", "dropdown", "toggle"] for c in classifications):
            categorized["inputs"].append(elem)
        elif any(c.startswith("state:") for c in classifications):
            categorized["states"].append(elem)
        elif any(c in ["modal", "dialog", "drawer"] for c in classifications):
            categorized["modals"].append(elem)
        elif any(c in ["tab", "menu"] for c in classifications):
            categorized["navigation"].append(elem)
        elif any(c in ["toast", "banner", "notification"] for c in classifications):
            categorized["feedback"].append(elem)
        elif classifications:
            categorized["other"].append(elem)

    return {
        "file_key": file_key,
        "node_id": node_id,
        "summary": {
            "total_functional_elements": len(functional_elements),
            "total_texts": len(all_texts),
            "total_frames": len(frames),
            "interactions": len(categorized["interactions"]),
            "inputs": len(categorized["inputs"]),
            "states": len(categorized["states"]),
            "modals": len(categorized["modals"]),
            "navigation": len(categorized["navigation"]),
            "feedback": len(categorized["feedback"]),
        },
        "categorized_elements": categorized,
        "frames": frames,
        "all_texts": all_texts[:100],  # Limit to first 100
        "raw_elements": functional_elements
    }

def main():
    import sys
    if len(sys.argv) < 2:
        print("Usage: python figma_element_extractor.py <figma_url>")
        sys.exit(1)

    figma_url = sys.argv[1]
    result = analyze_figma(figma_url)

    # Output as JSON
    output_path = "figma_analysis.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"\nAnalysis saved to {output_path}")
    print(f"\nSummary:")
    for key, value in result.get("summary", {}).items():
        print(f"  {key}: {value}")

if __name__ == "__main__":
    main()
