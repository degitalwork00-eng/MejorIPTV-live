#!/usr/bin/env python3
"""Mejor IPTV — static site generator.

site-config.json + content/pages/*.html  ->  HTML folders, 404.html, sitemap.xml, robots.txt
Never edit generated HTML by hand: change config/content/assets and rebuild:
    python3 tools/build.py && python3 tools/check.py
"""
import html, json, re, shutil, unicodedata, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "site-config.json").read_text(encoding="utf-8"))
BASE = CFG["base_url"].rstrip("/")
CSS = re.sub(r"\n+", "\n", (ROOT / "assets/site.css").read_text(encoding="utf-8"))
JS = (ROOT / "assets/site.js").read_text(encoding="utf-8")
WA = CFG["whatsapp"]["number"]
BRAND = CFG["brand"]
MARK = ROOT / ".generated"
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


def esc(s): return html.escape(str(s), quote=True)
def euro(v): return f"{v:.2f}".replace(".", ",") + " €"
def dur(m): return "1 mes" if m == 1 else f"{m} meses"
def wa_url(msg): return f"https://wa.me/{WA}?text=" + urllib.parse.quote(msg)
def es_date(iso):
    y, m, d = map(int, iso.split("-")); return f"{d} de {MESES[m-1]} de {y}"
def slug(s):
    s = unicodedata.normalize("NFD", re.sub(r"<[^>]+>", "", s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48]
def fill(s):
    for k, v in CFG["counts"].items(): s = s.replace("{" + k + "}", v)
    return s


WA_MSG = {
    "info": f"Hola, quiero información y la prueba gratis de 24 horas de {BRAND}.",
    "order": f"Hola, quiero contratar o renovar mi suscripción de {BRAND}.",
    "help": f"Hola, necesito ayuda para acceder a mi servicio de {BRAND}.",
    "bug": f"Hola, quiero avisar de un problema técnico en {BRAND}.",
    "refund": f"Hola, quiero solicitar el reembolso de mi suscripción de {BRAND}.",
}

# ------------------------------------------------------------------ icons
def _path(n): return re.search(r'<path d="([^"]+)"', (ROOT / f"assets/icons/{n}.svg").read_text()).group(1)
BRANDS = ["visa", "mastercard", "stripe", "paypal", "wise", "whatsapp"]
S = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
UI = {
    "check": f'<path d="M5 12.5l4.4 4.4L19.5 6.5" {S}/>',
    "clock": f'<circle cx="12" cy="12" r="8.6" {S}/><path d="M12 7.4V12l3.2 2" {S}/>',
    "refund": f'<path d="M4.2 12a7.8 7.8 0 1 0 2.5-5.7" {S}/><path d="M4 3.8v4.6h4.6" {S}/><path d="M14.8 9.4a3.4 3.4 0 1 0 0 5.2M8.6 11.2h4.2M8.6 13.2h3.6" {S}/>',
    "chat": f'<path d="M4 6.5A2.5 2.5 0 0 1 6.500 4h11A2.500 2.500 0 0 1 20 6.500v7a2.500 2.500 0 0 1-2.500 2.500H11l-4.500 4v-4A2.500 2.500 0 0 1 4 13.500z" {S}/><path d="M8 8.800h8M8 11.600h5" {S}/>',
    "tv": f'<rect x="3" y="4.500" width="18" height="12" rx="2" {S}/><path d="M8.500 20h7" {S}/>',
    "stick": f'<rect x="8.500" y="7" width="7" height="14" rx="2" {S}/><path d="M10.300 7V3h3.400v4" {S}/>',
    "box": f'<rect x="3" y="9" width="18" height="8.500" rx="2" {S}/><path d="M7 13.300h4M17 13.300h.01" {S}/>',
    "phone": f'<rect x="7" y="2.800" width="10" height="18.400" rx="2.300" {S}/><path d="M11 18h2" {S}/>',
    "laptop": f'<rect x="5" y="5" width="14" height="9.500" rx="1.600" {S}/><path d="M2.800 18.800h18.400" {S}/>',
    "arrow": f'<path d="M5 12h13.500M13 6.200l5.800 5.800-5.800 5.800" {S}/>',
    "menu": f'<path d="M4 7h16M4 12h16M4 17h16" {S}/>',
    "close": f'<path d="M6 6l12 12M18 6L6 18" {S}/>',
    "warn": f'<path d="M12 4l9 15.500H3z" {S}/><path d="M12 10v4M12 16.800h.01" {S}/>',
    "wifi": f'<path d="M3.500 9.500a12.500 12.500 0 0 1 17 0M6.800 13a7.800 7.800 0 0 1 10.400 0M10 16.400a3.200 3.200 0 0 1 4 0" {S}/><path d="M12 19.500h.01" {S}/>',
    "file": f'<path d="M7 3h7l4 4v14H7z" {S}/><path d="M14 3v4h4M10 12h5M10 15.500h5" {S}/>',
    "user": f'<circle cx="12" cy="8" r="3.800" {S}/><path d="M4.800 20a7.200 7.200 0 0 1 14.400 0" {S}/>',
}
# azulejos: four original tile motifs, 100x100
LEAF = "M2 2Q50 4 50 50Q4 50 2 2z"
def rot(p, attrs): return "".join(f'<path d="{p}" transform="rotate({a} 50 50)" {attrs}/>' for a in (0, 90, 180, 270))
TILES = {
    "a": f'<rect width="100" height="100" fill="#FBFCFF"/>{rot(LEAF, "fill=\'#1D3FBB\'")}{rot("M50 50L42 41L50 20L58 41z", "fill=\'#FFC02E\'")}<rect x="43" y="43" width="14" height="14" fill="#FFC02E"/>{rot("M34 0A16 16 0 0 0 66 0z", "fill=\'#CBD7F8\'")}',
    "b": f'<rect width="100" height="100" fill="#1D3FBB"/><rect x="26" y="26" width="48" height="48" fill="#fff"/><rect x="26" y="26" width="48" height="48" fill="#fff" transform="rotate(45 50 50)"/><rect x="38" y="38" width="24" height="24" fill="#FFC02E" transform="rotate(45 50 50)"/>{rot("M0 0H20A20 20 0 0 1 0 20z", "fill=\'#FFC02E\'")}',
    "c": f'<rect width="100" height="100" fill="#FFC02E"/>{rot("M0 0H50A50 50 0 0 1 0 50z", "fill=\'#fff\'")}{rot("M0 0H32A32 32 0 0 1 0 32z", "fill=\'#1D3FBB\'")}<rect x="41" y="41" width="18" height="18" fill="#0F1B4C" transform="rotate(45 50 50)"/>',
    "d": f'<rect width="100" height="100" fill="#EAF0FF"/>{rot("M50 50C34 38 34 16 50 6C66 16 66 38 50 50z", "fill=\'#1D3FBB\'")}{rot("M50 50C44 40 44 28 50 20C56 28 56 40 50 50z", "fill=\'#fff\'")}{rot("M0 0H26L0 26z", "fill=\'#FFC02E\'")}<circle cx="50" cy="50" r="5" fill="#0F1B4C"/>',
}
SPRITE = "".join(f'<symbol id="i-{n}" viewBox="0 0 24 24"><path d="{_path(n)}"/></symbol>' for n in BRANDS)
SPRITE += "".join(f'<symbol id="t-{k}" viewBox="0 0 100 100">{v}</symbol>' for k, v in TILES.items())


def ui(n, cls="ic"): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{UI[n]}</svg>'
def bi(n, cls="ic"): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{n}"/></svg>'
def tile(k, cls="tl"): return f'<svg class="{cls}" viewBox="0 0 100 100" aria-hidden="true"><use href="#t-{k}"/></svg>'
def strip():
    uri = "".join(f'<svg x="{i*100}" width="100" height="100" viewBox="0 0 100 100">{TILES[k]}</svg>' for i, k in enumerate("abdc"))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 100" width="400" height="100">{uri}</svg>'
    return "data:image/svg+xml," + urllib.parse.quote(svg, safe=" =:/'\"").replace('"', "'")
STRIP_URI = strip()


def pay_icons(cls="pay"):
    o = ""
    for p in CFG["payments"]:
        k = p.lower().replace(" ", "")
        o += (f'<span class="pay-i" title="{esc(p)}">{bi(k, "pi")}<span class="sr">{esc(p)}</span></span>' if k in BRANDS
              else f'<span class="pay-t">{esc(p)}</span>')
    return f'<div class="{cls}" role="group" aria-label="Métodos de pago">{o}</div>'


LOGO = (ROOT / "static/favicon.svg").read_text().strip().replace('<svg xmlns="http://www.w3.org/2000/svg"', '<svg class="logo-m" aria-hidden="true"')
def logo(): return f'<a class="logo" href="/" aria-label="{esc(BRAND)}, inicio">{LOGO}<span>{CFG["brand_a"]} <b>{CFG["brand_b"]}</b></span></a>'


def img(slot, cls="", eager=False, sizes="(max-width: 900px) 100vw, 560px"):
    m = CFG["images"][slot]
    ss = ", ".join(f"{p} {w}w" for p, w in m["srcset"])
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img class="{cls}" src="{m["src"]}" srcset="{ss}" sizes="{sizes}" width="{m["w"]}" height="{m["h"]}" '
            f'alt="{esc(m["alt"])}" {load} decoding="async">')


