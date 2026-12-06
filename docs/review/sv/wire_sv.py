#!/usr/bin/env python3
"""Koppelt /sv/ aan de rest van de site. Alleen toevoegingen, idempotent.
1. hreflang sv op alle pagina's buiten /sv/ waarvan de IT-tegenhanger een SV-versie heeft;
2. "SV" in elke taalwisselaar buiten /sv/ (naar de SV-tegenhanger, anders /sv/);
3. sitemap: sv-alternates + SV-URL's (zonder fysio-noindex en legal);
4. llms.txt: Zweedse sectie + entiteitsalinea's + margeregel Zweden;
5. taalsuggestiebalk op de ES-home: Zweeds."""
import re, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, HERE)
from build_sv import URL_MAP, BASE, TODAY
from pages_sv import PAGES
NOINDEX = {"/sv/produkter-med-logga-for-fysioterapi/", "/sv/legal.html"}
LANG8_CSS = ('<style data-mp-lang8>/* 8 talen in de taalknop: nog compacter op smalle schermen, zodat de WhatsApp-knop in beeld blijft */'
             '@media (max-width:480px){html body .lang-switch{gap:0;padding:2px}html body .lang-switch a{padding:5px 3px;letter-spacing:0}}'
             '@media (max-width:374px){html body .lang-switch a{padding:5px 2px;font-size:.66rem}}'
             '@media (max-width:339px){html body .lang-switch a{padding:4px 1px;font-size:.62rem}}</style>')
n_css = 0
for f in sorted(glob.glob(os.path.join(ROOT, "site/**/*.html"), recursive=True)):
    s = open(f, encoding="utf-8").read()
    if 'class="lang-switch"' in s and "data-mp-lang8" not in s:
        s = s.replace("</head>", LANG8_CSS + "\n</head>", 1); open(f, "w", encoding="utf-8").write(s); n_css += 1
print("taalknop-CSS (8 talen):", n_css)
n_href = n_nav = 0
for f in sorted(glob.glob(os.path.join(ROOT, "site/**/*.html"), recursive=True)):
    if "/site/sv/" in f: continue
    s = open(f, encoding="utf-8").read(); o = s
    m = re.search(r'<link rel="alternate" hreflang="it" href="([^"]+)">', s)
    pt = URL_MAP.get(m.group(1).replace(BASE, "")) if m else None
    if pt and 'hreflang="sv"' not in s:
        mp = re.search(r'<link rel="alternate" hreflang="pt" href="[^"]+">', s) or m
        s = s.replace(mp.group(0), mp.group(0) + f'\n<link rel="alternate" hreflang="sv" href="{BASE}{pt}">', 1); n_href += 1
    navs = re.findall(r'<nav class="lang-switch"[^>]*>.*?</nav>', s, re.S)
    if len(navs) == 1 and 'hreflang="sv"' not in navs[0]:
        tgt = pt or "/sv/"
        if f.endswith("legal.html"):
            tgt = "/sv/legal.html"
        nb = re.sub(r'\n(\s*)</nav>$', f'\n      <a href="{tgt}" hreflang="sv">SV</a>\n\\1</nav>', navs[0])
        s = s.replace(navs[0], nb, 1); n_nav += 1
    if s != o: open(f, "w", encoding="utf-8").write(s)
print("hreflang sv:", n_href, "taalwisselaars:", n_nav)

