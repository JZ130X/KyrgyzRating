# Перечень данных и документов для ввода в программу: каждый пункт программы → строка анкеты (ОсОО и ОАО/ЗАО),
# единица измерения, документ-источник. Результат — JSON для сборки docx (perechen.js).
import sys, os, re, json, tempfile
sys.path.insert(0, os.path.dirname(__file__))
import spec
from kg_sources import kg_src, where_doc
from gen_zayavka import Zayavka as Book

C = spec.C
FIELDS = spec.FIELDS

# Один файл шаблонов: расположение одинаково для ОсОО и ОАО / ЗАО (кроме шаблонов корпоративного управления)
_B = Book()
_T = _B.build(os.path.join(tempfile.gettempdir(), 'perechen_zayavka.xlsx'))
LOC1 = _B.loc
LAB1, DOCS1 = {}, {}
for t in _T:
    for r in t['rows']:
        if r['t'] == 'f':
            DOCS1[r['key']] = r.get('doc') or ''; LAB1[r['key']] = r.get('label')
        elif r['t'] == 'y':
            DOCS1['y:' + r['key']] = r.get('doc') or ''; LAB1['y:' + r['key']] = r['label']
        elif r['t'] == 'grid':
            for c in r['cols']:
                DOCS1['g:' + c['key']] = c.get('doc') or ''
        elif r['t'] == 'tbl':
            DOCS1['tbl:' + r['into']] = r.get('note') or ''
LOC = {spec.FORMS_OSOO: LOC1, spec.FORMS_OAO: LOC1}
LAB = {spec.FORMS_OSOO: LAB1, spec.FORMS_OAO: LAB1}
DOCS = {spec.FORMS_OSOO: DOCS1, spec.FORMS_OAO: DOCS1}
BOOKS = {spec.FORMS_OSOO: _B, spec.FORMS_OAO: _B}
TITLES = {t['num']: t['title'] for t in _T}

def where(form, key):
    x = LOC[form].get(key)
    if not x:
        return None
    if x[1] is None:
        return 'п. %s (таблица)' % x[0]
    return 'п. %s' % x[1]

AG = {k: (who, src) for k, who, src in spec.AGENCY}
COMP = spec.COMPUTED

def unit_of(f):
    return spec.unit_of(f)

DEFAULT_DOC = {
    'fin': 'Годовая финансовая отчётность',
}
TABLE_SRC = {
    'loans': 'Кредитные договоры, договоры лизинга, справки банков об остатке долга и ставке',
    'seg15': 'Продажи по номенклатуре (бухгалтерская программа); расшифровка себестоимости по видам продукции',
    'gardens': 'Акт инвентаризации многолетних насаждений (не старше 12 месяцев)',
    'equip': 'Ведомость основных средств; технические паспорта, инвентарные карточки',
    'restr': 'Справки кредиторов о реструктуризации; дополнительные соглашения к кредитным договорам; кредитный отчёт бюро',
}
TABLE_FORM = {'loans': 'loans', 'seg15': 'products', 'gardens': 'gardens', 'equip': 'equip', 'restr': 'restr'}

def row(item, osoo, oao, unit, src, key=None):
    return {'item': item, 'osoo': osoo or '—', 'oao': oao or '—', 'unit': unit or '—', 'src': src or '—', 'key': key, 'kg': kg_src(key) or '—'}

