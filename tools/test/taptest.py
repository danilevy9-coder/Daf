import asyncio,json,sys
from playwright.async_api import async_playwright
import os
PORT='8765'; SLUG=sys.argv[1]; STEP=int(os.environ.get('STEP','1'))
FIT='''()=>{let n=0,mn=1,over=0;document.querySelectorAll('.ln').forEach(d=>{const s=d.firstElementChild;if(!s)return;const m=/scaleX\\(([\\d.]+)\\)/.exec(s.style.transform||'');if(m){const v=parseFloat(m[1]);if(v<0.88)n++;mn=Math.min(mn,v)}const r=s.getBoundingClientRect(),q=d.getBoundingClientRect();if(r.width>q.width+1.5)over++;});return [n,Math.round(mn*1000)/1000,over,document.querySelectorAll('.ln').length]}'''
TAP='''()=>{let n=0,nosheet=0,refs=0,empty=0;document.querySelectorAll('.w').forEach(w=>{if(w.classList.contains('ref')){refs++;return;}w.click();n++;if(document.getElementById('sheet').hidden)nosheet++;else if(document.getElementById('sheetb').textContent.trim().length<3)empty++;});
 let big=0;document.querySelectorAll('.big').forEach(b=>{b.click();big++});let mg=0;document.querySelectorAll('.mg[data-note]').forEach(b=>{b.click();mg++});return {tapped:n,noSheet:nosheet,empty:empty,refs:refs,bigs:big,notes:mg,hash:location.hash}}'''
async def main():
    idx=json.load(open('/home/claude/site/public/data/'+SLUG+'/index.json')); pages=[p['page'] for p in idx['pages']]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,service_workers='block')
        pg=await ctx.new_page(); errs=[]; cur=['']
        pg.on('console',lambda m: errs.append(cur[0]+' '+m.text) if m.type=='error' else None)
        pg.on('pageerror',lambda e: errs.append(cur[0]+' PAGEERROR '+str(e)))
        out={}
        await pg.goto(f'http://localhost:{PORT}/index.html#'+SLUG+'/2a'); await pg.wait_for_timeout(1200)
        for mode in ('plain','nikud+margin'):
            if mode=='plain': await pg.evaluate("localStorage.removeItem('daf-nikud');localStorage.removeItem('daf-margin')")
            else: await pg.evaluate("localStorage.setItem('daf-nikud','1');localStorage.setItem('daf-margin','1')")
            for x in (pages[::STEP] if mode=='plain' else pages):
                cur[0]=mode+' '+x
                await pg.goto(f'http://localhost:{PORT}/index.html#'+SLUG+'/'+x); await pg.reload(); await pg.wait_for_timeout(650)
                f=await pg.evaluate(FIT); r={'fit':f}
                if mode=='plain': r['tap']=await pg.evaluate(TAP)
                out[cur[0]]=r
                if f[0] or f[2] or (mode=='plain' and (r['tap']['noSheet'] or r['tap']['empty'] or r['tap']['hash']!='#'+SLUG+'/'+x)): print('!!',cur[0],r,flush=True)
            print(mode,'done',len(pages[::STEP] if mode=='plain' else pages),flush=True)
        json.dump(out,open('/home/claude/audit/all3_'+SLUG+'.json','w')); print('errors',len(errs),errs[:8])
        tot=sum(v['tap']['tapped'] for k,v in out.items() if 'tap' in v); print('words tapped',tot,'min scale',min(v['fit'][1] for v in out.values()))
        await b.close()
asyncio.run(main())
