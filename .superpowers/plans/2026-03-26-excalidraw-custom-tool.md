# Excalidraw 定制模板工具 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 基于 @excalidraw/excalidraw npm 包构建一个本地运行的画图工具，左侧模板面板支持一键插入 4 个预置流程图模板。

**Architecture:** Vite + React 单页应用，@excalidraw/excalidraw 组件占据右侧主体，左侧 240px 固定侧边栏展示模板库。点击模板时计算当前视口中心并将模板元素插入画布中央。

**Tech Stack:** Node.js 18+, Vite 5, React 18, @excalidraw/excalidraw 0.17+, nanoid

**Project location:** `~/Desktop/excalidraw-custom/`

**Spec:** `docs/superpowers/specs/2026-03-26-excalidraw-custom-tool-design.md`

---

## File Map

| 文件 | 职责 |
|------|------|
| `src/App.jsx` | 主布局：左侧边栏 + 右画布，持有 excalidrawAPI state |
| `src/ExcalidrawCanvas.jsx` | Excalidraw 组件封装，通过 callback 向上暴露 API |
| `src/TemplateSidebar.jsx` | 左侧模板面板，分类折叠，点击插入 |
| `src/TemplateSidebar.css` | 侧边栏样式 |
| `src/templates.js` | 所有模板数据（唯一需要日后维护的文件）|
| `src/insertTemplate.js` | 计算视口中心坐标 + 注入新 ID + 调用 updateScene |
| `src/index.css` | 全局重置样式 |
| `启动.command` | 双击启动脚本 |

---

## Task 1: 项目脚手架

**Files:**
- Create: `~/Desktop/excalidraw-custom/`（项目根目录）
- Modify: `src/index.css`

- [ ] **Step 1: 创建 Vite React 项目**

```bash
cd ~/Desktop
npm create vite@latest excalidraw-custom -- --template react
cd excalidraw-custom
```

Expected: 看到 `Done. Now run: cd excalidraw-custom && npm install`

- [ ] **Step 2: 安装依赖**

```bash
npm install
npm install @excalidraw/excalidraw nanoid
```

Expected: 无报错，`node_modules/` 目录生成

- [ ] **Step 3: 替换全局样式**

Replace `src/index.css` with:

```css
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #root {
  width: 100%;
  height: 100%;
  overflow: hidden;
}
```

- [ ] **Step 4: 验证开发服务器**

```bash
npm run dev
```

Expected: 浏览器打开 `http://localhost:5173`，显示默认 Vite + React 页面，无报错

- [ ] **Step 5: 初始化 git 并提交**

```bash
git init
git add .
git commit -m "chore: scaffold vite react project"
```

---

## Task 2: 模板数据

**Files:**
- Create: `src/templates.js`

- [ ] **Step 1: 创建模板数据文件**

Create `src/templates.js`:

```js
// 模板数据 — 每个模板是 Excalidraw elements 数组
// 添加新模板：在对应 category.templates 数组末尾追加 { id, name, elements }

const D = {
  angle: 0,
  strokeColor: "#1e1e1e",
  backgroundColor: "#ffffff",
  fillStyle: "solid",
  strokeWidth: 2,
  strokeStyle: "solid",
  roughness: 0,
  opacity: 100,
  groupIds: [],
  frameId: null,
  seed: 1,
  version: 1,
  versionNonce: 0,
  isDeleted: false,
  boundElements: [],
  updated: 1,
  link: null,
  locked: false,
};

function rect(id, x, y, w, h, label, rounded = true) {
  return [
    {
      ...D,
      id,
      type: "rectangle",
      x, y, width: w, height: h,
      roundness: rounded ? { type: 3 } : null,
      boundElements: [{ type: "text", id: id + "_t" }],
    },
    {
      ...D,
      id: id + "_t",
      type: "text",
      x: x + 8, y: y + h / 2 - 12,
      width: w - 16, height: 24,
      text: label,
      fontSize: 14, fontFamily: 1,
      textAlign: "center", verticalAlign: "middle",
      containerId: id,
    },
  ];
}

function ellipse(id, x, y, w, h, label) {
  return [
    {
      ...D,
      id,
      type: "ellipse",
      x, y, width: w, height: h,
      backgroundColor: "#e9ecef",
      boundElements: [{ type: "text", id: id + "_t" }],
    },
    {
      ...D,
      id: id + "_t",
      type: "text",
      x: x + 4, y: y + h / 2 - 12,
      width: w - 8, height: 24,
      text: label,
      fontSize: 14, fontFamily: 1,
      textAlign: "center", verticalAlign: "middle",
      containerId: id,
    },
  ];
}

function diamond(id, x, y, w, h, label) {
  return [
    {
      ...D,
      id,
      type: "diamond",
      x, y, width: w, height: h,
      backgroundColor: "#fff3bf",
      boundElements: [{ type: "text", id: id + "_t" }],
    },
    {
      ...D,
      id: id + "_t",
      type: "text",
      x: x + 8, y: y + h / 2 - 12,
      width: w - 16, height: 24,
      text: label,
      fontSize: 14, fontFamily: 1,
      textAlign: "center", verticalAlign: "middle",
      containerId: id,
    },
  ];
}

function arrow(id, x1, y1, x2, y2, startId, endId) {
  return [
    {
      ...D,
      id,
      type: "arrow",
      x: x1, y: y1,
      width: x2 - x1, height: y2 - y1,
      points: [[0, 0], [x2 - x1, y2 - y1]],
      startBinding: startId ? { elementId: startId, focus: 0, gap: 8 } : null,
      endBinding: endId ? { elementId: endId, focus: 0, gap: 8 } : null,
      backgroundColor: "transparent",
      roundness: { type: 2 },
    },
  ];
}

// ── 模板 1：基础流程 ────────────────────────────────────────
const BASIC_FLOW = [
  ...ellipse("bf_s",   0, 30,  80, 40, "开始"),
  ...rect(   "bf_p1", 120, 20, 120, 60, "页面 A"),
  ...rect(   "bf_p2", 290, 20, 120, 60, "页面 B"),
  ...ellipse("bf_e",  460, 30,  80, 40, "结束"),
  ...arrow("bf_a1",  80, 50, 120, 50, "bf_s",  "bf_p1"),
  ...arrow("bf_a2", 240, 50, 290, 50, "bf_p1", "bf_p2"),
  ...arrow("bf_a3", 410, 50, 460, 50, "bf_p2", "bf_e"),
];

// ── 模板 2：带判断分支 ──────────────────────────────────────
const BRANCH_FLOW = [
  ...ellipse("br_s",    0,  50,  80,  40, "开始"),
  ...rect(   "br_p1", 120,  40, 120,  60, "页面 A"),
  ...diamond("br_d",  290,  20, 120,  90, "判断？"),
  ...rect(   "br_y",  460,   0, 120,  60, "页面 B"),
  ...ellipse("br_e1", 630,  10,  80,  40, "结束"),
  ...rect(   "br_n",  460, 110, 120,  60, "页面 C"),
  ...ellipse("br_e2", 630, 120,  80,  40, "结束"),
  ...arrow("br_a1",  80,  70, 120,  70, "br_s",  "br_p1"),
  ...arrow("br_a2", 240,  70, 290,  65, "br_p1", "br_d"),
  ...arrow("br_ay", 410,  30, 460,  30, "br_d",  "br_y"),
  ...arrow("br_an", 410, 110, 460, 140, "br_d",  "br_n"),
  ...arrow("br_a3", 580,  30, 630,  30, "br_y",  "br_e1"),
  ...arrow("br_a4", 580, 140, 630, 140, "br_n",  "br_e2"),
];

// ── 模板 3：模块关系图 ──────────────────────────────────────
const MODULE_REL = [
  ...rect("mr_a",   0,   0, 120, 50, "模块 A"),
  ...rect("mr_b", 200,   0, 120, 50, "模块 B"),
  ...rect("mr_c",   0, 120, 120, 50, "模块 C"),
  ...rect("mr_d", 200, 120, 120, 50, "模块 D"),
  ...arrow("mr_ab", 120,  25, 200,  25, "mr_a", "mr_b"),
  ...arrow("mr_ac",  60,  50,  60, 120, "mr_a", "mr_c"),
  ...arrow("mr_cd", 120, 145, 200, 145, "mr_c", "mr_d"),
];

// ── 模板 4：功能架构图 ──────────────────────────────────────
const FEATURE_ARCH = [
  ...rect("fa_r",  100,   0, 140, 50, "系统 / 功能"),
  ...rect("fa_a",    0, 120, 100, 50, "子模块 A"),
  ...rect("fa_b",  120, 120, 100, 50, "子模块 B"),
  ...rect("fa_c",  240, 120, 100, 50, "子模块 C"),
  ...arrow("fa_ra", 130,  50,  50, 120, "fa_r", "fa_a"),
  ...arrow("fa_rb", 170,  50, 170, 120, "fa_r", "fa_b"),
  ...arrow("fa_rc", 210,  50, 290, 120, "fa_r", "fa_c"),
];

export const TEMPLATE_CATEGORIES = [
  {
    id: "user-flow",
    name: "用户流程图",
    templates: [
      { id: "basic-flow",  name: "基础流程",   elements: BASIC_FLOW },
      { id: "branch-flow", name: "带判断分支", elements: BRANCH_FLOW },
    ],
  },
  {
    id: "prd",
    name: "PRD 配图",
    templates: [
      { id: "module-rel",   name: "模块关系图", elements: MODULE_REL },
      { id: "feature-arch", name: "功能架构图", elements: FEATURE_ARCH },
    ],
  },
];
```