# ------------------------------------------------------------------ pricing
def card(pk, i, o):
    pl = CFG["plans"][pk]; m, p = o["months"], o["price"]
    feats = "".join(f'<li>{ui("check")}<span>{esc(fill(f).replace("{quality}", pl["quality"]))}</span></li>' for f in CFG["features"])
    badge = f'<span class="badge">{esc(o["badge"])}</span>' if o.get("badge") else ""
    per = "un solo pago, sin permanencia" if m == 1 else f"sale a {euro(p/m)} al mes"
    msg = f'Hola, quiero contratar el plan {pl["name"]} de {dur(m)} ({euro(p)}) en {BRAND}.'
    return f'''<article class="card{" top" if badge else ""}" data-i="{i}" data-m="{m}">{badge}
<h3>{esc(pl["name"])} <span>{dur(m)}</span></h3>
<p class="price">{euro(p)}</p><p class="per">{per}</p>
<ul class="feats">{feats}</ul>
<a class="order" href="{esc(wa_url(msg))}" target="_blank" rel="noopener">Pedir {dur(m)} {ui("arrow")}</a>
{pay_icons()}</article>'''


def group(pk, hidden=False, title=False):
    pl = CFG["plans"][pk]; of = pl["offers"]
    sel = len(of) - 1
    pills = "".join(f'<button type="button" class="pill{" on" if i == sel else ""}" data-i="{i}" aria-pressed="{str(i == sel).lower()}"><b>{dur(o["months"])}</b><span>{euro(o["price"]/o["months"])}/mes</span></button>' for i, o in enumerate(of))
    head = f'<h3 class="gt" id="plan-{pk}">{esc(pl["name"])} <span>Calidad {esc(pl["quality"])}</span></h3>' if title else ""
    return f'''<div class="group" data-plan="{pk}" data-sel="{sel}"{" hidden" if hidden else ""}>{head}
<div class="pills" role="group" aria-label="Duración del plan {esc(pl["name"])}">{pills}</div>
<div class="cards n{len(of)}">{"".join(card(pk, i, o) for i, o in enumerate(of))}</div></div>'''


