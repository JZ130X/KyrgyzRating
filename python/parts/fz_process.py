
# ════════════════════════════════════════════════════════════════════════════
# 15. ЖИЗНЕННЫЙ ЦИКЛ ОЦЕНКИ: ПРОВЕРКА, КОМИТЕТ, РЕЙТИНГОВЫЕ ДЕЙСТВИЯ, МОНИТОРИНГ
#     (правила совпадают с web/src/process.js 1:1; сверка — tools/process_parity.py)
# ════════════════════════════════════════════════════════════════════════════

COMMITTEE = COMMITTEE_CFG
DECISION_STATUS = {d["value"]: d["status"] for d in COMMITTEE["decisions"]}
DECISION_LABEL = {d["value"]: d["label"] for d in COMMITTEE["decisions"]}
ACTION_LABEL = {a["value"]: a["label"] for a in COMMITTEE["actions"]}
REVIEW_LABEL = {a["value"]: a["label"] for a in COMMITTEE["review_states"]}
WORK_STATUSES = ("draft", "check", "committee")
_PDATE_RE = re.compile(r"^([0-9]{1,2})\.([0-9]{1,2})\.([0-9]{4})$")
DOC_ID_RE = re.compile(r"^[0-9a-f]{64}$")


def _mdays(y, m):
    if m == 2:
        return 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28
    return 30 if m in (4, 6, 9, 11) else 31


def date_iso(s):
    """«ДД.ММ.ГГГГ» → «ГГГГ-ММ-ДД» (или None, если дата неверная)."""
    m = _PDATE_RE.match(raw_str(s))
    if not m:
        return None
    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if y < 1900 or mo < 1 or mo > 12 or d < 1 or d > _mdays(y, mo):
        return None
    return "%04d-%02d-%02d" % (y, mo, d)


def iso_ru(iso):
    return "%s.%s.%s" % (iso[8:10], iso[5:7], iso[0:4])


def _ymd(iso):
    return int(iso[0:4]), int(iso[5:7]), int(iso[8:10])


def add_months(iso, n):
    y, m, d = _ymd(iso)
    t = y * 12 + (m - 1) + n
    y2, m2 = t // 12, t % 12 + 1
    return "%04d-%02d-%02d" % (y2, m2, min(d, _mdays(y2, m2)))


def _ordinal(iso):
    import datetime
    y, m, d = _ymd(iso)
    return datetime.date(y, m, d).toordinal()


def add_days(iso, n):
    import datetime
    return datetime.date.fromordinal(_ordinal(iso) + n).isoformat()


def days_between(a, b):
    return _ordinal(b) - _ordinal(a)


def person_key(s):
    """ФИО для сравнения: без регистра, лишних пробелов, «ё» = «е»."""
    return " ".join(raw_str(s).lower().replace("ё", "е").split())


