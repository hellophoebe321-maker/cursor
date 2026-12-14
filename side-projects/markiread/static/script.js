/* MarkiRead — frontend */

const fileTree = document.getElementById("fileTree");
const reader = document.getElementById("reader");
const breadcrumb = document.getElementById("breadcrumb");
const toc = document.getElementById("toc");
const searchInput = document.getElementById("searchInput");
const searchResults = document.getElementById("searchResults");
const settingsToggle = document.getElementById("settingsToggle");
const settingsMenu = document.getElementById("settingsMenu");
const fontOptions = document.getElementById("fontOptions");

let currentPath = "";
let searchTimer = null;
let loadedFontFamilies = new Set();

/* ===== Settings panel ===== */
settingsToggle.addEventListener("click", (e) => {
    e.stopPropagation();
    settingsMenu.classList.toggle("open");
});

settingsMenu.addEventListener("click", (e) => e.stopPropagation());

document.addEventListener("click", () => settingsMenu.classList.remove("open"));

/* ===== Theme ===== */
function initTheme() {
    const saved = localStorage.getItem("markiread-theme") || "binance";
    setTheme(saved);
}

function setTheme(name) {
    document.documentElement.setAttribute("data-theme", name);
    localStorage.setItem("markiread-theme", name);
    document.querySelectorAll(".theme-option").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.theme === name);
    });
}

settingsMenu.addEventListener("click", (e) => {
    const themeBtn = e.target.closest(".theme-option");
    if (themeBtn) setTheme(themeBtn.dataset.theme);

    const fontBtn = e.target.closest(".font-option");
    if (fontBtn) setFont(fontBtn.dataset.fontId, fontBtn.dataset.fontFamily, fontBtn.dataset.fontFiles);
});

/* ===== Fonts ===== */
const SYSTEM_FONT = "-apple-system, 'PingFang SC', 'Helvetica Neue', 'Noto Sans SC', sans-serif";

async function loadFonts() {
    const res = await fetch("/api/fonts");
    const data = await res.json();
    if (!data.fonts || data.fonts.length <= 1) {
        // Only "System Default" or empty — hide font section
        return;
    }

    fontOptions.innerHTML = data.fonts.map(f => {
        const preview = f.family || SYSTEM_FONT;
        return `<button class="font-option" data-font-id="${esc(f.id)}" data-font-family="${esc(f.family)}" data-font-files="${esc((f.files || []).join(','))}">
            <span>${esc(f.name)}</span>
        </button>`;
    }).join("");

    // Restore saved font
    const savedId = localStorage.getItem("markiread-font") || "system";
    const savedBtn = fontOptions.querySelector(`[data-font-id="${CSS.escape(savedId)}"]`);
    if (savedBtn) {
        setFont(savedBtn.dataset.fontId, savedBtn.dataset.fontFamily, savedBtn.dataset.fontFiles);
    } else {
        setFont("system", "");
    }
}

function setFont(id, family, filesStr) {
    localStorage.setItem("markiread-font", id);

    if (id === "system" || !family) {
        document.querySelector(".reader").style.fontFamily = "";
    } else {
        // Load font files if not yet loaded
        if (!loadedFontFamilies.has(id) && filesStr) {
            const files = filesStr.split(",").filter(Boolean);
            const mainFile = files.find(f => /regular/i.test(f)) || files[0];
            if (mainFile) {
                const fontName = family.split(",")[0].replace(/'/g, "").trim();
                const face = new FontFace(fontName, `url(/api/font-file/${encodeURIComponent(mainFile)})`);
                face.load().then(loaded => {
                    document.fonts.add(loaded);
                    loadedFontFamilies.add(id);
                }).catch(() => {});
            }
        }
        document.querySelector(".reader").style.fontFamily = family;
    }

    document.querySelectorAll(".font-option").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.fontId === id);
    });
}

/* ===== File Tree ===== */
async function loadTree() {
    const res = await fetch("/api/tree");
    const tree = await res.json();
    fileTree.innerHTML = renderTree(tree);
}

function renderTree(items) {
    return items.map(item => {
        if (item.type === "dir") {
            return `
                <div>
                    <div class="tree-item" onclick="toggleDir(this)">
                        <span class="icon">&#9656;</span>
                        <span>${esc(item.name)}</span>
                    </div>
                    <div class="tree-children collapsed">${renderTree(item.children)}</div>
                </div>`;
        }
        return `
            <div class="tree-item" data-path="${esc(item.path)}" onclick="openFile('${esc(item.path)}')">
                <span class="icon">#</span>
                <span>${esc(item.name)}</span>
            </div>`;
    }).join("");
}