def pay_line():
    return f'<p class="payline">Pago con {", ".join(CFG["payments"][:-1])} o {CFG["payments"][-1]}. {CFG["refund"]["short"]}. <a href="/reembolso/">Ver condiciones</a></p>'


def pricing_home():
    return f'''<div class="toggle" role="group" aria-label="Elegir calidad"><span class="knob" aria-hidden="true"></span>
<button type="button" class="tg on" data-plan="premium" aria-pressed="true">Premium <small>HD y Full HD</small></button>
<button type="button" class="tg" data-plan="diamond" aria-pressed="false">Diamond <small>4K</small></button></div>
<div class="flip">{group("premium")}{group("diamond", hidden=True)}</div>{pay_line()}
<p class="center"><a class="lnk inv" href="/comprar-iptv/">Ver planes y precios en detalle {ui("arrow")}</a></p>'''


def pricing_full(): return group("premium", title=True) + group("diamond", title=True) + pay_line()


def quiz():
    data = {pk: {"n": pl["name"], "o": [[o["months"], euro(o["price"]), euro(o["price"]/o["months"])] for o in pl["offers"]]} for pk, pl in CFG["plans"].items()}
    return f'''<div class="quiz" id="quiz" data-plans="{esc(json.dumps(data, ensure_ascii=False))}">
<div class="qz-screen"><p class="qz-n" aria-hidden="true"><i class="on"></i><i></i><i></i></p>
<div class="qz-step" data-s="1"><h3>¿Cómo es tu tele?</h3><div class="qz-a"><button type="button" data-k="premium">HD o Full HD</button><button type="button" data-k="diamond">4K</button><button type="button" data-k="premium">No lo sé</button></div></div>
<div class="qz-step" data-s="2" hidden><h3>¿Por cuánto tiempo la quieres?</h3><div class="qz-a"><button type="button" data-k="1">Lo mínimo</button><button type="button" data-k="6">Medio año</button><button type="button" data-k="12">Todo el año</button></div></div>
<div class="qz-step qz-res" data-s="3" hidden aria-live="polite"><p class="qz-k">Te encaja</p><h3 class="qz-t"></h3><p class="qz-p"></p><div class="qz-b"><a class="btn sun" href="#precios">Ver este plan {ui("arrow")}</a><button type="button" class="qz-r">Repetir</button></div></div>
</div><span class="qz-stand" aria-hidden="true"></span></div>'''


