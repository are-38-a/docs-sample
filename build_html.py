#!/usr/bin/env python3
"""ArcFlow ドキュメントを単一の HTML ファイルにビルドする."""

# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "markdown>=3.7",
#     "pymdown-extensions>=10.0",
# ]
# ///

import re
import textwrap
from pathlib import Path

import markdown

# ---------------------------------------------------------------------------
# 設定
# ---------------------------------------------------------------------------

DOCS_DIR = Path(__file__).parent
OUTPUT = DOCS_DIR / "html" / "index.html"

# 結合するファイルの順序
FILES = [
    DOCS_DIR / "README.md",
    DOCS_DIR / "docs" / "installation.md",
    DOCS_DIR / "docs" / "getting-started.md",
    DOCS_DIR / "docs" / "configuration.md",
    DOCS_DIR / "docs" / "api-reference.md",
    DOCS_DIR / "docs" / "faq.md",
]

# セクション ID (目次用)
SECTION_IDS = [
    "readme",
    "installation",
    "getting-started",
    "configuration",
    "api-reference",
    "faq",
]

SECTION_LABELS = [
    "Overview",
    "Install",
    "Getting Started",
    "Config",
    "API",
    "FAQ",
]

# ---------------------------------------------------------------------------
# 前処理: GitHub 固有の Markdown 構文を変換
# ---------------------------------------------------------------------------


def preprocess_github_alerts(text: str) -> str:
    """GitHub 形式のアラート (> [!NOTE] 等) を HTML に変換する."""
    alert_types = {
        "NOTE": ("info", "ℹ️", "Note"),
        "TIP": ("tip", "💡", "Tip"),
        "IMPORTANT": ("important", "📌", "Important"),
        "WARNING": ("warning", "⚠️", "Warning"),
        "CAUTION": ("caution", "🔴", "Caution"),
    }

    for key, (cls, icon, label) in alert_types.items():
        pattern = re.compile(
            rf"^> \[!{key}\]\s*\n((?:>.*\n?)*)", re.MULTILINE
        )

        def _replace(m: re.Match, _c: str = cls, _i: str = icon, _l: str = label) -> str:
            body = re.sub(r"^> ?", "", m.group(1), flags=re.MULTILINE).strip()
            return (
                f'<div class="alert alert-{_c}">'
                f'<span class="alert-title">{_i} {_l}</span>\n\n{body}\n</div>\n'
            )

        text = pattern.sub(_replace, text)
    return text


def preprocess_mermaid(text: str) -> str:
    """```mermaid コードブロックを <pre class="mermaid"> に変換する."""

    def _replace(m: re.Match) -> str:
        code = m.group(1).strip()
        return f'<pre class="mermaid">\n{code}\n</pre>'

    return re.sub(r"```mermaid\n(.*?)```", _replace, text, flags=re.DOTALL)


def strip_nav_links(text: str) -> str:
    """各ファイル先頭の「← README に戻る」リンクや末尾の「次のステップ →」を除去."""
    text = re.sub(r"^\[← .+?\]\(.+?\)\s*\n+---", "", text, flags=re.MULTILINE)
    text = re.sub(r"^---\s*\n+次のステップ.*$", "", text, flags=re.MULTILINE)
    return text


def rewrite_internal_links(text: str) -> str:
    """ファイル間リンクをページ内アンカーに書き換える."""
    link_map = {
        "docs/installation.md": "#installation",
        "docs/getting-started.md": "#getting-started",
        "docs/configuration.md": "#configuration",
        "docs/api-reference.md": "#api-reference",
        "docs/faq.md": "#faq",
        "../README.md": "#readme",
        "getting-started.md": "#getting-started",
        "configuration.md": "#configuration",
        "api-reference.md": "#api-reference",
        "faq.md": "#faq",
        "installation.md": "#installation",
    }
    for old, new in link_map.items():
        text = text.replace(f"]({old})", f"]({new})")
    return text


