"""Brödsmulebandet överst på varje sida på fysio-ht25.github.io, med webbplatsens enda temaknapp.

Verktygens egna byggskript importerar den här filen och lägger bandet i sina sidor,
så att färdiga HTML-filer kan kopieras in i webbplatsen för hand utan efterbearbetning.

    import brodsmulor
    html = brodsmulor.inject(html, "Fysioterapi 3", "M1 Stress")   # undersida
    html = brodsmulor.inject(html, "Fysioterapi 3")                # verktygets startsida

"← Alla verktyg" är en relativ länk till startsidan (depth = hur många mappar ned sidan ligger på
webbplatsen: 1 för lathund/, journal/, datum/; 2 för kurser/<kod>/). Den fungerar därför både
lokalt och på webbplatsen. Ligger samma fil i ett av de gamla fristående repona (t.ex.
fysio-ht25.github.io/fysio-lathund/) byter ett litet skript länken till webbplatsens fulla adress.

Tema: ett val för hela webbplatsen, sparat under nyckeln "fysio-tema" ("dark" eller inget).
Ljust är standard. inject() lägger temaskriptet först i <head> (så att sidan inte blinkar)
och knappen i bandet. Verktygen ska inte ha egna temaknappar eller temaskript.
Argumentet mode säger hur verktygets CSS växlar tema:
    mode="dark"  -> mörkt via data-theme="dark", ljust utan attribut (lathund, journal, slutenvård, startsidan)
    mode="light" -> ljust via data-theme="light", mörkt utan attribut (Fysioterapi 3, Med 1)

Bredd: bandets färg går alltid över hela fönstret, men länken och temaknappen linjerar med innehållet.
Är <body> lika bred som innehållet sker det av sig själv. Är <body> i full bredd (lathund, journal,
slutenvård, Med 1-quiz) anger verktygets CSS på html: --bandw = innehållets yttre bredd inklusive
sidmarginal, --bandg = sidmarginalen.

Importeras från byggskripten med:

    sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "Resources" / "Webbplats").is_dir()) / "Resources" / "Webbplats"))
"""
import html as _html
import re

HOME = "https://fysio-ht25.github.io/"
KEY = "fysio-tema"
HEIGHT = 48  # px; temaknappar som ligger absolut i <body> flyttas ned lika mycket

CSS = (
    f"#fysio-nav{{box-sizing:border-box;display:flex;align-items:center;height:{HEIGHT}px;margin:0;"
    "padding:0 calc(max(0px,(100% - var(--bandw,100vw)) / 2) + var(--bandg,max(0px,1rem - (100vw - 100%) / 2)));position:relative;z-index:50;"
    "background:#4F0433;box-shadow:0 0 0 100vmax #4F0433;clip-path:inset(0 -100vmax);"
    "color:#fff;font:600 15px/1.3 'DM Sans',Arial,sans-serif;text-align:left}"
    "#fysio-nav ol{list-style:none;display:flex;align-items:center;gap:.55rem;margin:0;padding:0;min-width:0;white-space:nowrap}"
    "#fysio-nav li{display:flex;align-items:center;gap:.55rem;margin:0;padding:0;min-width:0}"
    "#fysio-nav li+li::before{content:'\\203A';color:#EDDBE4;font-weight:400;font-size:18px}"
    "#fysio-nav a{color:#fff;text-decoration:none;border-bottom:1px solid rgba(255,255,255,.4)}"
    "#fysio-nav a:hover{color:#fff;border-bottom-color:#FF876F}"
    "#fysio-nav a.hem{background:#FF876F;color:#4F0433;border:0;padding:.3rem .75rem;font-weight:700;flex:none}"
    "#fysio-nav a.hem:hover{background:#fff;color:#4F0433}"
    "#fysio-nav li:first-child{flex:none}"
    "#fysio-nav li:not(:first-child){overflow:hidden}"
    "#fysio-nav li:not(:first-child)>*{overflow:hidden;text-overflow:ellipsis}"
    "#fysio-nav [aria-current]{color:#EDDBE4;font-weight:500}"
    "#fysio-nav .tema{margin-left:auto;flex:none;padding:.1rem 0 .05rem;border:0;border-bottom:1px solid rgba(255,255,255,.4);"
    "background:none;color:#fff;font:500 14px/1.3 'DM Sans',Arial,sans-serif;cursor:pointer}"
    "#fysio-nav .tema:hover{border-bottom-color:#FF876F}"
    "#fysio-nav .tema:focus-visible,#fysio-nav a:focus-visible{outline:2px solid #FF876F;outline-offset:3px}"
    f"body>.theme-btn{{margin-top:{HEIGHT}px}}"
    "@media (max-width:480px){#fysio-nav{font-size:14px}#fysio-nav a.hem{padding:.25rem .55rem}#fysio-nav .tema .l{display:none}}"
    "@media print{#fysio-nav{display:none}}"
)

