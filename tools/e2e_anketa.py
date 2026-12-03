import os as _os, tempfile as _tf
ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
TMPD = _tf.gettempdir()
# Анкета компании: шаблон Excel заполняется данными обучающих примеров, загружается в интерфейс,
# значения сверяются с примером, расчёт — с Python-движком; отдельно — расчёт 1.3/1.4 из таблиц продаж.
import asyncio, json, sys, re
sys.path.insert(0, _os.path.join(ROOT, 'python'))
import kg_agro_rating as K
from openpyxl import load_workbook
from playwright.async_api import async_playwright
HTML = 'file://' + _os.path.join(ROOT, 'web', 'dist', 'index.html')
TPL1 = _os.path.join(ROOT, 'templates', 'Шаблоны_анкеты_компании.xlsx')
TPL = {'osoo': TPL1, 'oao': TPL1}
FIELDS = {f['key']: f for f in K.FIELDS}
fails = []
def ok(name, cond, det=''):
    print(('  ✓ ' if cond else '  ✗ ') + name + ('' if cond else '  [' + str(det)[:600] + ']'))
    if not cond: fails.append(name)

def label_of(options, v):
    for o in options or []:
        if o['value'] == v:
            return o['label']
    return v

def cell_value(f, v):
    if f['type'] == 'bool':
        return 'да' if K.raw_bool(v) else 'нет'
    if f['type'] == 'select':
        return label_of(f.get('options'), v)
    return v

def read_map(wb):
    """Карта из скрытой колонки A единственного листа — в том же виде, что строит программа (web/src/anketa.js)."""
    ws = wb['Анкета']
    out, tbl = [['meta']], {}
    from openpyxl.utils import get_column_letter
    for r in range(1, ws.max_row + 1):
        spec = ws.cell(r, 1).value
        if not isinstance(spec, str) or not re.match(r'^[mt]=', spec):
            continue
        kv = dict(x.split('=', 1) for x in spec.split('|'))
        if 'm' in kv:
            for it in [x for x in kv['m'].split(',') if x]:
                col, key, typ = it.split(':')
                out.append(['f', 'Анкета', '%s%d' % (col, r), key, typ, kv.get('s', ''), ('%s%d' % (kv['d'], r)) if kv.get('d') else ''])
        else:
            idk = kv['t'] + '|' + kv.get('d', '')
            if idk not in tbl:
                tbl[idk] = [kv, r, r]
            else:
                tbl[idk][2] = r
    for kv, a, b in tbl.values():
        cols = kv['k'].split(',')
        out.append(['tbl', 'Анкета', 'C%d:%s%d' % (a, get_column_letter(2 + len(cols)), b), kv['t'], kv['k'], kv.get('s', ''), kv.get('d', ''), kv['y']])
    return out

def fill(form, inputs, path, buyers=None, products=None):
    wb = load_workbook(TPL[form])
    mp = read_map(wb)
    put = 0
    for r in mp[1:]:
        kind, sheet, cell, key, typ, src, doc = r[:7]
        ws = wb[sheet]
        if kind in ('f', 'y') and key in inputs and inputs[key] not in (None, ''):
            ws[cell] = cell_value(FIELDS[key], inputs[key]); put += 1
            for s in str(src or '').split(','):
                if s and inputs.get(s) and doc:
                    ws[doc] = inputs[s]; break
        elif kind == 'tbl':
            a, b = cell.split(':')
            m = re.match(r'([A-Z]+)(\d+)', a)
            r0 = int(m.group(2)); c0 = ord(m.group(1)) - 64
            cols = r[4].split(',')
            rows = None
            if key in ('loans', 'gardens', 'equip', 'restr'):
                rows = inputs.get(key) or []
                tdef = {c['key']: c for c in K.TABLES[key]['cols']}
            elif key == 'buyers':
                rows = buyers or []; tdef = {}
            elif key == 'products':
                rows = products or []; tdef = {}
            if rows:
                for i, o in enumerate(rows):
                    for j, ck in enumerate(cols):
                        if ck not in o or o[ck] in (None, ''):
                            continue
                        v = o[ck]
                        cd = tdef.get(ck)
                        if cd and cd['type'] == 'select':
                            v = label_of(cd.get('options'), v)
                        if isinstance(v, bool):
                            v = 'да' if v else 'нет'
                        ws.cell(row=r0 + i, column=c0 + j, value=v)
                if doc:
                    sk = {'loans': 's_loans', 'gardens': 's21g', 'equip': 's23V', 'restr': None, 'buyers': 's14A', 'products': 's13A'}.get(key)
                    ws[doc] = inputs.get(sk) or 'Реестр продаж за 2025 г.'
    wb.save(path)
    return put

async def load(pg, path, action):
    await pg.locator('input[type=file][accept*=".xlsx"][accept*="spreadsheetml"]').first.set_input_files(path)
    await pg.wait_for_timeout(700)
    summ = await pg.locator('#anketa-summary').inner_text() if await pg.locator('#anketa-summary').count() else ''
    warn = await pg.locator('#anketa-warn').inner_text() if await pg.locator('#anketa-warn').count() else ''
    await pg.click('.modal-f button:has-text("%s")' % action); await pg.wait_for_timeout(300)
    if await pg.locator('.modal-back').count():
        await pg.click('.modal-f button:has-text("Продолжить без сохранения")'); await pg.wait_for_timeout(300)
    return summ, warn

