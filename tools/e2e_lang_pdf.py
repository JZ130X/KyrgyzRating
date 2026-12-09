# Сквозной тест: английский язык интерфейса и сохранение отчёта и записки в PDF.
import asyncio, os, re, subprocess, tempfile
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = 'file://' + os.path.join(ROOT, 'index.html')
bad = []
def ok(name, cond, extra=''):
    print(('  ✓ ' if cond else '  ✗ ') + name + ('' if cond else '  ' + str(extra)))
    if not cond: bad.append(name)
async def main():
    tmp = tempfile.mkdtemp()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1500, 'height': 950}, accept_downloads=True)
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(HTML); await pg.wait_for_timeout(700)
        await pg.click('.nav-btn:has-text("Примеры")'); await pg.wait_for_timeout(150)
        await pg.click('.demo-card:has-text("Ала-Тоо") button:has-text("Открыть пример")'); await pg.wait_for_timeout(300)
        for tab, btn, fn in (('Отчёт', '#btn-report-pdf', 'ru_rep.pdf'), ('Аналитическая записка', '#btn-memo-pdf', 'ru_memo.pdf')):
            await pg.click(f'.nav-btn:has-text("{tab}")'); await pg.wait_for_timeout(400)
            async with pg.expect_download(timeout=120000) as dl:
                await pg.click(btn)
            d = await dl.value; path = os.path.join(tmp, fn); await d.save_as(path)
            n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout).group(1))
            ok('PDF скачивается: ' + d.suggested_filename + f' ({n} стр.)', d.suggested_filename.endswith('.pdf') and n >= 5, n)
        await pg.click('#lang-en'); await pg.wait_for_timeout(500)
        labels = [x.strip() for x in await pg.locator('.nav-btn .nav-label').all_inner_texts()]
        # верхняя панель: переключатель языка, «Сохранить» и одна кнопка «Действия» с тремя разделами
        nb = await pg.locator('.topbar .actions > button, .topbar .actions > .menu').count()
        await pg.click('#btn-actions'); await pg.wait_for_timeout(200)
        secs = await pg.locator('.menu-pop .menu-sec').count()
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        ok('Верхняя панель: переключатель-тогл, «Сохранить» и «Действия» (3 раздела)', await pg.locator('.lang-toggle').count() == 1 and nb == 2 and secs == 3, (nb, secs))
        ok('Меню на английском', 'Committee report' in labels and 'Data entry' in labels, labels[:4])
        await pg.locator('.nav-btn').nth(3).click(); await pg.wait_for_timeout(500)
        cyr = await pg.evaluate("()=>{const w=document.createTreeWalker(document.querySelector('.report'),NodeFilter.SHOW_TEXT);let n,c=0;while(n=w.nextNode()){const t=n.nodeValue.replace(/[А-Яа-яЁё]+ [А-Я]\\. [А-Я]\\./g,'');if(/[А-Яа-яЁё]/.test(t))c++}return c}")
        ok('Отчёт на английском (русского текста нет, кроме имени аналитика)', cyr == 0, cyr)
        async with pg.expect_download(timeout=120000) as dl:
            await pg.click('#btn-report-pdf')
        d = await dl.value; path = os.path.join(tmp, 'en.pdf'); await d.save_as(path)
        txt = subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout
        ok('Английский PDF скачивается, имя файла латиницей: ' + d.suggested_filename, 'Pages:' in txt and d.suggested_filename.startswith('report_LLC_Ala-Too_S') and not any('а' <= ch.lower() <= 'я' for ch in d.suggested_filename))
        # записка и отчёт полностью на английском: тексты примера (записка аналитика, источники, имя) переключаются на английский
        CYR = "()=>{const w=document.createTreeWalker(document.querySelector('.content'),NodeFilter.SHOW_TEXT);let n,c=[];while(n=w.nextNode()){const p=n.parentElement;if(!p||['TEXTAREA','SCRIPT','STYLE'].includes(p.tagName))continue;if(/[А-Яа-яЁё]/.test(n.nodeValue))c.push(n.nodeValue.trim().slice(0,80))}const ta=[...document.querySelectorAll('.content textarea')].filter(t=>/[А-Яа-яЁё]/.test(t.value)).length;return [c,ta]}"
        await pg.locator('.nav-btn').nth(2).click(); await pg.wait_for_timeout(600)
        c, ta = await pg.evaluate(CYR)
        ok('Записка на английском: ни одного русского слова, тексты аналитика примера — английские', not c and ta == 0, (c[:3], ta))
        await pg.locator('.nav-btn').nth(3).click(); await pg.wait_for_timeout(600)
        c, ta = await pg.evaluate(CYR)
        ok('Отчёт для комитета на английском: ни одного русского слова', not c, c[:3])
        await pg.locator('.nav-btn').nth(1).click(); await pg.wait_for_timeout(600)
        c, ta = await pg.evaluate(CYR)
        ok('Прогноз и стресс на английском', not c, c[:3])
        await pg.click('#lang-ru'); await pg.wait_for_timeout(400)
        await pg.locator('.nav-btn').nth(2).click(); await pg.wait_for_timeout(500)
        back = await pg.evaluate("()=>[...document.querySelectorAll('.content textarea')].some(t=>t.value.startsWith('ОсОО «Ала-Тоо Сүт» — второй'))")
        ok('При возврате на русский записка примера снова русская', back)
        labels = [x.strip() for x in await pg.locator('.nav-btn .nav-label').all_inner_texts()]
        ok('Возврат на русский', 'Отчёт для комитета' in labels, labels[:4])
        ok('Нет ошибок страницы', not errs, errs[:2])
        await b.close()
    print('Ошибок:', len(bad))
asyncio.run(main())