def build():
    sections = []
    cur = None
    done = set()
    groups = []
    for f in C['fields']:
        g = (f['card'], f['group'])
        if not groups or groups[-1] != g:
            groups.append(g)
    cards = {c['id']: c['title'] for c in C['cards']}
    by_group = {}
    for f in C['fields']:
        by_group.setdefault((f['card'], f['group']), []).append(f)
    tables_by_group = {}
    for t in C['table_order']:
        T = C['tables'][t]
        tables_by_group.setdefault((T['card'], T['group']), []).append(t)
    seen_groups = set()
    for g in groups:
        if g in seen_groups:
            continue
        seen_groups.add(g)
        card, grp = g
        title = cards.get(card, card)
        gname = grp
        if card in ('profile', 'fin', 'adj', 'fc'):
            gname = '%s — %s' % (title, grp) if grp and grp != title else title
        elif card == 'b4':
            gname = 'Блок 4. ' + grp
        # одна секция на группы «2.1 Сырьё: …» по видам деятельности
        if grp.startswith('2.1 Сырьё:'):
            gname = '2.1 Сырьё (по каждому виду деятельности)'
        if sections and sections[-1]['title'] == gname:
            sec = sections[-1]
        else:
            sec = {'title': gname, 'rows': []}
            sections.append(sec)
        for f in by_group[g]:
            k = f['key']
            if f['type'] == 'source' or k in done:
                continue
            # строки «по годам»
            m = re.match(r'^(rev|resale|op|da|bio|once|gain|young|np|div|buyback|ownloan)_(\d)$', k)
            if m:
                yk = m.group(1)
                if yk in done:
                    continue
                done.add(yk)
                yr = spec.YROWS[yk]
                lo, la = LAB['osoo'].get('y:' + yk), LAB['oao'].get('y:' + yk)
                wo, wa = where('osoo', yk + '_0'), where('oao', yk + '_0')
                item = '%s (по годам: %d %s)' % (yr['label'], yr['years'], 'лет' if yr['years'] == 5 else 'года')
                if lo != la:
                    wo = '%s: «%s»' % (wo, lo); wa = '%s: «%s»' % (wa, la)
                sec['rows'].append(row(item, wo, wa, 'сом', DOCS['osoo'].get('y:' + yk) or yr.get('doc'), 'y:' + yk))
                continue
            # доли видов деятельности, покупное сырьё сегментов, 2.1 по видам — одной строкой на показатель
            m = re.match(r'^(sh|seg_raw|r21_need|r21_own|r21_contr|i21B|i21V|i21G|f21Gi\d)_([A-Z]{3})$', k)
            if m:
                pre = m.group(1)
                if pre in done:
                    continue
                done.add(pre)
                subs = [c for c in spec.SUB_ORDER if '%s_%s' % (pre, c) in FIELDS]
                locs_o = [LOC['osoo'].get('%s_%s' % (pre, c)) for c in subs]
                locs_o = [x for x in locs_o if x]
                if not locs_o:
                    continue
                n = locs_o[0][0]
                codes = sorted({x[1] for x in locs_o}, key=lambda c: [int(v) for v in c.split('.')])
                rng = codes[0] if len(codes) == 1 else '%s–%s' % (codes[0], codes[-1])
                if pre == 'sh':
                    item, loc, src = 'Доля вида деятельности в выручке (по каждому из %d видов)' % len(subs), 'п. %s' % rng, 'Расшифровка выручки по видам продукции'
                elif pre == 'seg_raw':
                    item, loc, src = 'Покупное ключевое сырьё сегмента агрохолдинга за последний год (по каждому сегменту)', 'п. %s' % rng, 'Расшифровка себестоимости сегмента'
                elif pre.startswith('f21Gi'):
                    lab = FIELDS['%s_%s' % (pre, spec.IMPORT_SUBS[0])]['label']
                    item = '2.1.Г* Импортный риск, пункт %s: %s (мукомольное, масложировое, сахарное производство, комбикорма)' % (pre[-1], lab)
                    loc = 'п. %s, графа %s' % (rng, pre[-1])
                    src = DOCS['osoo'].get('g:' + pre, '')
                else:
                    base = FIELDS['%s_%s' % (pre, subs[0])]
                    lab = re.sub(r'\s*\(.*?\)\s*$', '', base['label'])
                    col = ['r21_need', 'r21_own', 'r21_contr', 'i21B', 'i21V', 'i21G'].index(pre) + 1
                    extra = ' (кроме мукомольного, масложирового, сахарного производства и комбикормов — для них 2.1.Г*)' if pre == 'i21G' else ''
                    item = (base.get('ind') or '2.1') + ' ' + lab + extra
                    loc = 'п. %s (строка своего вида деятельности), графа %d' % (rng, col)
                    src = {'r21_need': 'Производственный план; нормы расхода сырья; журнал приёмки сырья',
                           'r21_own': 'Учёт собственного производства сырья (поголовье, посевы, урожай) компании и группы',
                           'r21_contr': 'Договоры поставки сырья на 12 месяцев и дольше с фиксированным объёмом',
                           'i21B': 'Квартальные балансы (запасы сырья); складской учёт',
                           'i21V': 'Оборотно-сальдовая ведомость по счёту 3110 «Счета к оплате»; реестр полученных ЭСФ',
                           'i21G': 'Декларации на товары (ДТ) на ввоз сырья; реестр закупок по странам'}[pre]
                sec['rows'].append(row(item, loc, loc, '%' if pre in ('sh', 'i21V', 'i21G') else ('да / нет' if pre.startswith('f21Gi') else ('мес.' if pre == 'i21B' else ('сом' if pre == 'seg_raw' else 'натур. ед./год'))), src, 'p:' + pre))
                continue
            done.add(k)
            label = f['label']
            item = ((f.get('ind') + ' ') if f.get('ind') and not label.startswith(f.get('ind')) else '') + label
            unit = unit_of(f)
            if k in ('report_year', 'harvest_year'):
                unit = 'год (ГГГГ)'
            if k in AG:
                who, src = AG[k]
                sec['rows'].append(row(item, who, who, unit, src, k))
                continue
            if k in COMP:
                n, how = COMP[k]
                loc = 'Расчёт программы по таблице п. %s: %s' % (LOC['osoo']['tbl:' + ('buyers' if n == '4' else 'products')][0], how)
                src = 'Оборотно-сальдовая ведомость по счёту 1410 «Счета к получению»; реестр выставленных ЭСФ; декларации на товары (ДТ) на вывоз' if n == '4' else 'Продажи по номенклатуре; свидетельства на товарные знаки'
                sec['rows'].append(row(item, loc, loc, unit, src, k))
                continue
            if k == 'org_form':
                sec['rows'].append(row(item, where('osoo', 'org_form') + ': «ОсОО»', where('oao', 'org_form') + ': «ОАО / ЗАО»', 'выбор из списка', 'Устав; справка о государственной регистрации', k))
                continue
            if k.startswith('f51o_') or k.startswith('f51_'):
                i = k[-1]
                if ('f51:' + i) in done:
                    continue
                done.add('f51:' + i)
                lo, la = FIELDS['f51o_' + i]['label'], FIELDS['f51_' + i]['label']
                item = '5.1.А Формализация политики и собственности, пункт %s' % i
                sec['rows'].append(row(item, '%s: «%s»' % (where('osoo', 'f51o_' + i), lo), '%s: «%s»' % (where('oao', 'f51_' + i), la), 'да / нет',
                                       'ОсОО: решения общего собрания участников (единственного участника), устав, положения. ОАО / ЗАО: решения совета директоров и общего собрания акционеров, устав, положения, публикации', 'f51'))
                continue
            wo, wa = where('osoo', k), where('oao', k)
            lo, la = LAB['osoo'].get(k), LAB['oao'].get(k)
            if wo and wa and lo and la and lo != la:
                wo = '%s: «%s»' % (wo, lo); wa = '%s: «%s»' % (wa, la)
            src = DOCS['osoo'].get(k) or DOCS['oao'].get(k) or f.get('doc') or ''
            if k in ('debt_st', 'debt_ltb', 'debt_lto', 'debt_lease', 'debt_begin', 'cash_end', 'cash_begin', 'assets_end', 'liabeq_end', 'liab_total', 'equity_end', 'oth_st') and not src:
                src = 'Бухгалтерский баланс (форма №1)'
            sec['rows'].append(row(item, wo, wa, unit, src, k))
        for t in tables_by_group.get(g, []):
            T = C['tables'][t]
            fk = TABLE_FORM[t]
            wo = where('osoo', 'tbl:' + fk); wa = where('oao', 'tbl:' + fk)
            if t == 'seg15':
                wo = wa = 'Расчёт программы по таблице п. %s: выручка и себестоимость, сложенные по товарным группам' % LOC['osoo']['tbl:products'][0]
            cols = ', '.join(re.sub(r',\s*(сом|%)$', '', c['label']) for c in T['cols'])
            sec['rows'].append(row('Таблица «%s»: %s' % (T['title'], cols), wo, wa, 'таблица (сом, %, годы, да / нет)', TABLE_SRC[t], 't:' + t))
    return [s for s in sections if s['rows']]

def forms_list():
    out = []
    for n, title, items in _B.S:
        out.append({'n': str(n), 'title': title, 'items': [{'n': t['num'], 'title': t['title']} for t in items]})
    out.append({'n': str(len(_B.S) + 1), 'title': 'Перечень прилагаемых документов', 'items': []})
    out.append({'n': str(len(_B.S) + 2), 'title': 'Заявления, согласия и подписи', 'items': []})
    return out

def docs_list():
    return [{'group': g, 'n': i, 'doc': d, 'forms': pts, 'who': who, 'where': where_doc(d)} for g, i, d, pts, who in _B.doclist]

if __name__ == '__main__':
    import kg_sources
    data = {'sections': build(), 'forms': forms_list(), 'docs': docs_list(), 'agency': [{'key': k, 'label': FIELDS[k]['label'], 'who': w, 'src': s} for k, w, s in spec.AGENCY],
            'kg_forms': [{'group': g, 'items': [list(x) for x in it]} for g, it in kg_sources.FORMS], 'kg_accounts': [list(x) for x in kg_sources.ACCOUNTS]}
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'perechen.json')
    json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('разделов', len(data['sections']), 'строк', sum(len(s['rows']) for s in data['sections']), 'документов', len(data['docs']))
