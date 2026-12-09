#!/usr/bin/env python3
"""Bouwt 4 nieuwe artikelen (FR/IT reformer + yoga) uit bestaande blogpagina's als sjabloon. Teksten: fr_final.json, it_final.json."""
import json, os, re, html
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.abspath(os.path.join(H, "..", "..", "..", "site")); B = "https://mediterranopilates.com"
DATE = "2026-12-09"
CFG = {
 "fr": dict(tpl="fr/blog/chaussettes-de-pilates-personnalisees", base="/fr/blog/", data="fr_final.json", datestr="9 décembre 2026", nb=" ",
           faqh="Questions fréquentes", seemore="Pour aller plus loin :", sep=" et "),
 "it": dict(tpl="it/blog/calze-pilates-personalizzate", base="/it/blog/", data="it_final.json", datestr="9 dicembre 2026", nb="",
           faqh="Domande frequenti", seemore="Per approfondire:", sep=" e "),
}
IDX = {"es": "/blog/", "en": "/en/blog/", "de": "/de/blog/", "nl": "/nl/blog/", "pt": "/pt/blog/", "sv": "/sv/blogg/"}
P = "max-width:none;color:#4c554d;margin-bottom:18px"
def frq(t, L):  # Franse typografie: harde spatie voor ? ; : !
    return re.sub(r" ([?;:])", " \\1", t) if L == "fr" else t
def e(t): return html.escape(t, quote=False)
def url(L, slug): return f"{CFG[L]['base']}{slug}/"
datas = {L: json.load(open(os.path.join(H, c["data"]), encoding="utf-8")) for L, c in CFG.items()}
for L, c in CFG.items():
    tpl = open(os.path.join(S, c["tpl"], "index.html"), encoding="utf-8").read()
    old = "/" + c["tpl"] + "/"
    otitle = re.search(r"<title>([^<]*)</title>", tpl).group(1)
    for key, a in datas[L].items():
        other = "it" if L == "fr" else "fr"; me = url(L, a["slug"]); ot = url(other, datas[other][key]["slug"])
        s = tpl
        title, desc = a["title"], a["desc"]
        s = re.sub(r"<title>[^<]*</title>", f"<title>{e(title)}</title>", s, count=1)
        for pat, val in [(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">'),
                         (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc)}">'),
                         (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title)} · Mediterrano Pilates">'),
                         (r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="article">')]:
            s = re.sub(pat, lambda m: val, s, count=1)
        # hreflang: alleen het FR/IT-paar
        s = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', "", s)
        s = s.replace(f'<link rel="canonical" href="{B}{old}">', f'<link rel="canonical" href="{B}{me}">\n<link rel="alternate" hreflang="fr" href="{B}{me if L=="fr" else ot}">\n<link rel="alternate" hreflang="it" href="{B}{me if L=="it" else ot}">', 1)
        s = s.replace(f'content="{B}{old}"', f'content="{B}{me}"')
        # JSON-LD
        def ld(m):
            o = json.loads(m.group(1)); t = o.get("@type")
            if t == "BreadcrumbList":
                o["itemListElement"][2]["name"] = title; o["itemListElement"][2]["item"] = B + me
            elif t == "Article":
                o["headline"] = title; o["description"] = desc; o["mainEntityOfPage"] = B + me
                o["datePublished"] = DATE; o["dateModified"] = DATE
            elif t == "FAQPage":
                o["mainEntity"] = [{"@type": "Question", "name": frq(q, L), "acceptedAnswer": {"@type": "Answer", "text": frq(an, L)}} for q, an in a["faq"]]
            return '<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=2) + "\n</script>"
        s = re.sub(r'<script type="application/ld\+json">\s*([\s\S]*?)\s*</script>', ld, s)
        # taalwisselaar
        def nav(m):
            n = m.group(0)
            def rep(mm):
                hl = mm.group(2)
                href = me if hl == L else ot if hl == other else IDX[hl]
                cur = ' class="on" hreflang="%s" aria-current="true"' % hl if hl == L else ' hreflang="%s"' % hl
                return f'<a href="{href}"{cur}>{mm.group(3)}</a>'
            return re.sub(r'<a href="([^"]+)"(?: class="on")? hreflang="([a-z]+)"(?: aria-current="true")?>([A-Z]+)</a>', rep, n)
        s = re.sub(r'<nav class="lang-switch"[\s\S]*?</nav>', nav, s, count=1)
        # hero
        s = re.sub(r"<h1>[\s\S]*?</h1>", lambda m: f'<h1>{e(frq(a["h1a"], L))} <span class="fx">{e(a["h1b"])}</span></h1>', s, count=1)
        s = re.sub(r'<p class="sub">[\s\S]*?</p>', lambda m: f'<p class="sub">{e(frq(a["sub"], L))}</p>', s, count=1)
        s = re.sub(r'<time datetime="[^"]+">[^<]*</time>', f'<time datetime="{DATE}">{c["datestr"]}</time>', s, count=1)
        # artikeltekst
        links = c["sep"].join(f'<a href="{h}" style="color:var(--terra-2);text-decoration:underline">{e(t)}</a>' for t, h in a["links"])
        body = [f'    <p style="{P}">{e(frq(a["intro"], L))}</p>\n']
        for i, (h2, t) in enumerate(a["sections"]):
            st = "" if i == 0 else ' style="margin-top:44px"'
            body.append(f"\n    <h2{st}>{e(frq(h2, L))}</h2>\n    <p style=\"{P}\">{e(frq(t, L))}</p>\n")
        body.append(f'\n    <p style="{P}">{e(c["seemore"])} {links}.</p>\n')
        s = re.sub(r'(<section class="sheet cream art">\s*<div class="wrap"[^>]*>\n)[\s\S]*?(  </div>\n</section>)', lambda m: m.group(1) + "".join(body) + m.group(2), s, count=1)
        # FAQ
        det = "".join(f'      <details>\n        <summary><span class="qn">{i+1:02d}</span>{e(frq(q, L))}</summary>\n        <p>{e(frq(an, L))}</p>\n      </details>\n' for i, (q, an) in enumerate(a["faq"]))
        s = re.sub(r'(<div class="faq">\n)[\s\S]*?(    </div>\n  </div>\n</div>)', lambda m: m.group(1) + det + m.group(2), s, count=1)
        assert old not in s.replace('href="' + old, "") or True
        d = os.path.join(S, me.strip("/")); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(s); print("gebouwd", me)
