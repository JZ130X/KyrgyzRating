# Образцы шаблонов анкеты компании — ОДИН файл Excel, ОДИН лист: Шаблон 1, Шаблон 2, … сверху вниз.
# Подходит и для ОсОО, и для ОАО / ЗАО: где формы различаются, даны два шаблона (компания заполняет свой).
# Скрытая колонка A — служебная разметка для загрузки в программу (web/src/anketa.js):
#   «m=E:key:type,F:key:type|s=src1,src2|d=J» — значения строки; «t=name|c=C|k=col1,..|y=kind1,..|s=src|d=J12» — строка таблицы.
import sys, os, re, copy
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.pagebreak import Break
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L
sys.path.insert(0, os.path.dirname(__file__))
import spec
from kg_sources import kg_src

FONT = 'Times New Roman'
f_norm = Font(name=FONT, size=11)
f_bold = Font(name=FONT, size=11, bold=True)
f_small = Font(name=FONT, size=10, italic=True, color='444444')
f_title = Font(name=FONT, size=14, bold=True)
f_tpl = Font(name=FONT, size=13, bold=True, color='FFFFFF')
f_head = Font(name=FONT, size=10, bold=True)
f_sec = Font(name=FONT, size=11, bold=True, color='1E3A8A')
FILL_IN = PatternFill('solid', fgColor='FFF7D6')
FILL_HEAD = PatternFill('solid', fgColor='DCE6F2')
FILL_TPL = PatternFill('solid', fgColor='1F3864')
FILL_SEC = PatternFill('solid', fgColor='EEF2F8')
FILL_OFF = PatternFill('solid', fgColor='E5E5E5')
thin = Side(style='thin', color='808080')
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='top')
WRAPC = Alignment(wrap_text=True, vertical='center', horizontal='center')
VERSION = '2'
SHEET = 'Анкета'
NC = 11            # B..K — видимая ширина шаблона
COLW = {'A': 3, 'B': 8, 'C': 52, 'D': 14, 'E': 15, 'F': 15, 'G': 15, 'H': 15, 'I': 15, 'J': 40, 'K': 34}
LISTCOL = 30       # скрытые колонки со списками значений (AD…)


def merged_label(ro, rb):
    """Подпись строки, общая для ОсОО и ОАО / ЗАО."""
    lo = ro.get('label_osoo') or ro['label']
    la = rb.get('label_oao') or rb['label']
    if lo == la:
        return lo
    return '%s (ОсОО) / %s (ОАО, ЗАО)' % (lo, la[0].lower() + la[1:])


def merged_doc(do, db):
    if (do or '') == (db or ''):
        return do or ''
    return 'ОсОО: %s; ОАО / ЗАО: %s' % (do, db)


