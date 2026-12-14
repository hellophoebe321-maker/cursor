import pandas as pd
import sys
import os

def check_consistency(csv_path):
    print(f"\n=== Starting Consistency Check for {csv_path} ===")
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    issues = []
    
    # Rule 1: Check for empty instructions
    empty_instr = df[df['instruction'].isna() | (df['instruction'] == '')]
    if not empty_instr.empty:
        issues.append(f"[CRITICAL] Found {len(empty_instr)} rows with empty instructions.")
        for idx, row in empty_instr.iterrows():
            issues.append(f"  - Row {idx+2}: Key='{row.get('key_(variant)', 'Unknown')}'")
    else:
        print("[PASS] All instructions are present.")

    # Rule 2: Term Consistency Checks
    # We look at the 'instruction' column which contains the "zh-CN Suggestion"
    
    for idx, row in df.iterrows():
        instr = str(row.get('instruction', ''))
        key = str(row.get('key_(variant)', ''))
        
        # Check DEV -> 开发者
        # If 'DEV' is in key/content, check if suggestion uses '开发者'
        if 'dev' in key.lower() or 'dev' in str(row.get('string_content', '')).lower():
            if 'DEV' in instr and '开发者' not in instr:
                 issues.append(f"[WARN] Row {idx+2} ({key}): 'DEV' might be untranslated. Suggestion: '{instr}'")
        
        # Check Handle -> 账号/ID (Not 手柄)
        if 'handle' in key.lower():
            if '手柄' in instr:
                issues.append(f"[ERROR] Row {idx+2} ({key}): 'Handle' translated as '手柄'. Should be '账号' or 'ID'.")
            elif 'Handle' in instr and '账号' not in instr and 'ID' not in instr:
                 issues.append(f"[WARN] Row {idx+2} ({key}): 'Handle' might be untranslated. Suggestion: '{instr}'")

        # Check CA -> Contract Address (Not Certificate Authority)
        if 'ca' in key.lower().split('-') or key.lower() == 'ca':
            if 'certificate authorities' in instr.lower():
                issues.append(f"[ERROR] Row {idx+2} ({key}): AI interpreted 'CA' as 'Certificate Authorities'. Should likely be 'Contract Address' in Web3 context.")

    # Summary
    if issues:
        print("\n!!! Consistency Issues Found !!!")
        for issue in issues:
            print(issue)
        print("\nPlease review i18n_context_export.csv and fix these issues manually or adjust AI prompts.")
    else:
        print("\n[PASS] No obvious consistency issues found based on current rules.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        check_consistency(sys.argv[1])
    else:
        print("Usage: python consistency_check.py <path_to_csv>")
