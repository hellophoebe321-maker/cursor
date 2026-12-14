# Excalidraw Confluence Export Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an "导出配图" button to the excalidraw-custom sidebar that saves a named PNG to `~/Desktop/excalidraw-exports/` so Claude can later read it, upload it to Confluence, and embed it inline.

**Architecture:** A Vite server plugin handles the `/api/save-image` endpoint (Node.js `fs.writeFileSync`). A new React component `ExportPanel` lives at the bottom of `TemplateSidebar` and orchestrates: expand form → user types name → call `exportToBlob()` → POST to plugin → show filename in success notice. No routing or state management library needed — local `useState` is sufficient.

**Tech Stack:** React 18, Vite 5, `@excalidraw/excalidraw`, Node.js `fs`/`os`/`path` (built-in)

---

## File Structure

| File | Action | Responsibility |
|------|--------|----------------|
| `~/Desktop/excalidraw-custom/vite.config.js` | **Modify** | Add `saveImagePlugin()` that handles `POST /api/save-image` |
| `~/Desktop/excalidraw-custom/src/ExportPanel.jsx` | **Create** | Export button → name input → API call → success/error notice |
| `~/Desktop/excalidraw-custom/src/ExportPanel.css` | **Create** | Binance dark theme styling for the export panel |
| `~/Desktop/excalidraw-custom/src/TemplateSidebar.jsx` | **Modify** | Import and render `<ExportPanel>` at the bottom |

---

## Task 1: Vite server plugin — `POST /api/save-image`

**Files:**
- Modify: `~/Desktop/excalidraw-custom/vite.config.js`

- [ ] **Step 1: Write the modified vite.config.js**

Replace the entire file content:

```js
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { resolve } from 'path'
import { homedir } from 'os'
import { mkdirSync, writeFileSync } from 'fs'

function saveImagePlugin() {
  return {
    name: 'save-image',
    configureServer(server) {
      server.middlewares.use('/api/save-image', (req, res) => {
        if (req.method !== 'POST') {
          res.statusCode = 405;
          res.end('Method Not Allowed');
          return;
        }
        let body = '';
        req.on('data', chunk => { body += chunk.toString(); });
        req.on('end', () => {
          try {
            const { name, imageData } = JSON.parse(body);
            const dir = resolve(homedir(), 'Desktop/excalidraw-exports');
            mkdirSync(dir, { recursive: true });
            const timestamp = new Date().toISOString()
              .replace('T', '-').replace(/:/g, '').slice(0, 17);
            const filename = `${name}-${timestamp}.png`;
            writeFileSync(resolve(dir, filename), Buffer.from(imageData, 'base64'));
            res.setHeader('Content-Type', 'application/json');
            res.end(JSON.stringify({ filename }));
          } catch (err) {
            res.statusCode = 500;
            res.setHeader('Content-Type', 'application/json');
            res.end(JSON.stringify({ error: err.message }));
          }
        });
      });
    }
  };
}

export default defineConfig({
  plugins: [react(), saveImagePlugin()],
})
```

- [ ] **Step 2: Start the dev server and verify the plugin loads without error**

```bash
cd ~/Desktop/excalidraw-custom && npm run dev
```

Expected: dev server starts, no error about `fs`/`os`/`path`. Browser opens at `http://localhost:5173`.

- [ ] **Step 3: Test the endpoint with curl**

In a second terminal (keep dev server running):

```bash
# Create a minimal 1×1 transparent PNG in base64
PIXEL="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
curl -s -X POST http://localhost:5173/api/save-image \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"test-模块\",\"imageData\":\"$PIXEL\"}" | python3 -m json.tool
```

Expected output:
```json
{
    "filename": "test-模块-2026-03-26-XXXXXX.png"
}
```

- [ ] **Step 4: Verify file exists on disk**

```bash
ls ~/Desktop/excalidraw-exports/
```

Expected: `test-模块-2026-03-26-XXXXXX.png` is listed.

- [ ] **Step 5: Commit**

```bash
cd ~/Desktop/excalidraw-custom
git add vite.config.js
git commit -m "feat: add save-image Vite plugin for excalidraw export"
```

---

## Task 2: ExportPanel component

**Files:**
- Create: `~/Desktop/excalidraw-custom/src/ExportPanel.jsx`
- Create: `~/Desktop/excalidraw-custom/src/ExportPanel.css`

- [ ] **Step 1: Create ExportPanel.css**

