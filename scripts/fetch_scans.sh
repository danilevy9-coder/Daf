#!/bin/sh
# usage: fetch_scans.sh <Sefaria name> <dir> <last daf>   e.g. fetch_scans.sh Gittin scans/gittin 90
# Downloads the Romm Vilna page images Sefaria publishes, for checking the layout by eye (not committed).
mkdir -p "$2" && cd "$2" || exit 1
for d in $(seq 2 "$3"); do for s in a b; do
  [ -s "$d$s.jpg" ] || curl -sL -m 60 -o "$d$s.jpg" "https://manuscripts.sefaria.org/vilna-romm/$1_$d$s.jpg"
  sleep 0.3
done; done
echo done
