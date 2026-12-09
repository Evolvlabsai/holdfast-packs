"""Skill guide pages for holdfastprep.com (called by build_web.py).

Writes web/skills/index.html and one page per reviewed skill at web/skills/<id>/,
with the skill's drawings next to it. Draft skills are never published.
Returns the page URLs and their last-change dates for the sitemap."""
from __future__ import annotations

import json
import shutil
from html import escape
from pathlib import Path

from holdfast import content

SITE_URL = "https://holdfastprep.com"
PLAY = "https://play.google.com/store/apps/details?id=com.evolvlabs.holdfast"
APPLE = "https://apps.apple.com/us/app/holdfast-survival-vault/id6833131451"
SHARE = f"{SITE_URL}/assets/brand/share-card.png"

CATEGORIES = {  # display order and headings
    "water": "Water",
    "warmth": "Heat and cold",
    "shelter": "Shelter",
    "cooking": "Cooking",
    "fire": "Fire",
    "light": "Light",
    "sanitation": "Clean hands and toilets",
    "signals": "Signals for rescue",
    "knots": "Knots",
}

CSS = """@font-face { font-family: "Open Sans"; src: url("/assets/fonts/open-sans-regular.woff2") format("woff2"); font-weight: 400; font-display: swap; }
@font-face { font-family: "Open Sans"; src: url("/assets/fonts/open-sans-bold.woff2") format("woff2"); font-weight: 700; font-display: swap; }
:root { --forest: #164622; --deep: #0C2C16; --amber: #D88A13; --ivory: #FCF3E6; --charcoal: #20231F; --muted: #5A635A; --fog: #E7EBE5; --line: #CBD3C8; color-scheme: light; }
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; }
body { margin: 0; background: var(--fog); color: var(--charcoal); font: 400 1.0625rem/1.6 "Open Sans", system-ui, -apple-system, "Segoe UI", sans-serif; }
img { display: block; max-width: 100%; height: auto; }
a { color: inherit; text-underline-offset: .18em; }
a:focus-visible { outline: 3px solid var(--amber); outline-offset: 3px; border-radius: 2px; }
.wrap { max-width: 46rem; margin: 0 auto; padding: 0 1rem; }
.wide { max-width: 70rem; }
@media (min-width: 40rem) { .wrap { padding: 0 2rem; } }
h1, h2, h3 { line-height: 1.15; margin: 0; letter-spacing: -.015em; }
p { margin: 0; }
.skip { position: absolute; left: -999px; top: .5rem; background: var(--amber); color: var(--deep); padding: .5rem 1rem; font-weight: 700; z-index: 2; }
.skip:focus { left: .5rem; }
.bar { background: var(--forest); color: var(--ivory); }
.bar .wrap { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding-block: 1rem; }
.bar img { height: 1.75rem; width: auto; }
.bar nav { display: flex; gap: 1.25rem; font-weight: 700; font-size: .95rem; }
.bar nav a { text-decoration: none; opacity: .9; }
.bar nav a:hover { opacity: 1; text-decoration: underline; }
.crumbs { margin-top: 2rem; font-size: .9rem; color: var(--muted); }
.crumbs ol { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; gap: .4rem; }
.crumbs li + li::before { content: "\\203A"; margin-right: .4rem; }
h1 { margin-top: .75rem; font-size: clamp(2rem, 5.5vw, 3rem); font-weight: 700; letter-spacing: -.025em; text-wrap: balance; }
.lede { margin-top: 1rem; font-size: 1.2rem; color: #3E443C; }
.facts { margin: 1.25rem 0 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: .5rem; }
.facts li { background: #fff; border: 1px solid var(--line); border-radius: 999px; padding: .25rem .85rem; font-size: .92rem; font-weight: 700; }
.box { margin-top: 2rem; background: #fff; border: 1px solid var(--line); border-radius: .25rem; padding: 1.25rem 1.5rem; }
.box h2 { font-size: 1.2rem; }
.box ul { margin: .6rem 0 0; padding-left: 1.2rem; }
.box li + li { margin-top: .3rem; }
.warn { border-left: 4px solid #B3261E; }
.steps { list-style: none; margin: 2.5rem 0 0; padding: 0; counter-reset: step; }
.steps > li { counter-increment: step; padding-block: 2rem; border-top: 1px solid var(--line); }
.steps h2 { font-size: 1.45rem; display: flex; gap: .75rem; align-items: baseline; }
.steps h2::before { content: counter(step); flex: none; display: inline-grid; place-items: center; width: 2rem; height: 2rem; border-radius: 50%; background: var(--forest); color: var(--ivory); font-size: 1rem; }
.steps img { margin-top: 1rem; width: 100%; aspect-ratio: 3 / 2; background: #FFFBF4; border: 1px solid #E8D9C0; border-radius: .25rem; }
.steps p { margin-top: 1rem; }
.source { margin-top: 1rem; padding-top: 1.5rem; border-top: 1px solid var(--line); color: var(--muted); font-size: .95rem; }
.source p + p { margin-top: .5rem; }
.get { margin-top: 3rem; background: var(--forest); color: var(--ivory); border-radius: .25rem; padding: 1.75rem 1.5rem; }
.get h2 { font-size: 1.5rem; }
.get p { margin-top: .5rem; color: #E9E3D6; }
.badges { margin-top: 1.25rem; display: flex; flex-wrap: wrap; align-items: center; gap: 12px 16px; }
.badges a { display: block; border-radius: 9px; }
.badges a:focus-visible { outline-color: var(--ivory); }
.badges .play { margin: -14px; }
.badges .play img { height: 84px; width: auto; }
.badges .apple img { height: 56px; width: auto; }
.more { margin-top: 3rem; }
.more h2 { font-size: 1.4rem; }
.list { list-style: none; margin: 1rem 0 0; padding: 0; display: grid; gap: 1.5rem 2rem; grid-template-columns: repeat(auto-fill, minmax(min(100%, 15rem), 1fr)); }
.list a { display: block; text-decoration: none; }
.list a:hover h3 { text-decoration: underline; }
.list img { width: 100%; aspect-ratio: 3 / 2; background: #FFFBF4; border: 1px solid #E8D9C0; border-radius: .25rem; }
.list h3 { margin-top: .75rem; font-size: 1.1rem; }
.list p { margin-top: .25rem; color: #4D5249; font-size: .95rem; }
.group { margin-top: 3rem; }
.group > h2 { font-size: 1.6rem; padding-bottom: .5rem; border-bottom: 2px solid var(--charcoal); }
main { padding-bottom: 4rem; }
footer { background: var(--charcoal); color: #C9CCC5; padding-block: 2rem; font-size: .92rem; }
footer .wrap { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 1rem; }
footer nav { display: flex; flex-wrap: wrap; gap: 1.25rem; }
"""


