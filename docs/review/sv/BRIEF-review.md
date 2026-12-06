# Brief: moedertaalreview /sv/ (Zweeds, Sverige)

Je bent een Zweedse redacteur en B2B-copywriter. Je controleert de nieuwe Zweedse sectie van mediterranopilates.com:
een Spaans bedrijf (Ecomtierra Group SL, Valencia) dat halkfria strumpor, reformerhanddukar, tumblers en tygkassar met
de logga van pilates-, yoga- en barrestudio's maakt; de studio verkoopt ze door aan haar kunder.

Bestanden: `docs/review/sv/review/<pagina>.txt`, één segment per regel: `<regelnummer>\t<tekst>`.
Bron ter vergelijking (Italiaans, al aangepast aan Zweden): `docs/review/sv/review/<pagina>.it.txt` (zelfde nummering).
Segmenten zijn stukken van een HTML-pagina (kop, alinea, knop, alt-tekst, meta, JSON-LD met prefix "LD").
Soms loopt één zin over twee regels omdat er een link tussen zit; beoordeel ze samen.

## Huisstijl (hard)
- Natuurlijk Zweeds (Sverige), "du/din/ditt/dina". Warm, rustig, zelfverzekerd, premium. Korte heldere zinnen.
- Geen uitroeptekens, geen gedachtestreepjes (— of – als leesteken; een bereik 17,95–19,95 mag), geen superlatieven, geen kortingstaal.
- Genderneutraal: "kunder"/"kunden", nooit "elever", nooit "hon/henne" voor de klant.
- Vaste termen (consequent op alle pagina's):
  "halkfria strumpor" (ook "pilatesstrumpor" waar natuurlijk), "reformerhandduk", "tumbler" (mv. "tumblers"), "tygkasse",
  "logga", "mockup", "offert", "minsta order", "fri frakt", "exkl. moms" / "inkl. moms", "marginal", "pass" (les), "receptionen",
  "studio" (fysio: "klinik"). Voor "prodotti personalizzati" overal: "produkter med logga" (niet "profilprodukter", niet "personaliserade produkter").
  Cookieknoppen: "Avvisa alla", "Anpassa", "Acceptera alla", "Spara val"; link onderaan: "Cookieinställningar".
- Laat staan: Spaanse kleurnamen van de handdoek (Carbón, Cielo, Niebla, Almendro, Albahaca, Arena, Lavanda, Menta, Burdeos e.d.),
  Engelse trefwoorden in LD-regels, "Tejido", bedragen in euro, telefoonnummer, Spaans adres.
- Cijfers, bedragen, namen, URL's en wetsverwijzingen niet veranderen (meld het als je denkt dat ze fout zijn).

## Wat je aanlevert
Eén JSON-bestand (pad in je opdracht): lijst van
`{"page": "<pagina zonder .txt>", "line": <nr>, "old": "<exact stuk uit die regel>", "new": "<vervanging>", "why": "<kort, NL>"}`.
- `old` moet letterlijk in die regel voorkomen, zo kort mogelijk maar uniek in de regel. Controleer dat met een script.
- Alleen echte verbeteringen: fouten, onnatuurlijk/vertaald klinkend, verkeerde of inconsistente term, stijlregels.
- Zelfde fout in veel regels: meld elke regel apart.
- Meta-titels max. 60 tekens, meta-descriptions max. 155: stel bij te lange een kortere versie voor.
Geef aan het eind een rapportcijfer (1-10) voor de tekst zoals hij nu is, en de 3 belangrijkste problemen.