- [ ] **Step 2: 验证 import 无报错**

在 `src/main.jsx` 顶部临时加：
```js
import { TEMPLATE_CATEGORIES } from './templates.js';
console.log(TEMPLATE_CATEGORIES);
```
Run `npm run dev` → 打开 DevTools Console → 看到两个 category 对象，无报错。验证后删除这两行。

- [ ] **Step 3: Commit**

```bash
git add src/templates.js
git commit -m "feat: add 4 diagram templates data"
```

---

## Task 3: 模板插入工具函数

**Files:**
- Create: `src/insertTemplate.js`

- [ ] **Step 1: 创建工具函数**

Create `src/insertTemplate.js`:

```js
import { nanoid } from "nanoid";

/**
 * 将模板元素插入到 Excalidraw 画布的当前视口中央
 * @param {object} excalidrawAPI - Excalidraw API 实例
 * @param {Array}  templateElements - 模板 elements 数组
 */
export function insertTemplate(excalidrawAPI, templateElements) {
  const appState = excalidrawAPI.getAppState();
  const { scrollX, scrollY, zoom, width, height } = appState;

  // 视口中央（场景坐标）
  const viewCX = -scrollX + width / 2 / zoom.value;
  const viewCY = -scrollY + height / 2 / zoom.value;

  // 模板自身的边界框（排除 text 元素，因为它们跟随容器）
  const shapes = templateElements.filter((e) => e.type !== "text");
  const xs = shapes.map((e) => e.x);
  const ys = shapes.map((e) => e.y);
  const x2s = shapes.map((e) => e.x + (e.width || 0));
  const y2s = shapes.map((e) => e.y + (e.height || 0));

  const tmplCX = (Math.min(...xs) + Math.max(...x2s)) / 2;
  const tmplCY = (Math.min(...ys) + Math.max(...y2s)) / 2;

  const dx = viewCX - tmplCX;
  const dy = viewCY - tmplCY;

  // 为每个元素生成新 ID，避免与画布已有元素冲突
  const idMap = {};
  templateElements.forEach((el) => {
    idMap[el.id] = nanoid();
  });

  const newElements = templateElements.map((el) => {
    const next = { ...el, id: idMap[el.id], x: el.x + dx, y: el.y + dy };

    if (el.startBinding?.elementId) {
      next.startBinding = { ...el.startBinding, elementId: idMap[el.startBinding.elementId] ?? el.startBinding.elementId };
    }
    if (el.endBinding?.elementId) {
      next.endBinding = { ...el.endBinding, elementId: idMap[el.endBinding.elementId] ?? el.endBinding.elementId };
    }
    if (el.containerId) {
      next.containerId = idMap[el.containerId] ?? el.containerId;
    }
    if (el.boundElements?.length) {
      next.boundElements = el.boundElements.map((be) => ({ ...be, id: idMap[be.id] ?? be.id }));
    }

    return next;
  });

  const current = excalidrawAPI.getSceneElements();
  excalidrawAPI.updateScene({ elements: [...current, ...newElements] });
}
```

