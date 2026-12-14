import re,json,glob,io
CID="https://maps.google.com/?cid=11430030549636048616"
TP="https://www.trustpilot.com/review/mediterranopilates"
DIS={
"es":"Mediterrano Pilates no es un estudio de pilates ni da clases, y no tiene relación con estudios de nombre parecido: somos el proveedor que fabrica los productos con el logo de cada estudio.",
"en":"Mediterrano Pilates is not a Pilates studio, does not run classes and is not related to studios with a similar name: we are the supplier that makes products with each studio's logo.",
"de":"Mediterrano Pilates ist kein Pilates-Studio, bietet keine Kurse an und hat nichts mit Studios ähnlichen Namens zu tun: Wir sind der Lieferant, der Produkte mit dem Logo des jeweiligen Studios fertigt.",
"nl":"Mediterrano Pilates is geen pilatesstudio, geeft geen lessen en heeft niets te maken met studio's met een vergelijkbare naam: wij zijn de leverancier die producten maakt met het logo van elke studio.",
"fr":"Mediterrano Pilates n'est pas un studio de Pilates, ne donne pas de cours et n'a aucun lien avec des studios au nom proche : nous sommes le fournisseur qui fabrique les produits au logo de chaque studio.",
"it":"Mediterrano Pilates non è uno studio di pilates, non tiene lezioni e non ha legami con studi dal nome simile: siamo il fornitore che realizza i prodotti con il logo di ogni studio.",
"pt":"A Mediterrano Pilates não é um estúdio de pilates, não dá aulas e não tem qualquer relação com estúdios de nome semelhante: somos o fornecedor que produz os artigos com o logótipo de cada estúdio.",
"sv":"Mediterrano Pilates är ingen pilatesstudio, håller inga klasser och har ingen koppling till studior med liknande namn: vi är leverantören som tillverkar produkter med varje studios logga.",
}
ABOUT={"es":"site/sobre-mediterrano-pilates/index.html","en":"site/en/about-mediterrano-pilates/index.html","de":"site/de/ueber-mediterrano-pilates/index.html","nl":"site/nl/over-mediterrano-pilates/index.html","fr":"site/fr/a-propos-de-mediterrano-pilates/index.html","it":"site/it/chi-siamo-mediterrano-pilates/index.html","pt":"site/pt/sobre-a-mediterrano-pilates/index.html","sv":"site/sv/om-mediterrano-pilates/index.html"}
def lang(p):
    m=re.match(r'site/(en|de|nl|fr|it|pt|sv)/',p); return m.group(1) if m else "es"
changed=[]
for p in sorted(glob.glob('site/**/*.html',recursive=True)):
    h=open(p,encoding='utf-8').read(); o=h
    if 'wikidata.org/wiki/Q141627743"' not in h: continue
    L=lang(p)
    def fix(m):
        t=m.group(0)
        if CID in t: return t
        mm=re.search(r'\n([ \t]*)"https://www\.wikidata\.org/wiki/Q141627743"',t)
        ind=mm.group(1)
        t=t.replace('"https://www.wikidata.org/wiki/Q141627743"','"https://www.wikidata.org/wiki/Q141627743",\n'+ind+'"'+CID+'",\n'+ind+'"'+TP+'"',1)
        ms=re.search(r'\n([ \t]*)"sameAs": \[',t)
        ki=ms.group(1)
        add=ki+'"alternateName": ["MediterranoPilates", "mediterranopilates.com"],\n'+ki+'"disambiguatingDescription": '+json.dumps(DIS[L],ensure_ascii=False)+',\n'
        t=t[:ms.start()+1]+add+t[ms.start()+1:]
        return t
    h=re.sub(r'<script type="application/ld\+json">.*?</script>',lambda m: fix(m) if 'Q141627743' in m.group(0) else m.group(0),h,flags=re.S)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',h,re.S):
        json.loads(m.group(1))
    if h!=o: open(p,'w',encoding='utf-8').write(h); changed.append(p)
for L,p in ABOUT.items():
    h=open(p,encoding='utf-8').read()
    if DIS[L] in h.split('<script')[0] or ('<p class="sub">' in h and DIS[L] in h[h.find('<p class="sub">'):h.find('<p class="sub">')+1500]): continue
    i=h.find('<p class="sub">'); assert i>0,p
    j=h.find('</p>',i)
    h=h[:j]+' '+DIS[L]+h[j:]
    open(p,'w',encoding='utf-8').write(h)
    if p not in changed: changed.append(p)
print(len(changed)); print("\n".join(changed))
