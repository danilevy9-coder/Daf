#!/bin/sh
# usage: fetch_scans.sh <dir>  — downloads the Romm Vilna page images Sefaria publishes, for checking the layout
cd "$1" || exit 1
for d in $(seq 2 82); do for s in a b; do
  [ -s "$d$s.jpg" ] || curl -sL -m 60 -o "$d$s.jpg" "https://manuscripts.sefaria.org/vilna-romm/Kiddushin_$d$s.jpg"
  sleep 0.3
done; done
echo done
