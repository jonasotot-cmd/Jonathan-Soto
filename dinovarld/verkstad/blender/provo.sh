#!/bin/bash
# provo.sh bredd prov vy... – snabba provbilder av öarna
cd "$(dirname "$0")"; b=$1; p=$2; shift 2; for vy in "$@"; do timeout 170 v/bin/python kor.py oar $vy-l $b $p prov-oar-$vy > logg/prov-oar-$vy.txt 2>&1 || { echo "FEL $vy"; grep -v "^00:" logg/prov-oar-$vy.txt | tail -6 | cut -c1-300; continue; }; grep "RITAD" logg/prov-oar-$vy.txt; v/bin/python -I packa_o.py prov-oar-$vy ut/oar-$vy.png; done
