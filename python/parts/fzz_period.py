

# ════════════════════════════════════════════════════════════════════════════
# 15а. ОТЧЁТНЫЙ ПЕРИОД: ГОДЫ И ДАТЫ ОТ ПОСЛЕДНЕГО ПОЛНОГО ГОДА; ПЕРЕНОС НА СЛЕДУЮЩИЙ ГОД
#     (совпадает с web/src/period.js 1:1; сверка — tools/period_parity.py)
# ════════════════════════════════════════════════════════════════════════════

def valid_year(v):
    x = parse_num(v)
    if x is None or x < 1990 or x > 2100:
        return None
    return int(x)


def add_months_eom(iso, n):
    """Сдвиг на n месяцев; последний день месяца остаётся последним (30.06 → 31.12, 28.02.2027 → 29.02.2028)."""
    y, m, d = _ymd(iso)
    if d == _mdays(y, m):
        t = y * 12 + (m - 1) + n
        y2, m2 = t // 12, t % 12 + 1
        return "%04d-%02d-%02d" % (y2, m2, _mdays(y2, m2))
    return add_months(iso, n)


def _year_end(iso):
    return iso[5:] == "12-31"


def period_info(raw):
    """Все годы и даты, которые программа выводит из отчётного периода (для подписей полей, отчёта и переноса)."""
    r = raw if isinstance(raw, dict) else {}
    ry = valid_year(r.get("report_year"))
    fy = raw_str(r.get("fy_type")) or "year"
    if fy not in ("year", "ltm", "interim"):
        fy = "year"
    mo = parse_num(r.get("interim_months"))
    mo = int(mo) if mo in (3, 6, 9) else 6
    bal = date_iso(r.get("bal_date"))
    ev = date_iso(r.get("eval_date"))
    hy = valid_year(r.get("harvest_year"))
    out = {"report_year": ry, "fy_type": fy, "interim_months": mo, "bal": bal, "eval": ev,
           "harvest_year": hy if hy is not None else ry, "bal_assumed": False}
    # дата баланса для производных периодов: если не указана, у годовой отчётности — 31.12 последнего года
    be = bal
    if be is None and ry is not None and fy == "year":
        be = "%04d-12-31" % ry
        out["bal_assumed"] = True
    out["bal_eff"] = be
    out["years"] = [ry - i for i in range(5)] if ry is not None else None
    out["begin"] = None
    out["m12_from"] = None
    out["fc_from"] = out["fc_to"] = out["f6_to"] = None
    out["quarters"] = None
    if be is not None:
        out["begin"] = add_days(add_months_eom(be, -12), 1) if fy == "ltm" else be[0:4] + "-01-01"
        out["m12_from"] = add_days(add_months_eom(be, -12), 1)
        out["fc_from"] = add_days(be, 1)
        out["fc_to"] = add_months_eom(be, 12)
        out["f6_to"] = add_months_eom(be, 6)
        out["quarters"] = [add_months_eom(be, -3 * k) for k in (1, 2, 3)]
    out["e36_from"] = add_days(add_months(ev, -36), 1) if ev else None
    out["e60_from"] = add_days(add_months(ev, -60), 1) if ev else None
    # следующий отчётный год
    out["next_year"] = ry + 1 if ry is not None else None
    out["next_bal"] = add_months_eom(be, 12) if be is not None else None
    return out


def next_year_inputs(raw, today_iso):
    """Данные новой оценки за следующий отчётный год. Возвращает (данные, None) или (None, текст ошибки)."""
    r = raw if isinstance(raw, dict) else {}
    pi = period_info(r)
    if pi["report_year"] is None:
        return None, "Укажите последний полный финансовый год — от него считается следующий."
    cfg = NEXT_YEAR_CFG
    out = {}
    for f in FIELDS:
        k = f["key"]
        if f["card"] == "profile" and k not in cfg["reset_profile"] and k in r:
            out[k] = copy.deepcopy(r[k])
    out["report_year"] = pi["next_year"]
    if pi["next_bal"] is not None:
        out["bal_date"] = iso_ru(pi["next_bal"])
    out["eval_date"] = iso_ru(today_iso)
    for key, n in cfg["shift"]:
        for y in range(n - 1, 0, -1):
            v = r.get("%s_%d" % (key, y - 1))
            if v is not None and v != "":
                out["%s_%d" % (key, y)] = copy.deepcopy(v)
    for dst, src in cfg["pairs"]:
        v = r.get(src)
        if v is not None and v != "":
            out[dst] = copy.deepcopy(v)
    hy = valid_year(r.get("harvest_year"))
    if hy is not None:
        out["harvest_year"] = hy + 1
    for t in cfg["tables"]:
        rows = r.get(t)
        if isinstance(rows, list) and len(rows) > 0:
            out[t] = copy.deepcopy(rows)
    return out, None
