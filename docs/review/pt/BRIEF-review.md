# Brief: moedertaalreview /pt/ (Portugees van Portugal)

Je bent een Portugese (PT-PT) redacteur en B2B-copywriter. Je controleert de nieuwe Portugese sectie van
mediterranopilates.com: een Spaans bedrijf (Ecomtierra Group SL, Valencia) dat sokken met grip, reformer-handdoeken,
thermische bekers en tote bags met het logo van pilates-, yoga- en barrestudio's maakt, die de studio doorverkoopt.

Bestanden: `docs/review/pt/review/<pagina>.txt`, één segment per regel: `<regelnummer>\t<tekst>`.
Bron ter vergelijking (Italiaans, al aangepast aan Portugal): `docs/review/pt/review/<pagina>.it.txt` (zelfde nummering).
Segmenten zijn stukken van een HTML-pagina (kop, alinea, knop, alt-tekst, meta, JSON-LD met prefix "LD").
Soms loopt één zin over twee regels omdat er een link tussen zit; beoordeel ze dan samen.

## Huisstijl (hard)
- PT-PT, niet Braziliaans. Formeel-neutraal: "o seu estúdio", werkwoord in de 3e persoon; geen "você" uitgeschreven, geen "tu".
- Warm, rustig, zelfverzekerd, premium. Geen uitroeptekens, geen gedachtestreepjes (— of – als leesteken; een bereik 14,95–17,95 mag),
  geen superlatieven, geen kortingstaal.
- Genderneutraal: "alunos" als algemeen meervoud is goed; nooit "alunas".
- Vaste termen: "meias antiderrapantes" (ook "meias de pilates" waar natuurlijk), "toalha para reformer", "copo térmico",
  "a tote bag", "logótipo", "mockup" (niet "maquete"), "orçamento", "encomenda mínima", "envio gratuito",
  "IVA não incluído" / "IVA incluído", "estúdio", bij fysio "clínica".
- Cijfers, bedragen, namen, URL's en wetsverwijzingen niet veranderen (meld het als je denkt dat ze fout zijn).

## Wat je aanlevert
Eén JSON-bestand (pad staat in je opdracht): een lijst van objecten
`{"page": "<pagina zonder .txt>", "line": <nr>, "old": "<exact stuk uit die regel>", "new": "<vervanging>", "why": "<kort, NL>"}`.
- `old` moet letterlijk in die regel voorkomen en zo kort mogelijk zijn (maar uniek in de regel).
- Alleen echte verbeteringen: fouten, Braziliaans, onnatuurlijk/vertaald klinkend, verkeerde term, inconsistentie, stijlregels.
- Zelfde fout in veel regels: meld elke regel apart (geen "overal").
- Geen herschrijvingen uit smaak. Liever 150 precieze correcties dan 30 vage.
Geef aan het eind een rapportcijfer (1-10) voor de tekst zoals hij nu is, en de 3 belangrijkste problemen.
