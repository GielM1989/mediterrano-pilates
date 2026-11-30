# Brief: feiten-, cijfer- en wetcheck /pt/

Bestanden: `docs/review/pt/review/<pagina>.txt` (Portugees, genummerd) en `<pagina>.it.txt` (Italiaanse bron, zelfde nummering,
al aangepast aan Portugal). De Italiaanse sectie is eerder volledig op feiten gecontroleerd; die is de referentie.

Controleer:
1. **Betekenis:** zegt de Portugese regel hetzelfde als de Italiaanse? Niets weggelaten (bijv. "en buiten Europa", "nooit bedrukt",
   "kosteloos opnieuw"), niets toegevoegd, geen omgedraaide betekenis, geen nieuwe claims, superlatieven of kortingstaal.
2. **Cijfers:** alle bedragen en percentages kloppen met `docs/review/pt/MARGES.md` (btw 23%). Meld elk afwijkend getal.
3. **Portugal-specifiek:** regels waar de Italiaanse bron niet overeenkomt (ze zijn bewust in het Portugees herschreven: btw-uitleg,
   fysio-regels, juridische pagina). Controleer of deze verwijzingen kloppen en actueel zijn (zoek op het web):
   - Decreto-Lei n.º 7/2004 (omzetting richtlijn 2000/31/EG);
   - artigo 5.º da Lei n.º 41/2004 (cookies), gewijzigd door Lei n.º 46/2012; CNPD (cnpd.pt) als toezichthouder;
   - Decreto-Lei n.º 238/2015 (publicidade em saúde), toezicht door de ERS; Ordem dos Fisioterapeutas;
   - artigo 53.º do Código do IVA (vrijstellingsregeling), autoliquidação / inversão do sujeito passivo bij intracommunautaire levering;
   - btw-tarief 23% (continentaal Portugal) en of het verstandig is Madeira/Azoren (lagere tarieven) apart te noemen.
   - zorgdiensten zijn in Portugal btw-vrij, verkoop van producten niet.
4. **Merk/feiten:** geen klanten, testimonials of aantallen studio's; mockup gratis binnen 24 uur; minimum 50 paar sokken en 50 tote bags;
   levertijd ±4 weken na goedkeuring offerte en betaling; gratis verzending in heel Europa; daarbuiten op offerte; bedrijf Ecomtierra Group SL, Valencia.

Lever een JSON-bestand (pad in je opdracht): lijst van
`{"page": "...", "line": n, "old": "<exact stuk uit de PT-regel>", "new": "<voorstel, Portugees>", "why": "<NL>", "severity": "hoog|middel|laag"}`.
Voor wettelijke punten zonder concrete tekstwijziging: `old` = "" en leg het uit in `why` (met bron-URL).
Houd je aan de huisstijl: PT-PT formeel ("o seu"), geen uitroeptekens, geen gedachtestreepjes, "alunos", "mockup", "logótipo".
