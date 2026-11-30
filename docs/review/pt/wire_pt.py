#!/usr/bin/env python3
"""Koppelt /pt/ aan de rest van de site. Alleen toevoegingen, idempotent.
1. hreflang pt op alle pagina's buiten /pt/ waarvan de IT-tegenhanger een PT-versie heeft;
2. "PT" in elke taalwisselaar buiten /pt/ (naar de PT-tegenhanger, anders /pt/);
3. sitemap: pt-alternates + PT-URL's (zonder fysio-noindex en legal);
4. llms.txt: Portugese sectie + entiteitsalinea's + margeregel Portugal;
5. taalsuggestiebalk op de ES-home: Portugees."""
import re, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, HERE)
from build_pt import URL_MAP, BASE, TODAY
from pages_pt import PAGES
NOINDEX = {"/pt/produtos-personalizados-clinicas-fisioterapia/", "/pt/legal.html"}
LANG7_CSS = ('<style data-mp-lang7>/* 7 talen in de taalknop: compacter op smalle schermen, zodat de WhatsApp-knop in beeld blijft */'
             '@media (max-width:420px){html body .lang-switch{gap:0;padding:2px}html body .lang-switch a{padding:5px 4px;letter-spacing:0}}'
             '@media (max-width:359px){html body .lang-switch a{padding:5px 2px;font-size:.68rem}}</style>')
n_css = 0
for f in sorted(glob.glob(os.path.join(ROOT, "site/**/*.html"), recursive=True)):
    s = open(f, encoding="utf-8").read()
    if 'class="lang-switch"' in s and "data-mp-lang7" not in s:
        s = s.replace("</head>", LANG7_CSS + "\n</head>", 1); open(f, "w", encoding="utf-8").write(s); n_css += 1
print("taalknop-CSS:", n_css)
n_href = n_nav = 0
for f in sorted(glob.glob(os.path.join(ROOT, "site/**/*.html"), recursive=True)):
    if "/site/pt/" in f: continue
    s = open(f, encoding="utf-8").read(); o = s
    m = re.search(r'<link rel="alternate" hreflang="it" href="([^"]+)">', s)
    pt = URL_MAP.get(m.group(1).replace(BASE, "")) if m else None
    if pt and 'hreflang="pt"' not in s:
        s = s.replace(m.group(0), m.group(0) + f'\n<link rel="alternate" hreflang="pt" href="{BASE}{pt}">', 1); n_href += 1
    navs = re.findall(r'<nav class="lang-switch"[^>]*>.*?</nav>', s, re.S)
    if len(navs) == 1 and 'hreflang="pt"' not in navs[0]:
        tgt = pt or "/pt/"
        if f.endswith("legal.html"):
            tgt = "/pt/legal.html"
        nb = re.sub(r'\n(\s*)</nav>$', f'\n      <a href="{tgt}" hreflang="pt">PT</a>\n\\1</nav>', navs[0])
        s = s.replace(navs[0], nb, 1); n_nav += 1
    if s != o: open(f, "w", encoding="utf-8").write(s)
print("hreflang pt:", n_href, "taalwisselaars:", n_nav)

# sitemap
p = os.path.join(ROOT, "site/sitemap.xml"); s = open(p, encoding="utf-8").read()
if 'hreflang="pt"' not in s:
    blocks = re.findall(r"  <url>.*?</url>\n", s, re.S); new = []
    for b in blocks:
        m = re.search(r'<xhtml:link rel="alternate" hreflang="it" href="([^"]+)" />', b)
        if not m: continue
        itp = m.group(1).replace(BASE, ""); pt = URL_MAP.get(itp)
        if not pt or pt in NOINDEX: continue
        nb = b.replace(m.group(0), m.group(0) + f'\n    <xhtml:link rel="alternate" hreflang="pt" href="{BASE}{pt}" />', 1)
        s = s.replace(b, nb, 1)
        if re.search(r"<loc>([^<]+)</loc>", b).group(1) == BASE + itp:
            pb = re.sub(r"<loc>[^<]+</loc>", f"<loc>{BASE}{pt}</loc>", nb, 1)
            pb = re.sub(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{TODAY}</lastmod>", pb, 1)
            new.append(pb)
    s = s.replace("</urlset>", f"  <!-- Secção portuguesa /pt/ ({TODAY}) -->\n" + "".join(new) + "</urlset>", 1)
    open(p, "w", encoding="utf-8").write(s); print("sitemap PT-URL's:", len(new))

# llms.txt
p = os.path.join(ROOT, "site/llms.txt"); s = open(p, encoding="utf-8").read()
if "## Português" not in s:
    ent = ("A Mediterrano Pilates é a parceira dos estúdios de pilates e yoga para os seus produtos personalizados. Personalizamos meias antiderrapantes, "
           "toalhas para reformer, copos térmicos e tote bags com o logótipo do seu estúdio, para que os venda aos seus alunos. Meias antiderrapantes "
           "a partir de 50 pares, mockup gratuito em 24 horas, envio gratuito para toda a Europa (Portugal incluído). Trabalhamos a partir de Espanha "
           "com estúdios de toda a Europa e de fora dela. Marca da Ecomtierra Group SL (Espanha).\n\n")
    anchor = "Los calcetines de Mediterrano Pilates son"
    assert s.count(anchor) == 1
    s = s.replace(anchor, ent + anchor, 1)
    socks = ("As meias da Mediterrano Pilates são meias antiderrapantes técnicas para a aula, com sola antiderrapante em PVC ou silicone, corte a meio da perna, "
             "material verificado segundo o REACH e o logótipo tecido (jacquard) ou bordado na meia, nunca impresso.\n\n")
    a2 = "## Key facts"
    s = s.replace(a2, socks + a2, 1)
    it_line = re.search(r"  - Italy: [^\n]*\n", s).group(0)
    s = s.replace(it_line, it_line + "  - Portugal: €14.95–17.95 incl. 23% IVA, margin €5.20–7.64 (43–52%). Prices in the Portuguese section are shown \"IVA não incluído\" and \"IVA incluído\".\n", 1)
    titles = {}
    for name, (itf, pt) in PAGES.items():
        if pt in NOINDEX: continue
        h = open(os.path.join(ROOT, "site", pt.lstrip("/"), "index.html"), encoding="utf-8").read()
        t = re.search(r"<title>(.*?)</title>", h).group(1).replace(" · Mediterrano Pilates", "")
        titles[pt] = ("Início (português)" if pt == "/pt/" else "Blog (português)" if pt == "/pt/blog/" else ("Blog: " + t if "/blog/" in pt else t))
    sec = "\n## Português\n\n" + "".join(f"- [{t}]({BASE}{u})\n" for u, t in titles.items())
    m = re.search(r"## Italiano\n\n(?:- [^\n]*\n)+", s)
    s = s[:m.end()] + sec + s[m.end():]
    open(p, "w", encoding="utf-8").write(s); print("llms.txt: Português toegevoegd,", len(titles), "pagina's")

# taalsuggestie ES-home
p = os.path.join(ROOT, "site/index.html"); s = open(p, encoding="utf-8").read()
if "primary.indexOf('pt')===0" not in s:
    old = "    } else if(primary.indexOf('it')===0){"
    assert s.count(old) == 1
    s = s.replace(old, "    } else if(primary.indexOf('pt')===0){\n      target='/pt/'; code='pt';\n      msg='Parece que prefere o português. Quer ver esta página em português?';\n      btnLabel='Ver em português';\n" + old, 1)
    open(p, "w", encoding="utf-8").write(s); print("taalbalk ES-home: pt toegevoegd")
