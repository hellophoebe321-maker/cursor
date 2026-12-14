import sys
import os
import csv
import re
import run  # Import the main logic

def parse_input_text(raw_text):
    """
    Parses raw text input into a list of (key, english) tuples.
    Supports tab-separated, double-space separated, or simple line-by-line formats.
    """
    rows = []
    lines = raw_text.strip().split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Try to split by tab first (common for copy-paste from Excel/Sheets)
        parts = line.split('\t')
        
        # If no tab, try to split by 2+ spaces
        if len(parts) < 2:
            parts = re.split(r'\s{2,}', line)
            
        if len(parts) >= 2:
            key = parts[0].strip()
            # Join the rest as the value (in case value contains spaces)
            english = " ".join(parts[1:]).strip()
            rows.append({"key": key, "english": english})
        else:
            # Fallback: Maybe just key? or skip?
            # For now, let's skip lines that don't look like key-value pairs
            print(f"Skipping unparseable line: {line}")
            
    return rows

def main():
    if len(sys.argv) < 3:
        print("Usage: python parse_and_run.py <FIGMA_URL> <RAW_TEXT_OR_FILE> [PRD_TITLE]")
        return

    figma_url = sys.argv[1]
    raw_input = sys.argv[2]
    prd_title = sys.argv[3] if len(sys.argv) >= 4 else ""
    
    # Check if raw_input is a file path, otherwise treat as string
    content = ""
    if os.path.exists(raw_input):
        with open(raw_input, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        content = raw_input

    # Parse content
    print(">>> Parsing input text...")
    data = parse_input_text(content)
    
    if not data:
        print("Error: No valid key-value pairs found in input.")
        return
        
    print(f"Found {len(data)} translation keys.")
    
    # Generate CSV
    csv_filename = "generated_template.csv"
    # Use absolute path relative to script location to avoid confusion
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, csv_filename)
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # Write header required by i18n_manager
        writer.writerow(['key_(variant)', 'string_content', 'instruction', 'max_length', 'support_type', 'placeholder_name'])
        
        for item in data:
            # We only fill key and string_content, others are empty for AI to fill or ignored
            writer.writerow([item['key'], item['english'], '', '', '', ''])
            
    print(f"Generated CSV at: {csv_path}")
    
    # Delegate to run.py logic
    # We can invoke run.main() directly but we need to mock args or modify run.py to be callable.
    # The easiest way to reuse run.py without modifying it too much is to call it via subprocess
    # OR better: make run.py accept arguments programmatically.
    
    # Let's use subprocess to ensure clean environment and argument parsing
    import subprocess
    
    print("\n>>> Launching automation pipeline...")
    cmd = [sys.executable, os.path.join(script_dir, "run.py"), csv_path, figma_url]
    if prd_title:
        cmd += ["--prd-title", prd_title]
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Pipeline failed with error code {e.returncode}")

if __name__ == "__main__":
    main()
