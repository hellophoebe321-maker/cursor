---
name: jira-creator
description: 自动创建 Jira Issue。用户输入一段需求描述，自动凝练成标题和描述，通过浏览器自动化创建 Jira。
---

# Jira Issue 自动创建器

用户输入一段需求描述（可以很长、很随意），自动凝练标题、整理描述、通过 Playwright 在 Jira Web 端自动创建 Issue。

## When to Use This Skill

- User says `/jira <description>`
- User says "创建jira"、"新建jira"、"建个jira"
- User needs to quickly create a structured Jira issue from a free-form requirement

## Dependencies

| Dependency | Required | Notes |
|-----------|----------|-------|
| **Playwright MCP** | Yes | Browser automation to fill Jira forms |

## How to Use This Skill

### Step 1: Parse User Input

Extract from the user's description:

| Field | Detection Logic |
|-------|----------------|
| **Issue Type** | 「问题」「报错」「无法」→ Bug；「优化」「改进」「提升」→ Improvement；otherwise → Task |
| **Priority** | 「紧急」「尽快」「严重」→ High；otherwise → Medium |
| **Summary** | Condense to ≤15 characters, verb-first (优化/修复/添加/实现/调整) |
| **Description** | Structured Markdown with sections: 问题背景 → 需求目标 → 实现方案 → 验收标准 |

### Step 2: Confirm with User

```
📋 即将创建 Jira Issue：

- 项目：Web3Wallet (W3W)
- 类型：Improvement
- 优先级：Medium
- 标题：优化详情页加载性能
- 描述：
  ## 问题背景
  ...

确认创建？[Y/n]
```

### Step 3: Auto-create via Playwright

1. Navigate to Jira: `https://jira.toolsfdg.net/secure/CreateIssue!default.jspa`
2. Wait for page load (if login needed, prompt user to log in in Playwright browser)
3. Select Project → Issue Type → Click Next
4. Fill form fields:
   - **Summary**: condensed title
   - **Description**: switch to "Text" mode, paste Jira wiki markup (`h3.` headings, `*` bullets, `||table||` syntax)
   - **Priority**: based on detection
   - **Assignee**: if specified by user
   - **Linked Issues**: if specified by user
5. Click Create
6. Capture the new issue URL from redirect

### Step 4: Return Result

```
✅ Jira Issue 创建成功！

🔗 W3W-34323: 优化详情页加载性能
   https://jira.toolsfdg.net/browse/W3W-34323
```

## Configuration

> **[SETUP] 首次使用请修改以下配置：**
>
> 把 `jira.toolsfdg.net` 换成你公司的 Jira 域名。
> 把默认项目 `Web3Wallet (W3W)` 换成你的项目。

- **Jira URL**: `https://jira.toolsfdg.net`
- **Default Project**: `Web3Wallet (W3W)`
- **Auth method**: SSO (cookies saved in `~/.claude/playwright-profile`)

## Optional Parameters

Users can specify in the description:

| Parameter | Example | Effect |
|-----------|---------|--------|
| `项目:XXX` | `项目:INFRA` | Override default project |
| `类型:Bug` | `类型:Bug` | Force issue type |
| `指派:xxx` | `指派:your-colleague` | Set assignee |
| `Sprint:xxx` | `Sprint:W3W-Sprint-12` | Assign to sprint |

## Summary Condensing Rules

1. **Verb-first**: 「优化」「修复」「添加」「实现」「调整」
2. **Core object**: identify the feature/page/module
3. **≤15 characters**
4. **No fluff words**: remove 「需要」「希望」「建议」

## Description Template (Jira Wiki Markup)

```
h3. 问题背景
[描述现状和问题]

h3. 需求目标
[期望达到的效果]

h3. 实现方案
* [具体方案1]
* [具体方案2]

h3. 验收标准
* [标准1]
* [标准2]
```

## Quick Usage

```bash
# Quick Bug
/jira bug: 详情页点击收藏按钮无反应

# Quick Task
/jira task: 接入新链 Monad 的行情数据

# With priority
/jira 紧急：首页白屏问题

# With assignee
/jira 指派:your-colleague 交易历史去重逻辑需要调整
```

## Error Handling

| Error | Detection | Resolution |
|-------|-----------|------------|
| Browser launch failure | "Failed to launch" | Kill stale Chrome processes, retry |
| Login expired | Redirects to SSO | Prompt user to re-login in Playwright browser |
| Form submission error | Error banner on page | Capture error message, report to user |
| Issue link not found | No redirect after Create | Use browser_snapshot to check result |

## Notes

1. **First-time login required**: Playwright browser is separate from system browser; first use requires SSO login in the Playwright window
2. **Session persistence**: Login session is kept via cookies for ~7-14 days
3. **Network**: Must be on internal network or VPN to access Jira
4. **Assignee multiple candidates**: When typing a name in the Assignee field and the dropdown returns **multiple candidates**, do NOT select one yourself. Instead, list all candidates and return to the user for confirmation. Only auto-select when the candidate is unique.
