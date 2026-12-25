# Dinovärlden

Läs- och mattespel på svenska för barn som kan bokstäverna men ännu inte läser. Allt går att göra utan att kunna läsa: rösten säger vad man ska göra, och en hand visar var man trycker.

- Tolv 3D-världar. Varje värld har egna ord, egna spel och en egen dinosaurie att kläcka.
- Sex stopp i varje värld, läsning och matte om vartannat. En ny värld öppnas när alla sex är klara.
- Varje stopp går att spela tre varv. Andra och tredje varvet är lite svårare.
- Det går inte att misslyckas. Efter ett fel svar blir uppgiften lättare.

## Starta

Sidan behöver en webbserver, till exempel `python3 -m http.server` i den här mappen. Öppna sedan `http://localhost:8000`. Webbläsaren behöver WebGL 2.

## Filer

| Fil | Innehåll |
| --- | --- |
| `js/data.js` | Ord, världar, sagor och repliker. Ändra här för att byta innehåll. |
| `js/spel-las.js`, `js/spel-mat.js` | Läs- och mattespelen |
| `js/app.js` | Start, karta, världar, garderob, dinopark, räknare och vuxensida |
| `js/motor.js`, `js/lera.js`, `js/varldar.js`, `js/figurer.js`, `js/ting.js` | Grafiken |
| `js/spara.js` | Sparar framstegen |
| `js/paket.js` | Hämtar bilderna till figurer och utsikter, från egna filer eller ur en ihoplagd fil |
| `varld/` | Världarna och kartorna: ritade bilder med djup, så att de rör sig lite när kameran gör det. Saknas de byggs världen i webbläsaren. |
| `figur/` | Dinosaurierna, barnets figur, kläderna och sakerna: nät, färg och ytstruktur. |
| `bild/` | Små bilder av sakerna, till korten. |
| `modell/` | Färdigräknade 3D-modeller. Saknas de räknas de ut i webbläsaren. |
| `verkstad/` | Skripten som ritade världarna och figurerna. Appen behöver dem inte. |
| `ljud/` | Inspelat tal. Saknas ett klipp läser enhetens egen röst. |

Barnets namn läses från `jag.js`, som med flit inte ligger här. Utan den heter barnet Mio i spelet.

Licenser för sådant andra har gjort står i `LICENSER.md`.
