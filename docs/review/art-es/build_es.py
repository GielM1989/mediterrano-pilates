#!/usr/bin/env python3
"""Bouwt 2 Spaanse artikelen (reformer + yoga) uit es_final.json, met het ES-blogsjabloon, en koppelt ze (hreflang es/fr/it, blogindex, sitemap, llms.txt, interne links). Idempotent."""
import json, os, re, html
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(H,"..","..","..")); S=R+"/site"; B="https://mediterranopilates.com"
DATE="2026-12-29"; DATESTR="29 de diciembre de 2026"
ES=json.load(open(H+"/es_final.json",encoding="utf-8"))
FR=json.load(open(R+"/docs/review/art-dec/fr_final.json",encoding="utf-8")); IT=json.load(open(R+"/docs/review/art-dec/it_final.json",encoding="utf-8"))
TPL="blog/calcetines-antideslizantes-para-pilates"
IDX={"en":"/en/blog/","de":"/de/blog/","nl":"/nl/blog/","pt":"/pt/blog/","sv":"/sv/blogg/"}
P="max-width:none;color:#4c554d;margin-bottom:18px"
e=lambda t: html.escape(t,quote=False)
MOB='<style>@media(max-width:600px){[data-mp-tbl] th,[data-mp-tbl] td{padding:8px 5px!important;font-size:.8rem;hyphens:auto}}</style>'
def table(tb, h2style=' style="margin-top:44px"'):
    th="".join(f'<th style="text-align:left;padding:10px 12px;border-bottom:2px solid var(--line)">{e(c)}</th>' for c in tb["cols"])
    trs="".join("<tr>"+"".join(f'<td style="padding:10px 12px;border-bottom:1px solid var(--line);{"font-weight:700;" if j==0 else ""}">{e(c)}</td>' for j,c in enumerate(r))+"</tr>" for r in tb["rows"])
    return (f'\n    <h2{h2style}>{e(tb["h2"])}</h2>\n    {MOB}\n    <div data-mp-tbl style="overflow-x:auto;margin-bottom:18px"><table style="width:100%;border-collapse:collapse;font-size:.95rem;background:#fff;border-radius:14px;color:#2a3a2f"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>\n')