def best():
    lo = min(o["price"]/o["months"] for p in CFG["plans"].values() for o in p["offers"])
    return f'''<section class="best"><div class="wrap best-in">{tile("c", "best-t")}<div><h2>Planes desde {euro(lo)} al mes</h2>
<p>Premium en HD y Full HD o Diamond en 4K. Un pago por periodo, sin renovación automática y con {CFG["refund"]["short"].lower().replace("50 %", "50&nbsp;%")}.</p></div>
<a class="btn blue" href="/comprar-iptv/">Ver planes y precios {ui("arrow")}</a></div></section>'''


def trial():
    return f'''<section class="trial" id="prueba"><div class="wrap trial-in"><div><h2>Pruébalo 24 horas en tu tele, gratis</h2>
<p>Escríbenos, dinos qué aparato tienes y te enviamos un acceso de prueba. Sin tarjeta.</p></div>
<a class="btn wa js-wa" href="{esc(wa_url(WA_MSG["info"]))}" target="_blank" rel="noopener">{bi("whatsapp")} Pedir la prueba de 24 h</a></div></section>'''


def band(meta):
    t, x, l, u = meta["band"]
    return f'''<section class="trial soft"><div class="wrap trial-in"><div><h2>{t}</h2><p>{x}</p></div><a class="btn blue" href="{u}">{l} {ui("arrow")}</a></div></section>'''


