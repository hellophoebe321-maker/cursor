# Design DNA Expansion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Extend `.design-dna/` with icons, elements, snippets, and effects directories — turning it into a complete design ingredient library for local HTML authoring.

**Architecture:** Four new peer directories under `.design-dna/`, each with its own `index.json`. Gallery `index.html` gets 4 new main-level tabs that fetch and render from these JSONs. No new `*-data.js` wrapper files — these datasets are small enough to fetch JSON directly via `fetch()` (with `file://` fallback via inline `<script>` tags).

**Tech Stack:** HTML, CSS, SVG, vanilla JS. No build tools. CDN references for icon libraries (Lucide, Phosphor, Tabler, Heroicons) and animation libraries (AOS, Animate.css).

**Known Issues:** N/A

---

## Decision Log

### Why fetch JSON instead of another `*-data.js` wrapper
The styles use `dna-data.js` (180KB+) because the data is too large to inline. Icons/elements/snippets/effects JSONs are small (< 10KB each). Using `fetch()` with a fallback `<script>` tag for `file://` keeps it simple — no need to maintain another JS wrapper file per directory.

### Why `file://` fallback matters
The user opens `index.html` directly in browser (no server). `fetch()` fails on `file://` in some browsers due to CORS. Fallback: embed small JSON as `<script>` tag setting `window.ICONS_DATA` etc., same pattern as existing `dna-data.js`. Since these are small, the overhead is negligible.

**Decision: use inline `<script>` tags consistently** — same pattern as styles/fonts. One `icons/icons-data.js`, `elements/elements-data.js`, `snippets/snippets-data.js`, `effects/effects-data.js`. Keeps `file://` working reliably.

### Why inline SVGs for elements instead of separate files
Dividers/patterns are tiny SVGs (< 2KB each). Storing them as `code` fields in the JSON avoids file proliferation and makes copy-paste trivial. Only create separate `.svg` files for complex elements (> 2KB).

### Why CSS custom properties in snippets
Snippets use `var(--bg)`, `var(--text)`, `var(--accent)` etc. This means any style's CSS variables can be dropped in and the snippet adapts. No need for per-style snippet variants.

---

## File Structure

```
.design-dna/
├── icons/
│   ├── icons-data.js           # window.ICONS_DATA (libraries + custom index)
│   ├── index.json              # Same data, pure JSON for programmatic use
│   └── custom/                 # User SVGs (empty initially)
├── elements/
│   ├── elements-data.js        # window.ELEMENTS_DATA
│   └── index.json
├── snippets/
│   ├── snippets-data.js        # window.SNIPPETS_DATA
│   ├── index.json
│   └── {category}/             # cards/, nav/, forms/, heroes/, tables/, footers/
│       └── {name}.html         # Self-contained HTML+CSS component
├── effects/
│   ├── effects-data.js         # window.EFFECTS_DATA
│   └── index.json
├── index.html                  # Modified: 4 new tabs
├── README.md                   # Modified: new sections
├── styles/                     # Unchanged
├── fonts/                      # Unchanged
└── snapshots/                  # Unchanged
```

---

### Task 1: Icons directory + data

**Files:**
- Create: `.design-dna/icons/index.json`
- Create: `.design-dna/icons/icons-data.js`
- Create: `.design-dna/icons/custom/.gitkeep`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p /Users/panphoebe/Desktop/Cursor/.design-dna/icons/custom
touch /Users/panphoebe/Desktop/Cursor/.design-dna/icons/custom/.gitkeep
```

- [ ] **Step 2: Write icons index.json**

Write `/Users/panphoebe/Desktop/Cursor/.design-dna/icons/index.json` with 4 icon libraries:
- Lucide (线性简洁) — `https://unpkg.com/lucide@latest/dist/umd/lucide.min.js`
- Phosphor (多风格) — `https://unpkg.com/@phosphor-icons/web@2`
- Tabler Icons (线性粗) — `https://unpkg.com/@tabler/icons@latest/icons-react/dist/esm/tabler-icons-react.js` (or CDN link)
- Heroicons (圆润) — `https://unpkg.com/heroicons@2`

Each entry: `id`, `name`, `style`, `cdn`, `usage` (minimal HTML to render one icon), `homepage`, `count`, `bestFor` (category tags).

Verify CDN URLs are correct by checking unpkg.com.

- [ ] **Step 3: Write icons-data.js**

```js
window.ICONS_DATA = { /* same content as index.json */ };
```