def rewrite_image_paths(text: str, source_file: Path) -> str:
    """画像パスをインライン SVG の data URI やそのまま維持."""
    def _replace_img(m: re.Match) -> str:
        alt = m.group(1)
        src = m.group(2)
        # 相対パスを解決
        img_path = (source_file.parent / src).resolve()
        if img_path.exists() and img_path.suffix == ".svg":
            svg_content = img_path.read_text(encoding="utf-8")
            import base64
            b64 = base64.b64encode(svg_content.encode()).decode()
            return f"![{alt}](data:image/svg+xml;base64,{b64})"
        return m.group(0)

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", _replace_img, text)


def preprocess(text: str, source_file: Path) -> str:
    """すべての前処理をまとめて適用する."""
    text = strip_nav_links(text)
    text = rewrite_internal_links(text)
    text = rewrite_image_paths(text, source_file)
    text = preprocess_github_alerts(text)
    text = preprocess_mermaid(text)
    return text


# ---------------------------------------------------------------------------
# Markdown → HTML 変換
# ---------------------------------------------------------------------------


def build_html(sections: list[tuple[str, str, str]]) -> str:
    """(section_id, label, md_text) のリストから HTML を組み立てる."""

    md = markdown.Markdown(
        extensions=[
            "extra",
            "codehilite",
            "toc",
            "sane_lists",
            "pymdownx.tasklist",
            "pymdownx.superfences",
        ],
        extension_configs={
            "codehilite": {"css_class": "highlight", "guess_lang": False},
            "toc": {"permalink": False},
        },
    )

    body_parts: list[str] = []
    for section_id, _label, text in sections:
        md.reset()
        html = md.convert(text)
        body_parts.append(f'<section id="{section_id}">\n{html}\n</section>')

    nav_items = "".join(
        f'<a href="#{sid}" class="nav-link">{lbl}</a>'
        for sid, lbl, _ in sections
    )

    body_html = "\n<hr>\n".join(body_parts)

    return textwrap.dedent(f"""\
    <!DOCTYPE html>
    <html lang="ja">
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ArcFlow Documentation</title>
    {CSS}
    </head>
    <body>
    <nav id="topnav">
      <span class="nav-brand">⚡ ArcFlow</span>
      <div class="nav-links">{nav_items}</div>
    </nav>
    <main>
    {body_html}
    </main>
    <footer>
      <p>ArcFlow Documentation — Built from Markdown sources</p>
    </footer>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
    <script>mermaid.initialize({{startOnLoad:true, theme:'dark'}});</script>
    </body>
    </html>
    """)


# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------

