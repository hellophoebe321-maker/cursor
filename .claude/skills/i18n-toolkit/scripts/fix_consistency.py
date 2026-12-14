import pandas as pd
import sys
import os

def fix_consistency(csv_path):
    print(f"\n=== Starting Auto-Fix for {csv_path} ===")
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    changes_count = 0
    
    for idx, row in df.iterrows():
        instr = str(row.get('instruction', ''))
        original_instr = instr
        
        # Fix 1: Handle -> 账号
        if '手柄' in instr:
            instr = instr.replace('手柄', '账号')
        if '句柄' in instr:
            instr = instr.replace('句柄', '账号')
            
        # Fix 2: Dev -> 开发者
        if '开发人员' in instr:
            instr = instr.replace('开发人员', '开发者')
            
        # Fix 3: CA -> Contract Address
        if 'Certificate Authorities' in instr:
            instr = instr.replace('Certificate Authorities', 'Contract Addresses')
        if 'certificate authorities' in instr:
            instr = instr.replace('certificate authorities', 'contract addresses')

        if instr != original_instr:
            df.at[idx, 'instruction'] = instr
            changes_count += 1
            print(f"Row {idx+2} Fixed: \n  Old: {original_instr}\n  New: {instr}")

    if changes_count > 0:
        df.to_csv(csv_path, index=False)
        print(f"\n[SUCCESS] Fixed {changes_count} issues. File saved.")
    else:
        print("\n[INFO] No issues found that match auto-fix rules.")

if __name__ == "__main__":
    # Default path if not provided
    path = "i18n_context_export.csv"
    if len(sys.argv) > 1:
        path = sys.argv[1]
    
    if os.path.exists(path):
        fix_consistency(path)
    else:
        # Try looking in same dir as script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(script_dir, path)
        if os.path.exists(path):
             fix_consistency(path)
        else:
             print(f"File not found: {path}")
