#!/bin/bash
# Ritkön: tar en rad i taget ur ko.txt ("värld vy bredd prov [ljus]"), ritar, packar och lägger i fardig/. Slutar själv när kön är tom, när filen "stopp" finns eller efter 105 minuter.
cd "$(dirname "$0")"; touch ko.txt klart.txt; while [ ! -f stopp ] && [ $SECONDS -lt 6300 ]; do r=$(head -1 ko.txt); [ -z "$r" ] && break; sed -i 1d ko.txt; echo "$r" > pagar.txt; set -- $r; n=$1-$2; t=$SECONDS
nice -n 12 timeout 1500 v/bin/python kor.py $r > logg/$n.txt 2>&1 && nice -n 12 v/bin/python -I packa.py $n >> logg/$n.txt 2>&1 && echo "$n klar $((SECONDS - t)) s: $(tail -1 logg/$n.txt)" >> klart.txt || echo "$n FEL $(grep -v '^00:' logg/$n.txt | tail -2 | tr '\n' ' ')" >> klart.txt; rm -f pagar.txt; done; echo "Kvar i kön: $(grep -c . ko.txt)"
