# Verkstaden

Här finns skripten som ritar bilderna och figurerna i appen. Appen behöver dem inte för att fungera.

- **blender/** ritar världarna, kartans öar och springbanorna med Blender (Python-paketet `bpy` 5.0.1, `numpy`, `scipy`, `numba`, `OpenEXR`, `Pillow`).
  - `prov.sh is 640 12 spel-l` gör en snabb provbild av Isvärlden.
  - `rita.sh` ritar raderna i `ko.txt`, till exempel `is spel-l 2400 16 ljus`, och lägger bild och djup i `fardig/`. De filerna ska till `varld/`.
- **figurer/** gör dinosaurierna, barnets figur, kläderna och sakerna. `node def.mjs` samlar formerna, `python bak.py hero` gör nät, färg och ytstruktur i `ut/`. De filerna ska till `figur/`.
  - `ordform.mjs` har formerna för sakerna i orden, till exempel katten och traktorn. Ytorna står i `sakyta.py`.
- **prov/** startar appen i en osynlig webbläsare (Playwright), spelar igenom den och tar bilder.
  - `node server.mjs 8123` startar appen lokalt.
  - `./testa.sh 8123 ut/t.txt "1194 748 1"` spelar alla spel i alla världar en gång. Varje del ska sluta med `klara 24`.
  - `node foto.mjs ut/foto 320 "=KATT@0.2"` tar en bild av en sak. Sådana bilder ligger i `bild/`.
- **ihop.py** lägger bilderna till varje figur och utsikt i samma fil som siffrorna. En sida på claude.ai får ha högst 512 filer, så kör `python3 ihop.py <kopia av appen>` innan den läggs upp. Kör det på en kopia, inte här.
