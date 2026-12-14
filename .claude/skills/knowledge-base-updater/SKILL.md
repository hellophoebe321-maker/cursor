---
name: knowledge-base-updater
description: Read Confluence documents and update persistent knowledge base files. Batch-extract content from multiple URLs, structure into product knowledge, and maintain memory files. Use when the user provides Confluence links to build/update a knowledge base, or says "更新知识库", "补充知识库", "整理文档到知识库".
---

# Knowledge Base Updater

批量读取 Confluence 文档，提取结构化产品知识，更新持久化知识库文件。

## 触发场景

- 用户说"更新知识库"、"补充知识库"、"整理文档到知识库"
- 用户提供一批 Confluence 链接，要求提取和整理
- 用户指出知识库中的信息有误，需要修正
- 用户新增了文档，需要同步到知识库

## 知识库存储位置

所有知识库文件存放在：
```
~/.claude/projects/-Users-panphoebe-Desktop-Cursor/memory/
```

已有文件：
- `MEMORY.md` — 索引文件（会自动加载到对话上下文，保持简洁）
- `user-profile.md` — 用户背景信息
- `recurring-tasks.md` — 周期性任务定义
- `dex-product.md` — DEX 产品线知识库
- `topic-rush.md` — Topic Rush 模块知识库

新增模块时，创建 `<module-name>.md` 并在 `MEMORY.md` 中添加链接。

## 工作流程

### Step 1: 确认范围

明确用户要更新哪个知识库文件、涉及哪些文档 URL。

如果是新模块：
1. 创建 `<module-name>.md`，用标准模版初始化
2. 在 `MEMORY.md` 中添加索引链接

### Step 2: 批量读取文档

使用 Playwright 的 `browser_run_code` 批量访问 Confluence 页面并提取内容：

```javascript
async (page) => {
  const urls = [/* 目标 URL 列表 */];
  const results = [];
  for (const url of urls) {
    try {
      await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 15000 });
      await page.waitForSelector('#main-content', { timeout: 10000 });
      const title = await page.title();
      const content = await page.evaluate(() => {
        const el = document.querySelector('#main-content');
        return el ? el.innerText.substring(0, 3000) : 'No content';
      });
      results.push({ url, title: title.replace(' - Web3 Wallet - Confluence', ''), content });
    } catch (e) {
      results.push({ url, title: 'Error', content: e.message.substring(0, 200) });
    }
  }
  return JSON.stringify(results);
}
```

> **注意**：每批建议不超过 5-7 个 URL，避免结果过大。如果文档很多，分批执行。

结果文件如果过大，用 Bash + Python 解析：
```bash
python3 -c "
import json
with open('<result_file>') as f:
    data = json.load(f)
text = data[0]['text'].replace('### Result\n', '')
first_line = text.split('\n')[0]
result = json.loads(json.loads(first_line))
for item in result:
    print('=' * 80)
    print('TITLE:', item['title'])
    print('URL:', item['url'])
    print('CONTENT:', item['content'][:2000])
    print()
"
```

### Step 3: 整理与更新

将提取的内容整理为结构化知识，更新知识库文件：

1. **文档链接**：把 `Page XXXXXX` 替换为实际页面标题
2. **产品信息**：提取核心功能、用户场景、技术细节等，归入对应章节
3. **版本历史**：从文档中的时间线信息整理版本记录
4. **去重合并**：多篇文档涉及同一功能时，合并为一条完整描述

### Step 4: 用户确认

更新完成后：
1. 列出本次更新摘要（新增/修改了哪些章节）
2. 提示用户 review（`open <file_path>` 打开查看）
3. 根据用户反馈修正

## 知识库文件模版

新模块使用以下模版：

```markdown
# <Module Name> - Product Knowledge Base

## Module Overview
- **Product Line**: <产品线>
- **Module**: <模块名>
- **Phoebe's Role**: <角色>
- **Platform**: <Web / APP / 两端>
- **Supported Chains**: <支持的链>

## Team
| Role | Name |
|------|------|
| PM | |
| Frontend | |
| Backend | |
| Product Designer | |
| QA | |

## Key Documents
<!-- 按类别分组，每条包含标题和简要说明 -->

## Product Details

### What is <Module>
<!-- 一段话描述 -->

### Core Features
<!-- 核心功能模块，每个功能一个子标题 -->

### Key Metrics
<!-- 核心指标定义 -->

### Version History
| 版本 | 时间 | 主要内容 |
|------|------|----------|
```

## 更新原则

- **用户说的优先于文档**：如果用户纠正了某个信息，以用户口述为准更新，不要用文档内容覆盖回去
- **保持简洁**：知识库是结构化参考，不是文档原文搬运。提炼要点，不要大段复制
- **标注过时信息**：如果某功能已被迭代替代，用 `> V1.0 历史：...` 格式标注，而不是删除
- **区分平台差异**：Web 和 APP 的功能差异需明确标注，不要混在一起写

## 错误处理

| 错误 | 处理 |
|------|------|
| Confluence 未登录 | 提示用户在浏览器窗口登录后继续 |
| 页面无权限 | 记录该 URL，告知用户跳过，继续处理其他 URL |
| 浏览器进程冲突 | `pkill -f "mcp-chrome"` + 删除 SingletonLock |
| 页面内容为空 | 标记该页面可能已归档或迁移，告知用户 |
