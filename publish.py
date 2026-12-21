"""UR BRUK (2026-12-21). Webbplatsen sköts nu för hand: verktygen bygger in brödsmulebandet själva
(se brodsmulor.py), sidorna kopieras in i docs/ för hand och docs/index.html redigeras för hand.
Skriptet stoppar direkt så att det inte skriver över startsidan eller lägger ett andra band på sidorna.
Filen och site.json kan tas bort.

Tidigare: bygger webbplatsen i docs/ från site.json.

Källorna ligger kvar i kursmapparna under D:\\Fysio. Bara filerna som site.json
listar kopieras hit; inget annat kan hamna på webben av misstag.

    py -X utf8 publish.py           kopiera färdiga sidor och bygg startsidan
    py -X utf8 publish.py --bygg    kör först varje verktygs eget byggskript

Skriptet committar och pushar inte. Granska docs/ och pusha själv.
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                  # D:\Fysio
DOCS = HERE / "docs"
MARKER = DOCS / ".genererad"


def fail(msg):
    sys.exit(f"STOPP: {msg}")


def entries(site):
    return site["verktyg"] + site["kurser"]


def run_builds(site):
    for e in entries(site):
        if "bygg" not in e:
            continue
        cwd = ROOT / e.get("byggmapp", e["kalla"])
        cmd = [sys.executable if a == "{python}" else a for a in e["bygg"]]
        print(f"Bygger {e['titel']} i {cwd.relative_to(ROOT)}")
        r = subprocess.run(cmd, cwd=cwd)
        if r.returncode:
            fail(f"bygget för {e['titel']} misslyckades (kod {r.returncode})")


def clean_docs():
    if DOCS.exists():
        if not MARKER.exists():
            fail("docs/ finns men är inte genererad av publish.py; rör den inte")
        shutil.rmtree(DOCS)
    DOCS.mkdir()
    MARKER.write_text("Genererad av publish.py. Redigera inte för hand.\n", encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")


# Brödsmulor överst på varje verktygssida: plommonband i full bredd, samma på alla sidor
# oavsett verktygets egen stil. Bandet är 48 px högt; verktygens temaknappar som är
# absolut placerade i <body> flyttas ned lika mycket så att de inte hamnar i bandet.
NAV_CSS = (
    "#fysio-nav{box-sizing:border-box;display:flex;align-items:center;height:48px;margin:0;"
    "padding:0 max(0px,calc(1rem - (100vw - 100%) / 2));position:relative;z-index:50;"
    "background:#4F0433;box-shadow:0 0 0 100vmax #4F0433;clip-path:inset(0 -100vmax);"
    "color:#fff;font:600 15px/1.3 'DM Sans',Arial,sans-serif;text-align:left}"
    "#fysio-nav ol{list-style:none;display:flex;align-items:center;gap:.55rem;margin:0;padding:0;min-width:0;white-space:nowrap}"
    "#fysio-nav li{display:flex;align-items:center;gap:.55rem;margin:0;padding:0;min-width:0}"
    "#fysio-nav li+li::before{content:'\\203A';color:#EDDBE4;font-weight:400;font-size:18px}"
    "#fysio-nav a{color:#fff;text-decoration:none;border-bottom:1px solid rgba(255,255,255,.4)}"
    "#fysio-nav a:hover{color:#fff;border-bottom-color:#FF876F}"
    "#fysio-nav a.hem{background:#FF876F;color:#4F0433;border:0;padding:.3rem .75rem;font-weight:700;flex:none}"
    "#fysio-nav a.hem:hover{background:#fff;color:#4F0433}"
    "#fysio-nav li:not(:first-child){overflow:hidden}"
    "#fysio-nav li:not(:first-child)>*{overflow:hidden;text-overflow:ellipsis}"
    "#fysio-nav [aria-current]{color:#EDDBE4;font-weight:500}"
    "body>.theme-btn{margin-top:48px}"
    "@media (max-width:480px){#fysio-nav{font-size:14px}#fysio-nav a.hem{padding:.25rem .55rem}}"
)
BODY_RE = re.compile(r"<body\b[^>]*>", re.I)
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.I | re.S)


def nav_html(depth, tool, tool_href, page):
    home = "../" * depth + "index.html"
    items = [f'<li><a class="hem" href="{home}">← Alla verktyg</a></li>']
    if page is None:
        items.append(f'<li><span aria-current="page">{esc(tool)}</span></li>')
    else:
        items.append(f'<li><a href="{tool_href}">{esc(tool)}</a></li>')
        items.append(f'<li><span aria-current="page">{esc(page)}</span></li>')
    return (f'<nav id="fysio-nav" aria-label="Var du är"><style>{NAV_CSS}</style>'
            f'<ol>{"".join(items)}</ol></nav>')


def inject_nav(text, depth, tool, page):
    m = BODY_RE.search(text)
    if not m:
        return None
    return text[:m.end()] + nav_html(depth, tool, "index.html", page) + text[m.end():]


def page_label(e, out, text):
    if out == "index.html":
        return None
    if out in e.get("sidor", {}):
        return e["sidor"][out]
    m = TITLE_RE.search(text)
    return html.unescape(m.group(1)).strip() if m else out


def copy_entry(e):
    src = ROOT / e["kalla"]
    dest = DOCS / e["mal"]
    dest.mkdir(parents=True, exist_ok=True)
    depth = len(Path(e["mal"]).parts)
    for name, out in e["filer"].items():
        f = src / name
        if not f.is_file():
            fail(f"{e['titel']}: {f.relative_to(ROOT)} saknas")
        target = dest / out
        if f.suffix == ".html":
            raw = f.read_text(encoding="utf-8")
            text = inject_nav(raw, depth, e["titel"], page_label(e, out, raw))
            if text is None:
                fail(f"{e['titel']}: ingen <body> i {name}")
            target.write_text(text, encoding="utf-8")
        else:
            shutil.copyfile(f, target)


LINK_RE = re.compile(r'(?:href|src)="([^"#?:]+\.(?:html|ics|css|js|woff2|png|jpg|svg|pdf))"', re.I)


def check_links():
    missing = []
    for page in DOCS.rglob("*.html"):
        for ref in LINK_RE.findall(page.read_text(encoding="utf-8")):
            if not (page.parent / ref).resolve().exists():
                missing.append(f"{page.relative_to(DOCS)} → {ref}")
    if missing:
        fail("trasiga länkar:\n  " + "\n  ".join(missing))


def esc(s):
    return html.escape(s, quote=True)


def card(e, href, meta=""):
    ext = "extern" in e
    base = e["extern"].rstrip("/") + "/" if ext else e["mal"] + "/"
    attrs = ' rel="noopener"' if ext else ""
    links = "".join(
        f'<a href="{esc(base + l["href"])}"{attrs}>{esc(l["titel"])}</a>'
        for l in e.get("lankar", []))
    sub = f'<div class="sub">{links}</div>' if links else ""
    meta = f'<span class="meta">{esc(meta)}</span>' if meta else ""
    return (f'<li><a class="main" href="{esc(href)}"{attrs}>'
            f'<span class="t">{esc(e["titel"])}</span>{meta}</a>'
            f'<p>{esc(e["beskrivning"])}</p>{sub}</li>')


def target_href(e):
    return e["extern"] if "extern" in e else e["mal"] + "/index.html"


def landing(site):
    tools = "".join(card(e, target_href(e)) for e in site["verktyg"])

    current, archive = {}, {}
    for c in site["kurser"]:
        bucket = current if c["status"] == "aktuell" else archive
        bucket.setdefault(c["termin"], []).append(c)

    def course_block(groups, heading_prefix):
        out = ""
        for term, cs in groups.items():
            items = "".join(card(c, target_href(c), c["kod"]) for c in cs)
            out += f'<h3>{esc(heading_prefix + term)}</h3><ul class="list">{items}</ul>'
        return out

    courses = course_block(current, "")
    arch = ""
    if archive:
        arch = ('<details class="arkiv"><summary>Arkiv: tidigare kurser</summary>'
                + course_block(archive, "") + "</details>")

    return PAGE.format(
        titel=esc(site["titel"]), tagg=esc(site["tagg"]), ingress=esc(site["ingress"]),
        verktyg=tools, kurser=courses, arkiv=arch)


PAGE = """<!DOCTYPE html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel} – Fysio HT25</title>
<meta name="description" content="{ingress}">
<script>try{{if(localStorage.getItem('fysio-start-tema')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script>
<link rel="stylesheet" href="assets/start.css">
</head>
<body>
<button class="theme-btn" type="button" id="tema">Mörkt tema</button>
<header class="hero">
  <div class="tag">{tagg}</div>
  <h1>{titel}</h1>
  <p class="sub">{ingress}</p>
</header>
<main>
  <section><h2>Verktyg</h2><ul class="boxes">{verktyg}</ul></section>
  <section><h2>Kurser</h2>{kurser}{arkiv}</section>
</main>
<footer>
  <p>Studentproducerat material, inte kurslitteratur och inte granskat av lärare. Vid skillnad gäller Canvas och TimeEdit.</p>
  <p>Inga cookies. Verktygen sparar bara egna inställningar och resultat i din webbläsare.</p>
</footer>
<script>
(function(){{var b=document.getElementById('tema'),r=document.documentElement;
function lab(){{b.textContent=r.dataset.theme==='dark'?'Ljust tema':'Mörkt tema'}}
b.onclick=function(){{if(r.dataset.theme==='dark'){{delete r.dataset.theme;try{{localStorage.removeItem('fysio-start-tema')}}catch(e){{}}}}
else{{r.dataset.theme='dark';try{{localStorage.setItem('fysio-start-tema','dark')}}catch(e){{}}}}lab()}};lab()}})();
</script>
</body>
</html>
"""


def main():
    sys.exit("publish.py är ur bruk: webbplatsen sköts för hand. Se README.md.")
    site = json.loads((HERE / "site.json").read_text(encoding="utf-8"))
    if "--bygg" in sys.argv:
        run_builds(site)
    clean_docs()
    for e in entries(site):
        if "extern" not in e:
            copy_entry(e)
    shutil.copytree(HERE / "assets", DOCS / "assets")
    (DOCS / "index.html").write_text(landing(site), encoding="utf-8")
    check_links()
    n = sum(1 for _ in DOCS.rglob("*") if _.is_file())
    print(f"Klart: {n} filer i docs/. Granska, committa och pusha själv.")


if __name__ == "__main__":
    main()
