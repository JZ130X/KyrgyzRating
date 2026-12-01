
# ════════════════════════════════════════════════════════════════════════════
# 15б. БЮЛЛЕТЕНЬ НБКР: СТАВКИ ПО НОВЫМ КРЕДИТАМ В СОМАХ ПО ОТРАСЛЯМ (табл. IV.2.19)
#     Файл бюллетеня (.xlsx; бывает с расширением .xls) читается без внешних библиотек.
#     Разбор таблицы и выбор ставки совпадают с web/src/engine.js (nbkrExtract, nbkrRate);
#     сверка — tools/e2e_nbkr.py
# ════════════════════════════════════════════════════════════════════════════

NBKR_TABLE_NEW = "IV.2.19"
NBKR_TABLE_PORT = "IV.2.22"


def xlsx_sheets(data, want):
    """Листы книги Excel 2007+ (zip с XML) как сетки: {имя листа: [[значение, …], …]}; только листы из want."""
    import io as _io
    import zipfile as _zf
    import xml.etree.ElementTree as ET
    if data[:4] == b"\xd0\xcf\x11\xe0":
        raise ValueError("Файл в старом формате Excel 97–2003. Откройте его в Excel и сохраните как «Книга Excel (.xlsx)».")
    if data[:2] != b"PK":
        raise ValueError("Это не файл Excel: ожидается бюллетень НБКР в формате .xlsx (или .xls, сохранённый как .xlsx).")
    z = _zf.ZipFile(_io.BytesIO(data))
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {}
    for r in rels:
        t = r.get("Target")
        t = t[1:] if t.startswith("/") else "xl/" + t
        target[r.get("Id")] = t
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
    out = {}
    for sh in wb.find("m:sheets", ns):
        name = (sh.get("name") or "").strip()
        if name not in want:
            continue
        root = ET.fromstring(z.read(target[sh.get(rid)]))
        rows = {}
        for c in root.iter("{%s}c" % ns["m"]):
            ref = c.get("r")
            col = 0
            i = 0
            while i < len(ref) and ref[i].isalpha():
                col = col * 26 + (ord(ref[i].upper()) - 64)
                i += 1
            row = int(ref[i:]) - 1
            t = c.get("t")
            v = c.find("m:v", ns)
            if t == "s":
                val = ss[int(v.text)] if v is not None else None
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter("{%s}t" % ns["m"]))
            elif t in ("str", "e", "b"):
                val = (v.text if v is not None else None) if t == "str" else None
            else:
                val = float(v.text) if v is not None and v.text not in (None, "") else None
            if val is not None and val != "":
                rows.setdefault(row, {})[col - 1] = val
        n = max(rows) + 1 if rows else 0
        grid = []
        for r in range(n):
            cells = rows.get(r, {})
            w = max(cells) + 1 if cells else 0
            grid.append([cells.get(k) for k in range(w)])
        out[name] = grid
    return out