- [ ] **Step 2: Commit**

```bash
git add src/insertTemplate.js
git commit -m "feat: add insertTemplate with viewport-centered insertion"
```

---

## Task 4: ExcalidrawCanvas 组件

**Files:**
- Create: `src/ExcalidrawCanvas.jsx`

- [ ] **Step 1: 创建组件**

Create `src/ExcalidrawCanvas.jsx`:

```jsx
import { Excalidraw } from "@excalidraw/excalidraw";
import "@excalidraw/excalidraw/index.css";

export function ExcalidrawCanvas({ onAPIReady }) {
  return (
    <div style={{ width: "100%", height: "100%" }}>
      <Excalidraw
        excalidrawAPI={(api) => onAPIReady(api)}
        initialData={{
          appState: { viewBackgroundColor: "#f8f9fa" },
        }}
      />
    </div>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add src/ExcalidrawCanvas.jsx
git commit -m "feat: add ExcalidrawCanvas component"
```

---

## Task 5: TemplateSidebar 组件

**Files:**
- Create: `src/TemplateSidebar.jsx`
- Create: `src/TemplateSidebar.css`

- [ ] **Step 1: 创建侧边栏组件**

Create `src/TemplateSidebar.jsx`:

```jsx
import { useState } from "react";
import { TEMPLATE_CATEGORIES } from "./templates.js";
import { insertTemplate } from "./insertTemplate.js";
import "./TemplateSidebar.css";

export function TemplateSidebar({ excalidrawAPI }) {
  const [open, setOpen] = useState(
    Object.fromEntries(TEMPLATE_CATEGORIES.map((c) => [c.id, true]))
  );

  const toggle = (id) => setOpen((prev) => ({ ...prev, [id]: !prev[id] }));

  return (
    <div className="sidebar">
      <div className="sidebar-header">📋 模板库</div>
      {TEMPLATE_CATEGORIES.map((cat) => (
        <div key={cat.id} className="category">
          <button className="category-title" onClick={() => toggle(cat.id)}>
            <span>{open[cat.id] ? "▼" : "▶"}</span>
            {cat.name}
          </button>
          {open[cat.id] && (
            <div className="template-list">
              {cat.templates.map((tpl) => (
                <button
                  key={tpl.id}
                  className="template-item"
                  onClick={() => excalidrawAPI && insertTemplate(excalidrawAPI, tpl.elements)}
                >
                  {tpl.name}
                </button>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
```

- [ ] **Step 2: 创建侧边栏样式**

Create `src/TemplateSidebar.css`:

```css
.sidebar {
  width: 240px;
  height: 100%;
  background: #f1f3f5;
  border-right: 1px solid #dee2e6;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  flex-shrink: 0;
}

.sidebar-header {
  padding: 14px 16px;
  font-size: 14px;
  font-weight: 600;
  color: #343a40;
  border-bottom: 1px solid #dee2e6;
}

.category {
  border-bottom: 1px solid #dee2e6;
}

.category-title {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  background: none;
  border: none;
  font-size: 13px;
  font-weight: 600;
  color: #495057;
  cursor: pointer;
  text-align: left;
}

.category-title:hover {
  background: #e9ecef;
}

.template-list {
  padding: 4px 8px 8px;
}

.template-item {
  width: 100%;
  padding: 8px 12px;
  background: #ffffff;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  margin-bottom: 4px;
  font-size: 13px;
  color: #343a40;
  cursor: pointer;
  text-align: left;
  transition: background 0.15s;
}

.template-item:hover {
  background: #e7f5ff;
  border-color: #74c0fc;
}

.template-item:active {
  background: #d0ebff;
}
```

- [ ] **Step 3: Commit**

```bash
git add src/TemplateSidebar.jsx src/TemplateSidebar.css
git commit -m "feat: add TemplateSidebar with collapsible categories"
```

---

## Task 6: App 主布局

**Files:**
- Modify: `src/App.jsx`

- [ ] **Step 1: 重写 App.jsx**

Replace the full contents of `src/App.jsx` with:

```jsx
import { useState } from "react";
import { ExcalidrawCanvas } from "./ExcalidrawCanvas.jsx";
import { TemplateSidebar } from "./TemplateSidebar.jsx";

export default function App() {
  const [excalidrawAPI, setExcalidrawAPI] = useState(null);

  return (
    <div style={{ display: "flex", width: "100%", height: "100%" }}>
      <TemplateSidebar excalidrawAPI={excalidrawAPI} />
      <div style={{ flex: 1, height: "100%" }}>
        <ExcalidrawCanvas onAPIReady={setExcalidrawAPI} />
      </div>
    </div>
  );
}
```

- [ ] **Step 2: 手动验证所有功能**

Run `npm run dev`，逐项检查：

1. 左侧模板面板可见，标题「📋 模板库」
2. 「用户流程图」和「PRD 配图」两个分类，点击可折叠/展开
3. 点击「基础流程」→ 画布中央出现 开始→页面A→页面B→结束 图形
4. 点击「带判断分支」→ 出现含菱形判断框和双分支的流程图
5. 点击「模块关系图」→ 出现 4 个模块方块 + 带箭头连线
6. 点击「功能架构图」→ 出现 1 父节点 + 3 子节点的层级结构
7. 多次点击同一模板 → 每次插入一个新副本（不覆盖已有内容）
8. 导出 PNG 功能正常（右上角菜单）

- [ ] **Step 3: Commit**

```bash
git add src/App.jsx
git commit -m "feat: wire up App layout with sidebar + canvas"
```

---

## Task 7: 启动脚本

**Files:**
- Create: `启动.command`

- [ ] **Step 1: 创建脚本文件**

Create `启动.command`（项目根目录）:

```bash
#!/bin/bash
# 进入脚本所在目录（无论从哪里双击都能找到项目）
cd "$(dirname "$0")"

# 启动开发服务器（后台运行）
npm run dev &

# 等待服务器就绪
sleep 3

# 打开浏览器
open http://localhost:5173

# 等待后台进程（保持终端窗口打开）
wait
```

- [ ] **Step 2: 赋予执行权限**

```bash
chmod +x 启动.command
```

- [ ] **Step 3: 验证双击启动**

双击 `启动.command` → 等待 3 秒 → 浏览器自动打开 → 页面正常显示

- [ ] **Step 4: Final commit**

```bash
git add 启动.command
git commit -m "chore: add 启动.command one-click launch script"
```

---

## 验收清单

- [ ] 双击 `启动.command` 可正常打开工具
- [ ] 左侧 4 个模板全部可点击插入
- [ ] 插入位置在当前视口中央
- [ ] 多次点击模板，每次创建新副本
- [ ] Excalidraw 原生功能正常（绘图、撤销、导出 PNG）
- [ ] 分类可折叠/展开