async def state(pg):
    await pg.wait_for_timeout(300)
    form = await pg.evaluate("JSON.parse(localStorage.getItem('kyrgyz-rating-form-v2'))")
    st = await pg.evaluate("localStorage.getItem('kyrgyz-rating-settings-v2')")
    st = json.loads(st) if st else None
    code = (await pg.locator('.engine-chip .mono').last.inner_text()).strip()
    fin = (await pg.locator('.kpi.hl .v').inner_text()).strip()
    return form, st, code, fin

async def open_demo(pg, text):
    await pg.click('.nav-btn:has-text("Примеры")'); await pg.wait_for_timeout(150)
    await pg.click(f'.demo-card:has-text("{text}") button:has-text("Открыть пример")'); await pg.wait_for_timeout(200)
    if await pg.locator('.modal-back').count():
        await pg.click('.modal-f button:has-text("Продолжить без сохранения")'); await pg.wait_for_timeout(150)

def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) < 1e-6
    return a == b

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1600, 'height': 1000}, accept_downloads=True)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(HTML); await pg.wait_for_timeout(700)
        # шаблоны скачиваются из меню «Анкета»
        from openpyxl import load_workbook as _lw
        ok('Образцы шаблонов — один лист', _lw(TPL1).sheetnames == ['Анкета'], _lw(TPL1).sheetnames)
        for bid, fn in (('#btn-anketa-xlsx', 'Шаблоны_анкеты_компании.xlsx'), ('#btn-anketa-docx', 'Перечень_данных_и_документов.docx')):
            await pg.click('button:has-text("Анкета")')
            async with pg.expect_download() as dl:
                await pg.click(bid)
            d = await dl.value
            pth = _os.path.join(TMPD, 'dl_' + fn)
            await d.save_as(pth)
            ok('Файл скачивается: ' + fn, open(pth, 'rb').read() == open(_os.path.join(ROOT, 'templates', fn), 'rb').read())
        # обучающие примеры: анкета → «Дополнить текущую» → те же значения и та же оценка
        titles = {'dairy': 'Ала-Тоо', 'garden': 'Ысык-Көл', 'mill': 'Нан-Ата', 'holding': 'Сары-Өзөн', 'problem': 'Талас'}
        for key in K.DEMO_ORDER:
            inp = K.DEMO_CASES[key]['inputs']
            form = 'osoo' if inp.get('org_form') == 'osoo' else 'oao'
            prods = [{'name': s.get('name') or 'Продукция', 'group': s.get('group'), 'rev': s.get('rev'), 'cogs': s.get('cogs')} for s in (inp.get('seg15') or [])]
            for pr in prods:
                pr['group'] = label_of(K.TABLES['seg15']['cols'][0]['options'], pr['group'])
            path = _os.path.join(TMPD, 'anketa_%s.xlsx' % key)
            n = fill(form, inp, path, products=prods)
            await open_demo(pg, titles[key])
            f0, st, code0, fin0 = await state(pg)
            # очистим значения, которые должна вернуть анкета, — чтобы проверить перенос
            mp = read_map(load_workbook(TPL[form]))
            clear = [x[3] for x in mp[1:] if x[0] in ('f', 'y')] + ['loans', 'gardens', 'equip', 'restr', 'seg15', 'org_form']
            await pg.evaluate("""(keys) => { const f = JSON.parse(localStorage.getItem('kyrgyz-rating-form-v2')); for (const k of keys) delete f[k]; localStorage.setItem('kyrgyz-rating-form-v2', JSON.stringify(f)); }""", clear)
            await pg.reload(); await pg.wait_for_timeout(600)
            summ, warn = await load(pg, path, 'Дополнить текущую')
            f1, st, code, fin = await state(pg)
            r = K.compute(f1, st)
            pf = r['rating']['national'] if r['status'] == 'rated' else 'не присв.'
            ok(f'{key}: анкета ({form}) — заполнено {n} ячеек, загружено', 'Значений' in summ and ({'osoo': 'ОсОО', 'oao': 'ОАО / ЗАО'}.get(inp.get('org_form'), 'не указана') in summ), summ)
            ok(f'{key}: форма собственности из шаблона 1', f1.get('org_form') == inp.get('org_form'), f1.get('org_form'))
            diff = [k for k in inp if k in f1 and not isinstance(inp[k], list) and not k.startswith('s') and not same(inp[k], f1[k])]
            ok(f'{key}: значения из анкеты совпадают с примером', not diff, [(k, inp[k], f1.get(k)) for k in diff[:6]])
            ok(f'{key}: сегменты 1.5 из формы 5 совпадают', [(x['group'], x['rev'], x.get('cogs')) for x in (inp.get('seg15') or [])] == [(x['group'], x['rev'], x.get('cogs')) for x in (f1.get('seg15') or [])], f1.get('seg15'))
            for t in ('loans', 'gardens', 'equip', 'restr'):
                if inp.get(t):
                    ok(f'{key}: таблица «{t}» перенесена', len(f1.get(t) or []) == len(inp[t]) and all(all(same(a.get(k), bb.get(k)) for k in a) for a, bb in zip(inp[t], f1[t])), (inp[t][:1], (f1.get(t) or [])[:1]))
            ok(f'{key}: оценка та же ({fin0}) и код = Python', fin == fin0 and code == r['result_hash'][:10] and fin == pf, (fin0, fin, code, r['result_hash'][:10], pf))
        # таблицы продаж → 1.3.А/Б, 1.4.А–Г
        buyers = [
            {'name': 'ОсОО «Альфа»', 'region': 'г. Бишкек', 'rev': 30_000_000},
            {'name': 'Сеть «Бета», магазин 1', 'grp': 'Сеть Бета', 'region': 'Чуйская обл.', 'rev': 20_000_000},
            {'name': 'Сеть «Бета», магазин 2', 'grp': 'Сеть Бета', 'region': 'Чуйская обл.', 'rev': 10_000_000},
            {'name': 'ТОО «Гамма»', 'region': 'Экспорт', 'country': 'Казахстан', 'rev': 15_000_000},
            {'name': 'ООО «Дельта»', 'region': 'Экспорт', 'country': 'Россия', 'rev': 5_000_000},
            {'name': 'Прочие покупатели', 'region': 'г. Ош', 'pooled': True, 'rev': 20_000_000},
        ]
        prods = [{'name': 'Йогурт', 'group': 'Молочная продукция', 'va': True, 'tm': True, 'rev': 60_000_000, 'cogs': 40_000_000},
                 {'name': 'Молоко сырое', 'group': 'Молочная продукция', 'va': False, 'tm': False, 'rev': 40_000_000, 'cogs': 35_000_000}]
        path = _os.path.join(TMPD, 'anketa_sales.xlsx')
        fill('osoo', {'company': 'ОсОО «Тест продаж»', 'rev_0': 100_000_000, 'org_form': 'osoo'}, path, buyers=buyers, products=prods)
        await open_demo(pg, 'Ала-Тоо')
        summ, warn = await load(pg, path, 'Новая оценка из анкеты')
        f, st, code, fin = await state(pg)
        exp = {'i14A': 30, 'i14B': 80, 'i14V': 30, 'i14G': 20, 'i14G_top': 75, 'i13A': 60, 'i13B': 60}
        ok('Продажи по покупателям и продукции → 1.4.А–Г и 1.3.А/Б', all(same(f.get(k), v) for k, v in exp.items()), {k: f.get(k) for k in exp})
        ok('Сегменты 1.5 из продукции: одна товарная группа', f.get('seg15') == [{'group': 'milk', 'name': 'Йогурт, Молоко сырое', 'rev': 100_000_000, 'cogs': 75_000_000}], f.get('seg15'))
        ok('Новая оценка из анкеты: ОсОО, наименование, источник 1.4 из документа', f.get('org_form') == 'osoo' and f.get('company') == 'ОсОО «Тест продаж»' and 'анкета компании, шаблон 6' in (f.get('s14A') or ''), (f.get('org_form'), f.get('s14A')))
        ok('Данные прошлой компании не остались', f.get('rev_1') is None and f.get('i21V_DAI') is None, (f.get('rev_1'), f.get('i21V_DAI')))
        r = K.compute(f, st)
        ok('Код расчёта после загрузки = Python', code == r['result_hash'][:10], (code, r['result_hash'][:10]))
        # ошибки в анкете
        wb = load_workbook(TPL['osoo']); mp = read_map(wb)
        cell = [x for x in mp if len(x) > 3 and x[3] == 'rev_0'][0]
        wb[cell[1]][cell[2]] = 'много'
        bad = _os.path.join(TMPD, 'anketa_bad.xlsx'); wb.save(bad)
        await pg.locator('input[type=file][accept*="spreadsheetml"]').first.set_input_files(bad); await pg.wait_for_timeout(600)
        warn = await pg.locator('#anketa-warn').inner_text() if await pg.locator('#anketa-warn').count() else ''
        ok('Нераспознанное значение → предупреждение с номером шаблона, строки и ячейкой', 'не распознано' in warn and 'Шаблон 3, стр. 010' in warn, warn)
        await pg.click('.modal-f button:has-text("Отмена")')
        notx = _os.path.join(TMPD, 'not_anketa.xlsx')
        from openpyxl import Workbook
        Workbook().save(notx)
        await pg.locator('input[type=file][accept*="spreadsheetml"]').first.set_input_files(notx); await pg.wait_for_timeout(600)
        ok('Чужой файл Excel → понятная ошибка', 'не анкета компании' in (await pg.locator('.toast').inner_text() if await pg.locator('.toast').count() else ''))
        ok('Нет ошибок JavaScript', not errs, errs[:3])
        await b.close()
    print('Ошибок:', len(fails))
    sys.exit(1 if fails else 0)

asyncio.run(main())