_BODY = re.compile(r"<body\b[^>]*>", re.I)
_HEAD = re.compile(r"<head\b[^>]*>", re.I)


def head_js(mode):
    """Sätter temat innan sidan ritas."""
    if mode == "dark":
        return f'try{{if(localStorage.getItem("{KEY}")==="dark")document.documentElement.setAttribute("data-theme","dark")}}catch(e){{}}'
    return f'try{{if(localStorage.getItem("{KEY}")!=="dark")document.documentElement.setAttribute("data-theme","light")}}catch(e){{}}'


def _toggle_js(mode):
    return ("(function(){var r=document.documentElement,b=document.getElementById('fysio-tema'),M='" + mode + "';"
            "function dark(){return M==='dark'?r.getAttribute('data-theme')==='dark':r.getAttribute('data-theme')!=='light'}"
            "function lbl(){b.innerHTML=dark()?'Ljust<span class=\"l\"> läge</span>':'Mörkt<span class=\"l\"> läge</span>'}"
            "b.addEventListener('click',function(){var d=!dark();"
            "if(M==='dark'){if(d)r.setAttribute('data-theme','dark');else r.removeAttribute('data-theme')}"
            "else{if(d)r.removeAttribute('data-theme');else r.setAttribute('data-theme','light')}"
            "try{if(d)localStorage.setItem('" + KEY + "','dark');else localStorage.removeItem('" + KEY + "')}catch(e){}lbl()});lbl()})();")


SECTIONS = ("kurser", "lathund", "journal", "datum", "sok")
# I ett gammalt fristående repo (första mappen i adressen är inte en av webbplatsens) -> full adress
_HOME_FIX = ("(function(){var a=document.querySelector('#fysio-nav a.hem'),l=location;"
             "if(a&&l.hostname==='fysio-ht25.github.io'&&['" + "','".join(SECTIONS) + "'].indexOf(l.pathname.split('/')[1])<0)"
             "a.href='" + HOME + "'})();")


def nav(tool, page=None, tool_href="index.html", mode="dark", home=False, depth=1):
    esc = _html.escape
    if home:
        items = [f'<li><span aria-current="page">{esc(tool)}</span></li>']
    else:
        items = [f'<li><a class="hem" href="{"../" * depth}index.html">← Alla verktyg</a></li>']
        if page is None:
            items.append(f'<li><span aria-current="page">{esc(tool)}</span></li>')
        else:
            items.append(f'<li><a href="{esc(tool_href)}">{esc(tool)}</a></li>')
            items.append(f'<li><span aria-current="page">{esc(page)}</span></li>')
    return (f'<nav id="fysio-nav" aria-label="Var du är"><style>{CSS}</style><ol>{"".join(items)}</ol>'
            f'<button class="tema" type="button" id="fysio-tema">Mörkt<span class="l"> läge</span></button>'
            f'<script>{_toggle_js(mode)}{"" if home else _HOME_FIX}</script></nav>')


def inject(doc, tool, page=None, tool_href="index.html", mode="dark", depth=1):
    """Lägger temaskriptet först i <head> och bandet direkt efter <body>. Gör inget om sidan redan har ett band."""
    if 'id="fysio-nav"' in doc:
        return doc
    h, m = _HEAD.search(doc), _BODY.search(doc)
    if not h or not m:
        raise ValueError(f"{tool}: sidan saknar <head> eller <body>")
    doc = doc[:m.end()] + nav(tool, page, tool_href, mode, depth=depth) + doc[m.end():]
    return doc[:h.end()] + f"<script>{head_js(mode)}</script>" + doc[h.end():]
