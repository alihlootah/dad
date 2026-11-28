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


def page(title, body, depth, desc, moment=False):
    base = "../" * depth
    extra_head = (f'<script>document.documentElement.classList.add("mo-js");setTimeout(()=>document.documentElement.classList.add("mo-safe"),2500)</script>'
                  f'<link rel="modulepreload" href="{base}assets/moments/moments.js"><link rel="modulepreload" href="{base}assets/moments/lib.js">'
                  f'<link rel="modulepreload" href="{base}assets/moments/word-highlight/moment.js">' if moment else "")
    extra_tail = f'<script type="module" src="{base}assets/moments/moments.js"></script>' if moment else ""
    return f"""<!doctype html>
<html lang="ar" dir="rtl" data-type="place" data-motion>
<head>
<meta charset="utf-8">
<meta name="page-type" content="place"><meta name="site-kind" content="other"><meta name="page-kind" content="place">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{FONTS}
<link rel="stylesheet" href="{base}style.css">
<link rel="stylesheet" href="{base}assets/motion/motion.css">
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
{extra_head}
</head>
<body>
<header class="site"><a class="m-link" href="{base}index.html">{html.escape(SITE)}</a></header>
<main>
{body}
</main>
<footer class="site">© {html.escape(POET)}</footer>
<script type="module" src="{base}assets/motion/motion.js"></script>
{extra_tail}
</body>
</html>
"""


def main():
    poems = [parse(p) for p in sorted((ROOT / "poems").glob("*.txt"), key=lambda f: (int(f.stem.split("-")[0]), f.name))]
    out = ROOT / "poem"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()

    for i, p in enumerate(poems):
        rows = []
        for v in p["verses"]:
            if p.get("layout") == "lines":
                rows.append('<div class="stanza">' + "".join(f"<span>{html.escape(l)}</span>" for l in v) + "</div>")
                continue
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
        body = (f'<div class="wrap"><article><h1>{html.escape(p["title"])}</h1>'
                f'<p class="by">{html.escape(p.get("author", POET))}</p>'
                f'<div class="poem">{"".join(rows)}</div>'
                + (f'<p class="meta">{meta}</p>' if meta else "")
                + f'</article>{nav}</div>')
        first = p["verses"][0][0]
        (out / f'{p["slug"]}.html').write_text(
            page(f'{p["title"]} — {SITE}', body, 1, first), encoding="utf-8")

    def ar(n):
        return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    years = sorted({re.search(r"\d{4}", p["date"]).group() for p in poems if p.get("date")})
    span = f"{ar(years[0])} – {ar(years[-1])}" if len(years) > 1 else ar(years[0])
    pick = next(p for p in poems if p["slug"] == "qul-lilzaman")
    last = pick["verses"][-1]
    stmt = f"{last[0]} <strong>{html.escape(last[1].split()[-1])}</strong>"
    stmt = html.escape(last[0]) + " " + html.escape(" ".join(last[1].split()[:-1])) + f" <strong>{html.escape(last[1].split()[-1])}</strong>"
    rows = "".join(
        f'<li><a class="row" href="poem/{p["slug"]}.html"><span class="n">{ar(i + 1)}</span>'
        f'<span class="t"><b>{html.escape(p["title"])}</b><small>{html.escape(p["verses"][0][0])}</small></span>'
        f'<span class="d">{html.escape(p.get("date", ""))}</span></a></li>' for i, p in enumerate(poems))
    paras = []
    for block in (ROOT / "bio.txt").read_text(encoding="utf-8").strip().split("\n\n"):
        ls = [l.strip() for l in block.splitlines() if l.strip()]
        items = [l[2:] for l in ls if l.startswith("* ")]
        intro = [l for l in ls if not l.startswith("* ")]
        if intro:
            paras.append(f"<p>{html.escape(' '.join(intro))}</p>")
        if items:
            paras.append('<ul class="works">' + "".join(f"<li>{html.escape(i)}</li>" for i in items) + "</ul>")
    portrait = next((f for f in ("portrait.jpg", "portrait.jpeg", "portrait.png", "portrait.webp") if (ROOT / f).exists()), None)
    if portrait:
        pic = f'<div class="portrait"><img src="{portrait}" alt="{html.escape(POET)}"></div>'
    else:
        pic = ('<div class="portrait is-empty" role="img" aria-label="مكان صورة الشاعر">'
               '<svg viewBox="0 0 120 150" aria-hidden="true"><circle cx="60" cy="52" r="26"/>'
               '<path d="M12 150c2-34 20-54 48-54s46 20 48 54z"/></svg></div>')
    arrow = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'
    home = (f'<section class="hero" data-enter><div class="wrap hero__grid">{pic}<div class="hero__text">'
            f'<p class="eyebrow">شعر</p><h1>{html.escape(POET)}</h1>'
            f'<p class="lead">شاعر وأديب ومحامٍ إماراتي، ولد ونشأ في دبي.</p>'
            f'<a class="btn" href="#bio">نبذة عن الشاعر{arrow}</a></div></div></section>'
            f'<section class="bio" id="bio"><div class="wrap"><h2>نبذة عن الشاعر</h2><div class="bio__text">{"".join(paras)}</div></div></section>'
            f'<section class="statement" data-moment="word-highlight"><div class="wrap"><p class="mo-wh__text">{stmt}</p></div></section>'
            f'<section class="list" id="poems"><div class="wrap"><h2>القصائد</h2>'
            f'<p class="count">{ar(len(poems))} {"قصائد" if len(poems) <= 10 else "قصيدة"} من الشعر النبطي والفصيح، كُتبت بين {span}.</p>'
            f'<input class="find" type="search" placeholder="ابحث في القصائد" aria-label="ابحث في القصائد">'
            f'<ol>{rows}</ol></div></section>'
            '<script>(function(){var q=document.querySelector(".find"),l=[].slice.call(document.querySelectorAll(".list li"));'
            'var n=function(s){return s.replace(/[\\u064B-\\u0652\\u0640]/g,"").replace(/[إأآ]/g,"ا").replace(/ى/g,"ي").replace(/ة/g,"ه")};'
            'q.addEventListener("input",function(){var v=n(q.value.trim());l.forEach(function(li){li.hidden=v&&n(li.textContent).indexOf(v)<0})})})()</script>')
    (ROOT / "index.html").write_text(page(SITE, home, 0, "قصائد " + POET, moment=True), encoding="utf-8")
    print(f"built {len(poems)} poems")


if __name__ == "__main__":
    main()
