# Brief: vertaling /pt/ (IT -> PT-PT)

Bron: `docs/review/pt/src/<naam>.txt` (Italiaans, al aangepast aan Portugal: btw 23%, Portugese marges, "Portogallo").
Elke regel is één segment van een webpagina (koptekst, alinea, knoptekst, alt-tekst, meta). Regels hangen soms samen
(een zin kan over twee regels lopen omdat er een link of <strong> tussen zit); vertaal dan zo dat de twee delen na elkaar
nog een correcte zin vormen.

## Uitvoer
1. `docs/review/pt/pt_deepl/<naam>.txt`: ruwe DeepL-vertaling (translate-text, sourceLang IT, targetLangs ["PT-PT"]).
2. `docs/review/pt/pt/<naam>.txt`: na DeepL Write (rephrase-text, targetLang "PT-PT", geen style/tone).
Beide bestanden hebben PRECIES evenveel regels als de bron, in dezelfde volgorde (regel n = vertaling van regel n).

## Regels
- Regels die beginnen met `@@OVR ` ongewijzigd overnemen (niet vertalen).
- Prefix `LD ` behouden (`LD ` + vertaling).
- Tekens als `✳ `, `✓`, `→`, `·`, `€`, `%` behouden. Bedragen precies zoals in de bron (6,95 €, 14,95–17,95 €, 5,20–7,64 €). Getallen nooit veranderen.
- "Mediterrano Pilates", "Ecomtierra Group SL", "REACH", "Pantone", "Calma", "Sol", URL's, e-mailadres, telefoonnummer: ongewijzigd.
- Portugees van Portugal (PT-PT), niet Braziliaans: "o seu estúdio" (formeel, geen "você" uitschrijven, geen "tu"), "equipa", "fatura", "contabilista", "telemóvel", "receção", "stock", "e-mail".
- Termen: mockup = "mockup" (niet "maquete"); calze antiscivolo = "meias antiderrapantes"; tumbler termico = "copo térmico"; telo = "toalha"; tote bag = "tote bag" (vrouwelijk: "a tote bag"); logo = "logótipo"; brand = "marca"; preventivo = "orçamento"; IVA esclusa/inclusa = "IVA não incluído" / "IVA incluído"; allieve/allievi = "alunos" (genderneutraal meervoud, nooit "alunas"); studio = "estúdio" (fisioterapia: "clínica"); ordine minimo = "encomenda mínima"; spedizione gratuita = "envio gratuito".
- Geen uitroeptekens, geen gedachtestreepjes (— of –) als leesteken in zinnen (een bereik als 14,95–17,95 mag), geen superlatieven toevoegen.

## Werkwijze
- translate-text: bundel opeenvolgende regels met "\n" tot teksten van max. ±4500 tekens, max. 50 teksten per aanroep. Splits de uitkomst weer op "\n". Klopt het aantal regels van een bundel niet, vertaal die bundel dan regel voor regel opnieuw.
- rephrase-text: alleen regels van 40+ tekens (kortere regels overnemen uit pt_deepl). Bundel met "\n" tot max. 1900 tekens per tekst. Neem een herschrijving alleen over als getallen, namen, termen hierboven en de betekenis gelijk blijven en het aantal regels klopt; anders de DeepL-regel houden.
- Controleer na afloop per bestand: aantal regels gelijk aan de bron, geen lege regels waar de bron tekst heeft, `@@OVR`-regels onveranderd.