def _ld(data: dict) -> str:
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + text.replace("</", "<\\/") + "</script>"


def _head(title: str, description: str, url: str, og_type: str, ld: list[dict]) -> str:
    t, d, u = escape(title), escape(description), escape(url)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="theme-color" content="#164622">
<link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/brand/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon-180.png">
<link rel="canonical" href="{u}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="google-play-app" content="app-id=com.evolvlabs.holdfast">
<meta name="apple-itunes-app" content="app-id=6833131451">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Holdfast">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{SHARE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Holdfast logo on dark green: Offline survival and emergency prep.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{SHARE}">
{chr(10).join(_ld(x) for x in ld)}
<link rel="preload" href="/assets/fonts/open-sans-bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/skills.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar"><div class="wrap wide">
  <a href="/"><img src="/assets/brand/logo-reverse.svg" alt="Holdfast home" width="160" height="32"></a>
  <nav aria-label="Main"><a href="/skills/">Skills</a><a href="/#faq">FAQ</a></nav>
</div></header>
"""


BADGES = f"""<p class="badges"><a class="apple" href="{APPLE}"><img src="/assets/brand/app-store-badge.svg" width="120" height="40" alt="Download on the App Store"></a><a class="play" href="{PLAY}"><img src="/assets/brand/google-play-badge.png" width="646" height="250" alt="Get it on Google Play"></a></p>"""

FOOT = """<footer>
  <div class="wrap wide">
    <p>&copy; 2026 EvolvLabs, LLC</p>
    <nav aria-label="Footer">
      <a href="/skills/">Survival skills</a>
      <a href="https://evolvlabsai.github.io/holdfast-packs/privacy.html">Privacy policy</a>
      <!--email_off--><a href="mailto:support@holdfastprep.com">support@holdfastprep.com</a><!--/email_off-->
    </nav>
  </div>
