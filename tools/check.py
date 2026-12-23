#!/usr/bin/env python3
"""Checks the built site: mapping, keywords, links, images, fixed service. Exit 1 on error."""
import csv, html, json, re, sys, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parent.parent
CFG = json.loads((R/"site-config.json").read_text()); MAP = json.loads((R/"tools/mapping.json").read_text())
err, warn = [], []
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
    return " " + re.sub(r"[^a-z0-9]+", " ", s).strip() + " "
def page(u): return (R/("404.html" if u == "/404" else u.strip("/")+"/index.html" if u != "/" else "index.html")).read_text()
def text(h, main=True):
    if main: h = re.search(r"<main.*?</main>", h, re.S).group(0)
    h = re.sub(r"<(script|style|svg|title)\b.*?</\1>", " ", h, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))
urls = re.findall(r"<loc>https://[^/]+(/[^<]*)</loc>", (R/"sitemap.xml").read_text())
rows = list(csv.DictReader((R/"keywords.csv").open()))
titles, descs = {}, {}
tot = hit = 0; missing = []
for u in urls:
    h = page(u); t = text(h); n = norm(t)
    if h.count("<h1") != 1: err.append(f"{u}: {h.count('<h1')} h1")
    lv = [int(x) for x in re.findall(r"<h([1-6])", re.search(r"<main.*?</main>", h, re.S).group(0))]
    for a, b in zip(lv, lv[1:]):
        if b > a+1: err.append(f"{u}: heading jump h{a}->h{b}")
    ti = html.unescape(re.search(r"<title>(.*?)</title>", h).group(1)); de = html.unescape(re.search(r'name="description" content="([^"]*)"', h).group(1))
    if len(ti) > 62: warn.append(f"{u}: title {len(ti)}")
    if not 70 <= len(de) <= 160: warn.append(f"{u}: description {len(de)}")
    if ti in titles or de in descs: err.append(f"{u}: duplicate title/description")
    titles[ti] = descs[de] = u
    if f'<link rel="canonical" href="{CFG["base_url"]}{u}">' not in h: err.append(f"{u}: canonical")
    if "{{" in h or re.search(r"\{(channels|vod|uptime)\}", h): err.append(f"{u}: unresolved placeholder")
    json.loads(re.search(r'ld\+json">(.*?)</script>', h, re.S).group(1))
    for a in set(re.findall(r'(?:href|src)="(/[^"#]*)(?:#[^"]*)?"', h)) | {x.split()[0] for s in re.findall(r'srcset="([^"]+)"', h) for x in s.split(", ")}:
        p = R/a.lstrip("/"); 
        if not (p/"index.html").exists() and not p.is_file(): err.append(f"{u}: broken {a}")
    for i in re.findall(r'href="#([^"]+)"', h):
        if f'id="{i}"' not in h: err.append(f"{u}: missing anchor #{i}")
    ims = re.findall(r'src="/assets/img/([a-z0-9]+)-', re.search(r"<main.*?</main>", h, re.S).group(0))
    if len(ims) != len(set(ims)): err.append(f"{u}: image used twice {ims}")
    w = len(t.split())
    if u in MAP:
        m = MAP[u]; body = re.search(r"<main.*?</main>", h, re.S).group(0)
        for l in m["links"]:
            if f'href="{l}"' not in body: err.append(f"{u}: mapping link missing {l}")
        if m["h1"] not in html.unescape(h): err.append(f"{u}: H1 differs")
        h2 = " | ".join(html.unescape(re.sub("<[^>]+>", "", x)) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body))
        for x in m["h2"]:
            if x not in h2: warn.append(f"{u}: H2 adapted: {x}")
        if m["faq"] not in html.unescape(body): err.append(f"{u}: FAQ missing {m['faq']}")
        foc = [r for r in rows if r["url"] == u]; out = []
        for r in foc:
            c = n.count(norm(r["keyword"])); tot += 1; hit += c > 0
            if not c: missing.append((u, r["keyword"], r["role"]))
            if r["role"] == "primary":
                if not 1 <= c <= 5: err.append(f'{u}: focus "{r["keyword"]}" x{c}')
                out.append(f'{r["keyword"]}={c}')
                for k in r["related_keywords"].split("; "):
                    ok = norm(k) in n; tot += 1; hit += ok
                    if not ok: missing.append((u, k, "related"))
        print(f"{u:38} {w:5} words  focus {out[0]}")
    else: print(f"{u:38} {w:5} words")
prices = {f'{o["price"]:.2f}'.replace(".", ",") for p in CFG["plans"].values() for o in p["offers"]}
for u in urls+["/404"]:
    h = page(u)
    if h.count('class="order"') not in (0, 7): err.append(f"{u}: order buttons")
    if re.search(r">\s*\+?212[\s\d-]+<", h): err.append(f"{u}: phone number shown")
    for b in ["8K", "American Express", "iDEAL", "SIRET", "Carte Bancaire", "Lorem", "IPTV España One", "iptv-es"]:
        if b in text(h, False): err.append(f"{u}: banned '{b}'")
print(f"\ncoverage {hit}/{tot} = {hit/tot:.0%}"); print("missing:", *[f"\n  {a}  {b} ({c})" for a, b, c in missing])
print("\nWARN", *["\n  "+x for x in warn]); print("\nERR", *["\n  "+x for x in err]) if err else print("\n0 errors")
sys.exit(bool(err))