def _d(x):
    return x if isinstance(x, dict) else {}


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def committee_check(entry, process):
    """Проверка протокола по правилам процедуры. Возвращает ошибки этапа проверки вторым аналитиком,
    ошибки заседания комитета, предупреждения и решение (если ошибок нет)."""
    p = _d(process)
    chk = _d(p.get("check"))
    com = _d(p.get("committee"))
    e_chk, e_com, warns = [], [], []
    preparer = person_key(entry.get("analyst"))
    eval_iso = date_iso(entry.get("eval_date"))
    # 1. Проверка вторым аналитиком (принцип «четырёх глаз»)
    by = person_key(chk.get("by"))
    if not preparer:
        e_chk.append("В данных оценки не указан аналитик, подготовивший оценку (поле «Аналитик» в профиле).")
    if not by:
        e_chk.append("Не указан проверяющий — второй аналитик.")
    elif by == preparer:
        e_chk.append("Проверяющий совпадает с аналитиком, подготовившим оценку: проверку проводит другой сотрудник.")
    chk_iso = date_iso(chk.get("date"))
    if not chk_iso:
        e_chk.append("Дата проверки: укажите в формате ДД.ММ.ГГГГ.")
    elif eval_iso and chk_iso < eval_iso:
        e_chk.append("Дата проверки раньше даты оценки.")
    res = raw_str(chk.get("result"))
    if res not in ("ok", "remarks"):
        e_chk.append("Укажите результат проверки.")
    elif res == "remarks" and len(raw_str(chk.get("comment"))) < COMMITTEE["min_reason"]:
        e_chk.append("Опишите замечания проверяющего (не короче %d знаков)." % COMMITTEE["min_reason"])
    check_ok = not e_chk and res == "ok"
    # 2. Заседание комитета
    if not check_ok:
        e_com.append("Комитет рассматривает оценку только после проверки вторым аналитиком без замечаний.")
    number = raw_str(com.get("number"))
    if not number:
        e_com.append("Не указан номер протокола.")
    com_iso = date_iso(com.get("date"))
    if not com_iso:
        e_com.append("Дата заседания: укажите в формате ДД.ММ.ГГГГ.")
    elif chk_iso and com_iso < chk_iso:
        e_com.append("Дата заседания раньше даты проверки вторым аналитиком.")
    members = com.get("members") if isinstance(com.get("members"), list) else []
    seen = set()
    chairs = []
    n_voting = 0
    n_conf = 0
    votes = {"for": 0, "against": 0, "abstain": 0}
    for i, m in enumerate(members):
        m = _d(m)
        nm = person_key(m.get("name"))
        disp = raw_str(m.get("name"))
        if not nm:
            e_com.append("Состав комитета, строка %d: не указано ФИО." % (i + 1))
            continue
        if nm in seen:
            e_com.append("%s указан(а) в составе дважды." % disp)
            continue
        seen.add(nm)
        conflict = m.get("conflict") is True
        if raw_str(m.get("role")) == "chair":
            chairs.append((disp, conflict, nm))
        if preparer and nm == preparer:
            e_com.append("%s подготовил(а) оценку: докладчик не голосует и не входит в состав комитета." % disp)
            continue
        if conflict:
            n_conf += 1
            continue
        n_voting += 1
        v = raw_str(m.get("vote"))
        if v not in votes:
            e_com.append("%s: не указан голос." % disp)
            continue
        votes[v] += 1
    if len(chairs) != 1:
        e_com.append("В составе должен быть ровно один председатель (сейчас: %d)." % len(chairs))
    elif chairs[0][1]:
        e_com.append("Председатель заявил конфликт интересов — заседание ведёт другой член комитета.")
    if n_voting < COMMITTEE["quorum"]:
        e_com.append("Нет кворума: голосуют %d, нужно не меньше %d (члены с конфликтом интересов не голосуют)." % (n_voting, COMMITTEE["quorum"]))
    dec = raw_str(com.get("decision"))
    rated = entry.get("calc_status") == "rated" and _int(entry.get("final_index"))
    model_index = entry.get("final_index") if rated else None
    model_outlook = raw_str(entry.get("outlook_code")) if rated else None
    ri = com.get("rating_index")
    oc = raw_str(com.get("outlook"))
    rationale = raw_str(com.get("rationale"))
    if dec not in DECISION_STATUS:
        e_com.append("Выберите решение комитета.")
    elif DECISION_STATUS[dec] == "approved":
        if not rated:
            e_com.append("Программа не присвоила оценку (%s): комитет может только вернуть оценку на доработку или отклонить." % (raw_str(entry.get("message")) or "нет результата"))
        elif dec == "approve_dev":
            ok_ri = _int(ri) and 0 <= ri < len(RATING_SCALE)
            if not ok_ri:
                e_com.append("Выберите оценку, которую утверждает комитет.")
            if oc not in OUTLOOKS:
                e_com.append("Выберите прогноз, который утверждает комитет.")
            if ok_ri and oc in OUTLOOKS and ri == model_index and oc == model_outlook:
                e_com.append("Оценка и прогноз совпадают с программой — выберите «%s»." % DECISION_LABEL["approve"])
            if len(rationale) < COMMITTEE["min_rationale"]:
                e_com.append("Обоснование отклонения от программы — не короче %d знаков." % COMMITTEE["min_rationale"])
    elif len(rationale) < COMMITTEE["min_reason"]:
        e_com.append("Укажите причину решения (не короче %d знаков)." % COMMITTEE["min_reason"])
    if dec in DECISION_STATUS and n_voting >= COMMITTEE["quorum"] and votes["for"] * 2 <= n_voting:
        e_com.append("Решение не принято: «за» %d из %d голосующих — нужно больше половины." % (votes["for"], n_voting))
    decision = None
    if not e_chk and not e_com:
        st = DECISION_STATUS[dec]
        decision = {
            "decision": dec, "decision_label": DECISION_LABEL[dec], "status": st, "protocol": number,
            "date": iso_ru(com_iso), "date_iso": com_iso, "check_by": raw_str(chk.get("by")), "check_date": iso_ru(chk_iso),
            "votes_for": votes["for"], "votes_against": votes["against"], "votes_abstain": votes["abstain"],
            "voting": n_voting, "conflicts": n_conf, "chair": chairs[0][0],
            "model_index": model_index, "model_national": entry.get("final_national") if rated else None, "model_outlook": model_outlook,
            "final_index": None, "final_national": None, "final_internal": None, "outlook_code": None, "outlook_label": None,
            "deviation": None, "rationale": rationale,
        }
        if st == "approved":
            fi = model_index if dec == "approve" else ri
            fo = model_outlook if dec == "approve" else oc
            decision.update({"final_index": fi, "final_national": RATING_SCALE[fi]["national"], "final_internal": RATING_SCALE[fi]["internal"],
                             "outlook_code": fo, "outlook_label": OUTLOOKS[fo]["label"], "deviation": fi - model_index})
            dv = fi - model_index
            if dv != 0:
                warns.append("Решение комитета отличается от оценки программы на %d ступ. (%s → %s)%s." % (
                    abs(dv), RATING_SCALE[model_index]["national"], RATING_SCALE[fi]["national"],
                    " — значительное отклонение" if abs(dv) > COMMITTEE["big_deviation"] else ""))
            elif fo != model_outlook:
                warns.append("Комитет изменил прогноз программы: %s → %s." % (OUTLOOKS[model_outlook]["label"], OUTLOOKS[fo]["label"]))
    return {"errors_check": e_chk, "errors_committee": e_com, "warnings": warns, "check_ok": check_ok,
            "votes": votes, "voting": n_voting, "conflicts": n_conf, "decision": decision}


