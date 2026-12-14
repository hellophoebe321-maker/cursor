# Claude Code Skills Pack

14 个 PM 日常工作场景的 Claude Code Skill，开箱即用。

---

## AI 自动排障指令

> **给 Claude Code 的指令**：当你（AI）在执行任何 skill 时遇到环境相关的报错，请**先查阅本 README 的「常见问题 & 故障排查」章节**，按对应方案自动修复，而不是直接把错误抛给用户。

以下是常见报错和你应该自动执行的修复操作：

| 报错关键词 | 根因 | AI 应自动执行的修复 |
|-----------|------|-------------------|
| `xcode-select: error: command line tools are not installed` | Xcode CLI Tools 未装 | 运行 `xcode-select --install`，提示用户在弹窗中点安装 |
| `command not found: node` / `command not found: npm` / `command not found: npx` | Node.js 未装 | 先检查 `brew --version`，有 Homebrew 则 `brew install node`；否则引导用户手动安装 |
| `command not found: python3` / `command not found: pip3` | Python 未装 | `brew install python3`（有 Homebrew 时）；否则引导用户安装 |
| `command not found: claude` | Claude Code 未装 | `npm install -g @anthropic-ai/claude-code` |
| `Browser closed` / `Browser not found` / `Failed to launch` | Playwright 浏览器未下载 | 执行 `browser_install` 工具；如果不行则运行 `npx playwright install chromium` |
| `No MCP tool named browser_*` / `playwright` 相关 MCP 报错 | Playwright MCP 未配置 | 运行 `npx @anthropic-ai/claude-code mcp add playwright -- npx @playwright/mcp@latest --headless`，然后提示用户重启 Claude Code |
| `ModuleNotFoundError: No module named 'xxx'` | Python 依赖未装 | 在对应 skill 的 `scripts/` 目录下执行 `pip3 install -r requirements.txt`；如果报 `externally-managed-environment`，改用 `pip3 install --break-system-packages -r requirements.txt` |
| `No module named 'PIL'` / `Pillow` | Pillow 未装 | `pip3 install Pillow` |
| `No module named 'yfinance'` | yfinance 未装 | `pip3 install yfinance` |
| `No module named 'pandas'` | pandas 未装 | `pip3 install pandas` |
| `No module named 'matplotlib'` | matplotlib 未装 | `pip3 install matplotlib` |
| `findfont: Generic family 'sans-serif' not found` / 中文显示为方块 | 缺少中文字体 | 见下方「中文字体安装」章节 |
| `npm ERR! code EACCES` | npm 权限问题 | `sudo npm install -g ...` 或建议用户配置 npm prefix |
| `error: externally-managed-environment` | Python 3.12+ 限制 | 使用 `pip3 install --break-system-packages` 或 `python3 -m venv venv` |
| `ECONNREFUSED` / `ETIMEDOUT`（访问 Confluence/Jira） | 需要 VPN 或内网环境 | 提示用户："需要连接公司 VPN 或内网才能访问此服务" |
| `command not found: jq` | jq 未装 | `brew install jq` |
| `command not found: git` | git 未装 | `xcode-select --install`（git 随 Xcode CLI Tools 附带） |

**修复原则**：
1. **能自动修的就自动修**，修完后重试原操作
2. 需要用户交互的（如弹窗安装、VPN 连接），清楚告知用户要做什么
3. 修复后验证是否成功，不要盲目继续
4. **遇到上表没列出的报错也不要直接抛给用户** — 先自己分析报错信息，搜索解决方案（`web search`、`man` 命令、`--help` 参数等），尝试至少一种修复方案后再汇报。思考顺序：
   - 这个错误的根因是什么？（缺依赖？权限？路径？网络？）
   - 我能不能自己装上 / 修好？（`brew install`、`pip3 install`、`chmod`、创建目录等）
   - 试一次修复 → 验证 → 成功则继续，失败再告知用户
5. **禁止看到报错就直接说"请你手动执行xxx"** — 这是最后手段，不是第一反应

---

## 环境前置检查（必读）