CSS = """\
<style>
:root {
  --bg: #0d1117;
  --bg-surface: #161b22;
  --bg-surface2: #1c2333;
  --text: #e6edf3;
  --text-muted: #8b949e;
  --accent: #6C5CE7;
  --accent2: #00B894;
  --blue: #58a6ff;
  --yellow: #d29922;
  --red: #f85149;
  --green: #3fb950;
  --border: #30363d;
  --code-bg: #1a1f2b;
  --font-sans: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
  --font-mono: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
}

*, *::before, *::after { box-sizing: border-box; }

html { scroll-behavior: smooth; scroll-padding-top: 64px; }

body {
  margin: 0;
  font-family: var(--font-sans);
  font-size: 16px;
  line-height: 1.7;
  color: var(--text);
  background: var(--bg);
}

/* ---- Nav ---- */
#topnav {
  position: sticky; top: 0; z-index: 100;
  display: flex; align-items: center; gap: 16px;
  padding: 0 24px; height: 56px;
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(12px);
  overflow-x: auto;
}
.nav-brand {
  font-weight: 700; font-size: 18px;
  background: linear-gradient(90deg, var(--accent), var(--accent2));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  white-space: nowrap;
}
.nav-links { display: flex; gap: 4px; }
.nav-link {
  padding: 6px 14px; border-radius: 6px;
  font-size: 14px; color: var(--text-muted); text-decoration: none;
  transition: background .15s, color .15s;
  white-space: nowrap;
}
.nav-link:hover { background: var(--bg-surface2); color: var(--text); }

/* ---- Main ---- */
main {
  max-width: 860px;
  margin: 0 auto;
  padding: 40px 24px 80px;
}

section + hr {
  border: none;
  border-top: 1px solid var(--border);
  margin: 56px 0;
}

/* ---- Typography ---- */
h1 { font-size: 2em; margin: 0.4em 0; border-bottom: 1px solid var(--border); padding-bottom: 0.3em; }
h2 { font-size: 1.5em; margin: 1.4em 0 0.6em; border-bottom: 1px solid var(--border); padding-bottom: 0.25em; }
h3 { font-size: 1.25em; margin: 1.2em 0 0.5em; }
h4 { font-size: 1em; margin: 1em 0 0.4em; }
a { color: var(--blue); text-decoration: none; }
a:hover { text-decoration: underline; }

/* ---- Code ---- */
code {
  font-family: var(--font-mono);
  font-size: 0.88em;
  background: var(--code-bg);
  padding: 0.15em 0.4em;
  border-radius: 4px;
}
pre {
  background: var(--code-bg) !important;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px 20px;
  overflow-x: auto;
  font-size: 14px;
  line-height: 1.55;
}
pre code { background: none; padding: 0; font-size: inherit; }
.highlight pre { margin: 0; }

/* ---- Tables ---- */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 1em 0;
  font-size: 0.92em;
}
th, td {
  text-align: left;
  padding: 10px 14px;
  border: 1px solid var(--border);
}
th {
  background: var(--bg-surface);
  font-weight: 600;
}
tr:nth-child(even) td { background: var(--bg-surface); }

/* ---- Alerts ---- */
.alert {
  border-radius: 8px;
  padding: 14px 18px;
  margin: 1em 0;
  border-left: 4px solid;
}
.alert p { margin: 0.4em 0; }
.alert-title { font-weight: 700; display: block; margin-bottom: 4px; }
.alert-info    { background: #0d1f3c; border-color: var(--blue); }
.alert-tip     { background: #0d2818; border-color: var(--green); }
.alert-important { background: #1a1530; border-color: var(--accent); }
.alert-warning { background: #2a1e00; border-color: var(--yellow); }
.alert-caution { background: #2a0d0d; border-color: var(--red); }

/* ---- Details ---- */
details {
  border: 1px solid var(--border);
  border-radius: 8px;
  margin: 1em 0;
  padding: 0;
}
details > summary {
  padding: 10px 16px;
  cursor: pointer;
  font-weight: 600;
  background: var(--bg-surface);
  border-radius: 8px;
}
details[open] > summary { border-radius: 8px 8px 0 0; border-bottom: 1px solid var(--border); }
details > *:not(summary) { padding: 0 16px; }

/* ---- Images / badges ---- */
img { max-width: 100%; height: auto; }
p > img[alt="Version"], p > img[alt="License"], p > img[alt="Build"], p > img[alt="Coverage"] {
  display: inline-block; vertical-align: middle; height: 22px;
}

/* ---- Task lists ---- */
.task-list-item { list-style: none; margin-left: -1.5em; }
.task-list-item input[type="checkbox"] {
  margin-right: 6px; accent-color: var(--accent);
}

/* ---- Blockquote ---- */
blockquote {
  border-left: 3px solid var(--border);
  margin: 1em 0;
  padding: 0.5em 1em;
  color: var(--text-muted);
}

/* ---- Mermaid ---- */
pre.mermaid {
  background: transparent !important;
  border: 1px solid var(--border);
  text-align: center;
  padding: 20px;
}

/* ---- Footer ---- */
footer {
  text-align: center;
  padding: 32px 24px;
  color: var(--text-muted);
  font-size: 0.85em;
  border-top: 1px solid var(--border);
}

/* ---- Responsive ---- */
@media (max-width: 600px) {
  main { padding: 24px 16px 60px; }
  h1 { font-size: 1.6em; }
  table { font-size: 0.82em; }
  th, td { padding: 6px 8px; }
}
</style>"""


# ---------------------------------------------------------------------------
# メイン
# ---------------------------------------------------------------------------


def main() -> None:
    sections: list[tuple[str, str, str]] = []
    for f, sid, label in zip(FILES, SECTION_IDS, SECTION_LABELS):
        raw = f.read_text(encoding="utf-8")
        processed = preprocess(raw, f)
        sections.append((sid, label, processed))

    html = build_html(sections)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html, encoding="utf-8")
    print(f"✓ Built {OUTPUT} ({OUTPUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
