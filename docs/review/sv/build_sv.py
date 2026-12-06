#!/usr/bin/env python3
"""Bouwt de Zweedse sectie /sv/ uit de live Italiaanse pagina's (site/it/).

Vertaling per segment: segs/<pagina>.txt (IT, origineel) <-> sv/<pagina>.txt (SV), regel voor regel;
_common geldt voor alle pagina's. Regels '@@OVR pagina:n@@' komen uit overrides.json (Zweedse eigen tekst).
Daarna: correcties.json (moedertaalreview), terminologie (norm_sv) en de Zweedse cijfers (adapt.NUM).

Gebruik: python3 docs/review/sv/build_sv.py [pagina ...]   (vanuit de repo-root)
"""
import sys, os, re, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs/review/fr"))
sys.path.insert(0, os.path.join(ROOT, "docs/review/it"))
sys.path.insert(0, HERE)
import build_fr as B
import build_it as BI
from pages_sv import PAGES
sys.path.insert(0, os.path.join(ROOT, "docs/review/formulier"))
import inject_form as FORM

BASE = "https://mediterranopilates.com"
TODAY = "2026-12-07"
OVR = json.load(open(os.path.join(HERE, "overrides.json"), encoding="utf-8"))
CORR = json.load(open(os.path.join(HERE, "correcties.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "correcties.json")) else []

URL_MAP = {it.replace("index.html", ""): pt for it, pt in PAGES.values()}
URL_MAP.update({
    "/it/legal.html#note-legali": "/sv/legal.html#rattslig-information",
    "/it/legal.html#privacy": "/sv/legal.html#integritet",
    "/it/legal.html#condizioni": "/sv/legal.html#villkor",
    "/it/legal.html#contenuti": "/sv/legal.html#innehall",
    "/it/legal.html#cookie": "/sv/legal.html#cookies",
})
LEGAL_IDS = [('id="note-legali"', 'id="rattslig-information"'), ('id="privacy"', 'id="integritet"'),
             ('id="cookie"', 'id="cookies"'), ('id="condizioni"', 'id="villkor"'), ('id="contenuti"', 'id="innehall"')]

# terminologie die na DeepL en redactie consequent moet zijn (alleen zichtbare tekst/segmenten)
TERMS = [
    (r"\bMediterraneo Pilates\b", "Mediterrano Pilates"),
    (r"4\.325 €", "4 325 €"),
]

# Kronen naast euro's (klantbesluit 06-12-2026): we factureren in euro; kronen zijn een indicatie tegen de ECB-referentiekoers.
RATE = 11.2360            # ECB-referentiekoers EUR/SEK
RATE_DATE = "4 december 2026"
RATE_NOTE = ("Vi fakturerar i euro. Beloppen i kronor är ungefärliga och omräknade efter Europeiska centralbankens "
             "referenskurs den " + RATE_DATE + " (1 € = " + f"{RATE:.2f}".replace(".", ",") + " kr); den faktiska kursen varierar.")
NUMRX = r"\d{1,3}(?:[ \u00a0]\d{3})*(?:,\d{1,2})?"

def _kr(x):
    v = round(float(x.replace("\u00a0", "").replace(" ", "").replace(",", ".")) * RATE)
    return f"{v:,}".replace(",", "\u00a0")

CELLRX = r"≈?\s*(?P<a>" + NUMRX + r")(?:–(?P<b>" + NUMRX + r"))?[ \u00a0]€(?:\s*\((?P<pct>[\d–]+\s?%)\))?"

def sek(t):
    if "kr)" in t or "kronor)" in t or re.fullmatch(CELLRX, t.strip()):
        return t  # losse bedragen (tabelcellen, kassabon) krijgen de kronen via post()
    def rep(m):
        a, b, pct = m.group("a"), m.group("b"), m.group("pct")
        kr = _kr(a) + ("–" + _kr(b) if b else "")
        extra = f", {pct}" if pct else ""
        return f"{m.group('eur')} (ca. {kr} kr{extra})"
    t = re.sub(r"(?P<eur>(?P<a>" + NUMRX + r")(?:–(?P<b>" + NUMRX + r"))?[ \u00a0]€)(?: \((?P<pct>\d{1,2}(?:–\d{1,2})?\s?%)\))?", rep, t)
    t = re.sub(r"(?P<eur>(?P<a>" + NUMRX + r") euro)\b", lambda m: f"{m.group('eur')} (cirka {_kr(m.group('a'))} kronor)", t)
    return t

def norm_sv(t):
    for a, b in TERMS:
        t = re.sub(a, b, t)
    return t

def load_pairs(name):
    it = open(os.path.join(HERE, "segs", name + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    pt = open(os.path.join(HERE, "sv", name + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    if it == [""]:
        it, pt = [], []
    assert len(it) == len(pt), f"{name}: {len(it)} IT-regels, {len(pt)} SV-regels"
    out = {}
    for n, (a, b) in enumerate(zip(it, pt), 1):
        m = re.fullmatch(r"@@OVR (\S+)@@", b.strip())
        if m:
            b = OVR[m.group(1)]
        if a.startswith("LD "):
            assert b.startswith("LD "), f"{name}:{n} LD-regel niet uitgelijnd: {b[:60]}"
            a, b = a[3:], b[3:]
        b = norm_sv(b)
        for c in CORR:
            if c.get("page") in (name, "*") and c["old"] in b:
                b = b.replace(c["old"], c["new"])
        b = sek(b)
        if (name == "home" and b.startswith("Beräkningen bygger på")) or b.startswith("Mediterrano Pilates fakturerar från Spanien."):
            b = b.rstrip() + " " + RATE_NOTE
        out[a] = b
    return out

def map_url(u):
    if u.startswith(BASE):
        return BASE + map_path(u[len(BASE):])
    return map_path(u)

def map_path(p):
    for it in sorted(URL_MAP, key=len, reverse=True):
        if p == it or (p.startswith(it) and p[len(it):][:1] in ("#", "")):
            return URL_MAP[it] + p[len(it):]
    return p

AREA = [{"@type": "Country", "name": "Sverige"}, {"@type": "Country", "name": "Spanien"}, {"@type": "Place", "name": "Europa"}]

def tr_ld(txt, tmap, pt_path, faqs, miss):
    o = json.loads(txt)
    t = o.get("@type")
    if t == "FAQPage":
        o["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
        o["inLanguage"] = "sv-SE"
        return "\n" + json.dumps(o, ensure_ascii=False, indent=2) + "\n"
    SKIPK = {"@type", "@context", "inLanguage", "priceCurrency", "price", "unitCode", "availability", "businessFunction",
             "datePublished", "dateModified", "email", "telephone", "knowsLanguage", "addressCountry", "legalName", "taxID",
             "vatID", "foundingDate", "isoCode"}
    def walk(x, key=None):
        if isinstance(x, dict):
            return {k: (v if k in SKIPK else walk(v, k)) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v, key) for v in x]
        if isinstance(x, str):
            if x.startswith("http") or x.startswith("/"):
                return map_url(x)
            n = B.norm(x)
            if n in tmap:
                return B.norm(html.unescape(tmap[n]))
            if re.search(r"[A-Za-zÀ-ÿ]{3,}", x) and key not in ("@id",):
                miss.append(("LD", key, n[:90]))
            return x
        return x
    o = walk(o)
    if t == "Organization":
        o["url"] = BASE + "/sv/"
        o["areaServed"] = AREA
        o["knowsLanguage"] = ["sv", "es", "en", "de", "nl", "fr", "it", "pt"]
    if t == "WebSite":
        o["url"] = BASE + "/sv/"
    if t == "Service":
        o["@id"] = BASE + pt_path + "#service"
        o["areaServed"] = AREA
    if "inLanguage" in o:
        o["inLanguage"] = "sv-SE" if not isinstance(o["inLanguage"], list) else ["sv-SE"]
    if t in ("Article", "BlogPosting"):
        o["datePublished"] = TODAY
        o["dateModified"] = TODAY
    return "\n" + json.dumps(o, ensure_ascii=False, indent=2) + "\n"

JS = {
    "'Salva le scelte'": "'Spara val'",
    "'Invio in corso…'": "'Skickar…'",
    "'Stiamo già preparando una prima proposta per '": "'Vi förbereder redan ett första förslag för '",
    "'. Di norma la riceverai entro 24 ore.'": "'. Du får det normalt inom 24 timmar.'",
    "'Invio non riuscito. Controlla i campi e riprova, oppure scrivici a hola@mediterranopilates.com'": "'Det gick inte att skicka. Kontrollera fälten och försök igen, eller mejla oss på hola@mediterranopilates.com'",
    "'Invio non riuscito. Controlla la connessione e riprova, oppure scrivici a hola@mediterranopilates.com'": "'Det gick inte att skicka. Kontrollera anslutningen och försök igen, eller mejla oss på hola@mediterranopilates.com'",
    "'Scegli almeno un prodotto.'": "'Välj minst en produkt.'",
    "'Formato non supportato. Usa un file PNG, JPG o SVG.'": "'Formatet stöds inte. Använd en PNG-, JPG- eller SVG-fil.'",
    "'Il file è troppo pesante (max 7 MB).'": "'Filen är för stor (max 7 MB).'",
    "'Ciao Mediterrano Pilates, ho una domanda sui prodotti personalizzati per il mio studio.'": "'Hej Mediterrano Pilates, jag har en fråga om produkter med logga för min studio.'",
    "'Ciao Mediterrano Pilates, ho una domanda sui prodotti personalizzati per il mio studio di yoga.'": "'Hej Mediterrano Pilates, jag har en fråga om produkter med logga för min yogastudio.'",
    "'Ciao Mediterrano Pilates, ho una domanda sui prodotti personalizzati per il mio studio di fisioterapia.'": "'Hej Mediterrano Pilates, jag har en fråga om produkter med logga för min fysioterapiklinik.'",
    "'Riferimento: '": "'Referens: '",
    "'.mw-card[data-product=\"Calze antiscivolo\"]'": "'.mw-card[data-product=\"Halkfria strumpor\"]'",
    "remember(a.getAttribute('hreflang')||'it')": "remember(a.getAttribute('hreflang')||'sv')",
    "toLocaleString('de-DE')": "toLocaleString('sv-SE')",
    "m=pairs*7.76;": "m=pairs*9.01*11.236;",
    "toLocaleString('sv-SE')+'\\u00a0€';}": "toLocaleString('sv-SE')+'\\u00a0kr';}",
}
ATTR = {
    'data-product="Calze antiscivolo"': 'data-product="Halkfria strumpor"',
    'data-product="Tumbler termico 1,2 L"': 'data-product="Tumbler 1,2 L"',
    'data-product="Telo Reformer Calma"': 'data-product="Reformerhandduk Calma"',
}

COOKIE_BLOCK = BI.COOKIE_BLOCK
for a, b in [
    ('aria-label="Cookie"', 'aria-label="Cookies"'),
    ('aria-label="Chiudi senza accettare"', 'aria-label="Stäng utan att godkänna"'),
    ("<p>Usiamo cookie tecnici e, solo con il tuo consenso, cookie di statistica (Google Analytics) e di marketing (Meta Pixel). Chiudendo il banner con la X continui a navigare solo con i cookie tecnici. Puoi cambiare idea in qualsiasi momento con “Gestione dei cookie” in fondo alla pagina. <a href=\"/it/legal.html#cookie\">Cookie policy</a> · <a href=\"/it/legal.html#privacy\">Informativa sulla privacy</a>.</p>",
     "<p>Vi använder nödvändiga cookies och, bara om du samtycker, cookies för statistik (Google Analytics) och marknadsföring (Meta Pixel). Stänger du rutan med X fortsätter du bara med de nödvändiga cookies. Du kan ändra dig när som helst via ”Cookieinställningar” längst ned på sidan. <a href=\"/sv/legal.html#cookies\">Cookiepolicy</a> · <a href=\"/sv/legal.html#integritet\">Integritetspolicy</a>.</p>"),
    ("> Necessari (sempre attivi)", "> Nödvändiga (alltid aktiva)"),
    ("> Statistica (Google Analytics)", "> Statistik (Google Analytics)"),
    ('>Rifiuta tutto<', '>Avvisa alla<'), ('>Personalizza<', '>Anpassa<'), ('>Accetta tutto<', '>Acceptera alla<'),
    ("custom.textContent='Personalizza'", "custom.textContent='Anpassa'"),
    ("custom.textContent='Salva le scelte'", "custom.textContent='Spara val'"),
    ("/* Banner cookie secondo le linee guida del Garante Privacy (10 giugno 2021): nulla si carica prima di una scelta,\n     « Rifiuta tutto » e la X hanno lo stesso peso di « Accetta tutto », « Personalizza » permette di scegliere\n     le singole finalità, la scelta resta valida 6 mesi e si può modificare con « Gestione dei cookie » in fondo alla pagina. */",
     "/* Cookieruta (9 kap. 28 § lagen (2022:482) om elektronisk kommunikation och GDPR): inget laddas före ett val,\n     « Avvisa alla » och X väger lika tungt som « Acceptera alla », « Anpassa » låter dig välja\n     varje ändamål, valet gäller i 6 månader och kan ändras via « Cookieinställningar » längst ned på sidan. */"),
    ("/* revoca: elimina i cookie di Google Analytics e Meta e ricarica la pagina, così nessuno strumento resta attivo */",
     "/* återkallelse: raderar cookies från Google Analytics och Meta och laddar om sidan, så att inget verktyg är aktivt */"),
]:
    assert a in COOKIE_BLOCK, a[:50]
    COOKIE_BLOCK = COOKIE_BLOCK.replace(a, b)

COMMENTS = [
    ("/* Modalità « basic »: gtag.js si carica solo dopo « Accetta tutto » (linee guida del Garante Privacy), vedi lo script dei cookie in fondo alla pagina. */",
     "/* Läge « basic »: gtag.js laddas först efter « Acceptera alla », se cookieskriptet längst ned på sidan. */"),
    ("/* non si carica nulla */", "/* inget laddas */"),
    ("/* /it/: pulsanti del banner cookie di uguale dimensione e visibilità (Garante Privacy) */", "/* /sv/: knapparna i cookierutan lika stora och lika synliga */"),
    ("/* /it/: X di chiusura e scelta per finalità (Garante Privacy) */", "/* /sv/: X för att stänga och val per ändamål */"),
    ("/* segnali pubblicitari solo con il consenso marketing, vedi startPixel */", "/* annonssignaler bara med samtycke till marknadsföring, se startPixel */"),
]

def lang_switch(alts, pt_url):
    rel = {k: v[len(BASE):] for k, v in alts.items()}
    defaults = {"es": "/", "en": "/en/", "de": "/de/", "nl": "/nl/", "fr": "/fr/", "it": "/it/", "pt": "/pt/"}
    lines = ['    <nav class="lang-switch" aria-label="Språk">']
    for code in ["es", "en", "de", "nl", "fr", "it", "pt", "sv"]:
        if code == "sv":
            lines.append(f'      <a href="{pt_url[len(BASE):]}" class="on" hreflang="sv" aria-current="true">SV</a>')
        else:
            lines.append(f'      <a href="{rel.get(code, defaults[code])}" hreflang="{code}">{code.upper()}</a>')
    lines.append("    </nav>")
    return "\n".join(lines)

def build(name):
    it_rel, pt_path = PAGES[name]
    src = open(os.path.join(ROOT, "site", it_rel.lstrip("/")), encoding="utf-8").read()
    src = FORM.strip_for_translation(src)
    tmap = load_pairs("_common")
    tmap.update(load_pairs(name))
    segs = B.extract(src)
    miss = []
    out = src
    for i in sorted(range(len(segs)), key=lambda j: segs[j][1], reverse=True):
        kind, a, b, t = segs[i]
        tt = t.strip()
        if tt.startswith("{"):
            continue
        n = B.norm(tt)
        if n in tmap:
            new = tmap[n]
        elif tt in B.SKIP_EXACT or n in B.SKIP_EXACT or n in ("IT", "PT", "SV"):
            continue
        else:
            miss.append((kind, n[:90]))
            continue
        new = html.escape(new, quote=(kind != "text")).replace("&#x27;", "'")
        lead = t[:len(t) - len(t.lstrip())]
        trail = t[len(t.rstrip()):]
        out = out[:a] + lead + new + trail + out[b:]
    faqs = BI.visible_faqs(out)
    out = re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>',
                 lambda m: '<script type="application/ld+json">' + tr_ld(m.group(1), tmap, pt_path, faqs, miss) + "</script>", out)
    out = post(out, src, pt_path)
    return out, miss, faqs

def post(out, src, pt_path):
    pt_url = BASE + pt_path.replace("index.html", "")
    out = out.replace('<html lang="it">', '<html lang="sv">', 1)
    out = out.replace('lang="it-IT"', 'lang="sv-SE"')
    def href(m):
        return m.group(1) + map_url(m.group(2)) + '"'
    out = re.sub(r'(href=")((?:' + re.escape(BASE) + r')?/it/[^"]*)"', href, out)
    out = out.replace('href="/it/"', 'href="/sv/"')
    alts = dict(re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]+)">', src))
    alts["sv"] = pt_url
    order = ["es", "en", "de", "nl", "fr", "it", "pt", "sv", "x-default"]
    links = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{alts[l]}">' for l in order if l in alts)
    out, n = re.subn(r'<link rel="canonical" href="[^"]+">\n(?:<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?)+',
                     f'<link rel="canonical" href="{pt_url}">\n{links}\n', out, count=1)
    assert n == 1 or "noindex" in out, pt_path
    out = re.sub(r'<meta property="og:url" content="[^"]+">', f'<meta property="og:url" content="{pt_url}">', out, count=1)
    out = out.replace('<meta property="og:locale" content="it_IT">', '<meta property="og:locale" content="sv_SE">\n<meta property="og:locale:alternate" content="it_IT">', 1)
    out = re.sub(r'[ \t]*<nav class="lang-switch"[^>]*>[\s\S]*?</nav>', lambda m: lang_switch({k: v for k, v in alts.items() if k != "x-default"}, pt_url), out, count=1)
    out = out.replace('<input type="hidden" name="language" value="it">', '<input type="hidden" name="language" value="sv">')
    for k, v in JS.items():
        out = out.replace(k, v)
    # tabelcellen met een bedrag: kronen klein eronder
    def cell(m):
        mm = re.fullmatch(CELLRX, html.unescape(m.group(2)).strip())
        if not mm:
            return m.group(0)
        kr = _kr(mm.group("a")) + ("–" + _kr(mm.group("b")) if mm.group("b") else "")
        return m.group(1) + m.group(2) + '<br><span style="font-size:.82em;font-weight:400;opacity:.75;white-space:nowrap">ca. ' + kr + '\u00a0kr</span>' + m.group(3)
    out = re.sub(r'(<td[^>]*>)([^<]*€[^<]*)(</td>)', cell, out)
    # rekenhulp: startwaarden in kronen, gelijk aan wat het script berekent (40 paar x 9,01 € x koers)
    m0 = 40 * 9.01 * RATE
    out = re.sub(r'(id="mcMonth">)[^<]*(<)', lambda m: m.group(1) + f"{round(m0):,}".replace(",", "\u00a0") + "\u00a0kr" + m.group(2), out)
    out = re.sub(r'(id="mcYear">)[^<]*(<)', lambda m: m.group(1) + f"{round(m0 * 12):,}".replace(",", "\u00a0") + "\u00a0kr" + m.group(2), out)
    for k, v in ATTR.items():
        out = out.replace(k, v)
    for k, v in COMMENTS:
        out = out.replace(k, v)
    if 'id="cookieBar"' in out:
        out, n = re.subn(r'<div class="cookie-bar" id="cookieBar"[\s\S]*?</div>\n</div>\n<script>\n\(function\(\)\{[\s\S]*?</script>', lambda m: COOKIE_BLOCK, out, count=1)
        assert n == 1, "cookieblok niet gevonden"
    out = re.sub(r'<time datetime="\d{4}-\d{2}-\d{2}">', '<time datetime="' + TODAY + '">', out)
    for a, b in LEGAL_IDS:
        out = out.replace(a, b)
    return out

SPOT_IT = r"\b(il|della|delle|con il|tuo|tua|tue|allieve|calze|preventivo|spedizione|gratuito|esclusa|inclusa|studio di)\b"

def report(name, out, miss, faqs):
    vis = B.visible_text(out)
    hits = sorted(set(m.group(0) for m in re.finditer(SPOT_IT, vis)))
    print(f"== {name}: onvertaald {len(miss)}, IT-woorden {hits[:10]}, FAQ {len(faqs)}, '!' {len(re.findall(r'[^\s!]!', vis))}, '—' {vis.count('—')}, alunas {len(re.findall(r'alunas?\\b', vis))}")
    for m in miss[:20]:
        print("   ", m)
    for m in re.finditer(r'<script type="application/ld\+json">([\s\S]*?)</script>', out):
        json.loads(m.group(1))
    left = sorted(set(re.findall(r'href="(/it/[^"]*)"', out)))
    if left:
        print("    IT-links over:", left)

if __name__ == "__main__":
    names = sys.argv[1:] or list(PAGES)
    for name in names:
        out, miss, faqs = build(name)
        dst = os.path.join(ROOT, "site", PAGES[name][1].lstrip("/"))
        if dst.endswith("/"):
            dst += "index.html"
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "w", encoding="utf-8").write(out)
        report(name, out, miss, faqs)
    FORM.ROOT = os.path.join(ROOT, "site")
    FORM.run(["sv"])