def reviews():
    o = ""
    for r in CFG["reviews"][:3]:
        o += f'<figure class="review"><blockquote>{"".join(f"<p>{esc(t)}</p>" for t in r["text"])}</blockquote><figcaption><span class="av" aria-hidden="true">{esc(r["name"][0])}</span><span><b>{esc(r["name"])}</b><small>{ui("check")}Opinión de cliente verificada</small></span></figcaption></figure>'
    return f'<div class="reviews">{o}</div>'


def faq(meta, h2="Preguntas frecuentes"):
    q = meta.get("faq")
    if not q: return ""
    it = "".join(f'<details><summary><h3>{esc(a)}</h3><span aria-hidden="true"></span></summary><div>{b}</div></details>' for a, b in q)
    return f'<section class="sec faq" id="faq"><div class="wrap narrow"><h2>{h2}</h2>{it}</div></section>'


def gcard(u):
    m = next(p["meta"] for p in PAGES if p["meta"]["url"] == u)
    return f'<a class="gcard" href="{u}"><span class="gi">{img(m["image"], sizes="(max-width: 700px) 100vw, 380px")}</span><span class="gb"><b>{esc(m["card"][0])}</b><span>{esc(m["card"][1])}</span></span></a>'


def render(body, meta):
    simple = {"pricing_home": pricing_home, "pricing_full": pricing_full, "quiz": quiz, "best": best, "trial": trial,
              "reviews": reviews, "pay_icons": pay_icons, "pay_line": pay_line, "faq": lambda: faq(meta)}
    for k, f in simple.items():
        t = "{{" + k + "}}"
        if t in body: body = body.replace(t, f())
    body = re.sub(r"\{\{cards:([^}]+)\}\}", lambda m: '<div class="gcards">' + "".join(gcard(u.strip()) for u in m.group(1).split(",")) + "</div>", body)
    body = re.sub(r"\{\{img:([a-z0-9]+)(?:\|([^|}]*))?(?:\|([^}]*))?\}\}", lambda m: img(m.group(1), m.group(2) or "", m.group(3) == "eager"), body)
    body = re.sub(r"\{\{ui:([a-z]+)\}\}", lambda m: ui(m.group(1)), body)
    body = re.sub(r"\{\{bi:([a-z]+)\}\}", lambda m: bi(m.group(1)), body)
    body = re.sub(r"\{\{tile:([a-d])\}\}", lambda m: tile(m.group(1)), body)
    body = re.sub(r"\{\{wa:([a-z]+)\}\}", lambda m: esc(wa_url(WA_MSG[m.group(1)])), body)
    body = re.sub(r"<note>(.*?)</note>", lambda m: f'<div class="note">{ui("warn")}<div>{m.group(1)}</div></div>', body, flags=re.S)
    n = [0]
    def tw(m):
        n[0] += 1
        cols = len(re.findall(r"<t[hd]", re.search(r"<tr>.*?</tr>", m.group(0), re.S).group(0)))
        return f'<div class="tw" tabindex="0" role="region" aria-label="Tabla {n[0]}">' + m.group(0).replace("<table>", f'<table class="c{cols}">', 1).replace("<tr><th></th>", '<tr><th><span class="sr">Aspecto</span></th>') + "</div>"
    body = re.sub(r"<table>.*?</table>", tw, body, flags=re.S).replace("<pre>", '<pre tabindex="0">')
    return fill(body)


