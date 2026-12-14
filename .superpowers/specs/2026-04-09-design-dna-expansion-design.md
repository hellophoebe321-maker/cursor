# Design DNA Expansion — Icons, Elements, Snippets, Effects

**Date**: 2026-04-09
**Status**: Draft
**Scope**: Extend `.design-dna/` with four new asset directories

## Context

Design DNA currently covers design styles (`styles/`) and fonts (`fonts/`). When building local HTML documents, the user frequently needs icons, decorative elements, reusable UI components, and animation effects — all of which require ad-hoc searching or writing from scratch each time.

**Goal**: Turn Design DNA into a complete "design ingredient library" for local HTML authoring.

**User scenario**: The user opens a local HTML file, wants to add an icon / a divider / a card component / a fade-in effect. They should be able to look up Design DNA, find what they need, and copy-paste.

## Design

### 1. icons/

Icon libraries are CDN-based (no local icon files). Custom SVGs stored locally.

```
icons/
├── index.json          # Library catalog + custom icons list
└── custom/             # User's own SVGs
```

**index.json schema**:
```json
{
  "libraries": [
    {
      "id": "string",
      "name": "string",
      "style": "string — e.g. 线性简洁, 填充圆润",
      "cdn": "string — unpkg/jsdelivr URL",
      "usage": "string — minimal HTML to use one icon",
      "homepage": "string",
      "count": "string — e.g. 1500+",
      "bestFor": ["category tags matching styles/ categories"]
    }
  ],
  "custom": [
    { "name": "string", "file": "custom/{name}.svg" }
  ]
}
```

**Initial libraries to include**: Lucide (线性), Phosphor (多风格), Tabler (线性粗), Heroicons (圆润). These four cover most style directions.

### 2. elements/

Decorative assets stored locally. Small textures (< 2KB) use data URI in JSON `code` field, no separate file.

```
elements/
├── index.json
├── dividers/           # Separator SVGs (wave, zigzag, hand-drawn)
├── patterns/           # Tileable SVG patterns (grid, dots, geometric)
└── textures/           # Background textures (noise, paper, gradient)
```

**index.json schema**:
```json
{
  "dividers": [
    {
      "name": "string",
      "file": "dividers/{name}.svg",
      "style": ["style tags"],
      "usage": "inline | background-image",
      "preview": "ASCII preview for gallery"
    }
  ],
  "patterns": [
    {
      "name": "string",
      "file": "patterns/{name}.svg",
      "style": ["style tags"],
      "usage": "CSS background-image snippet"
    }
  ],
  "textures": [
    {
      "name": "string",
      "type": "file | css",
      "file": "textures/{name}.svg (if type=file)",
      "code": "CSS snippet with data URI (if type=css)",
      "style": ["style tags"]
    }
  ]
}
```

**Initial elements to include**: wave divider, zigzag divider, hand-drawn line, dot grid pattern, diagonal lines pattern, noise texture (CSS), paper texture (CSS).

### 3. snippets/

Self-contained HTML+CSS component fragments. Each snippet uses CSS custom properties (`--bg`, `--text`, `--accent`, etc.) so it adapts to any style by swapping variable values.

```
snippets/
├── index.json
├── cards/
├── nav/
├── forms/
├── heroes/
├── tables/
└── footers/
```

**index.json schema**:
```json
{
  "categories": ["cards", "nav", "forms", "heroes", "tables", "footers"],
  "snippets": [
    {
      "name": "string",
      "file": "cards/{name}.html",
      "description": "string",
      "tags": ["category tags"],
      "variables": ["--bg", "--text", "--accent"]
    }
  ]
}
```

Each `.html` file contains only the component HTML + inline `<style>` block. No external dependencies.

**Initial snippets to include**: stat card (KPI + trend), image card, top nav bar, search form, hero with CTA, data table, simple footer.

### 4. effects/

CDN-based animation libraries + local CSS presets. Small effects (< 10 lines CSS) stored as `code` field in JSON directly.

```
effects/
├── index.json
├── animations/         # Custom @keyframes CSS files
└── transitions/        # Hover / state-change CSS files
```

**index.json schema**:
```json
{
  "libraries": [
    {
      "id": "string",
      "name": "string",
      "cdn": { "css": "URL", "js": "URL" },
      "init": "JS init snippet",
      "usage": "HTML usage example",
      "bestFor": ["category tags"]
    }
  ],
  "animations": [
    {
      "name": "string",
      "file": "animations/{name}.css (if complex)",
      "code": "CSS string (if simple)",
      "duration": "string",
      "usage": "class name to apply"
    }
  ],
  "transitions": [
    {
      "name": "string",
      "file": "transitions/{name}.css (if complex)",
      "code": "CSS string (if simple)",
      "usage": "class name to apply",
      "description": "string"
    }
  ]
}
```

**Initial libraries**: AOS (scroll animations), Animate.css (utility animations).
**Initial custom effects**: fade-up, slide-in-left, card-hover (lift + shadow), button-press (scale down).

### 5. Gallery integration

`index.html` already has a tab system (Web Design | Font Styles). Add four new main-level tabs:

**Web Design | Font Styles | Icons | Elements | Snippets | Effects**

Each tab renders from its directory's `index.json`. No new `*-data.js` files needed — these are small enough to load JSON directly (unlike styles which are 180KB+).

### 6. SKILL.md update

Add the new directories to the Directory Structure section. Update the generation guide so Phase 3 (Generate) knows to pull from these directories:
- Select icon library based on style's `categories`
- Pick matching `elements` by `style` tags
- Use `snippets` as building blocks, applying style's CSS variables
- Add `effects` based on style's `motion` settings

### 7. Style association

Each `index.json` entry has a `style` or `bestFor` field with tags that loosely map to style categories. This enables:
- **Default recommendation**: when generating with a style, auto-pick matching assets
- **Manual override**: user can say "用 Lucide 图标" to override

No hard binding — tags are hints, not constraints.

## File changes

| Action | Path |
|--------|------|
| Create | `.design-dna/icons/index.json` |
| Create | `.design-dna/icons/custom/` (empty dir) |
| Create | `.design-dna/elements/index.json` |
| Create | `.design-dna/elements/dividers/` + initial SVGs |
| Create | `.design-dna/elements/patterns/` + initial SVGs |
| Create | `.design-dna/elements/textures/` (CSS-only, no files) |
| Create | `.design-dna/snippets/index.json` |
| Create | `.design-dna/snippets/{cards,nav,forms,heroes,tables,footers}/` + initial HTMLs |
| Create | `.design-dna/effects/index.json` |
| Create | `.design-dna/effects/animations/` + initial CSS |
| Create | `.design-dna/effects/transitions/` + initial CSS |
| Modify | `.design-dna/index.html` — add 4 new tabs |
| Modify | `.design-dna/README.md` — add new sections |
| Modify | `~/.claude/skills/design-dna/SKILL.md` — directory structure + Phase 3 updates |

## Out of scope

- No database or search engine — `index.json` + gallery is enough
- No auto-download of icon fonts — CDN references only
- No component framework (React/Vue) — raw HTML+CSS only
- No versioning of individual assets — git handles that
