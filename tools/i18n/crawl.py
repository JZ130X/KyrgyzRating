import asyncio, json, sys
from playwright.async_api import async_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else 'file:///tmp/kr_test.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/i18n/dom_missing.json'
DEMOS = ['Ала-Тоо', 'Ысык-Көл', 'Нан-Ата', 'Сары-Өзөн', 'Талас']
async def skip(pg):
    for t in ('Продолжить без сохранения', 'Continue without saving'):
        if await pg.locator(f'.modal-f button:has-text("{t}")').count():
            await pg.click(f'.modal-f button:has-text("{t}")'); await pg.wait_for_timeout(150)
async def nav(pg, i):
    await pg.locator('.nav-btn').nth(i).click(); await pg.wait_for_timeout(350)
async def clickall(pg, sel, limit=400):
    n = await pg.locator(sel).count()
    for i in range(min(n, limit)):
        try: await pg.locator(sel).nth(i).click(timeout=1500); await pg.wait_for_timeout(30)
        except Exception: pass
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1600, 'height': 1000}, accept_downloads=True)
        await ctx.add_init_script("try{localStorage.setItem('kr_lang','en')}catch(e){}")
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
        await pg.goto(URL); await pg.wait_for_timeout(800)
        navs = await pg.locator('.nav-btn').count()
        for i in range(navs): 
            await nav(pg, i)
        # каждый пример: все вкладки
        for d in DEMOS:
            await pg.locator('.nav-btn').nth(7).click(); await pg.wait_for_timeout(200)
            await pg.locator(f'.demo-card:has-text("{d}") button').first.click(); await skip(pg); await pg.wait_for_timeout(300)
            await nav(pg, 0)
            await pg.locator('.content button.btn.sm').filter(has=pg.locator('svg')).first.click()
            await clickall(pg, 'button.btn.sm:has(svg)', 3)
            # раскрыть всё
            btns = pg.locator('.content button:has-text("Раскрыть всё"), .content button:has-text("Expand all")')
            if await btns.count(): await btns.first.click(); await pg.wait_for_timeout(600)
            for i in (1, 2, 3):
                await nav(pg, i)
            await nav(pg, 4); await clickall(pg, '.rule-sec .incard-h, .incard-h', 60)
            # сохранить в архив
            await pg.click('#btn-save'); await pg.wait_for_timeout(200)
            for t in ('Сохранить', 'Save'):
                bb = pg.locator(f'.modal-f button.green, .modal-f button.primary')
                if await bb.count(): await bb.first.click(); await pg.wait_for_timeout(250); break
            await skip(pg)
        await nav(pg, 5); await nav(pg, 6); await clickall(pg, '.content .card button.btn.sm', 40)
        await nav(pg, 8); await clickall(pg, '.sub-btn', 20)
        await nav(pg, 4)
        sel = pg.locator('.content select').first
        if await sel.count():
            for v in await sel.locator('option').evaluate_all('os=>os.map(o=>o.value)'):
                try: await sel.select_option(v); await pg.wait_for_timeout(150); await clickall(pg, '.incard-h', 40)
                except Exception: pass
        await nav(pg, 9); await pg.wait_for_timeout(1500)
        for t in ('Запустить', 'Run'):
            bb = pg.locator(f'.content button:has-text("{t}")')
            if await bb.count(): await bb.first.click(); await pg.wait_for_timeout(4000); break
        await nav(pg, 10)
        # меню
        for m in range(await pg.locator('.topbar .menu > button').count()):
            try: await pg.locator('.topbar .menu > button').nth(m).click(timeout=1000); await pg.wait_for_timeout(150)
            except Exception: pass
        miss = await pg.evaluate('window.__krI18n.missing()')
        json.dump(miss, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        print('missing', len(miss), 'errors', errs[:3])
        await b.close()
asyncio.run(main())
