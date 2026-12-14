---
name: i18n-toolkit
description: Internationalization translation context automation toolkit. Extracts translation context from Figma designs, calculates character limits, generates annotated screenshots with red bounding boxes, and produces structured CSV output for translators. Use when the user needs to prepare translation materials, extract i18n context from Figma, or upload copy to BTS.
---

# i18n Context Automation Toolkit

Automatically extract translation context from Figma designs, generate annotated screenshots with red bounding boxes, and produce structured CSV files to help translators achieve accurate translations.

## When to Use This Skill

- User says "extract i18n context" or "prepare translation materials"
- User says "generate translation instructions from Figma"
- User says "准备 BTS 上传文案" / "BTS 上传" / "上传翻译文件" or similar
- User provides a Figma link + translation key list
- When localization team needs context for accurate translation

## How to Use This Skill

### Prerequisites

User needs to provide:
- **Figma link**: With `node-id` parameter (copy link after selecting a page/frame)
- **Translation key list**: In one of these formats:
  - CSV file (with `key` and `english` columns)
  - Confluence page link (with key table)
  - Direct key-value text paste

### PRD Title Prefix (New)

When a PRD document is provided, AI should extract or summarize the feature/title name and pass it via `--prd-title`. This prefix is applied to all output filenames for easy identification.

**How AI should extract the prefix:**
- Copy the document title directly if it's concise (e.g. "Swap v2 Redesign" → `Swap_v2_Redesign`)
- Or summarize to a short slug (e.g. "Token Detail Page - Phase 2" → `Token_Detail_P2`)
- Spaces and special chars are auto-sanitized to underscores

**Example output with prefix `Swap_v2`:**
```
~/Downloads/
├── Swap_v2_i18n_context_export.csv
├── Swap_v2_i18n_intermediate.json
└── screenshots/
    ├── Swap_v2_Confirm_Modal.png
    └── Swap_v2_Token_Selector.png
```

### Execution

```bash
# Mode A: CSV file input (with PRD title)
python3 ./scripts/run.py <csv_path> "<Figma URL>" --prd-title "Swap_v2"

# Mode A: CSV file input (no PRD title, generic filenames)
python3 ./scripts/run.py <csv_path> "<Figma URL>"

# Mode B: Quick input (paste text or file, with PRD title)
python3 ./scripts/parse_and_run.py "<Figma URL>" "<key-value text or file path>" "Swap_v2"

# Override output directory (optional, default is ~/Downloads)
python3 ./scripts/run.py <csv_path> "<Figma URL>" --prd-title "Swap_v2" --output-dir ~/Desktop
```

### Output

All output files are saved to **`~/Downloads/`** by default.

```
~/Downloads/
├── {prefix}_i18n_context_export.csv    ← Translation context CSV
│   ├── key_(variant)                   # Translation key name
│   ├── string_content                  # English original text
│   ├── instruction                     # AI-generated context description
│   └── max_length                      # Maximum character limit
├── {prefix}_i18n_intermediate.json     ← Raw extraction data (backup)
└── screenshots/
    └── {prefix}_*.png                  ← Annotated screenshots with red boxes
```

> If no `--prd-title` is given, filenames fall back to `i18n_context_export.csv` / `i18n_intermediate.json` / `{frame_name}.png`.

## Core Features

| Feature | Description |
|---------|-------------|
| **Text matching** | Auto-matches CSV keys with Figma text nodes |
| **Context generation** | AI generates human-readable context (e.g., "This text appears on the login button") |
| **Character limit calculation** | Calculates max chars based on text box width to prevent overflow |
| **Screenshot annotation** | Downloads page screenshots with red bounding boxes highlighting text locations |
| **Consistency check** | Detects blank instructions and terminology inconsistencies |

## Workflow Scenarios

### Scenario 1: Figma + Confluence Key Table

1. Open Confluence page via Playwright
2. Extract key-value table using JavaScript evaluation
3. Create temporary CSV file
4. Run `python3 ./scripts/run.py`
5. Display annotated screenshots and CSV results

### Scenario 2: Direct CSV Input

1. Run `python3 ./scripts/run.py <csv_path> "<Figma URL>"`
2. Display results

### Scenario 3: Pasted Key-Value Text

1. Save text to temporary CSV file
2. Run `python3 ./scripts/parse_and_run.py`
3. Display results

## Output File Details

### i18n_context_export.csv

| Column | Description |
|--------|-------------|
| `key_(variant)` | Translation key identifier |
| `string_content` | English source text |
| `instruction` | AI-generated context: page path, component type, translation guidance |
| `max_length` | Suggested max character count (prevents overflow after translation) |
| `support_type` | Reserved field |
| `placeholder_name` | Reserved field |

### screenshots/ Directory

- `*.png`: Figma page screenshots with red bounding boxes around each text element
- `manifest.json`: Screenshot metadata manifest

## Configuration

> **[SETUP] 首次使用请完成以下配置：**
>
> 1. 在 `./scripts/` 目录下，把 `.env.example` 复制为 `.env`：`cp scripts/.env.example scripts/.env`
> 2. 填入你的 Figma Token 和 AI API Key（见下方模板）
> 3. 如果用公司 API 代理，把 `ANTHROPIC_BASE_URL` 换成代理地址

Located at `./scripts/.env`:

```bash
# Figma API Token (required)
# 获取方式：Figma → Settings → Personal Access Tokens → 创建
FIGMA_ACCESS_TOKEN=your_figma_token_here

# AI Model Config (optional, for context generation)
# 直接用 Anthropic：填 https://api.anthropic.com
# 用公司代理：填代理地址
ANTHROPIC_API_KEY=your_api_key_here
ANTHROPIC_BASE_URL=https://api.anthropic.com
```

## Utility Commands

```bash
# Text extraction only (no screenshots), output to ~/Downloads
python3 ./scripts/i18n_manager.py input.csv "Figma URL"

# Screenshots only, output to ~/Downloads/screenshots/
python3 ./scripts/figma_screenshot.py "Figma URL" -o ~/Downloads/screenshots/

# Consistency check (point to wherever the CSV was saved)
python3 ./scripts/consistency_check.py ~/Downloads/Swap_v2_i18n_context_export.csv

# Fix consistency issues
python3 ./scripts/fix_consistency.py ~/Downloads/Swap_v2_i18n_context_export.csv
```

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Empty `instruction` for some keys | Text not found in this Figma frame | Provide additional Figma page links |
| No red boxes on screenshots | Pillow not installed | `pip3 install Pillow` |
| Empty `max_length` | Text box width > 800px (paragraph area) | No limit needed, this is expected |

## Examples

**Example 1**: Figma + Confluence
```
User: Extract i18n context
  Figma: https://www.figma.com/design/xxx?node-id=123-456
  Keys: https://your-confluence.com/pages/viewpage.action?pageId=xxx
AI: [Opens Confluence, extracts keys, runs tool, shows annotated screenshots]
```

**Example 2**: Direct key paste
```
User: /i18n-toolkit
  Figma: https://www.figma.com/design/xxx?node-id=123-456
  login-btn  Log In
  cancel-btn  Cancel
AI: [Saves as CSV, runs tool, outputs context + screenshots]
```

## Guidelines

- Always include `node-id` in Figma links for precise targeting
- If some keys have no instruction, check if they exist in a different Figma frame
- Context descriptions should be clear enough for a translator with no product knowledge
- Character limits are critical for CJK languages which are often longer than English