def deviation_text(dv):
    """Отклонение решения комитета от программы: индекс больше — оценка ниже."""
    if not _int(dv):
        return ""
    if dv == 0:
        return "нет"
    return ("ниже на %d ступ." if dv > 0 else "выше на %d ступ.") % abs(dv)


def withdrawal_check(entry, process):
    p = _d(process)
    d = _d(p.get("decision"))
    w = _d(p.get("withdrawal"))
    errs = []
    if d.get("status") != "approved":
        errs.append("Отозвать можно только оценку, утверждённую комитетом.")
    w_iso = date_iso(w.get("date"))
    if not w_iso:
        errs.append("Дата отзыва: укажите в формате ДД.ММ.ГГГГ.")
    elif d.get("date_iso") and w_iso < d["date_iso"]:
        errs.append("Дата отзыва раньше даты решения комитета.")
    if len(raw_str(w.get("reason"))) < COMMITTEE["min_reason"]:
        errs.append("Укажите причину отзыва (не короче %d знаков)." % COMMITTEE["min_reason"])
    if not person_key(w.get("by")):
        errs.append("Укажите, кто оформил отзыв.")
    return errs


def process_verify(e):
    """Перепроверка зафиксированного решения по протоколу (при записи в архив на сервере).
    Возвращает (None, []) — решения нет; (True, []) — решение воспроизводится; (False, ошибки)."""
    p = e.get("process")
    if not isinstance(p, dict) or not isinstance(p.get("decision"), dict):
        return None, []
    r = committee_check(e, p)
    errs = r["errors_check"] + r["errors_committee"]
    if not errs and canonical(r["decision"]) != canonical(p["decision"]):
        errs.append("Сохранённое решение не совпадает с протоколом.")
    if isinstance(p.get("withdrawal"), dict):
        errs += withdrawal_check(e, p)
    return (not errs), errs


