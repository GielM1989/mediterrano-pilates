#!/usr/bin/env python3
"""Bouwt de Portugese sectie /pt/ uit de live Italiaanse pagina's (site/it/).

Vertaling per segment: segs/<pagina>.txt (IT, origineel) <-> pt/<pagina>.txt (PT-PT), regel voor regel;
_common geldt voor alle pagina's. Regels '@@OVR pagina:n@@' komen uit overrides.json (Portugese eigen tekst).
Daarna: correcties.json (moedertaalreview), terminologie (norm_pt) en de Portugese cijfers (adapt.NUM).

Gebruik: python3 docs/review/pt/build_pt.py [pagina ...]   (vanuit de repo-root)
"""
import sys, os, re, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs/review/fr"))
sys.path.insert(0, os.path.join(ROOT, "docs/review/it"))
sys.path.insert(0, HERE)
import build_fr as B
import build_it as BI
from pages_pt import PAGES
sys.path.insert(0, os.path.join(ROOT, "docs/review/formulier"))
import inject_form as FORM

BASE = "https://mediterranopilates.com"
TODAY = "2026-11-30"
OVR = json.load(open(os.path.join(HERE, "overrides.json"), encoding="utf-8"))
CORR = json.load(open(os.path.join(HERE, "correcties.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "correcties.json")) else []

URL_MAP = {it.replace("index.html", ""): pt for it, pt in PAGES.values()}
URL_MAP.update({
    "/it/legal.html#note-legali": "/pt/legal.html#aviso-legal",
    "/it/legal.html#privacy": "/pt/legal.html#privacidade",
    "/it/legal.html#condizioni": "/pt/legal.html#condicoes",
    "/it/legal.html#contenuti": "/pt/legal.html#conteudos",
    "/it/legal.html#cookie": "/pt/legal.html#cookies",
})
LEGAL_IDS = [('id="note-legali"', 'id="aviso-legal"'), ('id="privacy"', 'id="privacidade"'),
             ('id="cookie"', 'id="cookies"'), ('id="condizioni"', 'id="condicoes"'), ('id="contenuti"', 'id="conteudos"')]

# terminologie en spelling PT-PT die na DeepL/Write consequent moet zijn (alleen zichtbare tekst/segmenten)
TERMS = [
    (r"\bmaquetes?\b", lambda m: "mockups" if m.group(0).endswith("s") else "mockup"),
    (r"\bmeias antideslizantes\b", "meias antiderrapantes"),
    (r"\bas suas alunas\b", "os seus alunos"), (r"\bàs suas alunas\b", "aos seus alunos"), (r"\bdas suas alunas\b", "dos seus alunos"),
    (r"\bnas suas alunas\b", "nos seus alunos"), (r"\bpelas suas alunas\b", "pelos seus alunos"),
    (r"\bas alunas\b", "os alunos"), (r"\bàs alunas\b", "aos alunos"), (r"\bdas alunas\b", "dos alunos"), (r"\bnas alunas\b", "nos alunos"),
    (r"\bnovas alunas\b", "novos alunos"), (r"\bcada aluna\b", "cada aluno"), (r"\ba aluna\b", "o aluno"), (r"\bda aluna\b", "do aluno"),
    (r"\bà aluna\b", "ao aluno"), (r"\buma aluna\b", "um aluno"), (r"\balunas\b", "alunos"), (r"\baluna\b", "aluno"),
    (r"\bAs suas alunas\b", "Os seus alunos"), (r"\bAs alunas\b", "Os alunos"),
    (r"3\.667 €", "3667 €"),
    (r"≈8,50 € \(42%\)", "≈8,33 € (41%)"),
    (r"\bioga\b", "yoga"), (r"\bIoga\b", "Yoga"), (r"\bMediterraneo Pilates\b", "Mediterrano Pilates"),
    (r"\blogotipo", "logótipo"), (r"\bLogotipo", "Logótipo"), (r"\bpanturrilha\b", "barriga da perna"),
]

def norm_pt(t):
    for a, b in TERMS:
        t = re.sub(a, b, t)
    return t

def load_pairs(name):
    it = open(os.path.join(HERE, "segs", name + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    pt = open(os.path.join(HERE, "pt", name + ".txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    if it == [""]:
        it, pt = [], []
    assert len(it) == len(pt), f"{name}: {len(it)} IT-regels, {len(pt)} PT-regels"
    out = {}
    for n, (a, b) in enumerate(zip(it, pt), 1):
        m = re.fullmatch(r"@@OVR (\S+)@@", b.strip())
        if m:
            b = OVR[m.group(1)]
        if a.startswith("LD "):
            assert b.startswith("LD "), f"{name}:{n} LD-regel niet uitgelijnd: {b[:60]}"
            a, b = a[3:], b[3:]
        b = norm_pt(b)
        for c in CORR:
            if c.get("page") in (name, "*") and c["old"] in b:
                b = b.replace(c["old"], c["new"])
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

AREA = [{"@type": "Country", "name": "Portugal"}, {"@type": "Country", "name": "Espanha"}, {"@type": "Place", "name": "Europa"}]

def tr_ld(txt, tmap, pt_path, faqs, miss):
    o = json.loads(txt)
    t = o.get("@type")
    if t == "FAQPage":
        o["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
        o["inLanguage"] = "pt-PT"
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
        o["url"] = BASE + "/pt/"
        o["areaServed"] = AREA
        o["knowsLanguage"] = ["pt", "es", "en", "de", "nl", "fr", "it"]
    if t == "WebSite":
        o["url"] = BASE + "/pt/"
    if t == "Service":
        o["@id"] = BASE + pt_path + "#service"
        o["areaServed"] = AREA
    if "inLanguage" in o:
        o["inLanguage"] = "pt-PT" if not isinstance(o["inLanguage"], list) else ["pt-PT"]
    if t in ("Article", "BlogPosting"):
        o["datePublished"] = TODAY
        o["dateModified"] = TODAY
    return "\n" + json.dumps(o, ensure_ascii=False, indent=2) + "\n"

JS = {
    "'Salva le scelte'": "'Guardar escolhas'",
    "'Invio in corso…'": "'A enviar…'",
    "'Stiamo già preparando una prima proposta per '": "'Já estamos a preparar uma primeira proposta para '",
    "'. Di norma la riceverai entro 24 ore.'": "'. Normalmente recebe-a no prazo de 24 horas.'",
    "'Invio non riuscito. Controlla i campi e riprova, oppure scrivici a hola@mediterranopilates.com'": "'Não foi possível enviar. Verifique os campos e tente novamente, ou escreva-nos para hola@mediterranopilates.com'",
    "'Invio non riuscito. Controlla la connessione e riprova, oppure scrivici a hola@mediterranopilates.com'": "'Não foi possível enviar. Verifique a ligação e tente novamente, ou escreva-nos para hola@mediterranopilates.com'",
    "'Scegli almeno un prodotto.'": "'Escolha pelo menos um produto.'",
    "'Formato non supportato. Usa un file PNG, JPG o SVG.'": "'Formato não suportado. Utilize um ficheiro PNG, JPG ou SVG.'",
    "'Il file è troppo pesante (max 7 MB).'": "'O ficheiro é demasiado grande (máx. 7 MB).'",
    "'Ciao Mediterrano Pilates, ho una domanda sui prodotti personalizzati per il mio studio.'": "'Olá, Mediterrano Pilates. Tenho uma pergunta sobre os produtos personalizados para o meu estúdio.'",
    "'Ciao Mediterrano Pilates, ho una domanda sui prodotti personalizzati per il mio studio di yoga.'": "'Olá, Mediterrano Pilates. Tenho uma pergunta sobre os produtos personalizados para o meu estúdio de yoga.'",
    "'Ciao Mediterrano Pilates, ho una domanda sui prodotti personalizzati per il mio studio di fisioterapia.'": "'Olá, Mediterrano Pilates. Tenho uma pergunta sobre os produtos personalizados para a minha clínica de fisioterapia.'",
    "'Riferimento: '": "'Referência: '",
    "'.mw-card[data-product=\"Calze antiscivolo\"]'": "'.mw-card[data-product=\"Meias antiderrapantes\"]'",
    "remember(a.getAttribute('hreflang')||'it')": "remember(a.getAttribute('hreflang')||'pt')",
    "toLocaleString('de-DE')": "toLocaleString('pt-PT')",
    "m=pairs*7.76;": "m=pairs*7.64;",
}
ATTR = {
    'data-product="Calze antiscivolo"': 'data-product="Meias antiderrapantes"',
    'data-product="Tumbler termico 1,2 L"': 'data-product="Copo térmico 1,2 L"',
    'data-product="Telo Reformer Calma"': 'data-product="Toalha Reformer Calma"',
}

COOKIE_BLOCK = BI.COOKIE_BLOCK
for a, b in [
    ('aria-label="Cookie"', 'aria-label="Cookies"'),
    ('aria-label="Chiudi senza accettare"', 'aria-label="Fechar sem aceitar"'),
    ("<p>Usiamo cookie tecnici e, solo con il tuo consenso, cookie di statistica (Google Analytics) e di marketing (Meta Pixel). Chiudendo il banner con la X continui a navigare solo con i cookie tecnici. Puoi cambiare idea in qualsiasi momento con “Gestione dei cookie” in fondo alla pagina. <a href=\"/it/legal.html#cookie\">Cookie policy</a> · <a href=\"/it/legal.html#privacy\">Informativa sulla privacy</a>.</p>",
     "<p>Utilizamos cookies técnicos e, apenas com o seu consentimento, cookies de estatística (Google Analytics) e de marketing (Meta Pixel). Se fechar este aviso com o X, continua a navegar apenas com os cookies técnicos. Pode mudar de ideias a qualquer momento em «Gestão de cookies», no fundo da página. <a href=\"/pt/legal.html#cookies\">Política de cookies</a> · <a href=\"/pt/legal.html#privacidade\">Política de privacidade</a>.</p>"),
    ("> Necessari (sempre attivi)", "> Necessários (sempre ativos)"),
    ("> Statistica (Google Analytics)", "> Estatística (Google Analytics)"),
    ('>Rifiuta tutto<', '>Rejeitar tudo<'), ('>Personalizza<', '>Personalizar<'), ('>Accetta tutto<', '>Aceitar tudo<'),
    ("custom.textContent='Personalizza'", "custom.textContent='Personalizar'"),
    ("custom.textContent='Salva le scelte'", "custom.textContent='Guardar escolhas'"),
    ("/* Banner cookie secondo le linee guida del Garante Privacy (10 giugno 2021): nulla si carica prima di una scelta,\n     « Rifiuta tutto » e la X hanno lo stesso peso di « Accetta tutto », « Personalizza » permette di scegliere\n     le singole finalità, la scelta resta valida 6 mesi e si può modificare con « Gestione dei cookie » in fondo alla pagina. */",
     "/* Aviso de cookies (art. 5.º da Lei n.º 41/2004 e RGPD; orientações da CNPD e do CEPD): nada é carregado antes de uma escolha,\n     « Rejeitar tudo » e o X têm o mesmo peso que « Aceitar tudo », « Personalizar » permite escolher\n     cada finalidade, a escolha é válida durante 6 meses e pode ser alterada em « Gestão de cookies », no fundo da página. */"),
    ("/* revoca: elimina i cookie di Google Analytics e Meta e ricarica la pagina, così nessuno strumento resta attivo */",
     "/* revogação: apaga os cookies do Google Analytics e da Meta e recarrega a página, para que nenhuma ferramenta fique ativa */"),
]:
    assert a in COOKIE_BLOCK, a[:50]
    COOKIE_BLOCK = COOKIE_BLOCK.replace(a, b)

COMMENTS = [
    ("/* Modalità « basic »: gtag.js si carica solo dopo « Accetta tutto » (linee guida del Garante Privacy), vedi lo script dei cookie in fondo alla pagina. */",
     "/* Modo « basic »: o gtag.js só é carregado depois de « Aceitar tudo », ver o script de cookies no fundo da página. */"),
    ("/* non si carica nulla */", "/* nada é carregado */"),
    ("/* /it/: pulsanti del banner cookie di uguale dimensione e visibilità (Garante Privacy) */", "/* /pt/: botões do aviso de cookies com o mesmo tamanho e a mesma visibilidade */"),
    ("/* /it/: X di chiusura e scelta per finalità (Garante Privacy) */", "/* /pt/: X para fechar e escolha por finalidade */"),
    ("/* segnali pubblicitari solo con il consenso marketing, vedi startPixel */", "/* sinais de publicidade apenas com consentimento de marketing, ver startPixel */"),
]

def lang_switch(alts, pt_url):
    rel = {k: v[len(BASE):] for k, v in alts.items()}
    defaults = {"es": "/", "en": "/en/", "de": "/de/", "nl": "/nl/", "fr": "/fr/", "it": "/it/"}
    lines = ['    <nav class="lang-switch" aria-label="Idioma">']
    for code in ["es", "en", "de", "nl", "fr", "it", "pt"]:
        if code == "pt":
            lines.append(f'      <a href="{pt_url[len(BASE):]}" class="on" hreflang="pt" aria-current="true">PT</a>')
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
    out = out.replace('<html lang="it">', '<html lang="pt-PT">', 1)
    out = out.replace('lang="it-IT"', 'lang="pt-PT"')
    def href(m):
        return m.group(1) + map_url(m.group(2)) + '"'
    out = re.sub(r'(href=")((?:' + re.escape(BASE) + r')?/it/[^"]*)"', href, out)
    out = out.replace('href="/it/"', 'href="/pt/"')
    alts = dict(re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]+)">', src))
    alts["pt"] = pt_url
    order = ["es", "en", "de", "nl", "fr", "it", "pt", "x-default"]
    links = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{alts[l]}">' for l in order if l in alts)
    out, n = re.subn(r'<link rel="canonical" href="[^"]+">\n(?:<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?)+',
                     f'<link rel="canonical" href="{pt_url}">\n{links}\n', out, count=1)
    assert n == 1 or "noindex" in out, pt_path
    out = re.sub(r'<meta property="og:url" content="[^"]+">', f'<meta property="og:url" content="{pt_url}">', out, count=1)
    out = out.replace('<meta property="og:locale" content="it_IT">', '<meta property="og:locale" content="pt_PT">\n<meta property="og:locale:alternate" content="it_IT">', 1)
    out = re.sub(r'[ \t]*<nav class="lang-switch"[^>]*>[\s\S]*?</nav>', lambda m: lang_switch({k: v for k, v in alts.items() if k != "x-default"}, pt_url), out, count=1)
    out = out.replace('<input type="hidden" name="language" value="it">', '<input type="hidden" name="language" value="pt">')
    for k, v in JS.items():
        out = out.replace(k, v)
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
    FORM.run(["pt"])