function toggleDir(el) {
    const children = el.nextElementSibling;
    const icon = el.querySelector(".icon");
    if (children) {
        children.classList.toggle("collapsed");
        icon.innerHTML = children.classList.contains("collapsed") ? "&#9656;" : "&#9662;";
    }
}

/* ===== Open File ===== */
async function openFile(path) {
    currentPath = path;

    // highlight active
    document.querySelectorAll(".tree-item.active").forEach(el => el.classList.remove("active"));
    const target = document.querySelector(`.tree-item[data-path="${CSS.escape(path)}"]`);
    if (target) target.classList.add("active");

    // breadcrumb
    const parts = path.split("/");
    const crumbs = parts.map((p, i) => {
        if (i === parts.length - 1) return `<span>${esc(p)}</span>`;
        return `<a href="javascript:void(0)">${esc(p)}</a>`;
    });
    breadcrumb.innerHTML = crumbs.join('<span>/</span>');

    // fetch and render
    const res = await fetch(`/api/read?path=${encodeURIComponent(path)}`);
    if (!res.ok) {
        reader.innerHTML = `<div class="empty-state"><p>Failed to load file.</p></div>`;
        return;
    }
    const data = await res.json();
    reader.innerHTML = data.html;

    // fix relative images
    fixImages(path);

    // build TOC
    buildToc();

    // scroll to top
    document.querySelector(".content").scrollTop = 0;
}

function fixImages(mdPath) {
    const dir = mdPath.substring(0, mdPath.lastIndexOf("/") + 1);
    reader.querySelectorAll("img").forEach(img => {
        const src = img.getAttribute("src");
        if (src && !src.startsWith("http") && !src.startsWith("/")) {
            img.src = `/api/image?path=${encodeURIComponent(dir + src)}`;
        }
    });
}

/* ===== TOC ===== */
function buildToc() {
    const headings = reader.querySelectorAll("h1, h2, h3");
    if (headings.length < 2) {
        toc.classList.remove("visible");
        toc.innerHTML = "";
        return;
    }

    let html = '<div class="toc-title">Contents</div>';
    headings.forEach((h, i) => {
        const id = `heading-${i}`;
        h.id = id;
        const level = h.tagName.toLowerCase();
        html += `<a href="#${id}" class="toc-${level}" onclick="scrollToHeading(event, '${id}')">${esc(h.textContent)}</a>`;
    });
    toc.innerHTML = html;
    toc.classList.add("visible");
}

function scrollToHeading(e, id) {
    e.preventDefault();
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
}

// highlight active TOC item on scroll
document.querySelector(".content")?.addEventListener("scroll", () => {
    const headings = reader.querySelectorAll("[id^='heading-']");
    const links = toc.querySelectorAll("a");
    if (!headings.length) return;

    let activeIdx = 0;
    const scrollTop = document.querySelector(".content").scrollTop;

    headings.forEach((h, i) => {
        if (h.offsetTop - 60 <= scrollTop) activeIdx = i;
    });

    links.forEach((a, i) => {
        a.classList.toggle("active", i === activeIdx);
    });
});

/* ===== Search ===== */
searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    const q = searchInput.value.trim();
    if (q.length < 2) {
        searchResults.style.display = "none";
        searchResults.innerHTML = "";
        fileTree.style.display = "";
        return;
    }
    searchTimer = setTimeout(() => doSearch(q), 300);
});

async function doSearch(q) {
    const res = await fetch(`/api/search?q=${encodeURIComponent(q)}`);
    const items = await res.json();

    if (!items.length) {
        searchResults.innerHTML = `<div class="search-item"><span class="name">No results</span></div>`;
        searchResults.style.display = "";
        fileTree.style.display = "none";
        return;
    }

    const qLower = q.toLowerCase();
    searchResults.innerHTML = items.map(item => {
        const snippet = highlightMatch(esc(item.snippet), qLower);
        return `
            <div class="search-item" onclick="openFile('${esc(item.path)}'); clearSearch();">
                <div class="name">${esc(item.name)}</div>
                <div class="snippet">${snippet}</div>
            </div>`;
    }).join("");
    searchResults.style.display = "";
    fileTree.style.display = "none";
}

function clearSearch() {
    searchInput.value = "";
    searchResults.style.display = "none";
    searchResults.innerHTML = "";
    fileTree.style.display = "";
}

function highlightMatch(text, query) {
    const idx = text.toLowerCase().indexOf(query);
    if (idx === -1) return text;
    return text.substring(0, idx) + "<mark>" + text.substring(idx, idx + query.length) + "</mark>" + text.substring(idx + query.length);
}

/* ===== Util ===== */
function esc(str) {
    const d = document.createElement("div");
    d.textContent = str;
    return d.innerHTML;
}

/* ===== Init ===== */
initTheme();
loadTree();
loadFonts();
