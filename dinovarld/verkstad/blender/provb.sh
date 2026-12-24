#!/bin/bash
# provb.sh bredd prov namn... – provbilder av banans delar (isvag, issida, isting ...)
cd "$(dirname "$0")"; b=$1; p=$2; shift 2; for n in "$@"; do timeout 170 v/bin/python kor.py bana $n-l $b $p prov-bana-$n > logg/prov-bana-$n.txt 2>&1 || { echo "FEL $n"; grep -v "^00:" logg/prov-bana-$n.txt | tail -4 | cut -c1-300; continue; }; grep RITAD logg/prov-bana-$n.txt; v/bin/python -I packa_o.py prov-bana-$n ut/bana-$n.png; done
