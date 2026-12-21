#!/bin/bash
# pub.sh <slug> "<Name>" : check, rebuild, compare words with HEAD, commit and push one masechta after its colours were read
set -e
s=$1; name=$2; cd /home/claude/site
bad=$(python3 scripts/check_colors.py $s $(ls colors/$s | sed 's/.txt//') | grep -v " ok " || true)
if [ -n "$bad" ]; then echo "COLOUR CHECK FAILED"; echo "$bad" | head; exit 1; fi
NOSTUDY=1 python3 -I build/make.py public $s 2>&1 | grep -c ": wrote" || true
node web/prerender.mjs --stamp 2>&1 | tail -1
python3 -I - $s <<'PY'
import json,subprocess,glob,sys
s=sys.argv[1]
def key(d): return ([(l.get('k'),l.get('x'),l.get('y'),l.get('w'),''.join(x[1] for x in l.get('r',[]))) for l in d.get('lines',[])], d.get('h'), d.get('bigs'), d.get('cws'), d.get('box'))
n=ch=0
for f in sorted(glob.glob(f'public/data/{s}/*.json')):
    if f.endswith('index.json'): continue
    r=subprocess.run(['git','show','HEAD:'+f],capture_output=True,text=True)
    if r.returncode: continue
    n+=1; ch+=key(json.loads(r.stdout))!=key(json.load(open(f)))
print('pages',n,'text/geometry changed',ch)
if ch: sys.exit(1)
PY
git add -A colors/$s public web/lastmod.json
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$name: colours read page by page

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_019eALA2Yh2isL6n3AAcXwNc" && git push -q origin main && git log --oneline -1