> 安装 skill 前，请先确认你的开发环境满足要求。
> 下面提供了**一键检查脚本**和**逐项手动检查**两种方式。

### 一键环境检查

复制下面的脚本，在终端执行，它会自动检测所有依赖并给出安装指引：

```bash
#!/bin/bash
echo "======================================"
echo "  Skills Pack 环境检查"
echo "======================================"
echo ""

PASS=0
FAIL=0
WARN=0

check_pass() { echo "  ✅ $1"; PASS=$((PASS+1)); }
check_fail() { echo "  ❌ $1"; echo "     👉 $2"; FAIL=$((FAIL+1)); }
check_warn() { echo "  ⚠️  $1"; echo "     👉 $2"; WARN=$((WARN+1)); }

# ---- 1. macOS 基础工具 ----
echo "【1/6】macOS 基础工具"

# Xcode Command Line Tools
if xcode-select -p &>/dev/null; then
  check_pass "Xcode Command Line Tools 已安装"
else
  check_fail "Xcode Command Line Tools 未安装" \
    "运行: xcode-select --install （弹窗后点安装，约5分钟）"
fi

# Homebrew
if command -v brew &>/dev/null; then
  check_pass "Homebrew 已安装 ($(brew --version | head -1))"
else
  check_warn "Homebrew 未安装（非必需，但推荐用来装 Node.js / Python / jq）" \
    '运行: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
fi
echo ""

# ---- 2. Node.js ----
echo "【2/6】Node.js 环境（5 个 skill 需要）"

if command -v node &>/dev/null; then
  NODE_VER=$(node --version)
  NODE_MAJOR=$(echo "$NODE_VER" | sed 's/v//' | cut -d. -f1)
  if [ "$NODE_MAJOR" -ge 18 ]; then
    check_pass "Node.js $NODE_VER（满足 >= 18 要求）"
  else
    check_fail "Node.js $NODE_VER 版本过低" \
      "需要 Node.js >= 18。运行: brew install node 或 nvm install --lts"
  fi
else
  check_fail "Node.js 未安装" \
    "运行: brew install node （推荐）或 通过 nvm 安装: https://github.com/nvm-sh/nvm"
fi

if command -v npm &>/dev/null; then
  check_pass "npm $(npm --version)"
else
  check_fail "npm 未安装" "通常随 Node.js 一起安装。重新安装 Node.js 即可"
fi

if command -v npx &>/dev/null; then
  check_pass "npx $(npx --version)"
else
  check_fail "npx 未安装" "通常随 npm 一起安装。运行: npm install -g npx"
fi
echo ""

# ---- 3. Python 3 ----
echo "【3/6】Python 3 环境（5 个 skill 需要）"

if command -v python3 &>/dev/null; then
  PY_VER=$(python3 --version 2>&1)
  check_pass "$PY_VER"
else
  check_fail "Python 3 未安装" \
    "运行: brew install python3 或从 https://www.python.org/downloads/ 下载"
fi

if command -v pip3 &>/dev/null; then
  check_pass "pip3 $(pip3 --version | awk '{print $2}')"
else
  check_warn "pip3 未安装" \
    "运行: python3 -m ensurepip --upgrade"
fi
echo ""

# ---- 4. Claude Code ----
echo "【4/6】Claude Code"

if command -v claude &>/dev/null; then
  check_pass "Claude Code 已安装"
else
  check_fail "Claude Code 未安装" \
    "运行: npm install -g @anthropic-ai/claude-code"
fi
echo ""

# ---- 5. Playwright MCP ----
echo "【5/6】Playwright MCP（浏览器自动化，5 个 skill 需要）"

CLAUDE_CONFIG="$HOME/.claude/settings.json"
if [ -f "$CLAUDE_CONFIG" ] && grep -q "playwright" "$CLAUDE_CONFIG" 2>/dev/null; then
  check_pass "Playwright MCP 已配置"
elif [ -f "$HOME/.claude.json" ] && grep -q "playwright" "$HOME/.claude.json" 2>/dev/null; then
  check_pass "Playwright MCP 已配置"
else
  check_fail "Playwright MCP 未配置" \
    '运行: npx @anthropic-ai/claude-code mcp add playwright -- npx @playwright/mcp@latest --headless'
fi
echo ""

# ---- 6. 可选工具 ----
echo "【6/6】可选工具"

if command -v jq &>/dev/null; then
  check_pass "jq 已安装（ondo-daily-report-generator 推荐）"
else
  check_warn "jq 未安装（仅 ondo-daily-report-generator 需要）" \
    "运行: brew install jq"
fi

if command -v git &>/dev/null; then
  check_pass "git $(git --version | awk '{print $3}')"
else
  check_warn "git 未安装（非必需，但推荐）" \
    "安装 Xcode CLI Tools 会自带 git"
fi

# matplotlib（tracking-weekly-reporter 生成图表需要）
if python3 -c "import matplotlib" &>/dev/null; then
  check_pass "matplotlib 已安装（tracking-weekly-reporter 图表生成）"
else
  check_warn "matplotlib 未安装（tracking-weekly-reporter 生成图表需要）" \
    "运行: pip3 install matplotlib"
fi

# pandas
if python3 -c "import pandas" &>/dev/null; then
  check_pass "pandas 已安装"
else
  check_warn "pandas 未安装（i18n-toolkit / tracking-weekly-reporter 需要）" \
    "运行: pip3 install pandas"
fi

# Pillow
if python3 -c "from PIL import Image" &>/dev/null; then
  check_pass "Pillow 已安装（i18n-toolkit 截图标注需要）"
else
  check_warn "Pillow 未安装（i18n-toolkit 红框截图标注需要）" \
    "运行: pip3 install Pillow"
fi

# 中文字体（matplotlib 图表中文渲染）
if python3 -c "
from matplotlib.font_manager import FontManager
fm = FontManager()
cjk = [f.name for f in fm.ttflist if any(k in f.name for k in ['PingFang','Heiti','Noto Sans CJK','WenQuanYi','SimHei'])]
assert len(cjk) > 0
" &>/dev/null 2>&1; then
  check_pass "中文字体可用（matplotlib 图表渲染）"
else
  check_warn "未检测到 CJK 中文字体（tracking-weekly-reporter 图表可能显示方块）" \
    "macOS 通常自带 PingFang，如有问题见 README 故障排查"
fi
echo ""

# ---- 汇总 ----
echo "======================================"
echo "  检查结果: ✅ $PASS 通过 | ❌ $FAIL 未通过 | ⚠️  $WARN 可选"
echo "======================================"
if [ "$FAIL" -gt 0 ]; then
  echo ""
  echo "  请先安装 ❌ 标记的依赖，再安装 skill。"
  echo "  安装顺序建议：Xcode CLI Tools → Homebrew → Node.js → Python3 → Claude Code → Playwright MCP"
fi
```