U={k:{"es":f"/blog/{ES[k]['slug']}/","fr":f"/fr/blog/{FR[k]['slug']}/","it":f"/it/blog/{IT[k]['slug']}/"} for k in ES}
tpl=open(f"{S}/{TPL}/index.html",encoding="utf-8").read(); old="/"+TPL+"/"
def alts(k): return "".join(f'<link rel="alternate" hreflang="{l}" href="{B}{U[k][l]}">\n' for l in ("es","fr","it"))
for k,a in ES.items():
    me=U[k]["es"]; s=tpl; title,desc=a["title"],a["desc"]
    s=re.sub(r"<title>[^<]*</title>",f"<title>{e(title)}</title>",s,count=1)
    for pat,val in [(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{html.escape(desc)}">'),
                    (r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{html.escape(desc)}">'),
                    (r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{html.escape(title)} · Mediterrano Pilates">')]:
        s=re.sub(pat,lambda m:val,s,count=1)
    s=re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n',"",s)
    s=s.replace(f'<link rel="canonical" href="{B}{old}">',f'<link rel="canonical" href="{B}{me}">\n'+alts(k).rstrip("\n"),1)
    s=s.replace(f'content="{B}{old}"',f'content="{B}{me}"')
    def ld(m):
        o=json.loads(m.group(1)); t=o.get("@type")
        if t=="BreadcrumbList": o["itemListElement"][2]["name"]=title; o["itemListElement"][2]["item"]=B+me
        elif t=="Article":
            o["headline"]=title; o["description"]=desc; o["mainEntityOfPage"]=B+me; o["datePublished"]=DATE; o["dateModified"]=DATE
        elif t=="FAQPage": o["mainEntity"]=[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":an}} for q,an in a["faq"]]
        return '<script type="application/ld+json">\n'+json.dumps(o,ensure_ascii=False,indent=2)+"\n</script>"
    s=re.sub(r'<script type="application/ld\+json">\s*([\s\S]*?)\s*</script>',ld,s)
    def nav(m):
        def rep(mm):
            hl=mm.group(2); href=U[k].get(hl) or IDX[hl]
            cur=f' class="on" hreflang="{hl}" aria-current="true"' if hl=="es" else f' hreflang="{hl}"'
            return f'<a href="{href}"{cur}>{mm.group(3)}</a>'
        return re.sub(r'<a href="([^"]+)"(?: class="on")? hreflang="([a-z]+)"(?: aria-current="true")?>([A-Z]+)</a>',rep,m.group(0))
    s=re.sub(r'<nav class="lang-switch"[\s\S]*?</nav>',nav,s,count=1)
    s=re.sub(r"<h1>[\s\S]*?</h1>",lambda m:f'<h1>{e(a["h1a"])} <span class="fx">{e(a["h1b"])}</span></h1>',s,count=1)
    s=re.sub(r'<p class="sub">[\s\S]*?</p>',lambda m:f'<p class="sub">{e(a["sub"])}</p>',s,count=1)
    s=re.sub(r'<time datetime="[^"]+">[^<]*</time>',f'<time datetime="{DATE}">{DATESTR}</time>',s,count=1)
    _l=[f'<a href="{h}" style="color:var(--terra-2);text-decoration:underline">{e(t[0].lower()+t[1:])}</a>' for t,h in a["links"]]
    links=", ".join(_l[:-1])+" y "+_l[-1]
    body=[f'    <p style="{P}">{e(a["intro"])}</p>\n']
    for i,(h2,t) in enumerate(a["sections"]):
        st="" if i==0 else ' style="margin-top:44px"'
        body.append(f'\n    <h2{st}>{e(h2)}</h2>\n    <p style="{P}">{e(t)}</p>\n')
        tb=a.get("table")
        if tb and tb["after"]==i: body.append(table(tb))
    body.append(f'\n    <p style="{P}">Para saber más: {links}.</p>\n')
    s=re.sub(r'(<section class="sheet cream art">\s*<div class="wrap"[^>]*>\n)[\s\S]*?(  </div>\n</section>)',lambda m:m.group(1)+"".join(body)+m.group(2),s,count=1)
    det="".join(f'      <details>\n        <summary><span class="qn">{i+1:02d}</span>{e(q)}</summary>\n        <p>{e(an)}</p>\n      </details>\n' for i,(q,an) in enumerate(a["faq"]))
    s=re.sub(r'(<div class="faq">\n)[\s\S]*?(    </div>\n  </div>\n</div>)',lambda m:m.group(1)+det+m.group(2),s,count=1)
    assert old not in s, "sjabloon-URL blijft staan"
    d=S+me.rstrip("/"); os.makedirs(d,exist_ok=True); open(d+"/index.html","w",encoding="utf-8").write(s); print("gebouwd",me)
# FR/IT-artikelen: hreflang es + taalwisselaar ES naar het nieuwe artikel
for k in ES:
    for l in ("fr","it"):
        p=S+U[k][l]+"index.html"; s=open(p,encoding="utf-8").read()
        if f'hreflang="es" href="{B}{U[k]["es"]}"' not in s:
            s=s.replace(f'<link rel="alternate" hreflang="fr" href="{B}{U[k]["fr"]}">',f'<link rel="alternate" hreflang="es" href="{B}{U[k]["es"]}">\n<link rel="alternate" hreflang="fr" href="{B}{U[k]["fr"]}">',1)
        s=s.replace('<a href="/blog/" hreflang="es">ES</a>',f'<a href="{U[k]["es"]}" hreflang="es">ES</a>',1)
        open(p,"w",encoding="utf-8").write(s)
# blogindex ES
p=S+"/blog/index.html"; s=open(p,encoding="utf-8").read()
def card(url,title,teaser):
    return (f'      <article style="border:1px solid rgba(46,64,52,.14);border-radius:16px;padding:28px 30px">\n'
            f'        <h2 style="margin:0 0 10px"><a href="{url}" style="color:inherit;text-decoration:none">{e(title)}</a></h2>\n'
            f'        <p style="max-width:none;color:#4c554d;margin-bottom:14px">{e(teaser)}</p>\n'
            f'        <a href="{url}" style="color:#AC512C;font-weight:700;text-decoration:underline">Leer el artículo →</a>\n      </article>\n')
for k,a in ES.items():
    url=U[k]["es"]
    if url in s: continue
    i=s.index('      <article style="border:1px solid rgba(46,64,52,.14)'); s=s[:i]+card(url,a["title"],a["desc"])+s[i:]
    j=s.index('    {"@type": "BlogPosting"'); s=s[:j]+f'    {{"@type": "BlogPosting", "headline": {json.dumps(a["title"],ensure_ascii=False)}, "url": "{B}{url}", "datePublished": "{DATE}", "dateModified": "{DATE}", "inLanguage": "es"}},\n'+s[j:]
open(p,"w",encoding="utf-8").write(s)
# sitemap: nieuwe ES-URL's + es-alternate bij de FR/IT-entries
p=S+"/sitemap.xml"; s=open(p,encoding="utf-8").read(); add=""
for k in ES:
    al="".join(f'    <xhtml:link rel="alternate" hreflang="{l}" href="{B}{U[k][l]}" />\n' for l in ("es","fr","it"))
    for l in ("fr","it"):
        loc=f"<loc>{B}{U[k][l]}</loc>"; i=s.index(loc); j=s.index("</url>",i)
        if f'hreflang="es" href="{B}{U[k]["es"]}"' not in s[i:j]:
            s=s[:j]+f'  <xhtml:link rel="alternate" hreflang="es" href="{B}{U[k]["es"]}" />\n  '+s[j:]
    if f"<loc>{B}{U[k]['es']}</loc>" not in s:
        add+=f"  <url>\n    <loc>{B}{U[k]['es']}</loc>\n    <lastmod>{DATE}</lastmod>\n{al}  </url>\n"
if add: s=s.replace("</urlset>",f"  <!-- Artikelen reformer en yoga ES ({DATE}) -->\n"+add+"</urlset>",1)
open(p,"w",encoding="utf-8").write(s)
# llms.txt
p=S+"/llms.txt"; s=open(p,encoding="utf-8").read()
anchor="- [Blog: Qué vender en la recepción de un estudio de pilates](https://mediterranopilates.com/blog/que-vender-estudio-pilates/)\n"
for k,a in ES.items():
    line=f"- [Blog: {a['title']}]({B}{U[k]['es']})\n"
    if line not in s: s=s.replace(anchor,anchor+line,1); anchor=line
open(p,"w",encoding="utf-8").write(s)
# interne links
LINKS=[
       ("merchandising-estudios-yoga",f' ¿Dudas sobre si tus alumnos necesitan calcetines? Lee nuestra guía de <a href="{U["yoga"]["es"]}" style="color:inherit;text-decoration:underline">calcetines de yoga antideslizantes</a>.')]
for page,ins in LINKS:
    p=f"{S}/{page}/index.html"; s=open(p,encoding="utf-8").read()
    if ins.strip()[:30] in s: continue
    m=re.search(r'REACH[^<]*\.',s[s.find('<body'):]) if 'calcetines-antideslizantes' in page else None
    if m: idx=s.index(m.group(0),s.find('<body'))+len(m.group(0))
    else:
        # eerste alinea na de eerste h2 in de body
        h2=s.index('<h2',s.find('<body')); pe=s.index('</p>',h2); idx=pe
    s=s[:idx]+ins+s[idx:]; open(p,"w",encoding="utf-8").write(s); print("link in",page)
print("klaar")
