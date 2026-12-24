# Verkstaden

Här finns skripten som ritar bilderna och figurerna i appen. Appen behöver dem inte för att fungera.

- **blender/** ritar världarna, kartans öar och springbanorna med Blender (Python-paketet `bpy` 5.0.1, `numpy`, `scipy`, `numba`, `OpenEXR`, `Pillow`).
  - `prov.sh is 640 12 spel-l` gör en snabb provbild av Isvärlden.
  - `rita.sh` ritar raderna i `ko.txt`, till exempel `is spel-l 2400 16 ljus`, och lägger bild och djup i `fardig/`. De filerna ska till `varld/`.
- **figurer/** gör dinosaurierna, barnets figur, kläderna och sakerna. `node def.mjs` samlar formerna, `python bak.py hero` gör nät, färg och ytstruktur i `ut/`. De filerna ska till `figur/`.