如果你不想复制脚本，也可以逐项手动检查：

### 逐项手动检查

#### 1. Xcode Command Line Tools（macOS 必需）

这是 macOS 上几乎所有开发工具的基础依赖。很多工具（git、make、编译器）都依赖它。

```bash
# 检查是否已安装
xcode-select -p

# 如果输出 "/Library/Developer/CommandLineTools" 说明已安装
# 如果报错，运行：
xcode-select --install
# 弹窗后点"安装"，等待约 5 分钟
```

#### 2. Homebrew（推荐）

macOS 上最方便的包管理器，用来安装 Node.js、Python、jq 等：

```bash
# 检查
brew --version

# 安装（如果没有）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Apple Silicon Mac 安装后需要手动添加到 PATH：
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

#### 3. Node.js >= 18 + npm + npx

5 个 skill 需要 Node.js 环境：`confluence-reader`(Playwright)、`jira-creator`(Playwright)、`design2track`、`tracking-weekly-reporter`(Playwright)、`ondo-daily-report-generator`。

```bash
# 检查
node --version   # 需要 >= v18
npm --version
npx --version

# 安装方式 A：Homebrew（推荐，简单直接）
brew install node

# 安装方式 B：NVM（适合需要多版本切换的场景）
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
# 重启终端后：
nvm install --lts
```

> **常见问题**：NVM 安装时报 `curl: (77) error setting certificate` 或编译失败 → 需要先装 Xcode CLI Tools（见第 1 步）

#### 4. Python 3 + pip3

5 个 skill 的脚本需要 Python：`prd-figma-checker`、`i18n-copy-reviewer`、`i18n-toolkit`、`ondo-monitor`、`dropbox-monitor`。

```bash
# 检查
python3 --version   # 需要 >= 3.8
pip3 --version

