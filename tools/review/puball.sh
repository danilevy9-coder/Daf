#!/bin/bash
# puball.sh "<message>" : check, rebuild, compare and publish every masechta whose colour files differ from HEAD
set -e
msg=$1; cd /home/claude/site
slugs=$(git status --short colors | awk '{print $2}' | cut -d/ -f2 | sort -u)
for s in $slugs; do
  pages=$(git status --short colors/$s | awk '{print $2}' | xargs -n1 basename | sed 's/.txt//')
  bad=$(python3 scripts/check_colors.py $s $pages | grep -v " ok " || true)
  if [ -n "$bad" ]; then echo "COLOUR CHECK FAILED $s"; echo "$bad" | head; exit 1; fi
  NOSTUDY=1 python3 -I build/make.py public $s >/dev/null 2>&1
  echo built $s
done
node web/prerender.mjs --stamp 2>&1 | tail -1
python3 -I - $slugs <<'PY'
import json,subprocess,glob,sys
def key(d): return ([(l.get('k'),l.get('x'),l.get('y'),l.get('w'),''.join(x[1] for x in l.get('r',[]))) for l in d.get('lines',[])], d.get('h'), d.get('bigs'), d.get('cws'), d.get('box'))
n=ch=0
for s in sys.argv[1:]:
  for f in sorted(glob.glob(f'public/data/{s}/*.json')):
    if f.endswith('index.json'): continue
    r=subprocess.run(['git','show','HEAD:'+f],capture_output=True,text=True)
    if r.returncode: continue
    n+=1; ch+=key(json.loads(r.stdout))!=key(json.load(open(f)))
print('pages',n,'text/geometry changed',ch)
if ch: sys.exit(1)
PY
git add -A colors public web/lastmod.json
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$msg

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019eALA2Yh2isL6n3AAcXwNc" && git push -q origin main && git log --oneline -1
echo DONE
