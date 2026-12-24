#!/bin/bash
# snabbt.sh "värld vy bredd prov [ljus]" ... – ritar en grov version till appen medan kön jobbar
cd "$(dirname "$0")"; for r in "$@"; do set -- $r; n=$1-$2; timeout 170 v/bin/python kor.py $r > logg/snabb-$n.txt 2>&1 && v/bin/python -I packa.py $n 2>&1 | tail -1 | cut -c1-110 || { echo "FEL $n"; grep -v "^00:" logg/snabb-$n.txt | tail -3 | cut -c1-300; }; done
