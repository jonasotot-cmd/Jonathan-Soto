#!/usr/bin/env python3
"""ihop.py <kopia av appen>: lägger bilderna till varje figur och utsikt i samma fil som siffrorna.

En sida på claude.ai får ha högst 512 filer. Kör skriptet på en kopia, inte på mappen här:
appen klarar båda sätten (js/paket.js), och här är det lättare att titta på bilderna när de ligger för sig.
"""
import base64, json, os, sys


def lagg_ihop(fil, bilder):
    with open(fil, encoding='utf-8') as f:
        j = json.load(f)
    j['bilder'] = {}
    for k, b in bilder.items():
        with open(b, 'rb') as f:
            j['bilder'][k] = base64.b64encode(f.read()).decode()
    with open(fil, 'w', encoding='utf-8') as f:
        json.dump(j, f, ensure_ascii=False, separators=(',', ':'))
    for b in bilder.values():
        os.remove(b)


def main(app):
    if os.path.exists(os.path.join(app, 'verkstad')):
        sys.exit('Det här ser ut som originalet. Gör en kopia utan verkstad/ först.')
    n = 0
    for mapp, namn in (('figur', lambda i: {k: f'{i}-{k}.webp' for k in 'fnm'}), ('varld', lambda i: {'b': f'{i}.webp'})):
        d = os.path.join(app, mapp)
        for fil in sorted(f for f in os.listdir(d) if f.endswith('.json')):
            bilder = {k: os.path.join(d, b) for k, b in namn(fil[:-5]).items() if os.path.exists(os.path.join(d, b))}
            if bilder:
                lagg_ihop(os.path.join(d, fil), bilder)
                n += 1
    print(n, 'ihoplagda,', sum(len(l) for _, _, l in os.walk(app)), 'filer i allt')


if __name__ == '__main__':
    main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
