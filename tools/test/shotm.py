import sys,asyncio
from playwright.async_api import async_playwright
# usage: shotm.py <slug> <width> page... ; writes /home/claude/audit/shots/<slug>_<page>_<width>.png
async def main():
    slug=sys.argv[1]; w=int(sys.argv[2]); pages=sys.argv[3:]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':w,'height':int(w*1.9)},device_scale_factor=1,service_workers='block')
        pg=await ctx.new_page(); errs=[]
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
        pg.on('pageerror',lambda e: errs.append(str(e)))
        for x in pages:
            await pg.goto('http://localhost:%s/index.html#%s/%s'%(__import__('os').environ.get('PORT','8765'),slug,x)); await pg.reload(); await pg.wait_for_timeout(1500)
            await pg.locator('#page').screenshot(path=f'/home/claude/audit/shots/{slug}_{x}_{w}.png')
        print('errors',errs)
        await b.close()
asyncio.run(main())