def _cell_str(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return str(int(v)) if v == int(v) else repr(v)
    return str(v).strip()


def _nbkr_table(grid):
    """Разбор таблицы «объёмы и ставки по отраслям»: {"years": {"2025": {отрасль: [ставка, объём]}}, "months": {"2025-01": …}}."""
    first = None
    lab = None
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if isinstance(v, str) and v.strip() == "Всего":
                first, lab = r, c
                break
        if first is not None:
            break
    if first is None:
        return None
    names = dict((n, k) for k, n in NBKR_SECTORS)
    srow = {}
    for r in range(first, len(grid)):
        row = grid[r]
        s = _cell_str(row[lab]) if lab < len(row) else ""
        if s.lower().startswith("из них"):
            break
        if s in names and names[s] not in srow:
            srow[names[s]] = r
    if "total" not in srow:
        return None
    ncol = max(len(row) for row in grid[:first]) if first > 0 else 0
    ncol = max(ncol, max(len(grid[r]) for r in srow.values()))
    years, months = {}, {}
    cur_year = None
    cur_key = None
    for c in range(lab + 1, ncol):
        texts = [grid[r][c] for r in range(first) if c < len(grid[r]) and grid[r][c] is not None]
        low = " ".join(_cell_str(t).lower() for t in texts)
        is_v = "объем" in low or "объём" in low
        is_r = "ставк" in low
        if not is_v and not is_r:
            continue
        if is_v:
            mon = None
            for t in texts:
                s = _cell_str(t).rstrip("*").strip()
                if len(s) == 4 and s.isdigit() and 1990 <= int(s) <= 2100:
                    cur_year = int(s)
                elif 1 <= len(s) <= 2 and s.isdigit() and 1 <= int(s) <= 12:
                    mon = int(s)
            if cur_year is None:
                cur_key = None
                continue
            cur_key = ("m", "%04d-%02d" % (cur_year, mon)) if mon is not None else ("y", "%04d" % cur_year)
        if cur_key is None:
            continue
        dst = months if cur_key[0] == "m" else years
        for k, r in srow.items():
            v = grid[r][c] if c < len(grid[r]) else None
            if not isinstance(v, float) or v != v:
                continue
            e = dst.setdefault(cur_key[1], {}).setdefault(k, [None, None])
            e[1 if is_v else 0] = v
    def clean(d):
        out = {}
        for p in sorted(d):
            row = {}
            for k, (rt, vol) in d[p].items():
                if rt is not None and vol is not None and 0 < rt < 100 and vol > 0:
                    row[k] = [rt, vol]
            if row:
                out[p] = row
        return out
    return {"years": clean(years), "months": clean(months)}


def nbkr_extract(sheets, fname=""):
    """Ставки из бюллетеня: новые кредиты в сомах (IV.2.19) и справочно портфель в сомах (IV.2.22)."""
    tit = ""
    for row in sheets.get("Титул", []):
        for v in row:
            s = _cell_str(v)
            m = re.search(r"№\s*(\d{1,2}\s*/\s*\d{4})", s)
            if m:
                tit = "№" + m.group(1).replace(" ", "")
                break
        if tit:
            break
    if NBKR_TABLE_NEW not in sheets:
        raise ValueError("В файле нет таблицы %s «Объёмы и процентные ставки по вновь выданным кредитам в национальной валюте». Нужен бюллетень НБКР целиком." % NBKR_TABLE_NEW)
    new = _nbkr_table(sheets[NBKR_TABLE_NEW])
    if new is None or (not new["years"] and not new["months"]):
        raise ValueError("Таблица %s не распознана: не найдены строки отраслей или столбцы «общий объем» / «средневз. ставка». Возможно, НБКР изменил формат." % NBKR_TABLE_NEW)
    port = _nbkr_table(sheets[NBKR_TABLE_PORT]) if NBKR_TABLE_PORT in sheets else None
    return {"title": ("Бюллетень НБКР " + tit) if tit else "Бюллетень НБКР", "file": fname, "new": new,
            "port": {"years": port["years"]} if port else {"years": {}}}


def nbkr_parse_file(path):
    with open(path, "rb") as fh:
        data = fh.read()
    return nbkr_extract(xlsx_sheets(data, ("Титул", NBKR_TABLE_NEW, NBKR_TABLE_PORT)), os.path.basename(path))


def _norm_rate_map(d, key_re):
    out = {}
    if not isinstance(d, dict):
        return out
    for p in sorted(d):
        if not isinstance(p, str) or not re.match(key_re, p) or not isinstance(d[p], dict):
            continue
        row = {}
        for k, _n in NBKR_SECTORS:
            e = d[p].get(k)
            if isinstance(e, list) and len(e) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in e):
                rt, vol = float(e[0]), float(e[1])
                if rt == rt and vol == vol and 0 < rt < 100 and vol > 0:
                    row[k] = [rt, vol]
        if row:
            out[p] = row
    return out


def norm_nbkr(raw, notes):
    """Проверяет загруженный бюллетень в настройках; неверные записи отбрасываются."""
    if raw is None:
        return None
    if not isinstance(raw, dict) or not isinstance(raw.get("new"), dict):
        notes.append("Данные бюллетеня НБКР в настройках повреждены — не используются.")
        return None
    new = {"years": _norm_rate_map(raw["new"].get("years"), r"^\d{4}$"),
           "months": _norm_rate_map(raw["new"].get("months"), r"^\d{4}-(0[1-9]|1[0-2])$")}
    if not new["years"] and not new["months"]:
        notes.append("В данных бюллетеня НБКР нет ни одной ставки — бюллетень не используется.")
        return None
    port = raw.get("port") if isinstance(raw.get("port"), dict) else {}
    return {"title": raw_str(raw.get("title")) or "Бюллетень НБКР", "file": raw_str(raw.get("file")),
            "new": new, "port": {"years": _norm_rate_map(port.get("years"), r"^\d{4}$")}}


def nbkr_rate(nb, sector, pi):
    """Ставка бюллетеня для отрасли за отчётный период компании: (ставка %, подпись периода) или (None, причина)."""
    ry = pi["report_year"]
    if pi["fy_type"] == "year":
        if ry is None:
            return None, "не указан последний полный финансовый год"
        e = nb["new"]["years"].get("%04d" % ry, {}).get(sector)
        if e is None:
            return None, "нет годовой ставки за %d год" % ry
        return e[0], "%d г." % ry
    bal = pi["bal"]
    if bal is None:
        return None, "не указана дата баланса"
    n = 12 if pi["fy_type"] == "ltm" else pi["interim_months"]
    y, m = int(bal[0:4]), int(bal[5:7])
    keys = []
    for i in range(n):
        t = y * 12 + (m - 1) - i
        keys.append("%04d-%02d" % (t // 12, t % 12 + 1))
    keys.reverse()
    # среднее арифметическое помесячных ставок — так НБКР считает годовую ставку в той же таблице
    # (годовая = среднее 12 месяцев; LTM на 31.12 совпадает с годовой ставкой)
    sr = 0.0
    for k in keys:
        e = nb["new"]["months"].get(k, {}).get(sector)
        if e is None:
            return None, "нет помесячных данных за %s.%s" % (k[5:7], k[0:4])
        sr += e[0]
    lab = "%s.%s–%s.%s" % (keys[0][5:7], keys[0][0:4], keys[-1][5:7], keys[-1][0:4])
    return sr / len(keys), lab


def nbkr_sector_of(st, code):
    ov = st["subsectors"].get(code, {})
    return ov.get("nbkr_sector") or NBKR_DEFAULT_MAP.get(code)