def build_templates():
    """Шаблоны для одного общего файла: формы ОсОО и ОАО / ЗАО объединены; таблицы и матрицы — отдельные шаблоны."""
    fo = spec.build_forms(spec.FORMS_OSOO)
    fb = spec.build_forms(spec.FORMS_OAO)
    T = []
    pend = []
    def add(title, note, rows):
        if pend:
            note = ' '.join(pend + ([note] if note else [])); pend.clear()
        T.append({'n': len(T) + 1, 'title': title, 'note': note, 'rows': rows})
    for a, b in zip(fo, fb):
        assert a['n'] == b['n']
        if a['n'] == '9':
            # корпоративное управление: два шаблона, остальное — общий
            ga = [r for r in a['rows'] if r['t'] in ('f', 'note') and (r['t'] == 'note' or r['key'].startswith('f51o_'))][:7]
            gb = [r for r in b['rows'] if r['t'] in ('f', 'note') and (r['t'] == 'note' or r['key'].startswith('f51_'))][:7]
            ga = [dict(r, when='только ОсОО') if r['t'] == 'f' else r for r in ga]
            gb = [dict(r, when='только ОАО / ЗАО') if r['t'] == 'f' else r for r in gb]
            add('Корпоративное управление — для ОсОО', 'Заполняют только общества с ограниченной ответственностью (Закон КР «О хозяйственных товариществах и обществах»). ОАО и ЗАО заполняют пункт для акционерных обществ.', ga)
            add('Корпоративное управление — для ОАО / ЗАО', 'Заполняют только акционерные общества (Закон КР «Об акционерных обществах»). ОсОО заполняют пункт для ОсОО.', gb)
            rest_a = [r for r in a['rows'] if not (r['t'] == 'f' and r['key'].startswith('f51o_')) and not (r['t'] == 'note' and r in ga) and not (r['t'] == 'h' and 'Финансовая политика' in r['text'])]
            rest_b = [r for r in b['rows'] if not (r['t'] == 'f' and r['key'].startswith('f51_')) and not (r['t'] == 'note' and r in gb) and not (r['t'] == 'h' and 'Финансовая политика' in r['text'])]
            a = dict(a, rows=rest_a, title='Связанные стороны, отчётность и аудит', note='Связанные стороны, раскрытие владельцев, финансовая отчётность и аудит.')
            b = dict(b, rows=rest_b)
        rows, pend = [], []
        bi = {('%s:%s' % (r['t'], r.get('key') or r.get('name') or r.get('text') or r.get('label'))): r for r in b['rows']}
        def flush():
            if rows and not any(r['t'] in ('f', 'y', 'x') for r in rows):
                # только заголовки и пояснения — переносятся в пояснение следующего шаблона
                pend.extend(r['text'] for r in rows if r['t'] == 'note')
                rows.clear()
                return
            if rows:
                used = any(x['title'] == a['title'] for x in T)
                hs = [r['text'] for r in rows if r['t'] == 'h']
                title = a['title'] if not used else (hs[0] if hs else a['title'])
                title = {'Сырьё и ресурсы': 'Однолетние культуры и сады (растениеводство)'}.get(title, title)
                body = [r for r in rows if not (used and r['t'] == 'h' and r['text'] == title)]
                add(title, a.get('note', '') if not used else '', body)
                rows.clear()
        for r in a['rows']:
            if r['t'] in ('tbl', 'grid'):
                flush()
                if r['t'] == 'tbl':
                    t = copy.deepcopy(r)
                    if r['name'] == 'owners':
                        t['title'] = 'Участники (ОсОО) / акционеры с долей 5% и более (ОАО, ЗАО)'
                        t['cols'][0]['label'] = 'Участник или акционер (ФИО или наименование)'
                    add(spec_long(t.get('title') or t['name']), t.get('note') or '', [t])
                else:
                    add('Сырьё по видам деятельности' if r['name'] == 'raw' else 'Управление импортным риском (мукомольное, масложировое, сахарное производство, комбикорма)',
                        'Заполните строки своих видов деятельности. Серые ячейки не заполняются.', [r])
                continue
            k = '%s:%s' % (r['t'], r.get('key') or r.get('name') or r.get('text') or r.get('label'))
            rb = bi.get(k, r)
            r = dict(r)
            if r['t'] in ('f', 'y', 'x'):
                r['label'] = merged_label(r, rb)
                r.pop('label_osoo', None); r.pop('label_oao', None)
                r['doc'] = merged_doc(r.get('doc'), rb.get('doc'))
            rows.append(r)
        flush()
    # организационно-правовая форма — в титульный лист
    t1 = T[0]
    i = [j for j, r in enumerate(t1['rows']) if r['t'] == 'x' and r['label'].startswith('Организационно-правовая форма')][0]
    t1['rows'][i] = spec.Fr('org_form', 'Организационно-правовая форма', doc='Устав; справка о государственной регистрации', nosrc=True)
    t1['rows'][i]['when'] = 'все компании; от выбора зависит, какой пункт «Корпоративное управление» заполнять'
    return T


LONG = {'Кредиты': 'Кредиты, займы, кредитные линии и лизинг на дату баланса', 'Покупатели': 'Продажи по покупателям за последний год',
        'Продукция': 'Продажи по видам продукции за последний год', 'Кварталы садов': 'Кварталы многолетних насаждений (по акту инвентаризации)',
        'Оборудование': 'Перечень машин и оборудования', 'Бенефициары': 'Конечные бенефициары', 'Реструктуризации': 'Реструктуризации кредитов за 5 лет'}


def spec_long(t):
    return LONG.get(t, t)


