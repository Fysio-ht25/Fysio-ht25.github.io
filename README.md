# Fysioplugg – interaktiva studieverktyg, Fysio HT25

En sammanhållen webbplats för alla interaktiva verktyg: lathund, journallexikon och kursverktygen.
Webbplatsen är innehållet i mappen `docs/`. Publiceras på https://fysio-ht25.github.io/
(GitHub Pages: gren `main`, mapp `/docs`).

## Publicera

```
py -X utf8 publicera.py --bygg     bygg alla verktyg, kopiera in, kontrollera, commit + push
py -X utf8 publicera.py            samma utan att bygga om (sidorna är redan byggda)
py -X utf8 publicera.py --torrt    kopiera och kontrollera, visa ändringar; ingen commit
```

Skriptet kopierar bara filerna i mappkartan nedan och stoppar före commit om `docs/` innehåller en
okänd fil, TimeEdit-länken, ett lärarnamn ur TimeEdit, Journalmeningar, Med 1-övningstentan
(riktiga tentafrågor; byggs till `Interaktiva\privat\`) eller registreringsstatus.
Det frågar innan det pushar. Ändras mappkartan, ändra också `KARTA` i skriptet.

Första gången: `git remote add origin https://github.com/fysio-ht25/fysio-ht25.github.io.git`

## Mappkarta: var varje sida kommer ifrån

`publicera.py` gör detta; för hand: bygg verktyget i sin egen mapp och kopiera filerna hit.

| I `docs/` | Kopiera från (under `D:\Fysio`) | Bygg med |
| --- | --- | --- |
| `index.html` | – redigeras för hand, se kommentaren i filen | – |
| `assets/` | – startsidans stil och typsnitt | – |
| `fysio-lathund/index.html` | – skickar gamla länkar till lathundens eget repo vidare till `lathund/`; gäller när det repots Pages är avstängt | – |
| `lathund/index.html` | `Fysioterapi\lathund\index.html` | `py -X utf8 build.py` i `lathund\` |
| `lathund/LICENSE.txt` | `Fysioterapi\lathund\LICENSE` | – |
| `journal/index.html` | `Fysioterapi\Slutenvård\Journal\Journallexikon.html` (byt namn) | `py -X utf8 build.py` i `Journal\` |
| `datum/index.html`, `datum/datum.js` | `Datum\ut\datum\` (båda filerna) | `py -X utf8 build.py` i `Datum\` |
| `kurser/1fy026/*.html` | `Fysioterapi\Fysioterapi 3\Interaktiva\*.html` | `py -X utf8 build.py` i `Interaktiva\` |
| `kurser/1fy027/*.html`, `*.ics` | `Fysioterapi\Slutenvård\Interaktiva\site\` (allt) | `py -X utf8 build.py` i `Interaktiva\bygg\` |
| `kurser/1fy030/*.html` | `Medicin\Medicinska ämnen 1\Revision guides\Interaktiva\webb\*.html` | `py -X utf8 build.py` i `Interaktiva\källa\` |
| `sok/index.html` (**inte publicerad**, se nedan) | `Resources\Söksträng\ut\index.html` | `py -X utf8 build.py` i `Söksträng\` |

Kopiera bara de filer som står här. Kursmapparna innehåller annat som inte ska ut på webben.

## Gemensam design

- **Brödsmulebandet** överst (← Hem › kurs › sida) skrivs in av varje verktygs eget
  byggskript via `brodsmulor.py` i den här mappen. Ändras bandet där, får alla verktyg det vid
  nästa bygge. Länken ”← Hem” är relativ och fungerar lokalt och på webbplatsen.
  Färgen går över hela fönstret, men länken och temaknappen linjerar med sidans innehåll (`--bandw` och
  `--bandg` i verktygets CSS, se `brodsmulor.py`).
- **Ett tema för hela webbplatsen.** Ljust som standard; knappen i bandet växlar till mörkt och valet
  följer med till alla sidor (sparas i webbläsaren som `fysio-tema`). Verktygen har inga egna temaknappar.
- **Inga egna Start-länkar** i verktygen; bandet är navigeringen uppåt.
- KI-plommon, DM Sans, raka hörn, inga skuggor. DM Sans är inbäddat i varje sida (eller ligger i `assets/fonts/`);
  ingen sida hämtar typsnitt från Google.
- **Härnäst** på startsidan läser `datum/datum.js`. Kopiera alltid in en ny `datum.js` efter att Datum byggts.

## Viktiga datum och Härnäst

Ett verktyg för hela webbplatsen (`docs/datum/`) med kommande examinationer, inlämningar,
obligatoriska moment, registreringar och kursstarter i alla pågående och kommande kurser.
Härnäst på startsidan visar de tre närmaste. Byggs i `D:\Fysio\Resources\Datum\`; detaljer i `Datum\README.md`.

- **Källor, i rangordning:** kursens egen datumlista eller Canvas-kalender (kontrollerad) och Ladok
  (studieperiod, registrering) går före TimeEdit. Datum som bara finns i TimeEdit märks *Preliminärt*.
  Säger TimeEdit något annat än kurslistan visas ”Kontrollera” tills skillnaden förts in i `Datum\losta.json`.
- **Bara datum som gäller alla.** Placeringsspecifika datum (KTC, VFU-plats) ligger på kursens egen sida.
- **Bara framåt.** Passerade datum faller bort av sig själva; ”idag / om 7 dagar” räknas fram i webbläsaren.
  Bygg om när datum ändras eller en ny kurs läggs till.
- **Publiceras aldrig:** TimeEdit-länken (`Datum\timeedit.txt`), TimeEdit-cachen, lärarnamn,
  egen registreringsstatus och händelser för kurser som inte står i `Datum\kurser.json`.

**När en ny kurs börjar:** lägg in den i `Datum\kurser.json` (med Ladokdatum), lägg kursens Canvas-kalender
i `Datum\kurser\<KOD>\` när den finns, bygg Datum och kopiera `index.html` och `datum.js` hit.
Får kursen en egen sida: fyll i `href` i `kurser.json`, lägg till kursen på startsidan och i mappkartan ovan.

## Startsidan

**Ordning** (användaren, 2026-12-21). *Verktyg:* det senaste verktyget överst. *Kurser:* tidsordning –
terminsflikarna från vänster (HT26, VT27 …) och kurserna inom en termin efter startdatum, tidigaste först.
Pågående kurs lyfts dessutom upp överst av sig själv.

**Kurser** visas som flikar, en per termin, med **Pågående kurs** överst. Den väljs
automatiskt ur varje kurs period (`data-fran`/`data-till`, Ladokdatum). Kommande kurser utan verktyg står
med `class="kommer"`, utan länk till verktyg men med länk till kurswebben på ki.se.

`docs/index.html` redigeras för hand. Kommentaren högst upp i filen visar hur man lägger till
ett verktyg eller en kurs och hur en avslutad kurs flyttas till Arkiv.

## Ur bruk

`publish.py`, `site.json` och `docs/.genererad` är från den tidigare skriptlösningen och kan tas bort (ersatt av `publicera.py`).
`.claude/launch.json` är en förhandsvisningsserver som jag (Claude) skapade av misstag här; den hör inte till webbplatsen och kan tas bort.
`publish.py` stoppar direkt om den körs.

## Sparad: söksträngsbyggaren (MeSH)

Bygger söksträngar för PubMed med MeSH-termer. Sparas till forskningskurserna (användaren, 2026-12-22);
källan är `Resources\Söksträng\`. Används lokalt: öppna `ut\Söksträngsbyggare.html` (kräver internet).
För att publicera: avkommentera raderna för Söksträng i `KARTA` och `BYGG` i `publicera.py` och lägg
till ett kort på startsidan.

## Nedlagt: Miniverktyg

Sidan med kalkylatorer är nedlagd (användaren, 2026-12-22). `docs/mini/` och `Resources\Miniverktyg\`
ligger kvar tills användaren raderar dem; `PAUSADE` i `publicera.py` gör att `docs/mini/` aldrig laddas upp.
