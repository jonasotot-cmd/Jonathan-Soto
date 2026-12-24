#!/bin/bash
# prov.sh värld vy bredd prov ... – snabb provbild till ut/, flera par "vy" efter varandra
cd "$(dirname "$0")"; v=$1; b=$2; p=$3; shift 3; for vy in "$@"; do timeout 170 v/bin/python kor.py $v $vy $b $p prov-$v-$vy > logg/prov-$v-$vy.txt 2>&1 || { grep -v "^00:" logg/prov-$v-$vy.txt | tail -8; continue; }; grep "RITAD" logg/prov-$v-$vy.txt; v/bin/python -I visa.py prov-$v-$vy; done
