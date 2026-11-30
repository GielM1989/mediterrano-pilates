#!/usr/bin/env python3
"""Calma-handdoek op de prijzenpagina in alle 7 talen (klantbesluit 30-11-2026).
Per pagina: tabelrij na de tote bag, 'drie producten' -> 'vier', een FAQ na de tote-vraag (nummering schuift door)
en dezelfde FAQ in de FAQPage-JSON-LD. Inkoop 11,95 / 10,95 / 10,45 € excl. btw (50 / 100 / 200+), advies 24,95 € incl. btw.
Marge bij 50 stuks per btw-tarief: ES/NL/EN 21% 8,67 € (42%) · DE 19% 9,02 € (43 %) · FR 20% 8,84 € (43 %) · IT 22% 8,50 € (42%) · PT 23% 8,33 € (41%).
Idempotent: slaat een pagina over die al 'Calma' in de tabel heeft."""
import re, json, html, os
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "site"))

C = {
 "precios-y-margenes": dict(
    name="Toalla para reformer Calma", href="/toalla-reformer-personalizada/", cells=["11,95 €", "24,95 €", "≈8,67 € (42%)"],
    intro=("de los tres productos", "de los cuatro productos"),
    q="¿Cuánto cuesta una toalla para reformer personalizada y qué margen deja?",
    a="La toalla para reformer Calma cuesta 11,95&nbsp;€ por unidad sin IVA a partir de 50 unidades (10,95&nbsp;€ desde 100 y 10,45&nbsp;€ desde 200). Se revende a unos 24,95&nbsp;€, IVA incluido; después de descontar el IVA, te quedan unos 8,67&nbsp;€ de margen por unidad en un pedido de 50 (aproximadamente un 42%)."),
 "en/pricing-margins": dict(
    name="Calma reformer towel", href="/en/#toalla-reformer", cells=["€11.95", "€24.95", "≈€8.67 (42%)"],
    intro=("for all three products", "for all four products"),
    q="How much does a custom reformer towel cost, and what margin does it leave?",
    a="The Calma reformer towel costs €11.95 per piece excl. VAT from 50 pieces (€10.95 from 100, €10.45 from 200). It resells for around €24.95 incl. VAT; after VAT you keep around €8.67 margin per piece on an order of 50 (about 42%)."),
 "de/preise-und-margen": dict(
    name="Reformer-Handtuch Calma", href="/de/#toalla-reformer", cells=["11,95&nbsp;€", "24,95&nbsp;€", "≈9,02&nbsp;€ (43&nbsp;%)"],
    intro=("aller drei Produkte", "aller vier Produkte"),
    q="Was kostet ein individuelles Reformer-Handtuch und welche Marge bringt es?",
    a="Das Reformer-Handtuch Calma kostet ab 50 Stück 11,95&nbsp;€ pro Stück zzgl. MwSt. (ab 100 Stück 10,95&nbsp;€, ab 200 Stück 10,45&nbsp;€). Verkauft wird es für rund 24,95&nbsp;€ inkl. MwSt.; nach Abzug der MwSt. bleiben dir bei 50 Stück rund 9,02&nbsp;€ Marge pro Stück (etwa 43&nbsp;%)."),
 "nl/prijzen-en-marges": dict(
    name="Calma reformer towel", href="/nl/#toalla-reformer", cells=["€&nbsp;11,95", "€ 24,95", "≈&nbsp;€ 8,67 (42%)"],
    intro=("en ook de tumbler en tote bag:", "en ook de tumbler, de tote bag en de reformer towel:"),
    q="Wat kost een reformer towel met logo en welke marge houd je over?",
    a="De Calma reformer towel koop je vanaf 50 stuks in voor € 11,95 per stuk exclusief btw (vanaf 100 stuks € 10,95, vanaf 200 stuks € 10,45). Je verkoopt hem voor ongeveer € 24,95 inclusief btw. Na aftrek van de btw houd je bij 50 stuks ongeveer € 8,67 marge per stuk over (ca. 42%)."),
 "fr/prix-et-marges": dict(
    name="Serviette pour Reformer Calma", href="/fr/serviette-pilates-reformer-personnalisee/", cells=["11,95&nbsp;€", "24,95&nbsp;€", "≈8,84&nbsp;€ (43&nbsp;%)"],
    intro=("des trois produits", "des quatre produits"),
    q="Combien coûte une serviette pour Reformer personnalisée et quelle marge laisse-t-elle&nbsp;?",
    a="La serviette pour Reformer Calma coûte 11,95&nbsp;€ HT l'unité dès 50 pièces (10,95&nbsp;€ dès 100, 10,45&nbsp;€ dès 200). Elle se revend environ 24,95&nbsp;€ TTC&nbsp;; après déduction de la TVA, il vous reste environ 8,84&nbsp;€ de marge par unité pour une commande de 50 (environ 43&nbsp;%)."),
 "it/prezzi-e-margini": dict(
    name="Telo per reformer Calma", href="/it/telo-reformer-personalizzato/", cells=["11,95 €", "24,95 €", "≈8,50 € (42%)"],
    intro=("dei tre prodotti", "dei quattro prodotti"),
    q="Quanto costa un telo per reformer personalizzato e quanto margine lascia?",
    a="Il telo per reformer Calma costa 11,95 € al pezzo, IVA esclusa, a partire da 50 pezzi (10,95 € da 100 e 10,45 € da 200). Si rivende a circa 24,95 € IVA inclusa; al netto dell'IVA, ti restano circa 8,50 € di margine a pezzo con un ordine di 50 (circa il 42%)."),
 "pt/precos-e-margens": dict(
    name="Toalha para reformer Calma", href="/pt/toalha-reformer-personalizada/", cells=["11,95 €", "24,95 €", "≈8,33 € (41%)"],
    intro=("dos três produtos", "dos quatro produtos"),
    q="Quanto custa uma toalha para reformer personalizada e qual é a respetiva margem de lucro?",
    a="A toalha para reformer Calma custa 11,95 € por unidade, IVA não incluído, a partir de 50 unidades (10,95 € a partir de 100 e 10,45 € a partir de 200). Revende-se por cerca de 24,95 €, IVA incluído; deduzido o IVA, fica-lhe uma margem de cerca de 8,33 € por unidade numa encomenda de 50 (cerca de 41%)."),
}

