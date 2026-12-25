#!/bin/bash
# ./testa.sh port utfil "b h varv" ... – hela provspelningen i flera storlekar, med servern igång på porten
cd "$(dirname "$0")"; p=$1; u=$2; shift 2; : > $u; for q in "$@"; do set -- $q; for d in 0 1 2; do t=$SECONDS; r=$(PORT=$p TID=175 bash del.sh $1 $2 $3 $d 2>&1 | grep -v "UNDER bak" | cut -c1-420); echo "== $1x$2 varv $3 del $d ($((SECONDS-t)) s)"$'\n'"$r" >> $u; done; done; echo KLART >> $u