```css
/* ~/Desktop/excalidraw-custom/src/ExportPanel.css */

.export-panel {
  margin-top: auto;
  padding: 10px 8px 12px;
}

.export-divider {
  height: 1px;
  background: #2B2F36;
  margin-bottom: 10px;
}

.export-btn {
  width: 100%;
  padding: 8px 12px;
  background: #181A20;
  border: 1px solid #2B2F36;
  border-radius: 8px;
  font-size: 13px;
  color: #848E9C;
  cursor: pointer;
  text-align: left;
  transition: border-color 0.15s, color 0.15s;
  font-family: inherit;
}

.export-btn:hover {
  border-color: #F0B90B;
  color: #F0B90B;
}

.export-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.export-form {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.export-input {
  width: 100%;
  padding: 7px 10px;
  background: #181A20;
  border: 1px solid #2B2F36;
  border-radius: 6px;
  font-size: 13px;
  color: #EAECEF;
  font-family: inherit;
  box-sizing: border-box;
  outline: none;
}

.export-input:focus {
  border-color: #F0B90B;
}

.export-input::placeholder {
  color: #848E9C;
}

.export-actions {
  display: flex;
  gap: 6px;
}

.export-cancel {
  flex: 1;
  padding: 6px;
  background: none;
  border: 1px solid #2B2F36;
  border-radius: 6px;
  font-size: 12px;
  color: #848E9C;
  cursor: pointer;
  font-family: inherit;
  transition: border-color 0.15s, color 0.15s;
}

.export-cancel:hover {
  border-color: #EAECEF;
  color: #EAECEF;
}

.export-save {
  flex: 1;
  padding: 6px;
  background: #F0B90B;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  color: #181A20;
  cursor: pointer;
  font-family: inherit;
  transition: background 0.15s;
}

.export-save:hover {
  background: #d4a20a;
}

.export-save:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.export-notice {
  font-size: 11px;
  color: #0ECB81;
  padding: 4px 2px 0;
  word-break: break-all;
  line-height: 1.4;
}

.export-notice--error {
  color: #F6465D;
}
```

- [ ] **Step 2: Create ExportPanel.jsx**

```jsx
// ~/Desktop/excalidraw-custom/src/ExportPanel.jsx
import { useState } from "react";
import "./ExportPanel.css";

export function ExportPanel({ excalidrawAPI }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [status, setStatus] = useState(null); // null | "saving" | { filename } | { error }

  const reset = () => { setOpen(false); setName(""); setStatus(null); };

  const handleSave = async () => {
    if (!name.trim() || !excalidrawAPI || status === "saving") return;
    setStatus("saving");
    try {
      const blob = await excalidrawAPI.exportToBlob({
        mimeType: "image/png",
        appState: {
          ...excalidrawAPI.getAppState(),
          viewBackgroundColor: "#181A20",
          exportScale: 2,
        },
        elements: excalidrawAPI.getSceneElements(),
        files: excalidrawAPI.getFiles(),
      });
      const reader = new FileReader();
      reader.onload = async () => {
        const base64 = reader.result.split(",")[1];
        try {
          const res = await fetch("/api/save-image", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name: name.trim(), imageData: base64 }),
          });
          const data = await res.json();
          if (res.ok) {
            setStatus({ filename: data.filename });
            setTimeout(reset, 3000);
          } else {
            setStatus({ error: data.error || "保存失败" });
          }
        } catch (err) {
          setStatus({ error: err.message });
        }
      };
      reader.readAsDataURL(blob);
    } catch (err) {
      setStatus({ error: err.message });
    }
  };

  return (
    <div className="export-panel">
      <div className="export-divider" />
      {!open ? (
        <button
          className="export-btn"
          disabled={!excalidrawAPI}
          onClick={() => setOpen(true)}
        >
          📤 导出配图
        </button>
      ) : (
        <div className="export-form">
          <input
            className="export-input"
            placeholder="图表名称（如：用户流程）"
            value={name}
            onChange={(e) => setName(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSave()}
            autoFocus
          />
          <div className="export-actions">
            <button className="export-cancel" onClick={reset}>取消</button>
            <button
              className="export-save"
              disabled={!name.trim() || status === "saving"}
              onClick={handleSave}
            >
              {status === "saving" ? "保存中…" : "保存"}
            </button>
          </div>
          {status && status !== "saving" && (
            <div className={`export-notice${status.error ? " export-notice--error" : ""}`}>
              {status.error ? `✗ ${status.error}` : `✓ 已保存 ${status.filename}`}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
cd ~/Desktop/excalidraw-custom
git add src/ExportPanel.jsx src/ExportPanel.css
git commit -m "feat: add ExportPanel component with Binance dark theme"
```