- [ ] **Step 4: Verify files**

```bash
cat .design-dna/icons/index.json | python3 -m json.tool > /dev/null && echo "Valid JSON"
```

- [ ] **Step 5: Commit**

```bash
git add .design-dna/icons/
git commit -m "feat(design-dna): add icons/ with 4 icon library references"
```

---

### Task 2: Elements directory + initial SVGs

**Files:**
- Create: `.design-dna/elements/index.json`
- Create: `.design-dna/elements/elements-data.js`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p /Users/panphoebe/Desktop/Cursor/.design-dna/elements
```

- [ ] **Step 2: Write elements index.json**

Include 7 initial elements as inline SVG/CSS `code` fields (no separate files needed since all are < 2KB):

**Dividers (3):**
- `wave` — smooth SVG wave, `style: ["playful", "landing-page"]`
- `zigzag` — sharp zigzag SVG, `style: ["editorial", "neobrutalism"]`
- `hand-drawn` — irregular hand-drawn line SVG, `style: ["literary", "playful"]`

**Patterns (2):**
- `dot-grid` — tileable dot grid SVG, `style: ["dashboard", "geometric"]`
- `diagonal-lines` — tileable diagonal lines SVG, `style: ["editorial", "corporate"]`

**Textures (2):**
- `noise` — CSS `background-image` with inline SVG noise filter, `style: ["editorial", "portfolio"]`
- `paper` — CSS `background-image` with paper-like grain, `style: ["literary", "artisan"]`

Each entry: `name`, `type` (svg | css), `code` (inline SVG string or CSS snippet), `style` tags, `usage` (how to apply: inline HTML or CSS property).

- [ ] **Step 3: Write elements-data.js**

```js
window.ELEMENTS_DATA = { /* same content as index.json */ };
```

- [ ] **Step 4: Verify**

```bash
cat .design-dna/elements/index.json | python3 -m json.tool > /dev/null && echo "Valid JSON"
```

- [ ] **Step 5: Commit**

```bash
git add .design-dna/elements/
git commit -m "feat(design-dna): add elements/ with 7 inline dividers, patterns, textures"
```

---

### Task 3: Snippets directory + initial components

**Files:**
- Create: `.design-dna/snippets/index.json`
- Create: `.design-dna/snippets/snippets-data.js`
- Create: `.design-dna/snippets/cards/stat-card.html`
- Create: `.design-dna/snippets/cards/image-card.html`
- Create: `.design-dna/snippets/nav/top-nav.html`
- Create: `.design-dna/snippets/forms/search-form.html`
- Create: `.design-dna/snippets/heroes/hero-cta.html`
- Create: `.design-dna/snippets/tables/data-table.html`
- Create: `.design-dna/snippets/footers/simple-footer.html`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p /Users/panphoebe/Desktop/Cursor/.design-dna/snippets/{cards,nav,forms,heroes,tables,footers}
```

- [ ] **Step 2: Write 7 snippet HTML files**

Each file is self-contained HTML+CSS using CSS custom properties:
- `var(--bg)` — background color
- `var(--surface)` — card/component surface color
- `var(--text)` — primary text color
- `var(--text-secondary)` — secondary text color
- `var(--accent)` — accent/CTA color
- `var(--border)` — border color
- `var(--radius)` — border radius

**stat-card.html**: KPI number + label + trend arrow (up/down with green/red)
**image-card.html**: placeholder image + title + description + tag
**top-nav.html**: logo area + nav links + action button
**search-form.html**: search input with icon + filter button
**hero-cta.html**: large heading + subtitle + primary/secondary CTA buttons
**data-table.html**: header row + 3 data rows + alternating bg
**simple-footer.html**: 3-column layout (brand, links, contact)

Each file: `<style>` block with CSS variables + semantic HTML. No classes longer than necessary. Clean, copy-paste-ready.

- [ ] **Step 3: Write snippets index.json**

```json
{
  "categories": ["cards", "nav", "forms", "heroes", "tables", "footers"],
  "snippets": [
    {
      "name": "统计卡片",
      "file": "cards/stat-card.html",
      "description": "KPI 数字 + 趋势箭头 + 小标签",
      "tags": ["dashboard", "fintech"],
      "variables": ["--bg", "--surface", "--text", "--accent"]
    },
    ...
  ]
}
```

- [ ] **Step 4: Write snippets-data.js**

```js
window.SNIPPETS_DATA = { /* same as index.json, plus inline `code` field with file contents for gallery preview */ };
```