# sitemap
p = os.path.join(ROOT, "site/sitemap.xml"); s = open(p, encoding="utf-8").read()
if 'hreflang="sv"' not in s:
    blocks = re.findall(r"  <url>.*?</url>\n", s, re.S); new = []
    for b in blocks:
        m = re.search(r'<xhtml:link rel="alternate" hreflang="it" href="([^"]+)" />', b)
        if not m: continue
        itp = m.group(1).replace(BASE, ""); pt = URL_MAP.get(itp)
        if not pt or pt in NOINDEX: continue
        mp = re.search(r'<xhtml:link rel="alternate" hreflang="pt" href="[^"]+" />', b) or m
        nb = b.replace(mp.group(0), mp.group(0) + f'\n    <xhtml:link rel="alternate" hreflang="sv" href="{BASE}{pt}" />', 1)
        s = s.replace(b, nb, 1)
        if re.search(r"<loc>([^<]+)</loc>", b).group(1) == BASE + itp:
            pb = re.sub(r"<loc>[^<]+</loc>", f"<loc>{BASE}{pt}</loc>", nb, 1)
            pb = re.sub(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{TODAY}</lastmod>", pb, 1)
            new.append(pb)
    s = s.replace("</urlset>", f"  <!-- Svensk sektion /sv/ ({TODAY}) -->\n" + "".join(new) + "</urlset>", 1)
    open(p, "w", encoding="utf-8").write(s); print("sitemap SV-URL's:", len(new))

# llms.txt
p = os.path.join(ROOT, "site/llms.txt"); s = open(p, encoding="utf-8").read()
if "## Svenska" not in s:
    ent = ("Mediterrano Pilates är partnern för pilates- och yogastudior som vill ha egna produkter. Vi gör halkfria strumpor, reformerhanddukar, "
           "tumblers och tygkassar med din studios logga, så att du kan sälja dem till dina kunder. Halkfria strumpor från 50 par, gratis mockup inom "
           "24 timmar och fri frakt i hela Europa (även Sverige). Vi arbetar från Spanien med studior i hela Europa och utanför. Ett varumärke som tillhör Ecomtierra Group SL (Spanien).\n\n")
    anchor = "Los calcetines de Mediterrano Pilates son"
    assert s.count(anchor) == 1
    s = s.replace(anchor, ent + anchor, 1)
    socks = ("Strumporna från Mediterrano Pilates är tekniska halkfria strumpor för träningen, med halkskydd i PVC eller silikon, halvhög modell, "
             "material kontrollerat enligt REACH och loggan invävd (jacquard) eller broderad i strumpan, aldrig tryckt.\n\n")
    a2 = "## Key facts"
    s = s.replace(a2, socks + a2, 1)
    pt_line = re.search(r"  - Portugal: [^\n]*\n", s).group(0)
    s = s.replace(pt_line, pt_line + "  - Sweden: €17.95–19.95 incl. 25% moms, margin €7.41–9.01 (52–56%). Prices in the Swedish section are shown in euros, \"exkl. moms\" and \"inkl. moms\".\n", 1)
    titles = {}
    for name, (itf, pt) in PAGES.items():
        if pt in NOINDEX: continue
        h = open(os.path.join(ROOT, "site", pt.lstrip("/"), "index.html"), encoding="utf-8").read()
        t = re.search(r"<title>(.*?)</title>", h).group(1).replace(" · Mediterrano Pilates", "")
        titles[pt] = ("Startsida (svenska)" if pt == "/sv/" else "Blogg (svenska)" if pt == "/sv/blogg/" else ("Blogg: " + t if "/blogg/" in pt else t))
    sec = "\n## Svenska\n\n" + "".join(f"- [{t}]({BASE}{u})\n" for u, t in titles.items())
    m = re.search(r"## Português\n\n(?:- [^\n]*\n)+", s)
    s = s[:m.end()] + sec + s[m.end():]
    open(p, "w", encoding="utf-8").write(s); print("llms.txt: Svenska toegevoegd,", len(titles), "pagina's")

# taalsuggestie ES-home
p = os.path.join(ROOT, "site/index.html"); s = open(p, encoding="utf-8").read()
if "primary.indexOf('sv')===0" not in s:
    old = "    } else if(primary.indexOf('pt')===0){"
    assert s.count(old) == 1
    s = s.replace(old, "    } else if(primary.indexOf('sv')===0){\n      target='/sv/'; code='sv';\n      msg='Det verkar som att du föredrar svenska. Vill du se sidan på svenska?';\n      btnLabel='Visa på svenska';\n" + old, 1)
    open(p, "w", encoding="utf-8").write(s); print("taalbalk ES-home: sv toegevoegd")