---

## Task 3: Wire ExportPanel into TemplateSidebar

**Files:**
- Modify: `~/Desktop/excalidraw-custom/src/TemplateSidebar.jsx`

- [ ] **Step 1: Add the ExportPanel import line after the existing imports**

In `TemplateSidebar.jsx`, add one import line after `import "./TemplateSidebar.css";`:

```jsx
import { ExportPanel } from "./ExportPanel.jsx";
```

- [ ] **Step 2: Render ExportPanel at the bottom of the sidebar JSX**

Inside the `return (...)`, add `<ExportPanel excalidrawAPI={excalidrawAPI} />` as the last child of `<div className="sidebar">`, after the `TEMPLATE_CATEGORIES.map(...)` block:

```jsx
    </div>   {/* closes last .category */}
    <ExportPanel excalidrawAPI={excalidrawAPI} />
  </div>   {/* closes .sidebar */}
```

Do not replace the whole file — only add the import and the one render line.

- [ ] **Step 3: Verify sidebar CSS supports margin-top: auto**

```bash
grep -n "flex\|height" ~/Desktop/excalidraw-custom/src/TemplateSidebar.css
```

Expected output includes `display: flex`, `flex-direction: column`, `height: 100%` on the `.sidebar` rule. These are prerequisites for `margin-top: auto` to push ExportPanel to the bottom. If any are missing, add them to `.sidebar` in `TemplateSidebar.css`.

- [ ] **Step 4: Commit**

```bash
cd ~/Desktop/excalidraw-custom
git add src/TemplateSidebar.jsx
git commit -m "feat: wire ExportPanel into TemplateSidebar"
```

---

## Task 4: End-to-end verification (manual browser test)

- [ ] **Step 1: Start the dev server (or confirm it's still running)**

```bash
cd ~/Desktop/excalidraw-custom && npm run dev
```

Open `http://localhost:5173`

- [ ] **Step 2: Verify the export button is visible and grayed out before canvas loads**

Expected: "📤 导出配图" button appears at the bottom of the sidebar with opacity 0.3, not clickable.

- [ ] **Step 3: Wait for canvas to load, then verify the button becomes active**

After `<Excalidraw>` mounts and fires `excalidrawAPI` callback, the button should become fully opaque and clickable.

- [ ] **Step 4: Click the button and verify the form appears**

Click "📤 导出配图". Expected: button disappears, name input + 取消/保存 buttons appear. Input is auto-focused.

- [ ] **Step 5: Type a name and save**

Type `模块结构` and click 保存 (or press Enter).

Expected:
- Button text changes to "保存中…" briefly
- Success notice appears: `✓ 已保存 模块结构-2026-03-26-XXXXXX.png`
- After 3 seconds, form auto-closes back to the export button

- [ ] **Step 6: Verify file on disk**

```bash
ls ~/Desktop/excalidraw-exports/
```

Expected: `模块结构-2026-03-26-XXXXXX.png` is present and has non-zero size.

```bash
file ~/Desktop/excalidraw-exports/模块结构-*.png
```

Expected: `PNG image data, ...`

- [ ] **Step 7: Verify it's a 2x-scaled PNG with dark background**

Open the file in Preview. Expected: dark `#181A20` background, 2x resolution (if canvas has content, shapes should be crisp).

- [ ] **Step 8: Final commit**

```bash
cd ~/Desktop/excalidraw-custom
git log --oneline -5
```

Confirm all 3 commits from Tasks 1–3 are present, no uncommitted changes.

---

## Part 2: Claude-side Confluence flow (no code needed)

This half of the feature is handled by Claude at runtime, not pre-built code. When the user says "把刚才那张图放进 [Confluence URL]", Claude will:

1. Read `~/Desktop/excalidraw-exports/` and pick the most recently modified `.png`
2. Call `GET /rest/api/content/{pageId}?expand=body.storage,version` with the Confluence token from MEMORY
3. Parse heading tags to list all section names, fuzzy-match against the image filename
4. `POST /rest/api/content/{pageId}/child/attachment` to upload the PNG
5. Insert `<ac:image ac:width="800"><ri:attachment ri:filename="{filename}" /></ac:image>` after the target heading
6. `PUT /rest/api/content/{pageId}` with `version.number + 1`

No implementation needed here — this is Claude's runtime capability.
