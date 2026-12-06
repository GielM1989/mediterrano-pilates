# Brief: feiten-, cijfer- en wetcheck /sv/

Bestanden: `docs/review/sv/review/<pagina>.txt` (Zweeds, genummerd) en `<pagina>.it.txt` (Italiaanse bron, zelfde nummering,
al aangepast aan Zweden). De Italiaanse sectie is eerder volledig op feiten gecontroleerd; die is de referentie.

Controleer:
1. **Betekenis:** zegt de Zweedse regel hetzelfde als de Italiaanse? Niets weggelaten (bijv. "en buiten Europa", "nooit bedrukt",
   "kosteloos opnieuw"), niets toegevoegd, geen omgedraaide betekenis, geen nieuwe claims, superlatieven of kortingstaal.
2. **Cijfers:** alle bedragen en percentages kloppen met `docs/review/sv/MARGES.md` (moms 25%). Meld elk afwijkend getal.
3. **Zweden-specifiek:** regels waar de Italiaanse bron niet overeenkomt, zijn bewust in het Zweeds herschreven (btw-uitleg,
   fysio-regels, juridische pagina). Controleer of deze verwijzingen kloppen en actueel zijn (zoek op het web, noem de bron-URL):
   - lag (2002:562) om elektronisk handel (omzetting richtlijn 2000/31/EG);
   - 9 kap. 28 § lag (2022:482) om elektronisk kommunikation (cookies); toezicht PTS voor cookies, IMY voor GDPR; is het juist IMY als klachtinstantie te noemen?
   - fysioterapeut als legitimationsyrke; patientsäkerhetslagen (2010:659); IVO als toezichthouder; marknadsföringslagen (2008:486);
     professionsförbundet Fysioterapeuterna en hun etiska regler;
   - omvänd skattskyldighet bij intracommunautaire levering; vrijstelling kleine ondernemers (momsbefrielse, huidige drempel);
     zorgdiensten momsvrij in Zweden, verkoop van producten 25%;
   - btw-tarief 25%.
4. **Merk/feiten:** geen klanten, testimonials of aantallen studio's; mockup gratis binnen 24 uur; minimum 50 paar sokken en 50 tygkassar;
   levertijd ±4 weken na goedkeuring offerte en betaling; gratis verzending in heel Europa; daarbuiten op offerte; Ecomtierra Group SL, Valencia.

Lever een JSON-bestand (pad in je opdracht): lijst van
`{"page": "...", "line": n, "old": "<exact stuk uit de SV-regel>", "new": "<voorstel, Zweeds>", "why": "<NL>", "severity": "hoog|middel|laag"}`.
Voor wettelijke punten zonder concrete tekstwijziging: `old` = "" en uitleg in `why` (met bron-URL).
Huisstijl: Zweeds "du", geen uitroeptekens, geen gedachtestreepjes, "kunder", "produkter med logga".
