#!/bin/bash
# del.sh bredd höjd varv del(0|1|2) [slump]: en tredjedel av appen (4 världar) i fyra processer, med kontroll av att allt syns
cd "$(dirname "$0")"; V=(ang hav vulkan is bond godis stad djungel spok grotta rymd slott); mkdir -p ut/syn
i=0; L=("" "" "" ""); for w in $(seq $(($4*4)) $(($4*4+3))); do for j in 0 1 2 3 4 5; do k=$((i%4)); L[$k]="${L[$k]}[\"${V[$w]}\",$j,$3,0],"; i=$((i+1)); done; done
for k in 0 1 2 3; do KOLL=1 timeout ${TID:-59} node prov.mjs $1 $2 "[${L[$k]%,}]" "" ${PORT:-8123} ${5:-0} > ut/syn/$1-$3-$4-$k.txt 2>&1 & done; wait
cat ut/syn/$1-$3-$4-?.txt | python3 -c "
import sys,json
n=0
for l in sys.stdin:
    try: d=json.loads(l)
    except Exception: print(l.strip()[:300]); continue
    if not isinstance(d,dict): print(d); continue
    n+=bool(d.get('klar'))
    x={k:d[k] for k in ('nan','kras','ute','tyst','syn','vrid') if k in d}
    if x or not d.get('klar'): print(d['v'],d['s'],'varv',d['n'],'' if d.get('klar') else 'INTE KLAR',json.dumps(x,ensure_ascii=False)[:700])
print('klara',n)"