Note: `snippets-data.js` includes the actual HTML source in a `code` field per snippet so the gallery can render previews and copy-to-clipboard without additional fetches.

- [ ] **Step 5: Verify all snippet HTML files render correctly**

Open each `.html` file in browser. Define CSS variables in `:root` to test:
```css
:root { --bg: #1a1a2e; --surface: #16213e; --text: #eee; --text-secondary: #888; --accent: #e94560; --border: #333; --radius: 8px; }
```

- [ ] **Step 6: Commit**

```bash
git add .design-dna/snippets/
git commit -m "feat(design-dna): add snippets/ with 7 reusable UI components"
```

---

### Task 4: Effects directory + data

**Files:**
- Create: `.design-dna/effects/index.json`
- Create: `.design-dna/effects/effects-data.js`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p /Users/panphoebe/Desktop/Cursor/.design-dna/effects
```

- [ ] **Step 2: Write effects index.json**

**Libraries (2):**
- AOS — `cdn.css`: `https://unpkg.com/aos@2.3.4/dist/aos.css`, `cdn.js`: `https://unpkg.com/aos@2.3.4/dist/aos.js`, `init`: `AOS.init();`, `bestFor: ["landing-page", "portfolio", "editorial"]`
- Animate.css — `cdn.css`: `https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css`, `bestFor: ["landing-page", "playful"]`

**Animations (2, inline `code`):**
- `fade-up` — `@keyframes fadeUp` + `.fade-up` class, duration 0.6s
- `slide-in-left` — `@keyframes slideInLeft` + `.slide-in-left` class, duration 0.5s

**Transitions (2, inline `code`):**
- `card-hover` — `.card-hover:hover { transform: translateY(-4px); box-shadow: ... }`, transition 0.2s
- `button-press` — `.button-press:active { transform: scale(0.96); }`, transition 0.1s

- [ ] **Step 3: Write effects-data.js**

```js
window.EFFECTS_DATA = { /* same content as index.json */ };
```

- [ ] **Step 4: Verify**

```bash
cat .design-dna/effects/index.json | python3 -m json.tool > /dev/null && echo "Valid JSON"
```

- [ ] **Step 5: Commit**

```bash
git add .design-dna/effects/
git commit -m "feat(design-dna): add effects/ with 2 CDN libs + 4 CSS presets"
```

---

### Task 5: Gallery — add 4 new tabs to index.html

**Files:**
- Modify: `.design-dna/index.html`

- [ ] **Step 1: Add 4 `<script>` tags for new data files**

After existing `<script src="fonts/font-data.js">`, add:
```html
<script src="icons/icons-data.js"></script>
<script src="elements/elements-data.js"></script>
<script src="snippets/snippets-data.js"></script>
<script src="effects/effects-data.js"></script>
```

- [ ] **Step 2: Add 4 new tab buttons in `.section-tabs`**

After the existing Font Styles tab button, add:
```html
<button class="section-tab" onclick="switchSection('icons')" id="tabIcons">Icons</button>
<button class="section-tab" onclick="switchSection('elements')" id="tabElements">Elements</button>
<button class="section-tab" onclick="switchSection('snippets')" id="tabSnippets">Snippets</button>
<button class="section-tab" onclick="switchSection('effects')" id="tabEffects">Effects</button>
```

- [ ] **Step 3: Add 4 new section `<div>`s**

After `sectionFonts`, add:
```html
<div id="sectionIcons" style="display:none;">
  <div class="gallery" id="iconsGallery"></div>
</div>
<div id="sectionElements" style="display:none;">
  <div class="gallery" id="elementsGallery"></div>
</div>
<div id="sectionSnippets" style="display:none;">
  <div class="gallery" id="snippetsGallery"></div>
</div>
<div id="sectionEffects" style="display:none;">
  <div class="gallery" id="effectsGallery"></div>
</div>
```

- [ ] **Step 4: Update `switchSection()` to handle all 6 tabs**

Refactor from if/else to a data-driven approach:
```js
function switchSection(section) {
  activeSection = section;
  const tabs = ['web', 'fonts', 'icons', 'elements', 'snippets', 'effects'];
  tabs.forEach(t => {
    const tabEl = document.getElementById('tab' + t.charAt(0).toUpperCase() + t.slice(1));
    const sectionEl = document.getElementById('section' + t.charAt(0).toUpperCase() + t.slice(1));
    if (tabEl) tabEl.classList.toggle('active', t === section);
    if (sectionEl) sectionEl.style.display = t === section ? '' : 'none';
  });
  document.getElementById('fontSubTabs').style.display = section === 'fonts' ? '' : 'none';
  updateCount();
}
```