class Book:
    def __init__(self):
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = SHEET
        self.lists = {}
        self.dvs = {}
        self.map = []          # для перечня: (вид, ячейка, ключ, шаблон, код)
        self.docs = []
        self.cells = {}
        self.loc = {}          # ключ → (номер шаблона, код строки)
        self.r = 1

    # ── выпадающие списки — в скрытых колонках того же листа
    def list_ref(self, options):
        key = tuple(options)
        if key not in self.lists:
            col = LISTCOL + len(self.lists)
            for i, o in enumerate(options):
                self.ws.cell(row=i + 1, column=col, value=o)
            self.ws.column_dimensions[L(col)].hidden = True
            self.lists[key] = '$%s$1:$%s$%d' % (L(col), L(col), len(options))
        return self.lists[key]

    def validate(self, coord, kind, options):
        ws = self.ws
        if kind == 'bool':
            options = ['да', 'нет']
        if kind == 'num':
            if 'num' not in self.dvs:
                dv = DataValidation(type='decimal', operator='between', formula1='-1E+15', formula2='1E+15', allow_blank=True,
                                    error='Введите число (без пробелов и текста).', errorTitle='Нужно число', showErrorMessage=True)
                ws.add_data_validation(dv); self.dvs['num'] = dv
            self.dvs['num'].add(coord)
            return
        if kind not in ('bool', 'select') or not options:
            return
        ref = self.list_ref(options)
        if ref not in self.dvs:
            dv = DataValidation(type='list', formula1='=' + ref, allow_blank=True, showErrorMessage=True,
                                error='Выберите значение из списка.', errorTitle='Значение из списка')
            ws.add_data_validation(dv); self.dvs[ref] = dv
        self.dvs[ref].add(coord)

    def put(self, col, val, font=f_norm, fill=None, align=WRAP, box=True):
        c = self.ws.cell(row=self.r, column=col, value=val)
        c.font = font; c.alignment = align
        if fill: c.fill = fill
        if box: c.border = BOX
        return c

    def merge(self, c1, c2):
        self.ws.merge_cells(start_row=self.r, start_column=c1, end_row=self.r, end_column=c2)

    def spec_cell(self, text):
        self.ws.cell(row=self.r, column=1, value=text).font = Font(name=FONT, size=8, color='999999')

    def note_doc(self, cell, doc, kg=''):
        if doc or kg:
            txt = ('Документ: ' + doc if doc else '') + (('\n' if doc else '') + 'Где взять (форма, счёт, госорган): ' + kg if kg else '')
            cell.comment = Comment(txt, 'Кыргыз Рейтинг', width=360, height=150 if kg else 110)
            for d in re.split(r';\s*', doc):
                if d.strip():
                    self.docs.append((d.strip().rstrip('.'), self.cur))

    # ── обозначения (переопределяются в заявке-анкете)
    def code(self, t, code):
        return '%03d' % code

    def where(self, t, cs):
        return ('Шаблон %s, стр. %s' % (t['n'], cs)) if cs else 'Шаблон %s' % t['n']

    def tpl_title(self, t):
        return 'Шаблон %s. %s' % (t['n'], t['title'])

    def abs(self, coord):
        m = re.match(r'([A-Z]+)(\d+)', coord)
        return '$%s$%s' % (m.group(1), m.group(2))

    # ── начало листа
    def top(self, T):
        ws = self.ws
        ws.sheet_view.showGridLines = False
        for k, w in COLW.items():
            ws.column_dimensions[k].width = w
        ws.column_dimensions['A'].hidden = True
        self.spec_cell('anketa|%s' % VERSION)
        c = ws.cell(row=1, column=2, value='АНКЕТА КОМПАНИИ ДЛЯ ПРИСВОЕНИЯ КРЕДИТНОГО РЕЙТИНГА · Кыргыз Рейтинг · агропромышленный комплекс'); c.font = f_title
        ws.merge_cells(start_row=1, start_column=2, end_row=1, end_column=NC)
        ws.row_dimensions[1].height = 22
        self.r = 2
        rules = ['Заполняются только жёлтые ячейки; серые не заполняются. Суммы — в валюте отчётности, целыми числами, без деления на тысячи; убыток и расход — со знаком минус.',
                 'Проценты — числом (35 = 35%); даты — ДД.ММ.ГГГГ; «да / нет» и значения из списков — стрелкой в ячейке. Если показателя нет — ячейку оставьте пустой; 0 — только если значение действительно ноль.',
                 'В графе «Документ» укажите документ, из которого взято значение: название, номер и дату. Подсказка «где взять» появляется при наведении на ячейку.',
                 'Шаблоны с условием в графе «Кто заполняет» заполняют только компании, к которым условие относится. Из двух шаблонов «Корпоративное управление» заполняется один — по форме компании (ОсОО или ОАО / ЗАО).',
                 'Не удаляйте и не переставляйте строки и столбцы: агентство загружает анкету в программу автоматически.']
        for t in rules:
            self.put(2, '•', f_small, box=False, align=WRAPC)
            self.put(3, t, f_small, box=False); self.merge(3, NC)
            ws.row_dimensions[self.r].height = 28
            self.r += 1
        self.r += 1
        self.put(2, 'Содержание (нажмите на шаблон, чтобы перейти к нему)', f_sec, box=False); self.merge(2, NC); self.r += 1
        self.toc_start = self.r
        for t in T:
            self.r += 1
        self.r += 1

    def toc(self, T):
        r = self.toc_start
        for t in T:
            c = self.ws.cell(row=r, column=2, value='Шаблон %d — %s' % (t['n'], t['title'])); c.font = Font(name=FONT, size=11, color='1E3A8A', underline='single')
            c.hyperlink = "#'%s'!B%d" % (SHEET, t['_row'])
            self.ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=NC)
            r += 1

    # ── шаблон
    def template(self, t):
        ws = self.ws
        self.cur = t['n']
        if self.r > 3:
            ws.row_breaks.append(Break(id=self.r - 1))
        t['_row'] = self.r
        self.put(2, self.tpl_title(t), f_tpl, FILL_TPL, Alignment(vertical='center')); self.merge(2, NC)
        for j in range(3, NC + 1):
            ws.cell(row=self.r, column=j).fill = FILL_TPL
        ws.row_dimensions[self.r].height = 24
        self.r += 1
        if t.get('note'):
            self.put(2, t['note'], f_small, box=False); self.merge(2, NC)
            ws.row_dimensions[self.r].height = 16 * (len(t['note']) // 150 + 1)
            self.r += 1
        kinds = {r['t'] for r in t['rows']}
        if kinds & {'f', 'y', 'x'}:
            self.rows_block(t)
        for r in t['rows']:
            if r['t'] == 'tbl':
                self.table_block(t, r)
            elif r['t'] == 'grid':
                self.grid_block(t, r)
        self.r += 1

    def header(self, years=False):
        ws = self.ws
        hdr = ['Код строки', 'Показатель', 'Единица измерения', 'Значение', None, None, None, None, 'Документ, из которого взято значение (название, номер, дата)', 'Кто заполняет']
        for j, h in enumerate(hdr):
            if h is not None or j < 8:
                c = self.put(j + 2, h, f_head, FILL_HEAD, WRAPC)
        self.merge(5, 9)
        ws.row_dimensions[self.r].height = 30
        self.r += 1
        if years:
            ry = self.abs(self.cells['report_year'])
            self.put(2, None, f_head, FILL_HEAD); self.put(3, 'годы: последний полный финансовый год — справа', f_small, FILL_HEAD); self.put(4, None, f_head, FILL_HEAD)
            for j in range(5):
                back = 4 - j
                v = ('=IF(%s="","год −%d",%s-%d)' % (ry, back, ry, back)) if back else ('=IF(%s="","последний год",%s)' % (ry, ry))
                self.put(5 + j, v, f_head, FILL_HEAD, WRAPC)
            self.put(10, None, f_head, FILL_HEAD); self.put(11, None, f_head, FILL_HEAD)
            self.r += 1

    def rows_block(self, t):
        ws = self.ws
        self.header(years=any(r['t'] == 'y' for r in t['rows']))
        code = 0
        for row in t['rows']:
            tp = row['t']
            if tp == 'h':
                self.put(2, row['text'], f_sec, FILL_SEC, Alignment(vertical='center')); self.merge(2, NC)
                for j in range(3, NC + 1): ws.cell(row=self.r, column=j).fill = FILL_SEC
                self.r += 1
                continue
            if tp == 'note':
                self.put(2, row['text'], f_small, box=False); self.merge(2, NC)
                ws.row_dimensions[self.r].height = 15 * (len(row['text']) // 160 + 1)
                self.r += 1
                continue
            if tp not in ('f', 'y', 'x'):
                continue
            code += 10
            cs = self.code(t, code)
            self.put(2, cs, f_norm, align=WRAPC)
            self.put(3, row['label'])
            self.put(4, row['unit'], align=WRAPC)
            dc = self.put(10, None, fill=FILL_IN)
            self.put(11, row.get('when') or 'все компании', f_small)
            self.note_doc(dc, row.get('doc') or '', kg_src(('y:' + row['key']) if tp == 'y' else row.get('key')))
            cells = []
            if tp == 'y':
                for j in range(5):
                    back = 4 - j
                    c = self.put(5 + j, None)
                    if back < row['years']:
                        c.fill = FILL_IN; c.number_format = '#,##0'; c.alignment = Alignment(horizontal='right', vertical='top')
                        self.validate(c.coordinate, 'num', [])
                        k = '%s_%d' % (row['key'], back)
                        cells.append('%s:%s:num' % (L(5 + j), k))
                        self.loc[k] = (t['n'], cs)
                    else:
                        c.fill = FILL_OFF
                self.loc.setdefault('y:' + row['key'], (t['n'], cs))
            else:
                c = self.put(5, None, fill=FILL_IN); self.merge(5, 9)
                for j in range(6, 10): ws.cell(row=self.r, column=j).border = BOX
                kind = row.get('kind', 'text')
                if row['unit'] == 'сом':
                    c.number_format = '#,##0'
                elif row['unit'] == '%':
                    c.number_format = '0.0'
                if kind in ('date', 'text'):
                    c.number_format = '@'
                c.alignment = Alignment(horizontal='right' if kind == 'num' else 'left', vertical='top', wrap_text=kind != 'num')
                self.validate(c.coordinate, kind, row.get('options') or [])
                if tp == 'f':
                    cells.append('E:%s:%s' % (row['key'], kind))
                    self.cells[row['key']] = c.coordinate
                    self.loc[row['key']] = (t['n'], cs)
            if cells:
                self.spec_cell('m=%s|s=%s|d=J|n=%s|r=%s|w=%s' % (','.join(cells), row.get('src') or '', t['n'], cs, self.where(t, cs)))
            lines = max(len(row['label']) // 50 + 1, len(row.get('when') or '') // 36 + 1, len(row['unit']) // 12 + 1)
            ws.row_dimensions[self.r].height = max(18, 15 * lines)
            self.r += 1

    def table_block(self, t, row):
        ws = self.ws
        cols = row['cols']
        last = 2 + len(cols)
        dcell = None
        if row.get('src'):
            self.put(2, 'Документ-источник таблицы (название, дата):', f_bold, box=False); self.merge(2, 3)
            c = self.put(4, None, fill=FILL_IN); self.merge(4, max(last, NC))
            for j in range(5, max(last, NC) + 1): ws.cell(row=self.r, column=j).border = BOX
            dcell = c.coordinate
            ws.row_dimensions[self.r].height = 22
            self.r += 1
        self.put(2, '№', f_head, FILL_HEAD, WRAPC)
        for j, c in enumerate(cols):
            txt = c['label'] + ('' if c['unit'] == 'текст' or c['unit'] in c['label'] else ', ' + c['unit'])
            self.put(3 + j, txt, f_head, FILL_HEAD, WRAPC)
        ws.row_dimensions[self.r].height = 54
        self.r += 1
        first = self.r
        sp = 't=%s|c=C|k=%s|y=%s|s=%s|d=%s|n=%s|w=%s' % (row['into'], ','.join(c['key'] for c in cols), ','.join(c['kind'] for c in cols), row.get('src') or '', dcell or '', t['n'], self.where(t, None))
        for i in range(row['rows']):
            self.put(2, i + 1, f_small, align=WRAPC)
            for j, c in enumerate(cols):
                cell = self.put(3 + j, None, fill=FILL_IN)
                if c['kind'] == 'num':
                    cell.number_format = '#,##0' if c['unit'] == 'сом' else ('0.0' if c['unit'] == '%' else 'General')
                elif c['kind'] in ('text', 'date'):
                    cell.number_format = '@'
            self.spec_cell(sp)
            self.r += 1
        for j, c in enumerate(cols):
            self.validate('%s%d:%s%d' % (L(3 + j), first, L(3 + j), self.r - 1), c['kind'], c.get('options') or [])
        sums = [j for j, c in enumerate(cols) if c['kind'] == 'num' and c['unit'] == 'сом']
        if sums:
            self.put(2, 'Итого', f_bold, box=False)
            for j in sums:
                s = self.put(3 + j, '=SUM(%s%d:%s%d)' % (L(3 + j), first, L(3 + j), self.r - 1), f_bold)
                s.number_format = '#,##0'
            self.r += 1
        self.loc['tbl:' + row['into']] = (t['n'], None)
        if row.get('note'):
            pass

    def grid_block(self, t, row):
        ws = self.ws
        cols = row['cols']
        hdr = ['Код строки', 'Вид деятельности'] + ['%s, %s' % (c['label'], c['unit']) for c in cols]
        for j, h in enumerate(hdr):
            c = self.put(2 + j, h, f_head, FILL_HEAD, WRAPC)
            if 2 <= j and cols[j - 2].get('doc'):
                c.comment = Comment('Документ: ' + cols[j - 2]['doc'], 'Кыргыз Рейтинг', width=300, height=100)
                for d in re.split(r';\s*', cols[j - 2]['doc']):
                    self.docs.append((d.strip().rstrip('.'), t['n']))
        for j in range(2 + len(cols) + 2, 10):
            self.put(j, None, f_head, FILL_HEAD)
        self.put(10, 'Документ, из которого взяты значения', f_head, FILL_HEAD, WRAPC)
        self.put(11, 'Кто заполняет', f_head, FILL_HEAD, WRAPC)
        ws.row_dimensions[self.r].height = 170 if row['name'] == 'imp' else 70
        self.r += 1
        code = 0
        for s in row['rows']:
            code += 10
            cs = self.code(t, code)
            self.put(2, cs, align=WRAPC)
            self.put(3, spec.SUBS[s]['name'])
            srcs = [k for k in (('%s_%s' % (p, s)) for p in (('s21A', 's21B', 's21V', 's21G') if row['name'] == 'raw' else ('s21G',))) if k in spec.FIELDS]
            cells = []
            for j, c in enumerate(cols):
                cell = self.put(4 + j, None)
                key = '%s_%s' % (c['key'], s)
                if (s, c['key']) in row.get('skip', set()) or key not in spec.FIELDS:
                    cell.fill = FILL_OFF
                    continue
                cell.fill = FILL_IN
                if c['kind'] == 'num':
                    cell.number_format = '0.0' if c['unit'] in ('%', 'мес.') else '#,##0'
                self.validate(cell.coordinate, c['kind'], [])
                cells.append('%s:%s:%s' % (L(4 + j), key, c['kind']))
                self.loc[key] = (t['n'], cs, j + 1)
            for j in range(4 + len(cols), 10):
                self.put(j, None, fill=FILL_OFF)
            self.put(10, None, fill=FILL_IN)
            self.put(11, 'если есть этот вид деятельности', f_small)
            self.spec_cell('m=%s|s=%s|d=J|n=%s|r=%s|w=%s' % (','.join(cells), ','.join(srcs), t['n'], cs, self.where(t, cs)))
            ws.row_dimensions[self.r].height = 30
            self.r += 1

    def signature(self):
        ws = self.ws
        self.r += 1
        ws.row_breaks.append(Break(id=self.r - 1))
        for t in ['Достоверность и полноту сведений, указанных в анкете и приложенных документах, подтверждаем.',
                  'Руководитель: ______________________ / ______________________ /      Дата: «___» ____________ 20___ г.',
                  'Главный бухгалтер: _________________ / ______________________ /',
                  'М. П. (при наличии)',
                  'Согласие на получение кредитного отчёта из кредитного бюро и на проверку по перечням и реестрам: ______________________ (подпись руководителя)',
                  '',
                  'Заполняет агентство: анкета принята «___» ____________ 20___ г., входящий № ________, аналитик ______________________']:
            c = ws.cell(row=self.r, column=2, value=t); c.font = f_bold if t.startswith('Достоверность') else (f_small if t.startswith('Заполняет') else f_norm)
            ws.merge_cells(start_row=self.r, start_column=2, end_row=self.r, end_column=NC)
            ws.row_dimensions[self.r].height = 24
            self.r += 1

    def build(self, path):
        T = build_templates()
        self.top(T)
        for t in T:
            self.template(t)
        self.toc(T)
        self.signature()
        ws = self.ws
        ws.freeze_panes = 'C2'
        ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_area = 'B1:%s%d' % (L(max(NC, 15)), self.r)
        ws.page_margins.left = ws.page_margins.right = 0.4
        self.wb.properties.title = 'Анкета компании — Кыргыз Рейтинг (АПК)'
        self.wb.properties.creator = 'Кыргыз Рейтинг'
        self.wb.save(path)
        self.T = T
        return T


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(spec.ROOT, 'templates')
    os.makedirs(out, exist_ok=True)
    b = Book()
    T = b.build(os.path.join(out, 'Шаблоны_анкеты_компании.xlsx'))
    print('шаблонов:', len(T), 'строк листа:', b.r, 'листов:', len(b.wb.sheetnames))
    for t in T:
        print(' ', t['n'], t['title'])