def plain(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", t)).replace("\xa0", " ")).strip()

for page, c in C.items():
    f = os.path.join(SITE, page, "index.html"); s = open(f, encoding="utf-8").read()
    rows = list(re.finditer(r"<tr[^>]*>.*?</tr>", s, re.S))
    if "Calma" in "".join(r.group(0) for r in rows):
        print(page, "al gedaan"); continue
    tote = rows[-1]; r = tote.group(0)
    r = re.sub(r'href="[^"]*"', f'href="{c["href"]}"', r, 1)
    r = re.sub(r'(<a [^>]*>)[^<]*(</a>)', lambda m: m.group(1) + c["name"] + m.group(2), r, 1)
    tds = list(re.finditer(r'(<td style="text-align:right[^"]*">)(.*?)(</td>)', r, re.S))
    assert len(tds) == 3, page
    for m, val in reversed(list(zip(tds, c["cells"]))):
        r = r[:m.start(2)] + val + r[m.end(2):]
    s = s[:tote.end()] + "\n          " + r + s[tote.end():]
    # dubbele ≈ in de tote-rij (EN/NL) rechtzetten
    s = s.replace("≈&nbsp;≈€", "≈&nbsp;€").replace("≈≈€", "≈€")
    a, b = c["intro"]; assert s.count(a) == 1, (page, a); s = s.replace(a, b)
    # FAQ na vraag 03
    dets = list(re.finditer(r"<details>\s*<summary><span class=\"qn\">(\d+)</span>.*?</details>", s, re.S))
    d3 = dets[2]; ind = re.match(r"<details>(\s*)", d3.group(0)).group(1)
    new = f'<details>{ind}<summary><span class="qn">04</span>{c["q"]}</summary>{ind}<p>{c["a"]}</p>\n      </details>'
    gap = s[dets[2].end():dets[3].start()]
    s = s[:d3.end()] + gap + new + s[d3.end():]
    n = [0]
    def renum(m):
        n[0] += 1; return f'<span class="qn">{n[0]:02d}</span>'
    s = re.sub(r'<span class="qn">\d+</span>', renum, s)
    # JSON-LD
    def ld(m):
        o = json.loads(m.group(1))
        if o.get("@type") != "FAQPage": return m.group(0)
        o["mainEntity"].insert(3, {"@type": "Question", "name": plain(c["q"]), "acceptedAnswer": {"@type": "Answer", "text": plain(c["a"])}})
        return '<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=2) + "\n</script>"
    s = re.sub(r'<script type="application/ld\+json">([\s\S]*?)</script>', ld, s)
    open(f, "w", encoding="utf-8").write(s); print(page, "bijgewerkt,", n[0], "vragen")
