import asyncio
from playwright.async_api import async_playwright
B='http://localhost:8765/index.html'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,service_workers='block')
        pg=await ctx.new_page(); errs=[]
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e: errs.append('PAGEERROR '+str(e)))
        st="()=>({hash:location.pathname,title:document.title,mas:document.getElementById('mpick').value,page:document.getElementById('pick').value,head:(document.querySelector('.hd')||{}).textContent,lines:document.querySelectorAll('.ln').length,opts:document.getElementById('pick').options.length,key:!document.getElementById('key').hidden})"
        await pg.goto(B); await pg.wait_for_timeout(1500); print('fresh visit      ',await pg.evaluate(st))
        await pg.goto(B+'#12a'); await pg.reload(); await pg.wait_for_timeout(1200); print('old link #12a    ',await pg.evaluate(st))
        await pg.select_option('#mpick','gittin'); await pg.wait_for_timeout(1200); print('pick Gittin      ',await pg.evaluate(st))
        await pg.screenshot(path='/home/claude/audit/shots/m_bar.png',clip={'x':0,'y':0,'width':390,'height':330})
        await pg.select_option('#pick','32a'); await pg.wait_for_timeout(900); print('Gittin 32a       ',await pg.evaluate(st))
        await pg.select_option('#mpick','kiddushin'); await pg.wait_for_timeout(1200); print('back to Kiddushin',await pg.evaluate(st))
        await pg.select_option('#mpick','gittin'); await pg.wait_for_timeout(1200); print('back to Gittin   ',await pg.evaluate(st))
        # a reference in Kiddushin 12b to Gittin 32a now stays on the site
        await pg.goto(B+'#kiddushin/12b'); await pg.reload(); await pg.wait_for_timeout(1300)
        n=await pg.evaluate("document.querySelectorAll('.w.ref').length"); print('refs on Kiddushin 12b',n)
        await pg.evaluate("(()=>{const r=[...document.querySelectorAll('.ln.t .w.ref, .ln.r .w.ref')].find(e=>/גיטין/.test(e.textContent)||/גיטין/.test((e.previousElementSibling||{}).textContent||''));if(r)r.click();return !!r})()")
        await pg.wait_for_timeout(1300); print('after tapping a Gittin reference',await pg.evaluate(st))
        # bookmark in one masechta, seen from the other
        await pg.goto(B+'#gittin/45a'); await pg.reload(); await pg.wait_for_timeout(1200)
        await pg.click('#bmenu'); await pg.click('#mmark'); await pg.wait_for_timeout(200)
        await pg.goto(B+'#kiddushin/3a'); await pg.reload(); await pg.wait_for_timeout(1200); await pg.click('#bmenu')
        print('bookmark button:',await pg.inner_text('#mgo')); await pg.click('#mgo'); await pg.wait_for_timeout(1300); print('after go to bookmark',await pg.evaluate(st))
        # search in Gittin
        await pg.click('#bsearch'); await pg.fill('#sq','פרוזבול'); await pg.wait_for_timeout(9000)
        print('search:',await pg.inner_text('#sstat'),'| placeholder',await pg.get_attribute('#sq','placeholder'))
        await pg.evaluate("document.querySelector('#sres li').click()"); await pg.wait_for_timeout(1500); print('after picking a result',await pg.evaluate(st),'marked',await pg.evaluate("document.querySelectorAll('.found').length"))
        # tap a word in Gittin
        await pg.goto(B+'#gittin/2a'); await pg.reload(); await pg.wait_for_timeout(1300)
        await pg.evaluate("document.querySelectorAll('.ln.g .w')[12].click()"); await pg.wait_for_timeout(500)
        print('tap:',(await pg.inner_text('#sheetb'))[:300].replace('\n',' | '))
        await pg.screenshot(path='/home/claude/audit/shots/m_g2a.png')
        print('errors',errs)
        await b.close()
asyncio.run(main())