# ------------------------------------------------------------------ JSON-LD
ORG = BASE + "/#org"
def strip_tags(s): return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()
def jsonld(m):
    L = CFG["legal"]; url = BASE + m["url"]
    g = [{"@type": "Organization", "@id": ORG, "name": BRAND, "url": BASE + "/", "logo": BASE + "/apple-touch-icon.png",
          "address": {"@type": "PostalAddress", "streetAddress": L["street"], "postalCode": L["postal"], "addressLocality": L["city"], "addressCountry": L["country_code"]},
          "contactPoint": {"@type": "ContactPoint", "contactType": "customer support", "telephone": "+" + WA, "availableLanguage": ["Spanish"], "areaServed": "ES"}},
         {"@type": "WebSite", "@id": BASE + "/#web", "url": BASE + "/", "name": BRAND, "inLanguage": "es-ES", "publisher": {"@id": ORG}},
         {"@type": "WebPage", "@id": url + "#page", "url": url, "name": m["title"], "description": m["description"], "inLanguage": "es-ES",
          "isPartOf": {"@id": BASE + "/#web"}, "datePublished": CFG["published"], "dateModified": m.get("updated", CFG["published"])}]
    if m["url"] != "/":
        c = [("Inicio", "/")] + ([tuple(m["parent"])] if m.get("parent") else []) + [(m["crumb"], m["url"])]
        g.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": BASE + u} for i, (n, u) in enumerate(c, 1)]})
    if m.get("offers"):
        of = [{"@type": "Offer", "name": f'{p["name"]} {dur(o["months"])}', "price": f'{o["price"]:.2f}', "priceCurrency": "EUR", "availability": "https://schema.org/InStock", "url": BASE + "/comprar-iptv/"} for p in CFG["plans"].values() for o in p["offers"]]
        pr = [float(o["price"]) for o in of]
        g.append({"@type": "Product", "name": f"Suscripción {BRAND}: Premium y Diamond 4K", "description": "Suscripción de televisión por internet para 1 pantalla, en HD y Full HD o en 4K.",
                  "image": BASE + "/og.jpg", "brand": {"@type": "Brand", "name": BRAND},
                  "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": f"{min(pr):.2f}", "highPrice": f"{max(pr):.2f}", "offerCount": len(of), "offers": of}})
    if m.get("faq"):
        g.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in m["faq"]]})
    if m["type"] == "guide":
        g.append({"@type": "Article", "headline": m["h1"], "description": m["description"], "image": BASE + CFG["images"][m["image"]]["srcset"][0][0],
                  "datePublished": CFG["published"], "dateModified": m.get("updated", CFG["published"]), "inLanguage": "es-ES", "author": {"@id": ORG}, "publisher": {"@id": ORG}, "mainEntityOfPage": url})
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":"))


# ------------------------------------------------------------------ layout
def header(m):
    def cur(u): return ' aria-current="page"' if u == m["url"] else ""
    links = "".join(f'<a href="{u}"{cur(u)}>{esc(t)}</a>' for t, u in CFG["nav"])
    return f'''<a class="skip" href="#main">Saltar al contenido</a><header class="hdr"><div class="wrap hdr-in">{logo()}
<nav class="nav" id="nav" aria-label="Menú principal">{links}</nav>
<a class="btn sun sm hdr-c js-wa" href="{esc(wa_url(WA_MSG["info"]))}" target="_blank" rel="noopener">Prueba 24 h</a>
<button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Abrir el menú">{ui("menu", "ic o")}{ui("close", "ic c")}</button></div></header>'''


def footer():
    cols = "".join(f'<div><h2>{esc(t)}</h2><ul>{"".join(f"""<li><a href="{u}">{esc(n)}</a></li>""" for n, u in ls)}</ul></div>' for t, ls in CFG["footer"].items())
    L = CFG["legal"]
    return f'''<div class="strip" aria-hidden="true"></div><footer class="ftr" id="footer"><div class="wrap"><div class="f-top"><div class="f-b">{logo()}
<p>Televisión por internet para España. Atención por WhatsApp las 24 horas, todos los días.</p>
<a class="btn wa sm js-wa" href="{esc(wa_url(WA_MSG["info"]))}" target="_blank" rel="noopener">{bi("whatsapp")} Escribir por WhatsApp</a></div>{cols}</div>
{pay_icons("pay f-pay")}<p class="f-l">© 2026 {esc(BRAND)}. {esc(L["street"])}, {L["postal"]} {L["city"]}, {L["country"]}. Servicio para uso personal en 1 pantalla.</p></div></footer>'''


