# Brief: vertaling /sv/ (IT -> SV, Zweeds)

Bron: `docs/review/sv/src/<naam>.txt` (Italiaans, al aangepast aan Zweden: moms 25%, Zweedse marges, "Svezia").
Elke regel is één segment van een webpagina (kop, alinea, knop, alt-tekst, meta). Een zin kan over twee regels lopen
(link of <strong> ertussen); vertaal dan zo dat de twee delen samen een correcte zin vormen.

## Uitvoer
1. `docs/review/sv/sv_deepl/<naam>.txt`: ruwe DeepL-vertaling (translate-text, sourceLang IT, targetLangs ["SV"]).
2. `docs/review/sv/sv/<naam>.txt`: na jouw redactie (DeepL Write ondersteunt geen Zweeds; jij bent hier de eerste redacteur).
Beide bestanden hebben PRECIES evenveel regels als de bron, in dezelfde volgorde.

## Regels
- Regels die beginnen met `@@OVR ` ongewijzigd overnemen. Prefix `LD ` behouden.
- Tekens `✳ `, `✓`, `→`, `·`, `≈`, `€`, `%` behouden. Bedragen exact zoals in de bron (6,95 €, 17,95–19,95 €, 7,41–9,01 €). Getallen nooit veranderen.
- Ongewijzigd: "Mediterrano Pilates", "Ecomtierra Group SL", "REACH", "Pantone", "Calma", "Sol", URL's, e-mail, telefoon, Spaanse kleurnamen van de handdoek (Carbón, Cielo, Niebla, Almendro, Albahaca, Arena, Lavanda, Burdeos e.d.), Engelse trefwoorden in LD-regels, "Tejido".
- Zweeds (Sverige), aanspreekvorm "du/din/ditt/dina" (zoals gebruikelijk in Zweeds B2B), warm, rustig, zakelijk.
- Termen: calze antiscivolo = "halkfria strumpor" (ook "pilatesstrumpor" waar natuurlijk); tumbler termico = "tumbler" (of "termosmugg" in uitleg); tote bag = "tygkasse"; telo = "handduk" ("reformerhandduk"); logo = "logga"; mockup = "mockup"; preventivo = "offert"; IVA = "moms"; IVA esclusa/inclusa = "exkl. moms" / "inkl. moms"; ordine minimo = "minsta order"; spedizione gratuita = "fri frakt"; allieve/allievi = "kunder" (genderneutraal; nooit "elever" of vrouwelijke vormen); studio = "studio" (fysio: "klinik"); reception = "receptionen"; margine = "marginal".
- Getalnotatie zoals de bron (komma als decimaalteken, "€" achter het bedrag met spatie). Procent mag "56 %" of "56%": volg de bron.
- Geen uitroeptekens, geen gedachtestreepjes (— of –) als leesteken in zinnen (een bereik 17,95–19,95 mag), geen superlatieven, geen kortingstaal.

## Werkwijze
- translate-text: bundel opeenvolgende regels met "\n" tot teksten van max. ±4500 tekens; één bundel per aanroep (DeepL Free: max 5000 tekens per aanroep). Splits de uitkomst op "\n". Klopt het aantal regels niet, vertaal die bundel regel voor regel opnieuw.
- Redigeer daarna elke regel naar de termen en stijl hierboven (script + handwerk). Let op Italiaanse resten en vertaalde productnamen.
- Controleer na afloop per bestand: aantal regels gelijk aan de bron, geen lege regels waar de bron tekst heeft, `@@OVR`-regels onveranderd, getallen per regel gelijk aan de bron.