def expected_status(e):
    p = _d(e.get("process"))
    d = _d(p.get("decision"))
    if not d.get("status"):
        return None
    return "withdrawn" if isinstance(p.get("withdrawal"), dict) else d["status"]


def company_key(e):
    inn = "".join(raw_str(e.get("inn")).split())
    return ("inn:" + inn) if inn else ("name:" + person_key(e.get("company")))


def _approved_decision(e):
    d = _d(_d(e.get("process")).get("decision"))
    if d.get("status") == "approved" and date_iso(d.get("date")) and _int(d.get("final_index")):
        return d
    return None


def rating_events(entries):
    ev = []
    for e in entries:
        if not isinstance(e, dict):
            continue
        d = _approved_decision(e)
        if not d:
            continue
        p = e["process"]
        eid = raw_str(e.get("id"))
        ev.append((date_iso(d["date"]), 0, raw_str(p.get("finalized_at")), eid, "decision", e))
        w = p.get("withdrawal")
        if isinstance(w, dict) and date_iso(w.get("date")):
            ev.append((date_iso(w["date"]), 1, raw_str(w.get("at")), eid, "withdraw", e))
    ev.sort(key=lambda x: x[:4])
    return ev


def _action(code, key, e, iso, prev, state, reason=None):
    return {"key": key, "company": raw_str(e.get("company")), "inn": raw_str(e.get("inn")), "entry_id": raw_str(e.get("id")),
            "date": iso_ru(iso), "date_iso": iso, "action": code, "action_label": ACTION_LABEL[code],
            "prev_national": prev["national"] if prev else None, "prev_outlook": prev["outlook_label"] if prev else None,
            "national": state["national"] if state else None, "outlook": state["outlook_label"] if state else None,
            "protocol": state["protocol"] if state else None, "deviation": state["deviation"] if state else None, "reason": reason}


def rating_actions(entries):
    """Рейтинговые действия по компаниям в хронологическом порядке и текущее состояние каждой компании."""
    cur = {}
    out = []
    for iso, _o, _at, eid, kind, e in rating_events(entries):
        key = company_key(e)
        prev = cur.get(key)
        d = e["process"]["decision"]
        if kind == "decision":
            fi, oc = d["final_index"], d.get("outlook_code")
            if prev is None:
                code = "assigned"
            elif fi < prev["index"]:
                code = "upgraded"
            elif fi > prev["index"]:
                code = "downgraded"
            elif oc != prev["outlook_code"]:
                code = "review" if oc == "REVIEW" else "outlook"
            else:
                code = "affirmed"
            state = {"entry_id": eid, "index": fi, "national": d.get("final_national"), "internal": d.get("final_internal"),
                     "outlook_code": oc, "outlook_label": d.get("outlook_label"), "date": iso_ru(iso), "date_iso": iso,
                     "protocol": raw_str(d.get("protocol")), "deviation": d.get("deviation"),
                     "company": raw_str(e.get("company")), "inn": raw_str(e.get("inn")), "report_year": raw_str(e.get("report_year"))}
            out.append(_action(code, key, e, iso, prev, state))
            cur[key] = state
        elif prev is not None and prev["entry_id"] == eid:
            out.append(_action("withdrawn", key, e, iso, prev, None, raw_str(e["process"]["withdrawal"].get("reason"))))
            cur[key] = None
    return out, cur


