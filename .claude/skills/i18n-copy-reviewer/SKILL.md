---
name: i18n-copy-reviewer
description: Multilingual copy quality reviewer for UI text. Checks English copy for capitalization consistency, CN-EN mixed formatting, singular/plural correctness, and native-like expression quality. Accesses Figma designs via API token. Use when the user needs to review UI copy quality before release.
---

# i18n Copy Reviewer

Lightweight quality review of UI copy across Chinese and English, focusing on English text correctness, consistency, and native expression quality.

## When to Use This Skill

- User says `/copy-review` or `/文案审核`
- User says "review the copy on this page"
- User says "check the English text quality"
- Before a release, when UI copy needs quality assurance

## How to Use This Skill

### Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Figma link or screenshot | Yes | To locate copy positions (Figma accessed via API) |
| Actual UI screenshot | No | To verify final rendering |
| PRD reference | No | To confirm terminology definitions |

### Figma Access

> **[SETUP] 需要配置 Figma Token 才能使用：**
>
> 1. 获取 Token：Figma → Settings → Personal Access Tokens
> 2. `cp scripts/.env.example scripts/.env`
> 3. 在 `scripts/.env` 中填入你的 Token
> 4. `pip3 install -r scripts/requirements.txt`

**Always use API token, never browser login:**

```bash
# Token location
scripts/.env → FIGMA_ACCESS_TOKEN

# Extract elements
python3 ./scripts/figma_element_extractor.py "<figma_url>"
```

## Review Scope

All **user-visible text** is checked:

- Buttons, titles, form labels, placeholders
- Hints, error messages, empty states
- Modals, toasts, snackbars
- Menu items, tabs, navigation items

**Focus: English copy**. Chinese is only checked for mixed-formatting rules, not fluency.

## Check Categories

### 1. Capitalization

| Check Point | Rule |
|-------------|------|
| Sentence casing | Consistent within the product (Sentence case or Title Case) |
| Proper nouns | Product/feature names capitalized consistently (Swap, DeFi, NFT) |
| Button text | Same page buttons follow same casing style |

### 2. CN-EN Mixed Formatting

| Check Point | Rule |
|-------------|------|
| Spacing | Space between Chinese and English/numbers (per product convention) |
| Punctuation | Chinese context uses Chinese punctuation, English uses English |
| Brackets | Chinese context uses full-width, English uses half-width |
| Number-unit mix | Consistent formatting across the UI |

### 3. Singular/Plural

| Check Point | Rule |
|-------------|------|
| Dynamic counts | `1 item` / `2 items`, `is` / `are` |
| a/an usage | `an` before vowel sounds |
| Uncountable nouns | `information`, `data`, `feedback` — no `s` |
| Fixed patterns | `No results` (typically plural) |

### 4. Native-like English

| Check Point | Rule |
|-------------|------|
| Grammar | Tense, subject-verb agreement, preposition usage |
| Chinglish | Avoid patterns like "Please kindly..." |
| Collocations | Verb-noun pairings should feel natural |
| Tone match | Buttons use verbs, hints are concise |
| Ambiguity | Text should not cause misunderstanding |

## Severity Levels

| Level | Criteria | Action |
|-------|----------|--------|
| **Blocker/Major** | Grammar errors, semantic errors, misleading text, obvious inconsistency | Must fix |
| **Minor** | Slightly unnatural but understandable, spacing issues, could be more concise | Suggest fix |
| **Ignore** | Pure style preference, no impact on understanding or consistency | Skip |

## Output Format

A review document is generated at `/tmp/copy-review-{timestamp}.md`:

```markdown
# Copy Review Report

**Review Date**: YYYY-MM-DD HH:MM
**Source**: [PRD link] + [Figma link]

## 1. Review Scope
- [x] Capitalization
- [x] CN-EN Mixed Formatting
- [x] Singular/Plural
- [x] Native-like English

**Total copy items**: X
**Modules covered**: [list]

## 2. Results Summary

| Severity | Count |
|----------|-------|
| Blocker | X |
| Major | X |
| Minor | X |

### Verdict
- [ ] **Ship-ready**: No blockers, majors acceptable
- [ ] **Fix then ship**: X blockers / X majors found
- [ ] **Do not ship**: Critical issues present

## 3. Issues Found

### Issue 1: [Location]
| Field | Value |
|-------|-------|
| **Location** | Page / Module / Component |
| **Original** | `1 tokens selected` |
| **Suggested** | `1 token selected` |
| **Category** | Singular/Plural |
| **Severity** | Major |
| **Reason** | Quantity is 1, use singular form |

### Issue 2: ...
(Sorted by severity: Blocker > Major > Minor)
```

## Examples

**Example 1**: Review from Figma link
```
User: /copy-review https://www.figma.com/design/xxx?node-id=123-456
AI: [Extracts text via Figma API, reviews all 4 categories]
Output: 2 Majors, 3 Minors found → Suggest fix then ship
```

**Example 2**: Review from screenshot
```
User: Review the copy on this page [screenshot]
AI: [Extracts text from image, runs review checks]
```

## Guidelines

- Only fix what needs fixing - no style upgrades or preference-based changes
- Use PRD terminology as source of truth for proper nouns
- Product consistency trumps "best practice" - match the product's existing style
- Always generate the review document to `/tmp/` for traceability
- Clearly label severity so dev/PM can prioritize quickly