</footer>
</body>
</html>
"""


def _crumbs(items: list[tuple[str, str]]) -> tuple[str, dict]:
    html = '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(
        f'<li><a href="{escape(u)}">{escape(n)}</a></li>' if i < len(items) - 1 else f'<li aria-current="page">{escape(n)}</li>'
        for i, (n, u) in enumerate(items)) + "</ol></nav>"
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + u} for i, (n, u) in enumerate(items)]}
    return html, ld


def _first_image(skill: dict) -> tuple[str, str] | None:
    for step in skill["steps"]:
        if step["image"]:
            return step["image"], step["alt"]
    return None


def _card(skill: dict, heading: str = "h3") -> str:
    img = _first_image(skill)
    pic = (f'<img loading="lazy" src="/skills/{skill["id"]}/{img[0]}" width="240" height="160" alt="">' if img else "")
    return (f'<li><a href="/skills/{skill["id"]}/">{pic}<{heading}>{escape(skill["title"])}</{heading}>'
            f'<p>{escape(skill["summary"])}</p></a></li>')


def _skill_page(skill: dict, related: list[dict]) -> str:
    url = f"{SITE_URL}/skills/{skill['id']}/"
    crumbs, crumbs_ld = _crumbs([("Home", "/"), ("Survival skills", "/skills/"), (skill["title"], f"/skills/{skill['id']}/")])
    howto = {
        "@context": "https://schema.org", "@type": "HowTo", "name": skill["title"], "description": skill["summary"],
        "url": url, "inLanguage": "en-US",
        "supply": [{"@type": "HowToSupply", "name": n} for n in skill["needs"]],
        "step": [{"@type": "HowToStep", "position": i + 1, "name": s["title"], "text": s["body"],
                  "url": f"{url}#step-{i + 1}",
                  **({"image": f"{url}{s['image']}"} if s["image"] else {})}
                 for i, s in enumerate(skill["steps"])],
        "publisher": {"@type": "Organization", "name": "EvolvLabs", "url": f"{SITE_URL}/"},
    }
    if skill["reviewed"]:
        howto["dateModified"] = skill["reviewed"]
    title = f"{skill['title']}: step-by-step guide | Holdfast"
    out = [_head(title, skill["summary"], url, "article", [howto, crumbs_ld]),
           '<main id="main"><div class="wrap">', crumbs,
           f"<h1>{escape(skill['title'])}</h1>",
           f'<p class="lede">{escape(skill["summary"])}</p>',
           f'<ul class="facts" aria-label="About this skill"><li>Time: {escape(skill["time"])}</li>'
           f'<li>{escape(skill["difficulty"].capitalize())}</li><li>{len(skill["steps"])} steps</li></ul>',
           '<section class="box" aria-labelledby="need"><h2 id="need">What you need</h2><ul>'
           + "".join(f"<li>{escape(n)}</li>" for n in skill["needs"]) + "</ul></section>"]
    if skill["warnings"]:
        out.append('<section class="box warn" aria-labelledby="careful"><h2 id="careful">Be careful</h2><ul>'
                   + "".join(f"<li>{escape(w)}</li>" for w in skill["warnings"]) + "</ul></section>")
    out.append('<ol class="steps">')
    for i, s in enumerate(skill["steps"]):
        pic = (f'<img loading="{"eager" if i == 0 else "lazy"}" src="{escape(s["image"])}" width="240" height="160" alt="{escape(s["alt"])}">'
               if s["image"] else "")
        out.append(f'<li id="step-{i + 1}"><h2>{escape(s["title"])}</h2>{pic}<p>{escape(s["body"])}</p></li>')
    out.append("</ol>")
    reviewed = f" Reviewed {skill['reviewed']}." if skill["reviewed"] else ""
    out.append(f'<div class="source"><p>Source: {escape(skill["source"])}.{reviewed}</p>'
               "<p>Holdfast is not a government app. No government agency made it or endorses it. "
               "In an emergency, call 911.</p></div>")
    out.append('<section class="get" aria-labelledby="get"><h2 id="get">Keep this guide on your phone</h2>'
               "<p>Holdfast has this skill and more, with offline maps and first aid. "
               "It works with no signal. Free on iPhone and Android.</p>" + BADGES + "</section>")
    if related:
        out.append('<section class="more" aria-labelledby="more"><h2 id="more">More survival skills</h2><ul class="list">'
                   + "".join(_card(r) for r in related) + "</ul></section>")
    out.append("</div></main>")
    out.append(FOOT)
    return "\n".join(out)


def _index_page(skills: list[dict]) -> str:
    url = f"{SITE_URL}/skills/"
    crumbs, crumbs_ld = _crumbs([("Home", "/"), ("Survival skills", "/skills/")])
    items = {"@context": "https://schema.org", "@type": "ItemList", "name": "Survival skills",
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{url}{s['id']}/", "name": s["title"]}
                                 for i, s in enumerate(skills)]}
    desc = ("Step-by-step survival skills with drawings: make water safe, stay warm or cool with no power, "
            "cook without power, build a shelter and signal for rescue.")
    out = [_head("Survival skills for power outages and emergencies | Holdfast", desc, url, "website", [items, crumbs_ld]),
           '<main id="main"><div class="wrap wide">', crumbs,
           "<h1>Survival skills you can do with what's in the house</h1>",
           '<p class="lede">Each skill has step-by-step drawings, a list of what you need and what to watch out for. '
           "Each one names its source, such as FEMA, the CDC or the EPA. Each one was reviewed before we published it.</p>"]
    for cat, heading in CATEGORIES.items():
        group = [s for s in skills if s["category"] == cat]
        if group:
            out.append(f'<section class="group" aria-labelledby="c-{cat}"><h2 id="c-{cat}">{escape(heading)}</h2>'
                       f'<ul class="list">{"".join(_card(s) for s in group)}</ul></section>')
    out.append('<section class="get" aria-labelledby="get"><h2 id="get">Have every skill with no signal</h2>'
               "<p>Holdfast keeps these skills on your phone with offline maps, first aid and your family's plan. "
               "Free on iPhone and Android.</p>" + BADGES + "</section>")
    out.append("</div></main>")
    out.append(FOOT)
    return "\n".join(out)


def build(packs: Path, site: Path) -> list[tuple[str, str | None]]:
    skills = [s for s in content.load_skills(packs / "packs/core/sources/skills") if not s["draft"]]
    missing = sorted({s["category"] for s in skills} - set(CATEGORIES))
    if missing:
        raise SystemExit(f"build_web: add a heading for skill categories {missing} in scripts/web_pages.py")
    out = site / "skills"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (site / "assets" / "skills.css").write_text(CSS, encoding="utf-8", newline="\n")
    urls: list[tuple[str, str | None]] = [(f"{SITE_URL}/skills/", max(s["reviewed"] or "" for s in skills) or None)]
    for skill in skills:
        folder = out / skill["id"]
        folder.mkdir()
        for step in skill["steps"]:
            if step["image"]:
                shutil.copy(Path(skill["folder"]) / step["image"], folder / step["image"])
        same = [s for s in skills if s["category"] == skill["category"] and s is not skill]
        others = [s for s in skills if s["category"] != skill["category"]]
        start = skills.index(skill)
        others = others[start % len(others):] + others[:start % len(others)] if others else []
        related = (same + others)[:3]
        (folder / "index.html").write_text(_skill_page(skill, related), encoding="utf-8", newline="\n")
        urls.append((f"{SITE_URL}/skills/{skill['id']}/", skill["reviewed"]))
    (out / "index.html").write_text(_index_page(skills), encoding="utf-8", newline="\n")
    print("skill pages", len(skills))
    return urls
