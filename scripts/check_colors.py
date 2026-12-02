# usage: check_colors.py <page> ...  — checks that every colour anchor is found, without writing anything
import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build'))
import layout as LY, colors as CL
LY.setsizes([f"{d}{s}" for d in range(2,83) for s in "ab"])
bad=0
for p in sys.argv[1:]:
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','colors',p+'.txt')
    if not os.path.exists(f): print(p,'no file'); continue
    L=LY.layout(p)
    try: used=CL.apply(L['lines'],f); print(p,'ok',len(open(f).read().splitlines()),'segments')
    except SystemExit as e: print(p,'ERROR',e); bad+=1
sys.exit(1 if bad else 0)
