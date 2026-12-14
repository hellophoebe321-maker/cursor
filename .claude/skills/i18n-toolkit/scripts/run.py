import os
import argparse
import sys
import re

# Add the current directory to sys.path to ensure we can import the other modules
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

import i18n_manager
import figma_screenshot
import consistency_check
import warnings

# Suppress urllib3 warnings (SSL/NotOpenSSLWarning) that clutter output
warnings.filterwarnings("ignore", category=UserWarning, module='urllib3')

def sanitize_prefix(title):
    """Convert a PRD title into a safe filename prefix."""
    if not title:
        return ""
    # Replace spaces and special chars with underscores, keep alphanumeric/CJK/hyphens
    sanitized = re.sub(r'[\\/*?:"<>|\s]+', "_", title.strip())
    sanitized = sanitized.strip("_")
    return sanitized

def main():
    parser = argparse.ArgumentParser(description="i18n Automation Toolkit - Unified Pipeline")
    parser.add_argument("input_csv", help="Path to input CSV file")
    parser.add_argument("figma_url", help="Figma URL (must contain node-id)")
    parser.add_argument("--prd-title", "-t", default="", help="PRD title used as filename prefix (e.g. 'Swap_v2')")
    parser.add_argument("--output-dir", "-d", default=os.path.expanduser("~/Downloads"), help="Output directory for CSV and screenshots (default: ~/Downloads)")

    args = parser.parse_args()

    prefix = sanitize_prefix(args.prd_title)
    output_dir = args.output_dir
    screenshot_dir = os.path.join(output_dir, "screenshots")

    print("==================================================")
    print("      Starting i18n Automation Pipeline")
    if prefix:
        print(f"      Prefix: {prefix}")
    print(f"      Output: {output_dir}")
    print("==================================================\n")

    # 1. Run Text Extraction & AI Instruction Generation
    print(">>> Step 1: Extracting Text & Generating Instructions...")
    relevant_frames_data = {}
    try:
        relevant_frames_data = i18n_manager.run_i18n_process(
            args.input_csv, args.figma_url,
            output_prefix=prefix, output_dir=output_dir
        )
        if relevant_frames_data is None:
            print("Step 1 failed (check logs above). Aborting pipeline.")
            return

        if relevant_frames_data:
            print(f"identified {len(relevant_frames_data)} relevant frames containing translation text.")
        else:
            print("No relevant frames identified in Step 1 (or no node-id provided). Screenshot download will run in Discovery Mode (if configured) or skip.")

    except Exception as e:
        print(f"Error in Step 1: {e}")
        return

    print("\n--------------------------------------------------\n")

    # 2. Run Screenshot Download
    print(">>> Step 2: Downloading Screenshots...")
    try:
        figma_screenshot.run_screenshot_process(
            args.figma_url, screenshot_dir,
            relevant_ids=relevant_frames_data, file_prefix=prefix
        )
    except Exception as e:
        print(f"Error in Step 2: {e}")

    print("\n--------------------------------------------------\n")

    # 3. Run Consistency Check
    print(">>> Step 3: Running Consistency Check...")
    csv_name = f"{prefix}_i18n_context_export.csv" if prefix else "i18n_context_export.csv"
    output_csv_path = os.path.join(output_dir, csv_name)

    if os.path.exists(output_csv_path):
        try:
            consistency_check.check_consistency(output_csv_path)
        except Exception as e:
            print(f"Error in Step 3: {e}")
    else:
        print(f"Skipping check: Output file not found at {output_csv_path}")

    print("\n==================================================")
    print("      Pipeline Completed!")
    print(f"      CSV  → {output_csv_path}")
    print(f"      Screenshots → {screenshot_dir}/")
    print("==================================================")

if __name__ == "__main__":
    main()