def popup():
    op = [("info", "Información y prueba gratis de 24 h", "clock"), ("order", "Contratar o renovar un plan", "check"), ("help", "Ayuda para acceder al servicio", "user"), ("bug", "Avisar de un problema técnico", "warn")]
    b = "".join(f'<a class="wo" href="{esc(wa_url(WA_MSG[k]))}" target="_blank" rel="noopener">{ui(i)}<span>{t}</span>{ui("arrow", "ic go")}</a>' for k, t, i in op)
    i = esc(wa_url(WA_MSG["info"]))
    return f'''<div class="pop" id="pop" role="dialog" aria-modal="true" aria-labelledby="pop-t" hidden><div class="pop-b"><button class="pop-x" type="button" aria-label="Cerrar">{ui("close")}</button>
<p class="pop-h" id="pop-t">¿Qué necesitas?</p><p class="pop-s">Te contestamos por WhatsApp a cualquier hora.</p>{b}</div></div>
<aside aria-label="Contacto rápido"><a class="fab js-wa" href="{i}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">{bi("whatsapp")}</a></aside>
<div class="bar" id="bar" aria-hidden="true"><a class="btn sun" href="/comprar-iptv/" tabindex="-1">Ver planes</a><a class="btn wa js-wa" href="{i}" target="_blank" rel="noopener" tabindex="-1">{bi("whatsapp")} Prueba 24 h</a></div>'''


FONTS = "".join(f'@font-face{{font-family:{f};src:url(/assets/fonts/{s}-latin-{w}-normal.woff2) format("woff2");font-weight:{w};font-display:swap}}'
                for f, s, ws in (("Gabarito", "gabarito", (600, 700, 800)), ("Instrument", "instrument-sans", (400, 600, 700))) for w in ws)


def page_hero(m):
    c = '<a href="/">Inicio</a>' + (f'<i>/</i><a href="{m["parent"][1]}">{esc(m["parent"][0])}</a>' if m.get("parent") else "") + f'<i>/</i><span aria-current="page">{esc(m["crumb"])}</span>'
    crumbs = f'<nav class="crumbs" aria-label="Ruta de navegación">{c}</nav>'
    if m["type"] == "legal":
        return f'<section class="ph plain" id="hero"><div class="wrap narrow">{crumbs}<h1>{m["h1"]}</h1><p class="lead">{m["lead"]}</p></div></section>'
    l, u = m["cta"]
    if u == "wa": a = f'<a class="btn sun" href="{esc(wa_url(WA_MSG["info"]))}" target="_blank" rel="noopener">{l} {ui("arrow")}</a>'
    else: a = f'<a class="btn sun" href="{u}">{l} {ui("arrow")}</a>'
    s = m.get("cta2")
    b = f'<a class="btn line" href="{s[1]}">{s[0]}</a>' if s else ""
    d = f'<p class="upd">Actualizado el <time datetime="{m.get("updated", CFG["published"])}">{es_date(m.get("updated", CFG["published"]))}</time></p>' if m["type"] == "guide" else ""
    t = m.get("tiles", "ab")
    return f'''<section class="ph" id="hero"><div class="wrap ph-in"><div>{crumbs}<h1>{m["h1"]}</h1><p class="lead">{m["lead"]}</p><div class="ctas">{a}{b}</div>{d}</div>
<div class="ph-m">{img(m["image"], eager=True)}{tile(t[0], "tl t1")}{tile(t[1], "tl t2")}</div></div></section>'''


def prose(m, body):
    heads = re.findall(r"<h2>(.*?)</h2>", body)
    for h in heads: body = body.replace(f"<h2>{h}</h2>", f'<h2 id="{slug(h)}">{h}</h2>', 1)
    toc = "".join(f'<li><a href="#{slug(h)}">{h}</a></li>' for h in heads)
    if m.get("faq"): toc += '<li><a href="#faq">Preguntas frecuentes</a></li>'
    brief = f'<aside class="brief"><p>En resumen</p>{m["brief"]}</aside>' if m.get("brief") else ""
    if m["type"] == "legal": return f'<div class="wrap narrow prose">{body}</div>'
    return f'<div class="wrap doc"><nav class="toc" aria-label="En esta página"><p>En esta página</p><ol>{toc}</ol></nav><div class="prose">{brief}{body}</div></div>'


