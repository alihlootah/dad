#!/usr/bin/env python3
"""Build the static poetry site.

Add a poem: drop a new file in poems/ (e.g. 05-name.txt), then run
    python3 build.py
Poem file format:
    title: ...
    date: ...        (optional)
    place: ...       (optional)
    author: ...      (optional, defaults to the poet below)
    ---
    first half of verse
    second half of verse
    <blank line between verses>
"""
import html, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
POET = "حسين علي لوتاه"
SITE = "ديوان " + POET
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700'
         '&family=Reem+Kufi:wght@500;700&display=swap" rel="stylesheet">')


def parse(path):
    head, _, body = path.read_text(encoding="utf-8").partition("\n---\n")
    meta = dict(l.split(":", 1) for l in head.splitlines() if ":" in l)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    verses = []
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = [re.sub(r"\s+", " ", l).strip() for l in block.splitlines() if l.strip()]
        verses.append(lines)
    meta["verses"] = verses
    meta["slug"] = re.sub(r"^\d+-", "", path.stem)
    return meta


def page(title, body, depth, desc):
    base = "../" * depth
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{FONTS}
<link rel="stylesheet" href="{base}style.css">
</head>
<body>
<header class="site"><a href="{base}index.html">{html.escape(SITE)}</a></header>
<main>
{body}
</main>
<footer class="site">© {html.escape(POET)}</footer>
</body>
</html>
"""


def main():
    poems = [parse(p) for p in sorted((ROOT / "poems").glob("*.txt"))]
    out = ROOT / "poem"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()

    for i, p in enumerate(poems):
        rows = []
        for v in p["verses"]:
            if len(v) != 2:
                raise SystemExit(f"{p['slug']}: verse must have 2 lines, got {v}")
            rows.append(f'<div class="bayt"><span>{html.escape(v[0])}</span>'
                        f'<span>{html.escape(v[1])}</span></div>')
        meta = " · ".join(html.escape(x) for x in (p.get("place"), p.get("date")) if x)
        prev = poems[i - 1] if i > 0 else None
        nxt = poems[i + 1] if i < len(poems) - 1 else None
        nav = ('<nav class="pn">'
               + (f'<a href="{prev["slug"]}.html">→ {html.escape(prev["title"])}</a>' if prev else "<span></span>")
               + (f'<a href="{nxt["slug"]}.html">{html.escape(nxt["title"])} ←</a>' if nxt else "<span></span>")
               + "</nav>")
        body = (f'<article><h1>{html.escape(p["title"])}</h1>'
                f'<p class="by">{html.escape(p.get("author", POET))}</p>'
                f'<div class="poem">{"".join(rows)}</div>'
                + (f'<p class="meta">{meta}</p>' if meta else "")
                + f'</article>{nav}')
        first = p["verses"][0][0]
        (out / f'{p["slug"]}.html').write_text(
            page(f'{p["title"]} — {SITE}', body, 1, first), encoding="utf-8")

    items = "".join(
        f'<li><a href="poem/{p["slug"]}.html"><b>{html.escape(p["title"])}</b>'
        f'<small>{html.escape(p["verses"][0][0])}</small></a></li>' for p in poems)
    home = (f'<section class="hero"><h1>{html.escape(SITE)}</h1>'
            f'<p>قصائد بخط الشاعر وبوحه</p></section><ol class="toc">{items}</ol>')
    (ROOT / "index.html").write_text(page(SITE, home, 0, "قصائد " + POET), encoding="utf-8")
    print(f"built {len(poems)} poems")


if __name__ == "__main__":
    main()
