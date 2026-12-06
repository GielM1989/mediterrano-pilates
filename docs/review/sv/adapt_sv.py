#!/usr/bin/env python3
"""Stap 1 voor /sv/: maakt van de Italiaanse segmenten (segs/) een Italiaanse brontekst over Zweden (src/),
klaar voor DeepL IT -> SV. Cijfers volgen de Zweedse moms (25%) en de Noord-Europese adviesprijs (17,95–19,95 €); zie MARGES.md.
Segmenten die inhoudelijk anders zijn voor Zweden (btw, zorgregels, juridisch) krijgen een Zweedse tekst
uit OVR en worden niet vertaald (regel '@@OVR n@@' in src/)."""
import os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))

NUM = [  # Italiaans (22%, advies 14,95–17,95) -> Zweeds (25%, advies 17,95–19,95)
    ("14,95–17,95", "17,95–19,95"),
    ("5,30–7,76", "7,41–9,01"), ("43–53%", "52–56%"), ("265–388", "371–451"),
    ("Fino al 54%", "Fino al 56%"), ("44–54%", "43–56%"), ("tra il 39 e il 54%", "tra il 38 e il 56%"),
    ("7,76 €", "9,01 €"), ("7,76 euro", "9,01 euro"), ("a 17,95 euro", "a 19,95 euro"), ("(53%)", "(56%)"), ("53 per cento", "56 per cento"),
    ("8,67", "8,20"), ("(44%)", "(43%)"), ("il 44%", "il 43%"),
    ("4,80–8,90", "4,51–8,51"), ("39–54%", "38–53%"),
    ("circa 8,50 €", "circa 8,01 €"), ("circa 9,50 €", "circa 9,01 €"), ("circa 10,00 €", "circa 9,51 €"),
    ("≈8,50 € (42%)", "≈8,01 € (40%)"), ("8,50 € di margine", "8,01 € di margine"), ("(circa il 42%)", "(circa il 40%)"),
    ("3,24 €", "3,99 €"), ("14,71 €", "15,96 €"), ("161,84 €", "199,50 €"), ("735,66 €", "798,00 €"), ("388,16 €", "450,50 €"), ("897,50 €", "997,50 €"),
    ("310 €", "360 €"), ("3.725 €", "4 325 €"),
    ("22%", "25%"), ("22 %", "25 %"),
]
STANDALONE = [(re.compile(r"(?<![–\d,])17,95(\s|&nbsp;)?€"), "19,95 €")]  # voorbeeldprijs sokken (na de bandbreedte)
TXT = [
    ("Italia e Svizzera comprese", "Svezia compresa"), ("Italia compresa", "Svezia compresa"),
    ("in Italia, in Svizzera e nel resto d'Europa", "in Svezia, nei paesi nordici e nel resto d'Europa"),
    ("Spedite in Italia e in Svizzera?", "Spedite in Svezia?"),
    ("in Italia e in Svizzera", "in Svezia"), ("come in Svizzera", "come in Norvegia"),
    ("l'IVA italiana", "l'IVA svedese"), ("studio italiano", "studio svedese"),
    ("esempio, Italia,", "esempio, Svezia,"), ("Italia · Milano", "Svezia · Stoccolma"),
    ("Esempio di margine per l'Italia", "Esempio di margine per la Svezia"),
    ("in Italia", "in Svezia"),
]

