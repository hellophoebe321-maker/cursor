# Excalidraw → Confluence 导出功能 设计文档

**日期：** 2026-03-26
**状态：** 已批准，待实现
**依赖：** excalidraw-custom 工具（`~/Desktop/excalidraw-custom/`）

---

## 背景与目标

用户在 excalidraw-custom 工具里画好流程图或配图后，需要把图片嵌入到 Confluence PRD 文档的对应章节。目前需要手动导出 → 手动上传 → 手动找位置插入，步骤繁琐。

**目标：** 在工具里添加「导出配图」按钮，配合 Claude 完成从画图到 PRD 嵌图的全流程自动化。

---

## 整体流程

```
用户画完图
  → 点「导出配图」→ 填图表名称 → PNG 保存到本地
  → 告诉 Claude：把这张图放进 [Confluence URL]
  → Claude 读页面结构 → 按名称匹配章节 → 上传图片 → 嵌入正文
```

---

## Part 1：工具侧改动（excalidraw-custom）

### 新增组件：ExportPanel

位置：`TemplateSidebar` 底部，分割线下方。

**交互流程：**

1. 用户点击「📤 导出配图」按钮
2. 侧边栏底部展开一个输入区域：
   ```
   图表名称：[____________]
   [取消]  [保存]
   ```
3. 用户填入名称（如"用户流程"、"模块结构"）并点保存
4. 前端调用 Excalidraw API `exportToBlob()` 获取 PNG 数据
5. 前端 POST `/api/save-image` 发送 PNG blob + 名称
6. Vite 服务端插件将文件保存到 `~/Desktop/excalidraw-exports/{名称}-{timestamp}.png`
7. 侧边栏底部显示成功通知：`✓ 已保存 用户流程-2026-03-26-143022.png`

**导出设置：**
- 背景色：`#181A20`（与画布一致）
- 分辨率：2x（清晰度适合文档展示）
- 格式：PNG

### 新增 Vite 服务端插件

在 `vite.config.js` 中添加自定义插件，提供：

```
POST /api/save-image
Body: { name: string, imageData: base64 string }
Response: { filename: string }
```

保存路径：`~/Desktop/excalidraw-exports/`（不存在时自动创建）。

### 文件结构变更

```
excalidraw-custom/
├── src/
│   ├── App.jsx                  （修改：集成 ExportPanel）
│   ├── ExportPanel.jsx          （新增：导出按钮 + 命名输入 + 通知）
│   ├── ExportPanel.css          （新增：导出区样式）
│   └── ...（现有文件不变）
└── vite.config.js               （修改：添加 save-image 插件）
```

---

## Part 2：Claude 侧 Confluence 流程

**触发方式：** 用户说"把刚才那张图放进 [Confluence URL]"（可选补充章节提示）

**Claude 执行步骤：**

### Step 1：找图
读取 `~/Desktop/excalidraw-exports/`，取修改时间最新的 PNG 文件。
文件名中的名称（如"用户流程"）作为章节匹配的提示词。

### Step 2：读页面结构
通过 Confluence REST API 获取页面内容：
```
GET /rest/api/content/{pageId}?expand=body.storage,version
Authorization: Bearer {token}
```
解析 `body.storage` 中的标题层级（`<h1>`/`<h2>`/`<h3>` 及 Confluence heading 宏），提取所有章节名称。

### Step 3：匹配章节
用文件名中的图表名称模糊匹配页面章节标题（不区分大小写，支持部分匹配）。

- **找到唯一匹配**：直接使用该章节
- **找到多个候选**：列出候选项，让用户确认
- **未找到**：列出当前页面所有章节，询问放哪里或是否新建

### Step 4：上传图片为附件
```
POST /rest/api/content/{pageId}/child/attachment
Authorization: Bearer {token}
Content-Type: multipart/form-data
```
上传 PNG 文件，获取返回的 attachment filename。

### Step 5：嵌入正文

在目标章节末尾插入 Confluence 图片宏（章节末尾定义为：目标标题之后、下一个同级或更高级标题之前；如为最后一个章节则插入到文档末尾）：
```xml
<ac:image ac:width="800">
  <ri:attachment ri:filename="{filename}" />
</ac:image>
```

通过 PUT 更新页面内容（需要带正确的 version number 防止冲突）：
```
PUT /rest/api/content/{pageId}
Body: { version: {n+1}, body: { storage: { value: {updated_html} } } }
```

### 错误处理

| 情况 | 处理方式 |
|------|----------|
| exports 目录为空 | 告知用户先在工具里导出图片 |
| 章节未找到 | 列出页面章节列表，让用户选择或确认新建 |
| 页面版本冲突（409） | 重新获取最新 version，重试一次 |
| API 权限错误（403） | 提示用户检查 Confluence Token 是否有效 |

---

## 不在范围内（本期不做）

- 批量上传多张图
- 替换已有图片（只做新增插入）
- 自动识别画布内容来推断图表名称

---

## 成功标准

- 点「导出配图」→ 填名称 → 文件出现在 `~/Desktop/excalidraw-exports/`
- 告诉 Claude 页面 URL → Claude 找到正确章节 → 图片出现在 Confluence 文档正文
- 图片以内嵌形式显示（不是附件链接）
