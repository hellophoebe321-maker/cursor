---
name: confluence-reader
description: Read and analyze internal Confluence documents using Playwright MCP browser. Supports pre-meeting document review with role-based analysis, content extraction, and structured summaries. Use when the user provides a Confluence URL or asks to review a document before a meeting.
---

# Confluence Document Reader

Read internal Confluence pages via Playwright browser automation, extract structured content, and provide role-based analysis for pre-meeting preparation.

## When to Use This Skill

- User provides a Confluence URL
- User says "help me review this doc before the meeting"
- User says "read this Confluence page"
- User needs a quick summary of a long document
- Pre-meeting preparation: analyze document from user's role perspective

## How to Use This Skill

### Step 1: Browser Pre-check

Check for stale browser processes before navigating:

```bash
ps aux | grep -i "mcp-chrome" | grep -v grep
```

If residual processes exist, clean up:
```bash
pkill -f "mcp-chrome"
sleep 2
rm -f "$HOME/Library/Caches/ms-playwright/mcp-chrome-*/SingletonLock"
```

### Step 2: Navigate to Page

Use `browser_navigate` to open the target Confluence URL.

### Step 3: Detect Page State

| Page State | Detection Signal | Action |
|-----------|-----------------|--------|
| **Needs login** | Login button or SSO login page | Prompt user to log in manually |
| **Page not found** | Title contains "页面未找到" | Inform user |
| **No permission** | Permission denied message | Inform user to request access |
| **Normal page** | Document content visible | Proceed to extract |

### Step 4: Extract Content

Use `browser_snapshot` to capture the full structured content, then `browser_evaluate` for specific data extraction if needed.

### Step 5: Output

```markdown
## Document Info
| Field | Value |
|-------|-------|
| **Title** | [document title] |
| **Space** | [space name] |
| **Author** | [author] |
| **Last Modified** | [date] |

## Document Summary
[Structured summary organized by sections]

## Key Points for Your Role
[Role-specific analysis based on user's perspective]
```

## Pre-Meeting Analysis Mode

When the user mentions "meeting prep" or "review before meeting":

1. **Extract** document structure and key sections
2. **Identify** decisions needed, open questions, and risks
3. **Analyze** from user's role perspective (PM, Tech Lead, etc.)
4. **Generate** a preparation brief:
   - Key points to review
   - Questions to raise
   - Potential concerns from your role's perspective
   - Suggested positions or recommendations

## Error Handling

| Error | Detection | Resolution |
|-------|-----------|------------|
| Browser launch failure | "Failed to launch" message | Kill stale processes, retry |
| Login expired | URL redirects to SSO login page | Prompt user to re-login |
| Network timeout | Page doesn't load in 30s | Wait 5s, retry up to 2 times |
| Incomplete page load | Snapshot has minimal content | Wait 3s, re-snapshot |

## Login Flow

**First-time login prompt**:
> Confluence is not logged in. Please complete the following in the Playwright browser window:
> 1. Click the login button
> 2. Enter credentials on the SSO page
> 3. Complete MFA verification (if required)
> 4. Tell me "done" when finished
>
> Cookies will be saved automatically for future sessions.

## Configuration

> **[SETUP] 首次使用请修改以下配置：**
>
> 把 `your-company.atlassian.net` 换成你公司的 Confluence 域名。
> 同时把下方 Examples 中的示例 URL 也一并替换。

- **Confluence URL**: `your-company.atlassian.net`
- **Auth method**: SSO (Okta, Azure AD, etc.)
- **Cookie storage**: `~/.claude/playwright-profile`
- **Cookie validity**: ~7-14 days

## Examples

**Example 1**: Quick document read
```
User: Read this: https://your-confluence.com/pages/viewpage.action?pageId=xxx
AI: [navigates, extracts, returns structured summary]
```

**Example 2**: Pre-meeting review
```
User: I have a review meeting in 30min, help me prep: [URL]
AI: [reads document, provides role-based analysis brief with key questions]
```

## Guidelines

- Always check actual page state via snapshot before claiming "needs login"
- Never assume page state without verification
- For large documents, break summary into logical sections
- Highlight action items and decisions separately from informational content
