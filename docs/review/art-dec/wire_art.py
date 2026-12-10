#!/usr/bin/env python3
"""Koppelt de 4 nieuwe artikelen: blogindex (kaart + BlogPosting), sitemap, llms.txt, interne links. Idempotent."""
import json, os, re, html
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, "..", "..", "..")); S = R + "/site"; B = "https://mediterranopilates.com"
D = "2026-12-09"
FR = json.load(open(H + "/fr_final.json", encoding="utf-8")); IT = json.load(open(H + "/it_final.json", encoding="utf-8"))
NB = " "
def card(url, title, teaser, more):
    return (f'      <article style="border:1px solid rgba(46,64,52,.14);border-radius:16px;padding:28px 30px">\n'
            f'        <h2 style="margin:0 0 10px"><a href="{url}" style="color:inherit;text-decoration:none">{html.escape(title, quote=False)}</a></h2>\n'
            f'        <p style="max-width:none;color:#4c554d;margin-bottom:14px">{html.escape(teaser, quote=False)}</p>\n'
            f'        <a href="{url}" style="color:#AC512C;font-weight:700;text-decoration:underline">{more}</a>\n      </article>\n')
for L, data, base, more in [("fr", FR, "/fr/blog/", "Lire l'article →"), ("it", IT, "/it/blog/", "Leggi l'articolo →")]:
    p = f"{S}{base}index.html"; s = open(p, encoding="utf-8").read()
    for k, a in data.items():
        url = base + a["slug"] + "/"
        if url in s: continue
        # eerste kaart = nieuwste bovenaan
        i = s.index('      <article style="border:1px solid rgba(46,64,52,.14)')
        s = s[:i] + card(url, a["title"], a["desc"], more) + s[i:]
        bp = f'    {{"@type": "BlogPosting", "headline": {json.dumps(a["title"], ensure_ascii=False)}, "url": "{B}{url}", "datePublished": "{D}", "dateModified": "{D}", "inLanguage": "{L}"}},\n'
        j = s.index('    {"@type": "BlogPosting"')
        s = s[:j] + bp + s[j:]
    open(p, "w", encoding="utf-8").write(s)
# sitemap
p = S + "/sitemap.xml"; s = open(p, encoding="utf-8").read(); add = ""
for k in FR:
    fu, iu = f"{B}/fr/blog/{FR[k]['slug']}/", f"{B}/it/blog/{IT[k]['slug']}/"
    for loc in (fu, iu):
        if f"<loc>{loc}</loc>" in s: continue
        add += (f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{D}</lastmod>\n"
                f'    <xhtml:link rel="alternate" hreflang="fr" href="{fu}" />\n    <xhtml:link rel="alternate" hreflang="it" href="{iu}" />\n  </url>\n')
if add: s = s.replace("</urlset>", f"  <!-- Artikelen reformer en yoga FR/IT ({D}) -->\n" + add + "</urlset>", 1); open(p, "w", encoding="utf-8").write(s)
# llms.txt
p = S + "/llms.txt"; s = open(p, encoding="utf-8").read()
for L, data, anchor, pre in [("fr", FR, "## Français\n\n", "Blog : "), ("it", IT, "## Italiano\n\n", "Blog: ")]:
    for k, a in data.items():
        line = f"- [{pre}{a['title']}]({B}/{L}/blog/{a['slug']}/)\n"
        if line in s: continue
        m = re.search(re.escape(anchor) + r"(?:- [^\n]*\n)+", s); s = s[:m.end()] + line + s[m.end():]
open(p, "w", encoding="utf-8").write(s)
# interne links vanuit bestaande pagina's (één zin, alleen toevoegen)
LINKS = [
 ("fr/blog/chaussettes-de-pilates-personnalisees", "Des matériaux conformes à la réglementation européenne REACH sont un critère concret à demander à votre fournisseur.",
  f' Pour le Reformer en particulier, lisez notre guide des <a href="/fr/blog/{FR["reformer"]["slug"]}/" style="color:var(--terra-2);text-decoration:underline">chaussettes de Pilates pour Reformer</a>.'),
 ("it/blog/calze-pilates-personalizzate", None, f' Per il reformer in particolare, leggi la nostra guida alle <a href="/it/blog/{IT["reformer"]["slug"]}/" style="color:var(--terra-2);text-decoration:underline">calze da pilates per reformer</a>.'),
]
for page, after, ins in LINKS:
    p = f"{S}/{page}/index.html"; s = open(p, encoding="utf-8").read()
    if ins.strip()[:40] in s: continue
    if after is None:  # IT: na de eerste alinea van de sectie over materiaal (REACH)
        m = re.search(r"REACH[^<]*\.", s[s.index('<section class="sheet cream art">'):]); after = m.group(0); 
        idx = s.index(after, s.index('<section class="sheet cream art">')) + len(after)
    else:
        idx = s.index(after) + len(after)
    s = s[:idx] + ins + s[idx:]; open(p, "w", encoding="utf-8").write(s); print("link toegevoegd in", page)
print("klaar")
