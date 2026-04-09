# Design DNA Library

Style presets, font library, icons, elements, snippets, and effects for prototype generation. Each style JSON follows the schema in `~/.claude/skills/design-dna/references/schema.md`.

## Structure

```
.design-dna/
├── index.html              # Gallery (open in browser to preview all 6 tabs)
├── styles/                 # Design style JSONs
│   ├── dna-data.js         # Gallery data
│   └── *.json              # One file per style
├── fonts/                  # Font library
│   ├── ttf/                # Font files
│   ├── meta/               # Per-font metadata
│   ├── combos/             # Font pairing recipes (self-contained)
│   ├── index.json          # Manifest
│   └── font-data.js        # Gallery data
├── icons/                  # Icon library references (CDN-based)
│   ├── index.json          # Library catalog
│   ├── icons-data.js       # Gallery data
│   └── custom/             # User's own SVGs
├── elements/               # Decorative assets (inline SVG/CSS)
│   ├── index.json          # Dividers, patterns, textures
│   └── elements-data.js    # Gallery data
├── snippets/               # Reusable UI components (HTML+CSS)
│   ├── index.json          # Snippet manifest
│   ├── snippets-data.js    # Gallery data
│   └── {category}/         # cards/, nav/, forms/, heroes/, tables/, footers/
│       └── {name}.html     # Self-contained HTML+CSS component
├── effects/                # Animation/transition presets
│   ├── index.json          # CDN libs + inline CSS presets
│   └── effects-data.js     # Gallery data
└── snapshots/              # Source screenshots
```

## Usage

- **Default style**: `binance` -- used automatically when no style is specified
- **Switch style**: say "用 neobrutalism 风格" or "use neobrutalism style" when requesting a prototype
- **Add new style**: run `/design-dna` with a reference URL/screenshot -- JSON is auto-saved here
- **Use a font combo**: copy the combo JSON from `fonts/combos/` (e.g. `书卷古典.json`), it contains CSS, @font-face declarations, and required file list
- **Browse all assets**: open `index.html` in browser -- 6 tabs: Web Design, Font Styles, Icons, Elements, Snippets, Effects

## Styles

| File | Style | Description |
|------|-------|-------------|
| `binance-dark-trading.json` | 币安暗黑交易 | Dark trading UI, dense, #F0B90B accent **(default)** |
| `neobrutalism.json` | 新粗野主义 | 2px black borders, hard-offset shadows, flat B&W + yellow |
| `warm-cream-playful.json` | 暖奶油趣味 | Cream base + dark frame, serif display, yellow/purple |
| `eco-glassmorphism.json` | 森系毛玻璃 | Frosted glass over nature photos, neon lime-green |
| `bold-editorial-resume.json` | 瑞士编辑简历 | Oversized condensed serif, pure white, single yellow |
| `clinical-green-dashboard.json` | 临床绿意仪表盘 | White clinical base, forest-green accent, KPI sparklines |
| `artisan-signpainter.json` | 手工匠人招牌 | Parchment + ink, gold leaf, calligraphic fonts |
| `romantic-botanical.json` | 浪漫植物编辑 | Didot italic + Futura, parchment-cream, terracotta |
| `paper-kinetic.json` | 纸感动态 | Dark editorial portfolio, WebGL distortion, GSAP reveals |
| `clean-ai-dashboard.json` | 清透智能仪表盘 | Light SaaS CRM, sage-green gradient, AI chat sidebar |

## Font Combos

| File | Name | Description |
|------|------|-------------|
| `文艺打字机.json` | 文艺打字机 | 中文为主的文艺写作风格 |
| `Industrial Mono.json` | Industrial Mono | 工业/技术风，开发者工具 |
| `书卷古典.json` | 书卷古典 | 中文楷书 + 英文 Garamond |
| `潮流杂志.json` | 潮流杂志 | 得意黑标题 + Space Grotesk |
| `端庄编辑.json` | 端庄编辑 | 思源宋体 + Playfair Display |
| `温暖圆润.json` | 温暖圆润 | 站酷黄油体，圆润可爱 |
| `清新文创.json` | 清新文创 | 站酷小薇体 + EB Garamond |

## Icons

4 CDN-based icon libraries, selected by style matching:

| Library | Style | Count | Best For |
|---------|-------|-------|----------|
| Lucide | 线性简洁 | 1500+ | dashboard, saas, documentation |
| Phosphor | 多风格 | 1200+ | saas, mobile-app, social |
| Tabler Icons | 线性粗 | 5000+ | dashboard, corporate, fintech |
| Heroicons | 圆润 | 300+ | landing-page, saas, e-commerce |

## Elements

7 decorative assets stored as inline SVG/CSS:

- **Dividers**: wave, zigzag, hand-drawn line
- **Patterns**: dot grid, diagonal lines (tileable)
- **Textures**: noise (CSS feTurbulence), paper grain (CSS)

## Snippets

7 self-contained HTML+CSS components using CSS custom properties (`--bg`, `--text`, `--accent`, etc.) for style-agnostic theming:

| Snippet | Category | Description |
|---------|----------|-------------|
| stat-card | cards | KPI number + trend arrow |
| image-card | cards | Cover image + title + description + tag |
| top-nav | nav | Logo + nav links + action button |
| search-form | forms | Search input with icon + filter pills |
| hero-cta | heroes | Large heading + dual CTA buttons |
| data-table | tables | Sortable header + alternating rows + status badges |
| simple-footer | footers | 3-column layout (brand, links, contact) |

## Effects

2 CDN animation libraries + 4 custom CSS presets:

| Effect | Type | Description |
|--------|------|-------------|
| AOS | Library | Scroll-triggered animations |
| Animate.css | Library | Utility animation classes |
| fade-up | Animation | Element fades in from below (0.6s) |
| slide-in-left | Animation | Element slides in from left (0.5s) |
| card-hover | Transition | Lift + shadow on hover |
| button-press | Transition | Scale down on click |