OVR = {
 "Mediterrano Pilates fattura dalla Spagna. Se il tuo studio ha una partita IVA attiva nel VIES":
 "Mediterrano Pilates fakturerar från Spanien. Om din studio har ett giltigt momsregistreringsnummer i VIES utfärdas fakturan utan moms, som en gemenskapsintern varuleverans, och du redovisar själv den svenska momsen (omvänd skattskyldighet, reverse charge). Utan ett giltigt momsregistreringsnummer i VIES, till exempel om din verksamhet är momsbefriad, innehåller fakturan moms: normalt spansk moms, eller svensk moms när EU:s regler för distansförsäljning kräver det. Vi anger den exakta hanteringen i offerten; i särskilda fall kan du stämma av med din redovisningskonsult. Vid leveranser utanför EU, till exempel till Norge, Schweiz eller Storbritannien, utfärdas fakturan utan moms: importmoms, eventuella tullavgifter och förtullningskostnader betalas alltid av mottagaren.",
 "Come funziona l'IVA per uno studio italiano?": "Hur fungerar momsen för en studio i Sverige?",
 "In Italia la comunicazione di un professionista sanitario":
 "I Sverige är fysioterapeut ett legitimationsyrke. Vården ska bedrivas i enlighet med vetenskap och beprövad erfarenhet enligt patientsäkerhetslagen (2010:659) och står under tillsyn av Inspektionen för vård och omsorg (IVO). Marknadsföring omfattas dessutom av marknadsföringslagen (2008:486), och professionsförbundet Fysioterapeuterna har egna etiska regler. Reglerna ska framför allt förhindra att en produkt tillskrivs hälsoeffekter utan grund och att patienter lockas eller binds med erbjudanden.",
 "Per quanto ne sappiamo e in termini generali, vendere una calza antiscivolo":
 "Så vitt vi vet, och i allmänna termer, omfattas försäljning av halkfria strumpor, en tumbler eller en tygkasse med klinikens logga inte av detta: det är försäljning av en vardagsprodukt, precis som i en pilatesstudio eller en butik. Det är inte marknadsföring av en behandling och inte ett erbjudande kopplat till ett besök. Stäm ändå av med ditt professionsförbund och din redovisningskonsult: försäljning av produkter är en kommersiell verksamhet, skild från hälso- och sjukvården, och beläggs med 25 % moms.",
 "È una nostra interpretazione, rivista a novembre 2026":
 "Det här är vår tolkning, granskad i december 2026. Reglerna kan ändras och skiljer sig mellan länder: i Sverige och i Spanien har kommunikation från vårdpersonal egna regler. Stäm av med ditt professionsförbund att upplägget stämmer med de etiska reglerna innan du berättar om försäljningen. Mer information i vår",
 "Informazioni fornite ai sensi dell'articolo 10 della legge spagnola 34/2002":
 "Information enligt artikel 10 i den spanska lagen 34/2002 (LSSI-CE), som genomför direktiv 2000/31/EG om elektronisk handel (i Sverige genomfört genom lagen (2002:562) om elektronisk handel och andra informationssamhällets tjänster)",
 "Mediterrano Pilates è un marchio di Ecomtierra Group SL. Lavoriamo dalla Spagna e forniamo prodotti personalizzati a clienti professionali":
 "Mediterrano Pilates är ett varumärke som tillhör Ecomtierra Group SL. Vi arbetar från Spanien och levererar produkter med logga till yrkeskunder (pilates-, yoga- och barrestudior samt fysioterapikliniker) i Sverige, i övriga Europa och utanför Europa.",
 "Se ritieni che i tuoi diritti non siano rispettati, puoi proporre reclamo":
 "Om du anser att dina rättigheter inte respekteras kan du lämna klagomål till valfri tillsynsmyndighet, särskilt Agencia Española de Protección de Datos (AEPD, aepd.es), som är behörig för Ecomtierra Group SL, eller till myndigheten i ditt land: i Sverige Integritetsskyddsmyndigheten (IMY, imy.se).",
 "Ai sensi dell'articolo 122 del Codice in materia di protezione dei dati personali":
 "Enligt 9 kap. 28 § lagen (2022:482) om elektronisk kommunikation och dataskyddsförordningen (GDPR)",
 "Le presenti condizioni sono disponibili in italiano":
 "Dessa villkor finns på svenska, spanska, engelska, tyska, nederländska, franska, italienska och portugisiska. Vid avvikelser gäller den spanska versionen.",
}

def adapt(line):
    for k, v in OVR.items():
        body = line[3:] if line.startswith("LD ") else line
        if body.startswith(k):
            return None, v
    out = line
    for a, b in NUM:
        out = out.replace(a, b)
    for rx, b in STANDALONE:
        out = rx.sub(b, out)
    for a, b in TXT:
        out = out.replace(a, b)
    return out, None

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "src"), exist_ok=True)
    ovr_map, n_ovr, n_chg = {}, 0, 0
    for f in sorted(os.listdir(os.path.join(HERE, "segs"))):
        lines = open(os.path.join(HERE, "segs", f), encoding="utf-8").read().rstrip("\n").split("\n")
        out = []
        for i, l in enumerate(lines):
            a, o = adapt(l)
            if o is not None:
                key = f"{f[:-4]}:{i+1}"; ovr_map[key] = ("LD " if l.startswith("LD ") else "") + o
                out.append(f"@@OVR {key}@@"); n_ovr += 1
            else:
                out.append(a); n_chg += a != l
        open(os.path.join(HERE, "src", f), "w", encoding="utf-8").write("\n".join(out) + "\n")
    json.dump(ovr_map, open(os.path.join(HERE, "overrides.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("overrides", n_ovr, "aangepast", n_chg)
    rest = []
    for f in sorted(os.listdir(os.path.join(HERE, "src"))):
        for i, l in enumerate(open(os.path.join(HERE, "src", f), encoding="utf-8")):
            if re.search(r"Itali|Svizzer|Milano|commercialist|Garante|\b22\s?%|7,76|5,30|8,67|14,95–17,95|4,80|8,50|388|265", l):
                rest.append(f"{f}:{i+1}: {l[:160].rstrip()}")
    print("\n".join(rest))