def review_due(state):
    if state["outlook_code"] == "REVIEW":
        return add_days(state["date_iso"], COMMITTEE["watch_review_days"])
    return add_months(state["date_iso"], COMMITTEE["review_months"])


def monitoring(entries, today_iso):
    """Действующие оценки и сроки пересмотра на дату today_iso («ГГГГ-ММ-ДД»)."""
    actions, cur = rating_actions(entries)
    in_work = {}
    for e in entries:
        if isinstance(e, dict) and e.get("status") in WORK_STATUSES:
            k = company_key(e)
            in_work[k] = in_work.get(k, 0) + 1
    active, withdrawn = [], []
    for key in sorted(cur):
        st = cur[key]
        if st is None:
            last = [a for a in actions if a["key"] == key][-1]
            withdrawn.append({"key": key, "company": last["company"], "inn": last["inn"], "date": last["date"], "date_iso": last["date_iso"],
                              "reason": last["reason"], "prev_national": last["prev_national"], "in_work": in_work.get(key, 0)})
            continue
        nxt = review_due(st)
        left = days_between(today_iso, nxt)
        state = "overdue" if left < 0 else ("soon" if left <= COMMITTEE["soon_days"] else "ok")
        row = dict(st)
        row.update({"key": key, "next_review_iso": nxt, "next_review": iso_ru(nxt), "days_left": left, "review_state": state,
                    "review_label": REVIEW_LABEL[state], "in_work": in_work.get(key, 0),
                    "review_basis": ("прогноз «На пересмотре»: не позднее %d дней" % COMMITTEE["watch_review_days"]) if st["outlook_code"] == "REVIEW"
                    else ("плановый пересмотр через %d месяцев" % COMMITTEE["review_months"])})
        active.append(row)
    active.sort(key=lambda x: (x["next_review_iso"], x["company"], x["key"]))
    withdrawn.sort(key=lambda x: (x["date_iso"], x["key"]), reverse=True)
    counts = {"active": len(active), "overdue": sum(1 for a in active if a["review_state"] == "overdue"),
              "soon": sum(1 for a in active if a["review_state"] == "soon"), "withdrawn": len(withdrawn)}
    return {"today": today_iso, "active": active, "withdrawn": withdrawn, "actions": actions, "counts": counts}


# ── Документы-основания (файлы хранятся отдельно от архива, имя файла = SHA-256 содержимого)

def docs_of(inputs):
    """Список (поле, описание файла) из inputs["docs"]. Документы не влияют на расчёт."""
    d = inputs.get("docs") if isinstance(inputs, dict) else None
    out = []
    if isinstance(d, dict):
        for k in sorted(d):
            lst = d[k]
            if not isinstance(lst, list):
                continue
            for m in lst:
                if isinstance(m, dict) and isinstance(m.get("id"), str) and DOC_ID_RE.match(m["id"]):
                    out.append((k, m))
    return out


def files_dir(archive_path=None):
    return os.path.join(os.path.dirname(os.path.abspath(archive_path or default_archive_path())), "kyrgyz_rating_files")


def file_store(data, folder):
    sha = hashlib.sha256(data).hexdigest()
    if not os.path.isdir(folder):
        os.makedirs(folder)
    path = os.path.join(folder, sha)
    if not os.path.exists(path):
        tmp = path + ".tmp"
        with open(tmp, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    return sha


def file_ok(folder, fid, deep=False):
    if not DOC_ID_RE.match(fid or ""):
        return False
    path = os.path.join(folder, fid)
    if not os.path.isfile(path):
        return False
    if deep:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest() == fid
    return True


def doc_field_label(key):
    if key == "_general":
        return "Общие документы компании"
    f = next((x for x in FIELDS if x["key"] == key), None)
    return f["group"] if f else key