- [ ] **Step 5: Add render functions for each new section**

```js
function renderIconsGallery() { /* render icon library cards from ICONS_DATA */ }
function renderElementsGallery() { /* render element preview cards from ELEMENTS_DATA */ }
function renderSnippetsGallery() { /* render snippet cards with code preview + copy button from SNIPPETS_DATA */ }
function renderEffectsGallery() { /* render effect demo cards from EFFECTS_DATA */ }
```

Each render function:
- Reads from its `window.*_DATA` global
- Creates cards with: name, description, style tags, usage snippet, copy button
- For snippets: live preview iframe + copy-source button
- For elements: inline SVG preview
- For effects: mini demo div with the animation applied

- [ ] **Step 6: Call render functions in `loadAll()`**

Add to existing `loadAll()`:
```js
renderIconsGallery();
renderElementsGallery();
renderSnippetsGallery();
renderEffectsGallery();
```

- [ ] **Step 7: Update `updateCount()` for new sections**

```js
function updateCount() {
  const counts = {
    web: () => { /* existing logic */ },
    fonts: () => { /* existing logic */ },
    icons: () => (typeof ICONS_DATA !== 'undefined') ? ICONS_DATA.libraries.length + ' libraries' : '',
    elements: () => { /* count dividers + patterns + textures */ },
    snippets: () => (typeof SNIPPETS_DATA !== 'undefined') ? SNIPPETS_DATA.snippets.length + ' snippets' : '',
    effects: () => { /* count libraries + animations + transitions */ }
  };
  document.getElementById('count').textContent = counts[activeSection]();
}
```

- [ ] **Step 8: Add CSS for new card types**

Add styles for:
- `.icon-card` — shows library name, style badge, CDN copy button
- `.element-card` — shows inline SVG preview with dark/light bg toggle
- `.snippet-card` — shows live HTML preview + copy button
- `.effect-card` — shows animated demo + CSS code

- [ ] **Step 9: Test all 6 tabs in browser**

Open `.design-dna/index.html` in browser. Verify:
- All 6 tabs switch correctly
- Icons tab shows 4 library cards
- Elements tab shows 7 element cards with previews
- Snippets tab shows 7 snippet cards with live previews
- Effects tab shows 6 effect cards (2 libs + 4 custom)
- Copy buttons work
- Count updates per tab

- [ ] **Step 10: Commit**

```bash
git add .design-dna/index.html
git commit -m "feat(design-dna): add Icons/Elements/Snippets/Effects tabs to gallery"
```

---

### Task 6: Update SKILL.md + README.md

**Files:**
- Modify: `~/.claude/skills/design-dna/SKILL.md`
- Modify: `.design-dna/README.md`

- [ ] **Step 1: Update SKILL.md Directory Structure**

Replace the existing structure block with the full expanded version including all 4 new directories.

- [ ] **Step 2: Update SKILL.md Phase 3 section**

Add guidance for using new asset directories during generation:
- Select icon library by matching style's `categories` to library's `bestFor`
- Pick elements by matching `style` tags
- Use snippets as building blocks, injecting style's CSS variables
- Add effects based on style's `motion` settings

- [ ] **Step 3: Update README.md**

Add sections for Icons, Elements, Snippets, Effects with brief descriptions and usage instructions. Update the Structure tree diagram.

- [ ] **Step 4: Commit**

```bash
git add ~/.claude/skills/design-dna/SKILL.md .design-dna/README.md
git commit -m "docs(design-dna): update SKILL.md and README for expanded library"
```

---

### Task 7: Verify end-to-end

- [ ] **Step 1: Open gallery and test all tabs**

Open `.design-dna/index.html` in Chrome. Click through all 6 tabs. Verify renders, counts, copy buttons.

- [ ] **Step 2: Test a snippet with different style variables**

Copy `stat-card.html`, add `:root` with Binance dark trading variables, open in browser. Then swap to neobrutalism variables. Verify the card adapts.

- [ ] **Step 3: Test icon library CDN**

Create a test HTML with Lucide CDN reference from `icons/index.json`. Verify icons render.

- [ ] **Step 4: Final commit if any fixes needed**

```bash
git add -A .design-dna/
git commit -m "fix(design-dna): polish gallery tabs and asset rendering"
```