# 安装（如果没有）
brew install python3

# 如果 pip3 找不到：
python3 -m ensurepip --upgrade
```

#### 5. Claude Code

所有 skill 的运行环境：

```bash
# 检查
claude --version

# 安装
npm install -g @anthropic-ai/claude-code

# 如果 npm install 报权限错误：
sudo npm install -g @anthropic-ai/claude-code
# 或者用 npx 直接运行（不需要全局安装）：
npx @anthropic-ai/claude-code
```

#### 6. Playwright MCP（浏览器自动化）

5 个 skill 需要通过浏览器操作网页：`confluence-reader`、`jira-creator`、`prd-figma-checker`、`tracking-weekly-reporter`、`ondo-daily-report-generator`。

```bash
# 安装 Playwright MCP
npx @anthropic-ai/claude-code mcp add playwright -- npx @playwright/mcp@latest --headless

# 验证是否生效：重启 Claude Code，在对话中输入：
# "打开 https://www.google.com" → 如果能看到页面快照，说明正常
```

> **常见问题**：首次运行时浏览器可能需要下载（Chromium ~150MB）。如果报 `Browser not found`，在 Claude Code 对话中让它执行 `browser_install` 即可。

---

## 依赖关系总览

一图看清每个 skill 需要什么：

| Skill | Node.js | Python3 | Playwright | Figma Token | API Keys | pip install | 其他 |
|-------|:-------:|:-------:|:----------:|:-----------:|:--------:|:-----------:|:----:|
| task-recorder | - | - | - | - | - | - | git(可选) |
| task-manager | - | - | - | - | - | - | git(可选) |
| prd-reviewer | - | - | *(URL输入时)* | - | - | - | - |
| knowledge-archive | - | - | - | - | - | - | - |
| confluence-reader | * | - | **需要** | - | - | - | VPN/内网 |
| jira-creator | * | - | **需要** | - | - | - | VPN/内网 |
| tracking-weekly-reporter | * | **需要** | **需要** | - | - | matplotlib, pandas | 中文字体 |
| prd-figma-checker | * | **需要** | **需要** | **需要** | - | requests, python-dotenv | VPN/内网 |
| i18n-copy-reviewer | - | **需要** | - | **需要** | - | requests, python-dotenv | - |
| i18n-toolkit | - | **需要** | - | **需要** | AI API Key | requests, pandas, Pillow, openai, python-dotenv | - |
| design2track | **需要** | - | - | - | AI API Key | - | npm install |
| ondo-daily-report-generator | **需要** | - | **需要** | - | FMP + Polygon Key | - | jq(推荐) |
| ondo-monitor | - | **需要** | - | - | LLM API Key | yfinance, openai, python-dotenv | - |
| dropbox-monitor | - | **需要** | - | - | Lark Webhook | python-dotenv | - |

> `*` = 间接依赖（Playwright MCP 的运行需要 Node.js）
> `-` = 不需要
> **VPN/内网** = 访问 Confluence/Jira 等企业内部系统时需要

**按你的使用场景选装**：
- **只用纯文本 skill**（task-recorder / task-manager / prd-reviewer / knowledge-archive）→ 只需 Claude Code，零配置
- **需要看 Confluence / 建 Jira**（confluence-reader / jira-creator）→ 加装 Node.js + Playwright MCP
- **需要 Figma 相关**（prd-figma-checker / i18n-*）→ 加装 Python3 + pip 依赖 + Figma Token
- **全部都要** → 按"逐项手动检查"从头到尾装一遍

---

## 快速安装

### 方法 1：一键安装（推荐）

把整个文件夹复制到你的 Claude Code skills 目录：

```bash
# 解压
unzip skills-share-pack.zip