def layout(m, body):
    url = BASE + ("/" if m["url"] == "/404" else m["url"]); t = m["type"]
    if t in ("guide", "legal"):
        inner = page_hero(m) + prose(m, body) + faq(m)
        if m.get("band"): inner += band(m)
        elif t == "guide": inner += best() + trial()
    elif t == "page": inner = page_hero(m) + body
    else: inner = body
    robots = "noindex" if m.get("noindex") else "index, follow, max-image-preview:large"
    canon = "" if m["url"] == "/404" else f'<link rel="canonical" href="{url}">'
    return f'''<!doctype html>
<html lang="es-ES"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(m["title"])}</title><meta name="description" content="{esc(m["description"])}"><meta name="robots" content="{robots}">{canon}
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#1D3FBB">
<meta property="og:type" content="{"article" if t == "guide" else "website"}"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="{esc(BRAND)}"><meta property="og:title" content="{esc(m["title"])}"><meta property="og:description" content="{esc(m["description"])}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/gabarito-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/assets/fonts/instrument-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<style>{FONTS}{CSS.replace("STRIP_URI", STRIP_URI)}</style><script type="application/ld+json">{jsonld(m)}</script></head>
<body class="t-{t}"><svg width="0" height="0" style="position:absolute" aria-hidden="true">{SPRITE}</svg>
{header(m)}
<main id="main">{inner}</main>
{footer()}
{popup()}
<script>{JS}</script></body></html>
'''


def load():
    out = []
    for f in sorted((ROOT / "content/pages").glob("*.html")):
        r = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)", f.read_text(encoding="utf-8"), re.S)
        if not r: raise SystemExit(f"Missing meta in {f.name}")
        try: m = json.loads(r.group(1))
        except json.JSONDecodeError as e: raise SystemExit(f"{f.name}: {e}")
        out.append({"meta": m, "body": r.group(2)})
    u = [p["meta"]["url"] for p in out]
    if len(u) != len(set(u)): raise SystemExit("Duplicate URL")
    return out


PAGES = load()


def main():
    if MARK.exists():
        for l in MARK.read_text().split():
            p = ROOT / l
            if p.is_file(): p.unlink()
            d = p.parent
            while d != ROOT and d.exists() and not any(d.iterdir()): d.rmdir(); d = d.parent
    w = []
    for p in PAGES:
        m = p["meta"]
        out = ROOT / ("404.html" if m["url"] == "/404" else m["url"].strip("/") + "/index.html" if m["url"] != "/" else "index.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        if m.get("faq"): m["faq"] = [[q, fill(a)] for q, a in m["faq"]]
        for k in ("lead", "brief"):
            if m.get(k): m[k] = fill(m[k])
        out.write_text(layout(m, render(p["body"], m)), encoding="utf-8"); w.append(out)
    urls = [p["meta"] for p in PAGES if not p["meta"].get("noindex")]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f'<url><loc>{BASE}{m["url"]}</loc><lastmod>{m.get("updated", CFG["published"])}</lastmod></url>\n' for m in urls) + "</urlset>\n"
    for n, t in (("sitemap.xml", sm), ("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")):
        (ROOT / n).write_text(t, encoding="utf-8"); w.append(ROOT / n)
    for f in (ROOT / "static").iterdir(): shutil.copy(f, ROOT / f.name); w.append(ROOT / f.name)
    MARK.write_text("\n".join(str(x.relative_to(ROOT)) for x in w) + "\n")
    print(f"{len(PAGES)} pages, {len(urls)} in sitemap")


if __name__ == "__main__":
    main()