# 复制到 Claude Code skills 目录
cp -r skills-share-pack/* ~/.claude/skills/
```

重启 Claude Code 后，所有 skill 自动生效。

### 方法 2：按需安装

只想用某个 skill？单独复制对应文件夹即可：

```bash
# 例：只装 prd-reviewer
cp -r skills-share-pack/prd-reviewer ~/.claude/skills/
```

---

## 首次使用必读：配置清单

> 大部分 skill 开箱即用，不需要配什么。
> 但以下 8 个 skill 需要你配一下自己的环境信息，**打开 SKILL.md 搜索 `[SETUP]` 标记**，按提示填入即可。

### 需要配置的 Skill

| Skill | 需要配什么 | 耗时 |
|-------|-----------|------|
| **jira-creator** | 你公司的 Jira 地址 + 默认项目名 | 30秒 |
| **confluence-reader** | 你公司的 Confluence 地址 | 30秒 |
| **prd-figma-checker** | Figma API Token + `pip3 install -r scripts/requirements.txt` | 2分钟 |
| **i18n-copy-reviewer** | Figma API Token + `pip3 install -r scripts/requirements.txt` | 2分钟 |
| **i18n-toolkit** | Figma Token + AI API Key + `pip3 install -r scripts/requirements.txt` | 3分钟 |
| **design2track** | `npm install` + API Key + 埋点命名规范 | 5分钟 |
| **ondo-daily-report-generator** | FMP API Key + Polygon API Key + 安装 sub-skills 到 `~/.claude/skills/` | 5分钟 |
| **ondo-monitor** | LLM API Key + 通知渠道配置 + `pip3 install -r scripts/requirements.txt` | 3分钟 |
| **dropbox-monitor** | Dropbox 分享链接 + Lark Webhook + `pip3 install -r scripts/requirements.txt` | 2分钟 |

### 需要 Python 依赖但无需配置文件的 Skill

| Skill | 说明 | 额外安装 |
|-------|------|---------|
| **tracking-weekly-reporter** | 埋点数据周报自动生成 | `pip3 install matplotlib pandas`（图表生成） |

### 不需要配置的 Skill（直接用）

| Skill | 说明 |
|-------|------|
| **task-recorder** | 截图丢给 AI，自动提取待办 |
| **task-manager** | 每日任务管理、周汇总 |
| **prd-reviewer** | PRD 多角色自审（PM/前端/后端） |
| **knowledge-archive** | 项目经验自动归档 |

---

## 配置指南

### 1. Confluence / Jira 地址

涉及 skill：`confluence-reader`、`jira-creator`、`prd-reviewer`、`prd-figma-checker`、`i18n-toolkit`

打开对应 SKILL.md，把 `your-confluence.com` 替换成你公司实际的 Confluence 域名：

```
# 替换前
https://your-confluence.com/pages/viewpage.action?pageId=xxx

# 替换后（示例）
https://confluence.yourcompany.com/pages/viewpage.action?pageId=xxx
```

### 2. Figma API Token

涉及 skill：`prd-figma-checker`、`i18n-toolkit`、`i18n-copy-reviewer`

获取方式：
1. 打开 Figma → 头像 → Settings → Personal Access Tokens
2. 创建一个 token
3. 在对应 skill 的 `.env` 文件或配置段落中填入

### 3. AI API Key

涉及 skill：`i18n-toolkit`、`design2track`

如果你用的是公司统一代理：填代理地址和 key
如果直接用 Anthropic API：填 `https://api.anthropic.com` 和你的 key

### 4. Python 依赖安装

涉及 skill：`prd-figma-checker`、`i18n-copy-reviewer`、`i18n-toolkit`、`ondo-monitor`、`dropbox-monitor`

```bash
# 在对应 skill 目录下
cd ~/.claude/skills/<skill-name>
pip3 install -r scripts/requirements.txt
```

> **常见问题**：`pip3 install` 报权限错误？
> - 方案 A：加 `--user` 参数：`pip3 install --user -r scripts/requirements.txt`
> - 方案 B：使用虚拟环境：`python3 -m venv venv && source venv/bin/activate && pip install -r scripts/requirements.txt`

### 5. design2track 本地项目

这个 skill 是一个本地 Web 应用，你需要：
1. 进入 `design2track/design2track-app/`
2. `cp .env.example .env` 并填入 API Key
3. `npm install` 安装依赖
4. 修改 SKILL.md 中的路径指向你的本地目录
5. 修改事件命名规范为你公司标准

### 6. Ondo Daily Report Generator

这个 skill 需要 6 个数据 API 子 skill 配合使用：
1. `cp scripts/.env.example scripts/.env` 并填入 FMP 和 Polygon API Key
2. 复制子 skill：`cp -r ondo-daily-report-generator/scripts/sub-skills/* ~/.claude/skills/`
3. 安装 Playwright MCP 用于 Grok/ChatGPT 自动查询

API Key 注册（均有免费额度）：
- FMP: https://financialmodelingprep.com/developer
- Polygon: https://polygon.io

### 7. Ondo Monitor / Dropbox Monitor 通知配置

两个监控 skill 都支持飞书(Lark)通知：
1. 打开飞书群 → 设置 → 群机器人 → 添加自定义机器人
2. 复制 Webhook URL 到对应 `.env` 文件

Ondo Monitor 额外需要 LLM API Key（DeepSeek 或 OpenAI）用于生成中英文描述。

---

## Skill 一览

| # | Skill | 一句话说明 | 使用方式 |
|---|-------|-----------|---------|
| 1 | **task-recorder** | 截图识别，自动提取待办 | 发截图给 AI |
| 2 | **task-manager** | 每日任务管理、周汇总 | "今天有什么要做的" |
| 3 | **confluence-reader** | 会前预审 Confluence 文档 | 发链接给 AI |
| 4 | **prd-reviewer** | PRD 多视角自审 | `/prd-review <链接>` |
| 5 | **knowledge-archive** | 项目经验归档到知识库 | "归档这个项目的经验" |
| 6 | **prd-figma-checker** | PRD ↔ Figma 一致性检查 | 同时发 PRD 链接 + Figma 链接 |
| 7 | **design2track** | UI 截图生成埋点规格 | `/design2track` |
| 8 | **i18n-copy-reviewer** | 英文文案质量检查 | `/copy-review <Figma链接>` |
| 9 | **i18n-toolkit** | 翻译上下文 + 红框标注 | 发 Figma 链接 + Key 列表 |
| 10 | **tracking-weekly-reporter** | 埋点数据周报全自动 | "生成本周埋点周报" |
| 11 | **ondo-daily-report-generator** | AI 生成 Ondo 美股日报 | "生成今天的 Ondo 日报" |
| 12 | **ondo-monitor** | Ondo 新增代币实时监控 | `python3 scripts/monitor.py` |
| 13 | **dropbox-monitor** | Dropbox 文件夹变动 Lark 通知 | `python3 scripts/monitor.py` |
| 14 | **jira-creator** | 需求描述自动创建 Jira Issue | `/jira <需求描述>` |

---

## 常见问题 & 故障排查

### Q: `xcode-select --install` 弹窗后安装失败？

可能是网络问题。尝试：
```bash
# 方法 1：重试
sudo xcode-select --reset
xcode-select --install

# 方法 2：直接从 Apple 下载
# 访问 https://developer.apple.com/download/more/
# 搜索 "Command Line Tools" 下载最新版 dmg 安装
```

### Q: `brew install node` 报错？

```bash
# 先确认 Homebrew 路径正确
which brew

# Apple Silicon Mac 常见问题：PATH 没配好
# 运行以下命令后重试：
eval "$(/opt/homebrew/bin/brew shellenv)"
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile

# 更新 Homebrew 后重试
brew update && brew install node
```

### Q: NVM 安装失败（curl 报证书错误）？

这通常是因为 Xcode CLI Tools 没装或版本太旧：
```bash
# 先装 Xcode CLI Tools
xcode-select --install

# 装完后重试 NVM
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
```

> 其实如果你不需要多版本管理，**直接用 `brew install node` 更简单**，不需要 NVM。

### Q: `pip3 install` 报 `externally-managed-environment` 错误？

Python 3.12+ 默认不允许直接 pip install 到系统。解决方案：
```bash
# 方案 A：用 --break-system-packages（简单但不推荐长期使用）
pip3 install --break-system-packages -r scripts/requirements.txt

# 方案 B：用虚拟环境（推荐）
cd ~/.claude/skills/<skill-name>
python3 -m venv venv
source venv/bin/activate
pip install -r scripts/requirements.txt
```

### Q: Playwright 浏览器打不开？

```bash
# 在 Claude Code 对话中，让 AI 执行 browser_install
# 或者手动安装：
npx playwright install chromium
```

### Q: Playwright MCP 报 `No MCP tool named browser_navigate`？

说明 Playwright MCP 没有正确注册。检查并重新添加：
```bash
# 查看当前 MCP 配置
cat ~/.claude/settings.json | grep -A5 playwright

# 如果没有，重新添加：
npx @anthropic-ai/claude-code mcp add playwright -- npx @playwright/mcp@latest --headless

# 添加后必须重启 Claude Code 才能生效
```

### Q: tracking-weekly-reporter 图表中文显示为方块 / `findfont` 警告？

这是 matplotlib 找不到中文字体。macOS 通常自带 PingFang，但 matplotlib 可能未识别：
```bash
# 方案 A：在 Python 脚本中指定字体（SKILL.md 中已配置）
# matplotlib 中使用 PingFang HK 或 Heiti TC

# 方案 B：清除 matplotlib 字体缓存后重试
python3 -c "import matplotlib; print(matplotlib.get_cachedir())"
# 删除输出目录中的 fontlist-*.json 文件后重新运行

# 方案 C：安装 Noto Sans CJK 字体
brew install font-noto-sans-cjk
```

### Q: `ModuleNotFoundError: No module named 'matplotlib'` / `'pandas'` / `'PIL'` 等？

这些是 Python 包依赖，需要单独安装：
```bash
# tracking-weekly-reporter 需要
pip3 install matplotlib pandas

# i18n-toolkit 需要
pip3 install requests pandas Pillow openai python-dotenv

# ondo-monitor 需要
pip3 install yfinance openai python-dotenv

# 或者进入对应 skill 目录，安装 requirements.txt（如果有）
cd ~/.claude/skills/<skill-name>
pip3 install -r scripts/requirements.txt
```

### Q: 访问 Confluence / Jira 报超时或连接拒绝？

这些是企业内部系统，需要：
1. **连接公司 VPN** 或处于公司内网环境
2. 首次访问需要在 Playwright 浏览器中**手动完成 SSO 登录**
3. 登录后 Cookie 会保存约 7-14 天，后续无需重复登录

### Q: `npm install` 时报 `gyp ERR! build error`（编译错误）？

通常是 Xcode CLI Tools 版本太旧或未装全：
```bash
# 重装 Xcode CLI Tools
sudo rm -rf /Library/Developer/CommandLineTools
xcode-select --install

# 装完后重试 npm install
```

### Q: 安装后 skill 没生效？

重启 Claude Code（退出再进），或在对话中输入 `/skills` 查看已加载的 skill。

### Q: 某个 skill 报错说找不到文件？

检查 SKILL.md 中的路径配置，搜索 `[SETUP]` 标记，确认已替换为你本地的实际路径。

### Q: 可以自己修改 skill 吗？

当然可以。SKILL.md 就是纯 Markdown，直接编辑就行。改完重启生效。

### Q: 怎么卸载某个 skill？

删除 `~/.claude/skills/` 下对应的文件夹即可。

---

## 格式说明

每个 skill 遵循 [Claude 官方 Agent Skills 标准](https://github.com/anthropics/skills)：

```
skill-name/
└── SKILL.md    ← YAML frontmatter + Markdown 指令
```

YAML frontmatter 包含 `name` 和 `description`，Claude Code 据此自动识别和加载。
