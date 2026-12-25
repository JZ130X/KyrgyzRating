
# ════════════════════════════════════════════════════════════════════════════
# 15. САМОПРОВЕРКА
# ════════════════════════════════════════════════════════════════════════════

# Эталонные хэши результатов обучающих примеров: любое изменение формул меняет хэш
GOLDEN = {
    "dairy": "5857f2a374303ddee685cda07741f56acdc037365313d7232ca99a8b3673d5fe",
    "garden": "56d2e8d2456ced76bb0c1ee092d7856734b073e444b6e84d68231c2f13818978",
    "mill": "96d24d430748c673a0142e94d12ee30cfc5f9172a85b7d6bb246cf5e9de46caf",
    "holding": "5715bd44a6c60addbd04bd005f59e5651d6c685db617b9f0b35e25af229a5106",
    "problem": "52b3ea1e563edfdd2abaa17b85bdfe7b97f9c3821d40aed378f1ee96562ecead",
}

def _base():
    return {"subsector": "DAI", "rev_0": 1000 * M, "op_0": 100 * M, "da_0": 20 * M}

def selftest(verbose=False):
    checks = []

    def chk(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    # 1. Примеры скоркарда
    r = compute({"subsector": "DAI", "rev_0": 1600 * M, "op_0": 1})
    chk("В.1: выручка 1 600 млн сом → 11,03", r["sf"]["1.1"]["score"] == 11.03, r["sf"]["1.1"]["score"])
    r = compute({"subsector": "DAI", "rev_0": 17500 * M, "op_0": 1})
    chk("В.1: выручка 17 500 млн сом → 1,0", r["sf"]["1.1"]["score"] == 1.0, r["sf"]["1.1"]["score"])
    b = _base()
    b.update({"i14A": 18, "s14A": "x", "i14B": 52, "i14V": 64, "i14G": 22})
    r = compute(b)
    chk("В.2: пример 1.4 → 10,05", r["sf"]["1.4"]["score"] == 10.05, r["sf"]["1.4"]["score"])
    g = compute(DEMO_CASES["garden"]["inputs"])
    parts = g["sf"]["2.1"]["parts"]
    chk("2.1.7: балл 2.1.2 = 7,05", parts[1]["score"] == 7.05, parts[1]["score"])
    chk("2.1.7: балл 2.1.1 = 10,20", parts[0]["score"] == 10.2, parts[0]["score"])
    chk("2.1.7: балл 2.1 = 8,00", g["sf"]["2.1"]["score"] == 8.0, g["sf"]["2.1"]["score"])
    chk("2.1.7: приведённая площадь 390 га → 13,62", g["sf"]["1.6"]["value"] == 390 and g["sf"]["1.6"]["score"] == 13.62, g["sf"]["1.6"]["score"])
    gc = parts[1]["garden"]
    chk("2.1.7: нормативный сбор 2 871 + 2 655 + 2 385 т", [q(x, 6) for x in gc["norms"]] == [2871, 2655, 2385], gc["norms"])
    chk("Сад: густота 800 → полуинтенсивная, норматив 14,5 т/га (переходная зона)", garden_type("apple_int", 8000, 10)[:2] == ("apple_semi", 14.5))
    chk("Сад: густота 2 400 → интенсивная, 45 т/га; 1 000 → 20 т/га; 500 → 9 т/га", garden_type("apple_trad", 24000, 10)[:2] == ("apple_int", 45.0) and garden_type("apple_int", 10000, 10)[1] == 20 and garden_type("apple_int", 5000, 10)[1] == 9)
    b = _base()
    b.update({"r61_report": "yes", "i61_max36": 12})
    r = compute(b)
    chk("6.1: просрочка 12 дней → 6,3", r["sf"]["6.1"]["score"] == 6.3, r["sf"]["6.1"]["score"])
    b = _base()
    b.update({"p62_sup": 220, "p62_tax": 30, "p62_soc": 15, "p62_wage": 25, "p62_oth": 10, "i62_overdue": 24})
    r = compute(b)
    chk("6.2: 8% → 9,0", r["sf"]["6.2"]["score"] == 9.0, r["sf"]["6.2"]["score"])
    b["f62_tax90"] = True
    r = compute(b)
    chk("6.2: налоги просрочены > 90 дней → 13,5", r["sf"]["6.2"]["score"] == 13.5, r["sf"]["6.2"]["score"])
    b["f62_noaging"] = True
    r = compute(b)
    chk("6.2: аналитики по срокам нет, но налоги просрочены > 90 дней → 13,5", r["sf"]["6.2"]["score"] == 13.5, r["sf"]["6.2"]["score"])
    chk("Значение ровно на границе: 4,8 / 24 = 0,2 → Caa (1.2.Б)", rule_category(4.8 / 24, IND["1.2.Б"]["rules"], IND["1.2.Б"]["else"]) == "Caa")
    b = _base()
    b.update({"p62_sup": 300, "i62_overdue": 1.5})
    r = compute(b)
    chk("6.2: 0,5% → 1,0", r["sf"]["6.2"]["score"] == 1.0, r["sf"]["6.2"]["score"])
    # 2. Правило границ
    chk("Граница «меньше = лучше»: 15% покупателя → A", rule_category(15, IND["1.4.А"]["rules"], "Ca") == "A")
    chk("Граница «меньше = лучше»: 15,01% → Baa", rule_category(15.01, IND["1.4.А"]["rules"], "Ca") == "Baa")
    chk("Граница «больше = лучше»: 1,0x → Baa", rule_category(1.0, IND["1.2.Б"]["rules"], "Ca") == "Baa")
    chk("Количественный: Debt/EBITDA 0,5 → Aaa", category_for_value(0.5, METRICS["de"]["bounds"], "lower") == "Aaa")
    chk("Количественный: просрочка 6 дней → A", category_for_value(6, METRICS["overdue"]["bounds"], "lower", True) == "A")
    chk("Шкала: 10,50 → Baa3", RATING_SCALE[rating_index(10.5)]["internal"] == "Baa3")
    chk("Шкала: 10,51 → Ba1", RATING_SCALE[rating_index(10.51)]["internal"] == "Ba1")
    chk("Шкала: 20,6 → C", RATING_SCALE[rating_index(20.6)]["internal"] == "C")
    # 3. Пропуски и источники
    b = _base()
    b.update({"i13A": 60})
    r = compute(b)
    chk("Значение без источника считается отсутствующим (12)", r["sf"]["1.3"]["indicators"][0]["missing"])
    chk("Более 50% веса без данных → не лучше 15", r["sf"]["1.3"]["score"] == 15)
    b = _base()
    b.update({"m12_share": 30, "m12_other": 10, "s12": "оценка компании", "s12_type": "company"})
    r = compute(b)
    chk("1.2: данные самой компании не принимаются", r["sf"]["1.2"]["indicators"][0]["missing"] and r["sf"]["1.2"]["indicators"][1]["missing"])
    # 4. Реструктуризации (6.1.1)
    b = _base()
    b.update({"eval_date": "16.11.2026", "r61_report": "yes", "i61_max36": 0, "restr": [
        {"date": "01.02.2024", "reason": "distress", "docs": True},
        {"date": "01.03.2025", "reason": "distress", "docs": True}]})
    r = compute(b)
    _bs = _base()
    _bs.update({"f53_sanct": True, "f53_crim": True})
    _rs = compute(_bs)
    _it = [x for x in _rs["adj"]["items"] if x["id"] == "aml"]
    chk("Санкции и уголовное дело вместе → −1 ступень и итог не выше B1, 5.3 = 20", len(_it) == 1 and _it[0]["notches"] == -1 and _rs["adj"]["cap_b1"] and _rs["sf"]["5.3"]["score"] == 20, _it)
    _bc = _base()
    _bc.update({"r61_report": "refused", "f61_writeoff": True})
    _rc = compute(_bc)
    _it = [x for x in _rc["adj"]["items"] if x["id"] == "credit"]
    chk("Дефолт и отказ в согласии вместе → −3 ступени, 6.1 = 20", len(_it) == 1 and _it[0]["notches"] == -3 and _rc["sf"]["6.1"]["score"] == 20 and _rc["adj"]["cap_b1"], _it)
    chk("Вторая вынужденная реструктуризация за 36 месяцев → вид 4", r["restr"][1]["type"] == 4 and r["credit"]["default"])
    chk("Дефолт: 6.1 = 20, итог не лучше B1", r["sf"]["6.1"]["score"] == 20 and r["index"] >= CAP_B1_INDEX)
    b["restr"] = [{"date": "01.03.2025", "reason": "system", "docs": True}]
    r = compute(b)
    chk("Системная реструктуризация не учитывается", r["restr"][0]["type"] == 1 and not r["credit"]["type3"] and not r["credit"]["default"])
    b["restr"] = [{"date": "01.03.2025", "reason": "system", "docs": False}]
    r = compute(b)
    chk("Без документов → вид 3: 6.1 не лучше 10,5, без корректировки", r["restr"][0]["type"] == 3 and r["sf"]["6.1"]["score"] == 10.5)
    b["restr"] = [{"date": "01.03.2025", "reason": "technical", "docs": True, "old_rate": 18, "new_rate": 12, "nbkr_rate": 15}]
    r = compute(b)
    chk("Ставка ниже рыночной → вид 4", r["restr"][0]["type"] == 4)
    b["restr"][0]["subsidy"] = True
    r = compute(b)
    chk("Снижение ставки за счёт субсидии — не ниже рыночной (вид 2)", r["restr"][0]["type"] == 2)
    b["restr"] = [{"date": "01.03.2019", "reason": "distress", "docs": True, "writeoff": True}]
    r = compute(b)
    chk("Реструктуризация старше 5 лет не учитывается", not r["credit"]["default"])
    # 5. Стоп-факторы и достаточность
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s["f53_list"] = True
    r = compute(s)
    chk("Стоп-фактор ПФПД/ЛПД → оценка не присваивается", r["status"] == "stop" and r["message"] == "Оценка не присваивается: стоп-фактор ПФПД/ЛПД")
    W = "Постановление о возбуждении дела № 45 от 10.02.2026, выписка из реестра"
    s = dict(DEMO_CASES["dairy"]["inputs"])
    r0 = compute(s)
    s.update({"q_keyman": "m1", "q_keyman_why": W})
    r = compute(s)
    chk("Качественная: ключевое лицо с обоснованием → −1", r["adj"]["notches"] == r0["adj"]["notches"] - 1)
    s["q_keyman_why"] = "коротко"
    r = compute(s)
    chk("Качественная без обоснования → 0 и предупреждение", r["adj"]["notches"] == r0["adj"]["notches"] and any("обоснование короче" in w for w in r["warnings"]))
    s.update({"q_keyman_why": W, "q_owner": "m2", "q_owner_why": W, "q_court": "m2", "q_court_why": W})
    r = compute(s)
    chk("Качественные вместе не больше −2", r["adj"]["notches"] == r0["adj"]["notches"] - 2 and any(i["id"] == "q_limit" for i in r["adj"]["items"]))
    s = dict(DEMO_CASES["dairy"]["inputs"])
    r0 = compute(s)
    s.update({"q_offtake": "p2", "q_offtake_why": W})
    r = compute(s)
    chk("Гарантированный сбыт на 2 года и дольше → +2", r["adj"]["notches"] == r0["adj"]["notches"] + 2)
    s.update({"q_assets": "p1", "q_assets_why": W, "q_devfin": "p1", "q_devfin_why": W})
    r = compute(s)
    chk("Качественные вместе не больше +2", r["adj"]["notches"] == r0["adj"]["notches"] + 2 and any(i["id"] == "q_limit" for i in r["adj"]["items"]))
    WI = "С 01.03.2027 вводится пошлина 15% на ввоз; 40% выручки компании — экспорт через Казахстан; в скоркарде событие после даты отчётности не учитывается (решение Совета ЕЭК № 12 от 01.12.2026)"
    s = dict(DEMO_CASES["dairy"]["inputs"])
    r0 = compute(s)
    s.update({"ind_level": "m1", "ind_what": "Новая пошлина ЕАЭС с 2027 года", "ind_check": True, "ind_why": WI})
    r = compute(s)
    chk("Индивидуальная корректировка −1: итог на ступень хуже, оценка по модели прежняя", r["index"] == r0["index"] + 1 and r["rating_model"]["index"] == r0["index"])
    s["ind_check"] = False
    r = compute(s)
    chk("Индивидуальная без подтверждения «нет в скоркарде» → 0", r["index"] == r0["index"] and r["rating_model"] is None)
    s.update({"ind_check": True, "ind_level": "m2", "q_owner": "m2", "q_owner_why": W, "q_court": "m2", "q_court_why": W})
    r = compute(s)
    s2 = dict(DEMO_CASES["dairy"]["inputs"])
    s2.update({"ind_level": "p2", "ind_what": "Новый экспортный контракт", "ind_check": True, "ind_why": WI, "q_offtake": "p2", "q_offtake_why": W})
    r2 = compute(s2)
    chk("Качественные и индивидуальная вместе не больше +2", r2["adj"]["notches"] == r0["adj"]["notches"] + 2 and any(i["id"] == "ind_limit" for i in r2["adj"]["items"]))
    chk("Качественные и индивидуальная вместе не больше −3", r["adj"]["notches"] == r0["adj"]["notches"] - 3 and any(i["id"] == "ind_limit" for i in r["adj"]["items"]))
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s.update({"permit_share": 40, "f_permit_active": True})
    r = compute(s)
    e1 = [i for i in r["adj"]["items"] if i["id"] == "event"][0]["notches"]
    s["f22_quar"] = True
    r = compute(s)
    e2 = [i for i in r["adj"]["items"] if i["id"] == "event"][0]["notches"]
    chk("Действующее ограничение учтено в 2.2 → событийный риск −1, а не −2", e1 == -2 and e2 == -1)
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s.update({"state_share": 60, "q_support": "p1", "q_support_why": W})
    r = compute(s)
    chk("Поддержка группы не складывается с государственной", [i for i in r["adj"]["items"] if i["id"] == "q_support"][0]["skip"] == "dup")
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s["i_undisclosed"] = 30
    r = compute(s)
    chk("Нераскрыто более 25% капитала → стоп-фактор", r["status"] == "stop")
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s["liabeq_end"] = 1700 * M
    s["cfs_change"] = 50 * M
    r = compute(s)
    chk("Провалены тесты 1 и 2 → недостаточно информации", r["status"] == "insufficient")
    r = compute({"subsector": "DAI"})
    chk("Нет отчётности → недостаточно информации", r["status"] == "insufficient")
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s["f53_sanct"] = True
    r = compute(s)
    chk("Санкции США/ЕС/Великобритании: 5.3 = 20, итог не выше B1", r["sf"]["5.3"]["score"] == 20 and r["index"] >= CAP_B1_INDEX)
    # 6. Блок 4: сезонный долг и запасы (мельница)
    m = compute(DEMO_CASES["mill"]["inputs"])
    d = m["b4"]["debt"]
    chk("Сезонный долг: среднее за 4 квартала (747,5 млн)", q(d["d43"] / M, 6) == 747.5, d["d43"])
    chk("Вычет запасов на каждую дату и среднее (301,25 млн)", q(d["d41"] / M, 6) == 301.25, d["d41"])
    chk("4.4: краткосрочный долг — максимум квартальных (820 млн)", q(d["st44"] / M, 6) == 820)
    s = dict(DEMO_CASES["mill"]["inputs"])
    for k in ("q_inv_1", "q_inv_2", "q_inv_3"):
        s.pop(k)
    r = compute(s)
    chk("Запасы только на дату баланса → без усреднения", r["b4"]["debt"]["mode"] == "bal_inv" and q(r["b4"]["debt"]["d41"] / M, 6) == 370)
    # 7. Рыночная ставка
    p = compute(DEMO_CASES["problem"]["inputs"])
    chk("Ставка выше 50% ключевой — проценты не пересчитываются", not p["b4"]["int"]["recompute"])
    s = dict(DEMO_CASES["problem"]["inputs"])
    s["fin_int"] = 0
    r = compute(s)
    chk("Долг есть, процентов нет → пересчёт по рыночной ставке 16%", r["b4"]["int"]["recompute"] and q(r["b4"]["int"]["used"] / M, 6) == 21.6)
    # 8. Прогноз по оценке: порядок проверки
    ctx0 = build_ctx({"subsector": "DAI"}, default_settings())
    chk("Прогнозная выше на 1 и стрессовая ниже на 3 → «Развивающийся»", outlook(ctx0, 10, 9, 13)["code"] == "DEVELOPING")
    chk("Прогнозная ниже на 1 → «Негативный»", outlook(ctx0, 10, 11, 10)["code"] == "NEGATIVE")
    chk("Прогнозная выше на 1, стресс −1 → «Позитивный»", outlook(ctx0, 10, 9, 11)["code"] == "POSITIVE")
    chk("Прогнозная выше на 1, стресс −2 → «Стабильный»", outlook(ctx0, 10, 9, 12)["code"] == "STABLE")
    # 9. Агрохолдинг
    h = compute(DEMO_CASES["holding"]["inputs"])
    chk("Агрохолдинг: сегменты от 10% выручки (4 сегмента)", h["main"] == "INT" and len(h["segs"]) == 4 and not any("А.2" in w for w in h["warnings"]))
    chk("Смешанная шкала маржи по долям групп", abs(h["gshare"]["I"] - 0.25) < 1e-9 and abs(h["gshare"]["III"] - 0.35) < 1e-9)
    s = dict(DEMO_CASES["holding"]["inputs"])
    for c in SEGMENT_SUBS:
        s.pop("sh_" + c, None)
    r = compute(s)
    chk("Агрохолдинг без долей выручки → расчёт невозможен", r["status"] == "error")
    s["sh_DAI"] = 70
    s["sh_FED"] = 30
    r = compute(s)
    chk("Агрохолдинг с долей 70% → предупреждение по правилу А.2", any("А.2" in w for w in r["warnings"]))
    # 9а. Выбор подсектора
    mm = compute(DEMO_CASES["mill"]["inputs"])
    chk("Выбранный подсектор применяется (мельница → группа маржи I, сезонный долг)", mm["main"] == "FLR" and mm["group"] == "I" and mm["seasonal"] and mm["sub_source"] == "selected")
    s = dict(DEMO_CASES["mill"]["inputs"])
    s["subsector"] = "DAI"
    r = compute(s)
    chk("Смена подсектора меняет шкалы (мельница как молочный завод → группа II)", r["main"] == "DAI" and r["group"] == "II" and not r["seasonal"])
    s = dict(DEMO_CASES["mill"]["inputs"])
    s.pop("subsector")
    s.update({"sh_FLR": 85, "sh_FED": 15})
    r = compute(s)
    chk("Подсектор не выбран → по долям выручки (А.2) с предупреждением, результат тот же", r["main"] == "FLR" and r["sub_source"] == "shares" and r["result_hash"] == mm["result_hash"])
    r = compute({"rev_0": 1})
    chk("Подсектор не выбран и долей нет → расчёт невозможен", r["status"] == "error")
    # 10. Повторяемость и настройки
    a1 = compute(DEMO_CASES["dairy"]["inputs"])
    a2 = compute(json.loads(json.dumps(DEMO_CASES["dairy"]["inputs"])))
    chk("Повторный расчёт даёт тот же хэш", a1["result_hash"] == a2["result_hash"])
    w = dict(sub_default_params("DAI")["weights"])
    w["1.1"] = 10
    w["1.2"] = 2
    st = {"subsectors": {"DAI": {"weights": w}}}
    a3 = compute(DEMO_CASES["dairy"]["inputs"], st)
    chk("Веса подсектора из настроек применяются к его компаниям", a3["result_hash"] != a1["result_hash"] and a3["settings_changed"] and a3["sf"]["1.1"]["weight"] == 10)
    m2 = compute(DEMO_CASES["mill"]["inputs"], st)
    chk("Веса другого подсектора не меняют результат", m2["result_hash"] == mm["result_hash"] and not m2["settings_changed"])
    st2 = {"subsectors": {"FLR": {"margin": [30, 25, 20, 16, 12, 9, 6, 3, 0], "bounds": {"de": [0, 1, 2, 3, 4, 5, 6, 8, 10]}}}}
    m3 = compute(DEMO_CASES["mill"]["inputs"], st2)
    chk("Пороги подсектора (маржа 3.1, Debt/EBITDA) применяются", m3["sf"]["3.1"]["score"] != mm["sf"]["3.1"]["score"] and m3["sf"]["4.1"]["score"] != mm["sf"]["4.1"]["score"])
    st3 = {"subsectors": {"DAI": {"margin": [30, 25, 20, 16, 12, 9, 6, 3, 0]}}}
    h2 = compute(DEMO_CASES["holding"]["inputs"], st3)
    chk("Агрохолдинг: пороги маржи сегмента входят в смешанную шкалу", h2["sf"]["3.1"]["score"] != h["sf"]["3.1"]["score"] and h2["settings_changed"])
    leg, _n = normalize_settings({"weights": w, "market_rate": 16})
    chk("Прежний формат настроек переносится во все подсекторы", len(leg["subsectors"]) == len(SUBSECTOR_ORDER) and leg["subsectors"]["FLR"]["weights"]["1.1"] == 10)
    bad, notes = normalize_settings({"subsectors": {"DAI": {"bounds": {"de": [1, 2, 3]}}}})
    chk("Неверные пороги заменяются порогами методологии", bad["subsectors"] == {} and len(notes) == 1)
    # 11. Валюта и аннуализация
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s.update({"currency": "USD", "rate_avg": 87.45, "rate_end": 87.0})
    for k in list(s.keys()):
        pass
    r = compute(s)
    chk("Отчётность в USD: выручка пересчитывается по среднему курсу", abs(r["sf"]["1.1"]["value"] - 2450 * 87.45) < 1e-6)
    s = dict(DEMO_CASES["dairy"]["inputs"])
    s.update({"fy_type": "interim", "interim_months": "6", "interim_typical": True})
    r = compute(s)
    chk("Полугодие × 2 и справочный сценарий −30%", abs(r["sf"]["1.1"]["value"] - 4900) < 1e-6 and r["ref30"] is not None)
    s["interim_typical"] = False
    r = compute(s)
    chk("Нетипичный промежуточный период → недостаточно информации", r["status"] == "insufficient")
    # 12. Эталонные хэши обучающих примеров
    for k in DEMO_ORDER:
        rr = compute(DEMO_CASES[k]["inputs"])
        if k in GOLDEN:
            chk("Эталон «%s»" % DEMO_CASES[k]["title"], rr["result_hash"] == GOLDEN[k], rr["result_hash"][:16])
    # 13. Документы и процедура комитета
    dd = json.loads(json.dumps(DEMO_CASES["dairy"]["inputs"]))
    dd["docs"] = {"s12": [{"id": "0" * 64, "name": "письмо.pdf", "type": "application/pdf", "size": 10}]}
    chk("Прикреплённые документы не меняют расчёт", compute(dd)["result_hash"] == GOLDEN.get("dairy", compute(DEMO_CASES["dairy"]["inputs"])["result_hash"]))
    ed = make_entry(DEMO_CASES["dairy"]["inputs"])
    mem = [{"name": "Председатель П. П.", "role": "chair", "vote": "for"}, {"name": "Член А. А.", "role": "member", "vote": "for"},
           {"name": "Член Б. Б.", "role": "member", "vote": "against"}]
    pr = {"check": {"by": "Второй В. В.", "date": "17.11.2026", "result": "ok"},
          "committee": {"number": "КР-1", "date": "18.11.2026", "members": mem, "decision": "approve"}}
    cr = committee_check(ed, pr)
    chk("Протокол: решение 2 из 3 «за» → утверждена оценка программы", cr["decision"] is not None and cr["decision"]["final_index"] == ed["final_index"]
        and cr["decision"]["status"] == "approved" and cr["decision"]["deviation"] == 0)
    pr2 = json.loads(json.dumps(pr))
    pr2["check"]["by"] = " абдыкадырова  а. т."
    chk("Проверяющий не может быть тем же аналитиком", any("Проверяющий совпадает" in x for x in committee_check(ed, pr2)["errors_check"]))
    pr2 = json.loads(json.dumps(pr))
    pr2["committee"]["members"].append({"name": "Абдыкадырова А. Т.", "role": "member", "vote": "for"})
    chk("Аналитик, подготовивший оценку, не голосует", any("докладчик не голосует" in x for x in committee_check(ed, pr2)["errors_committee"]))
    pr2 = json.loads(json.dumps(pr))
    pr2["committee"]["members"][2]["conflict"] = True
    chk("Конфликт интересов исключает из голосования → нет кворума", any("Нет кворума" in x for x in committee_check(ed, pr2)["errors_committee"]))
    pr2 = json.loads(json.dumps(pr))
    pr2["committee"]["members"][1]["vote"] = "abstain"
    chk("«За» не больше половины → решение не принято", any("Решение не принято" in x for x in committee_check(ed, pr2)["errors_committee"]))
    pr2 = json.loads(json.dumps(pr))
    pr2["committee"].update({"decision": "approve_dev", "rating_index": ed["final_index"] + 2, "outlook": "NEGATIVE", "rationale": "коротко"})
    chk("Отклонение от программы без обоснования (30 знаков) не принимается", any("Обоснование" in x for x in committee_check(ed, pr2)["errors_committee"]))
    pr2["committee"]["rationale"] = "Комитет учёл риск концентрации на одном покупателе после отчётной даты."
    cr2 = committee_check(ed, pr2)
    chk("Отклонение с обоснованием: оценка комитета на 2 ступени ниже программы", cr2["decision"] is not None and cr2["decision"]["deviation"] == 2
        and deviation_text(2) == "ниже на 2 ступ." and len(cr2["warnings"]) == 1)
    chk("Сроки: пересмотр через 12 месяцев, «На пересмотре» — 90 дней, 29.02 → 28.02",
        add_months("2026-11-18", 12) == "2027-11-18" and add_days("2026-11-18", 90) == "2027-02-16" and add_months("2028-02-29", 12) == "2029-02-28"
        and date_iso("31.02.2026") is None)

    def _fin(e, p, at):
        r = committee_check(e, p)
        q2 = json.loads(json.dumps(p))
        q2["decision"] = r["decision"]
        q2["finalized_at"] = at
        x = dict(e)
        x["process"] = q2
        x["status"] = r["decision"]["status"]
        return x
    e1 = _fin(ed, pr, "2026-11-18T10:00:00.000Z")
    e2 = make_entry(dict(DEMO_CASES["dairy"]["inputs"], eval_date="10.05.2027"), eid="k2")
    p2 = json.loads(json.dumps(pr))
    p2["check"]["date"] = "11.05.2027"
    p2["committee"].update({"number": "КР-7", "date": "12.05.2027", "decision": "approve_dev", "rating_index": ed["final_index"] + 1,
                            "outlook": "REVIEW", "rationale": "Существенное событие после отчётной даты: потеря ключевого покупателя."})
    e2 = _fin(e2, p2, "2027-05-12T10:00:00.000Z")
    mon = monitoring([e1, e2], "2027-07-20")
    acts = [a["action"] for a in mon["actions"]]
    chk("Рейтинговые действия: присвоен → понижен; «На пересмотре» — пересмотр через 90 дней (осталось 21 день)",
        acts == ["assigned", "downgraded"] and mon["active"][0]["next_review"] == "10.08.2027" and mon["active"][0]["review_state"] == "soon"
        and mon["active"][0]["days_left"] == 21, (acts, mon["active"][0]["next_review"], mon["active"][0]["days_left"]))
    e3 = json.loads(json.dumps(e2))
    e3["process"]["withdrawal"] = {"date": "01.08.2027", "reason": "Компания прекратила деятельность", "by": "Председатель П. П.", "at": "2027-08-01T09:00:00.000Z"}
    e3["status"] = "withdrawn"
    mon = monitoring([e1, e3], "2027-08-02")
    chk("Отзыв: оценка исключается из мониторинга, действие «Отозван»", mon["counts"]["active"] == 0 and mon["actions"][-1]["action"] == "withdrawn"
        and process_verify(e3) == (True, []))
    e4 = json.loads(json.dumps(e1))
    e4["process"]["decision"]["final_index"] = 0
    chk("Изменённое вручную решение не проходит перепроверку", process_verify(e4)[0] is False)
    # 14. Отчётный период: годы и даты от последнего полного года, проверки дат, перенос на следующий год
    dm = DEMO_CASES["dairy"]["inputs"]
    pi = period_info(dm)
    chk("Годы и даты от отчётного периода: 2025…2021, прогноз 2026, кварталы, окна 36 месяцев и 5 лет",
        pi["years"] == [2025, 2024, 2023, 2022, 2021] and pi["begin"] == "2025-01-01" and pi["fc_from"] == "2026-01-01" and pi["fc_to"] == "2026-12-31"
        and pi["quarters"] == ["2025-09-30", "2025-06-30", "2025-03-31"] and pi["e36_from"] == "2023-11-17" and pi["e60_from"] == "2021-11-17", pi)
    pi2 = period_info({"report_year": 2026, "fy_type": "interim", "interim_months": "6", "bal_date": "30.06.2027"})
    pi3 = period_info({"report_year": "2026"})
    chk("Промежуточная отчётность 30.06.2027: прогноз 01.07.2027–30.06.2028; без даты баланса — 31.12 года",
        pi2["begin"] == "2027-01-01" and pi2["fc_from"] == "2027-07-01" and pi2["fc_to"] == "2028-06-30" and pi2["f6_to"] == "2027-12-31"
        and pi3["bal_eff"] == "2026-12-31" and pi3["bal_assumed"] and add_months_eom("2027-02-28", 12) == "2028-02-29", [pi2, pi3])
    dw = json.loads(json.dumps(dm))
    dw["bal_date"] = "31.12.2024"
    rw = compute(dw)
    chk("Дата баланса не совпадает с годом → предупреждение, расчёт не меняется",
        any("не совпадает с концом последнего полного" in x for x in rw["warnings"]) and rw["result_hash"] == GOLDEN["dairy"], rw["warnings"])
    # перепродажа покупного сырья: до 10% выручки включается, больше 10% — исключается целиком
    dr = json.loads(json.dumps(dm))
    dr["resale_0"] = dr["rev_0"] * 0.1
    r10 = compute(dr)
    dr["resale_0"] = dr["rev_0"] * 0.25
    r25 = compute(dr)
    chk("Перепродажа сырья: 10% выручки не меняет расчёт; 25% — вся перепродажа исключается из выручки (1.1 и маржа) с предупреждением",
        r10["result_hash"] == GOLDEN["dairy"] and r25["result_hash"] != GOLDEN["dairy"] and any("Перепродажа покупного сырья" in x for x in r25["warnings"])
        and abs(r25["sf"]["1.1"]["value"] - dm["rev_0"] * 0.75 / 1e6) < 1e-6, [r25["warnings"][-1:], r25["sf"]["1.1"].get("value")])
    # 2.3.Г: плановые остановки (сезон, ППР, переналадка) не считаются простоем; плановые часы = 8 760 − плановые остановки
    dp = json.loads(json.dumps(dm))
    dp.pop("i23_plan", None)
    dp["i23_stop"] = 8760 - 6000
    rp = compute(dp)
    chk("2.3.Г: плановые часы не введены → 8 760 − плановые остановки (2 760 ч) = 6 000 ч, расчёт не меняется",
        rp["result_hash"] == GOLDEN["dairy"] and rp["sf"]["2.3"]["down_plan"] == 6000 and rp["sf"]["2.3"]["down_plan_auto"], rp["sf"]["2.3"].get("down_plan"))
    dp["i23_stop"] = 2160
    dp["i23_down"] = 100
    rs = compute(dp)
    g23 = [i for i in rs["sf"]["2.3"]["indicators"] if i["code"] == "2.3.Г"][0]
    chk("2.3.Г: сезонная остановка 3 месяца (2 160 ч), аварийные 100 ч → 100 / 6 600 = 1,52%", abs(g23["value"] - 100 / 6600 * 100) < 1e-9, g23["value"])
    dp["i23_plan"] = 8000
    rw2 = compute(dp)
    dp["i23_plan"] = 50
    rw3 = compute(dp)
    chk("2.3.Г: плановые часы + остановки больше года и аварийные больше плановых → предупреждения",
        any("больше часов в году" in x for x in rw2["warnings"]) and any("аварийные простои (100 ч) больше плановых" in x for x in rw3["warnings"]), rw2["warnings"][-1:])
    # единицы измерения: молоко в литрах, зерно в тоннах, рынок в тыс. л и т — пересчёт в единицу шкалы
    du = json.loads(json.dumps(dm))
    du["nat_DAI_milk"] = 48000 / 1.03 * 1000
    du["nat_DAI_milk_u"] = "l"
    ru = pct_auto_raw(du)
    chk("Единицы: 46,6 млн л молока × 1,03 кг/л = 48 000 т, расчёт тот же", abs(ru["nat_DAI_milk"] - 48000) < 1e-6 and compute(du)["result_hash"] != "" and
        compute(du)["sf"]["1.6"]["score"] == compute(dm)["sf"]["1.6"]["score"], ru["nat_DAI_milk"])
    rk_ = pct_auto_raw({"nat_FLR": 45000, "nat_FLR_u": "t", "m12_cvol": 43689.32, "m12_cvol_u": "kml", "m12_mvol": 250000, "m12_mvol_u": "t", "crp_area_green": 250, "crp_area_green_u": "sot"})
    chk("Единицы: 45 000 т зерна = 45 тыс. т; 43,7 млн л молока к рынку 250 тыс. т = 18%; 250 соток = 2,5 га",
        abs(rk_["nat_FLR"] - 45) < 1e-9 and abs(m12_share_value(rk_) - 18) < 1e-3 and abs(rk_["crp_area_green"] - 2.5) < 1e-9, [rk_["nat_FLR"], m12_share_value(rk_), rk_["crp_area_green"]])
    # процент из суммы: доля покупателя, экспорт, потери выручки, расхождение с налоговой, бизнес-план; введённый процент важнее
    dq = json.loads(json.dumps(dm))
    for _k in ("i14A", "i14G", "i14G_top", "i22B", "r52_diff", "bp_growth", "bp_margin"):
        dq.pop(_k, None)
    dq.update({"i14A_amt": 343000000, "i14G_amt": 294000000, "export_top": 235200000, "i22B_amt": 27000000, "i22B_year": "2", "r52_tax_rev": 2401000000,
               "bp_rev": 2744000000, "bp_ebitda": 411600000})
    rq = pct_auto_raw(dq)
    chk("Процент из суммы: 343 / 2 450 = 14%; экспорт 12%; из него в одну страну 80%; потеря 27 млн в 2023 г. (1 960) = 1,38%; расхождение 2%; рост 12%; маржа 15%",
        abs(rq["i14A"] - 14) < 1e-9 and abs(rq["i14G"] - 12) < 1e-9 and abs(rq["i14G_top"] - 80) < 1e-9 and abs(rq["i22B"] - 27 / 1960 * 100) < 1e-9
        and abs(rq["r52_diff"] - 2) < 1e-9 and abs(rq["bp_growth"] - 12) < 1e-9 and abs(rq["bp_margin"] - 15) < 1e-9, {k: rq.get(k) for k in ("i14A", "i14G", "i14G_top", "i22B", "r52_diff", "bp_growth", "bp_margin")})
    dq2 = dict(dq, i14A=20)
    chk("Процент, введённый вручную, важнее суммы", pct_auto_raw(dq2)["i14A"] == 20 and dq.get("i14A") is None)
    ds = {"sh_DAI_amt": 2300000000, "sh_MEA_amt": 150000000}
    rs_ = pct_auto_raw(ds)
    chk("Выручка по видам деятельности суммами → доли от их суммы (93,9% и 6,1%)", abs(rs_["sh_DAI"] + rs_["sh_MEA"] - 100) < 1e-9 and abs(rs_["sh_DAI"] - 2300 / 2450 * 100) < 1e-9)
    # калькулятор режима работы: одна смена 8 ч, пятидневка 2025 г. — 247 рабочих дней (14 праздничных в будни), 1 976 ч
    wt = work_time({"report_year": 2025, "w23_sched": "d5", "w23_shifts": 1, "w23_hours": 8})
    chk("Режим работы: пятидневка 2025 г., 1 смена × 8 ч → 247 дней, 1 976 ч", wt["days"] == 247 and wt["holidays"] == 14 and wt["plan"] == 1976, wt)
    wt = work_time({"report_year": 2025, "w23_sched": "d5", "w23_season": "июнь, июль, август", "w23_ppr": 10, "w23_chg": 2})
    chk("Режим работы: сезон июнь–август, ремонт 10 дней, переналадка 2 ч/нед → 173 дня, 1 314,8 ч", wt["days"] == 173 and abs(wt["plan"] - 1314.8) < 1e-9, wt)
    wt = work_time({"report_year": 2025, "w23_sched": "d7", "w23_shifts": 3, "w23_hours": 8, "w23_holwork": True})
    chk("Режим работы: непрерывное производство 3 × 8 ч без праздников → 8 760 ч", wt["plan"] == 8760, wt["plan"])
    wt = work_time({"report_year": 2024, "w23_sched": "d5"})
    chk("Режим работы 2024 г. (прежний кодекс, перенос выходных) → 248 дней", wt["days"] == 248, wt["days"])
    dk = json.loads(json.dumps(dm))
    dk.pop("i23_plan", None)
    dk.update({"w23_sched": "d5", "w23_shifts": 1, "w23_hours": 8})
    rk = compute(dk)
    gk = [i for i in rk["sf"]["2.3"]["indicators"] if i["code"] == "2.3.Г"][0]
    dk["i23_stop"] = 500
    rk2 = compute(dk)
    chk("2.3.Г по режиму работы: аварийные / рабочие часы по графику; введённые вручную остановки важнее расчёта",
        rk["sf"]["2.3"]["down_plan"] == work_time(dk)["plan"] and abs(gk["value"] - dk["i23_down"] / rk["sf"]["2.3"]["down_plan"] * 100) < 1e-9
        and rk2["sf"]["2.3"]["down_plan"] == 8760 - 500, [rk["sf"]["2.3"]["down_plan"], rk2["sf"]["2.3"]["down_plan"]])
    # один источник на подфактор: файлы прежних версий с отдельными источниками засчитываются
    dl = json.loads(json.dumps(dm))
    t14 = dl.pop("s14A")
    dl["s14B"] = t14
    t23 = dl.pop("s23A")
    dl["s23V"] = t23
    t63 = dl.pop("s63A")
    dl["s63G"] = t63
    chk("Источники прежних версий (1.4.Б, 2.3.В, 6.3.Г) засчитываются для всего подфактора — расчёт не меняется",
        compute(dl)["result_hash"] == GOLDEN["dairy"])
    # поле, не нужное подсектору, не влияет на расчёт: переоценка биоактивов у мельницы
    dmill = json.loads(json.dumps(DEMO_CASES["mill"]["inputs"]))
    dmill["bio_0"] = 50 * M
    dhold = json.loads(json.dumps(DEMO_CASES["holding"]["inputs"]))
    hb = compute(dhold)["result_hash"]
    dhold["bio_0"] = nz(parse_num(dhold.get("bio_0"))) + 50 * M
    chk("Поле, не нужное подсектору (переоценка биоактивов у мельницы), не меняет расчёт; у агрохолдинга с молочным сегментом — меняет",
        compute(dmill)["result_hash"] == GOLDEN["mill"] and compute(dhold)["result_hash"] != hb)
    dw2 = json.loads(json.dumps(dm))
    dw2.update({"report_year": 2026, "bal_date": "31.12.2026", "eval_date": "16.11.2026"})
    w2 = compute(dw2)["warnings"]
    dw3 = json.loads(json.dumps(dm))
    dw3["report_year"] = ""
    w3 = compute(dw3)["warnings"]
    chk("Год не закончился на дату оценки, баланс позже даты оценки, год не указан → предупреждения",
        any("ещё не закончился" in x for x in w2) and any("позже даты оценки" in x for x in w2) and any("Не указан последний полный" in x for x in w3), [w2, w3])
    ny, err = next_year_inputs(dm, "2027-11-20")
    chk("Перенос на следующий год: 2026, баланс 31.12.2026, оценка 20.11.2027; таблица «по годам» сдвинута",
        err is None and ny["report_year"] == 2026 and ny["bal_date"] == "31.12.2026" and ny["eval_date"] == "20.11.2027"
        and ny["rev_1"] == dm["rev_0"] and ny["rev_4"] == dm["rev_3"] and "rev_0" not in ny and ny["np_2"] == dm["np_1"] and "np_0" not in ny, err)
    chk("Перенос: профиль и реестры остаются; источники, документы и данные нового года очищены",
        ny["company"] == dm["company"] and ny["subsector"] == dm["subsector"] and ny.get("equip") == dm.get("equip")
        and "s12" not in ny and "key_rate" not in ny and "docs" not in ny and "debt_st" not in ny and "infl_0" not in ny
        and ny.get("infl_1") == dm.get("infl_0"))
    ny2 = json.loads(json.dumps(ny))
    ny2.update({"rev_0": 2600 * M, "op_0": 280 * M, "da_0": 100 * M})
    rn = compute(ny2)
    s0 = [x for x in compute(dm)["series"] if x["year"] == 0][0]
    s1 = [x for x in rn["series"] if x["year"] == 1][0]
    chk("Перенесённые годы считаются так же: EBITDA прошлого года = EBITDA последнего года прежней оценки",
        abs(s1["ebitda"] - s0["ebitda"]) < 1e-6 and abs(s1["margin"] - s0["margin"]) < 1e-9 and rn["input_hash"] != compute(dm)["input_hash"])
    chk("Перенос без последнего полного года невозможен", next_year_inputs({"company": "x"}, "2027-01-10")[0] is None)
    # 15. Рыночная ставка для отрасли и пересчёт процентов
    pz = dict(DEMO_CASES["problem"]["inputs"], fin_int=0)
    ra = compute(dict(pz, mkt_rate=14, s_mkt_rate="НБКР, ставки по кредитам в сомах, сельское хозяйство, 2025"))
    chk("Ставка аналитика для отрасли с источником → пересчёт процентов по 14%", ra["b4"]["int"]["market_src"] == "input" and q(ra["b4"]["int"]["used"] / M, 6) == 18.9, ra["b4"]["int"]["used"])
    rb = compute(dict(pz, mkt_rate=14))
    chk("Ставка без источника не учитывается → 16% из настроек и предупреждение",
        rb["b4"]["int"]["market_src"] == "all" and q(rb["b4"]["int"]["used"] / M, 6) == 21.6 and any("без источника" in x for x in rb["warnings"]))
    so, _n0 = normalize_settings({"subsectors": {"PRM": {"market_rate": 18}, "DAI": {"market_rate": 20}}})
    rc = compute(pz, so)
    chk("Ставка подсектора из настроек → 18% для животноводства; ставка молочного подсектора не влияет",
        rc["b4"]["int"]["market_src"] == "sub" and q(rc["b4"]["int"]["used"] / M, 6) == 24.3 and rc["settings_changed"])
    rd = compute(dict(pz, mkt_rate=14, s_mkt_rate="справка банка"), so)
    chk("Ставка аналитика важнее ставки из настроек", rd["b4"]["int"]["market_src"] == "input" and q(rd["b4"]["int"]["used"] / M, 6) == 18.9)
    hd = DEMO_CASES["holding"]["inputs"]
    sh, _n1 = normalize_settings({"subsectors": {"DAI": {"market_rate": 20}}})
    ctx_h = build_ctx(hd, sh)
    chk("Агрохолдинг без своей ставки → по долям сегментов: 0,4 × 20 + 0,6 × 16 = 17,6%",
        ctx_h["settings"]["market_src"] == "segments" and abs(ctx_h["settings"]["market_rate"] - 17.6) < 1e-9, ctx_h["settings"]["market_rate"])
    s16, n16 = normalize_settings({"market_rate": 18, "subsectors": {"PRM": {"market_rate": 18}, "MEA": {"market_rate": 150}}})
    chk("Ставка подсектора, равная общей, не хранится; неверная — замечание", "PRM" not in s16["subsectors"] and "MEA" not in s16["subsectors"] and any("рыночная ставка" in x for x in n16))
    re_ = compute(dict(DEMO_CASES["problem"]["inputs"], fin_int=4 * M))
    chk("Эффективная ставка ниже 50% ключевой → пересчёт процентов по рыночной ставке; фактическое покрытие — справочно",
        re_["b4"]["int"]["recompute"] and re_["b4"]["int"]["ic_actual"] is not None and abs(re_["b4"]["int"]["ic_actual"] - re_["b4"]["E0"] / (4 * M)) < 1e-9)
    rk = compute({k: v for k, v in DEMO_CASES["problem"]["inputs"].items() if k != "key_rate"})
    chk("Без ключевой ставки → предупреждение: пересчёт процентов не проверен", any("Ключевая ставка НБКР не указана" in x for x in rk["warnings"]))
    nyk, _e = next_year_inputs(dict(dm, mkt_rate=15, s_mkt_rate="НБКР"), "2027-11-20")
    chk("Перенос на следующий год очищает рыночную ставку и её источник", "mkt_rate" not in nyk and "s_mkt_rate" not in nyk)
    # 15а. Средневзвешенная ставка по кредитам компании (таблица «Кредиты и кредитные линии»)
    ln = [{"amount": 50 * M, "rate": 6, "soft": True}, {"amount": 30 * M, "rate": 16}]
    rl = compute(dict(pz, loans=ln, s_loans="кредитные договоры, справки банков"))
    chk("Пример черновика: 50 млн под 6% (льготный) и 30 млн под 16% → 6 × 0,625 + 16 × 0,375 = 9,75%; пересчёт процентов по 9,75%",
        rl["b4"]["int"]["market_src"] == "loans" and abs(rl["b4"]["int"]["market"] - 0.0975) < 1e-12 and rl["b4"]["int"]["loans"]["soft_share"] == 62.5
        and abs(rl["b4"]["int"]["used"] - 0.0975 * rl["b4"]["int"]["avg_debt"]) < 1e-6, rl["b4"]["int"]["market"])
    rl2 = compute(dict(pz, loans=ln))
    chk("Таблица кредитов без источника не учитывается → 16% и предупреждение",
        rl2["b4"]["int"]["market_src"] == "all" and rl2["b4"]["int"]["loans"]["rate"] == 9.75 and any("Таблица кредитов заполнена без источника" in x for x in rl2["warnings"]))
    rl3 = compute(dict(pz, loans=ln, s_loans="договоры", mkt_rate=14, s_mkt_rate="НБКР"))
    chk("Ставка по кредитам компании важнее ставки аналитика для отрасли", rl3["b4"]["int"]["market_src"] == "loans")
    ssl, _nsl = normalize_settings({"soft_loans": "market"})
    rl4 = compute(dict(pz, loans=ln, s_loans="договоры"), ssl)
    chk("Настройка «льготные — по рыночной ставке»: (50 × 16 + 30 × 16) / 80 = 16%; без настройки ключ не хранится",
        abs(rl4["b4"]["int"]["market"] - 0.16) < 1e-12 and rl4["b4"]["int"]["loans"]["rate_own"] == 9.75 and "soft_loans" not in normalize_settings({"soft_loans": "own"})[0])
    rl5 = compute(dict(pz, loans=[{"amount": 50 * M, "rate": 6}, {}, {"soft": True}, {"amount": 10 * M}], s_loans="договоры"))
    chk("Пустые строки пропускаются; строка без ставки — не учитывается с предупреждением; один кредит → его ставка",
        abs(rl5["b4"]["int"]["market"] - 0.06) < 1e-12 and rl5["b4"]["int"]["loans"]["bad"] == 1 and any("не учтено строк — 1" in x for x in rl5["warnings"]))
    chk("Сумма кредитов не совпадает с финансовым долгом более чем на 10% → предупреждение", any("отличается от финансового долга" in x for x in rl["warnings"]))
    nyl, _e2 = next_year_inputs(dict(dm, loans=ln, s_loans="договоры"), "2027-11-20")
    chk("Перенос на следующий год: таблица кредитов остаётся черновиком, источник очищается", nyl.get("loans") == ln and "s_loans" not in nyl)
    # 16. Бюллетень НБКР: чтение Excel, ставка за отчётный период, порядок источников ставки
    def _xlsx(sheets):
        import io as _io, zipfile as _zf
        from xml.sax.saxutils import escape as _esc
        bio = _io.BytesIO()
        z = _zf.ZipFile(bio, "w")
        wb = ['<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
        rl = ['<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
        for i, (nm, grid) in enumerate(sheets):
            wb.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (_esc(nm), i + 1, i + 1))
            rl.append('<Relationship Id="rId%d" Type="worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1))
            rows = []
            for r, row in enumerate(grid):
                cs = []
                for c, v in enumerate(row):
                    if v is None:
                        continue
                    ref = (chr(65 + c) if c < 26 else "A" + chr(65 + c - 26)) + str(r + 1)
                    if isinstance(v, str):
                        cs.append('<c r="%s" t="inlineStr"><is><t>%s</t></is></c>' % (ref, _esc(v)))
                    else:
                        cs.append('<c r="%s"><v>%s</v></c>' % (ref, repr(float(v))))
                rows.append('<row r="%d">%s</row>' % (r + 1, "".join(cs)))
            z.writestr("xl/worksheets/sheet%d.xml" % (i + 1), '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>%s</sheetData></worksheet>' % "".join(rows))
        z.writestr("xl/workbook.xml", "".join(wb) + "</sheets></workbook>")
        z.writestr("xl/_rels/workbook.xml.rels", "".join(rl) + "</Relationships>")
        z.close()
        return bio.getvalue()
    g19 = [["Таблица IV.2.19"], [None, None, None, 2025.0, None, "2025", None, None, None],
           [None, None, None, None, None, "01", None, "02*", None],
           [None, None, None, "общий объем", "средневз. ставка", "общий объем", "средневз. ставка", "общий объем", "средневз. ставка"],
           ["Бардыгы", "Всего", "Total", 100.0, 20.0, 40.0, 21.0, 60.0, 19.5],
           [None, "Промышленность", "Industry", 10.0, 15.0, 4.0, 16.0, 6.0, "-"],
           [None, "Сельское хозяйство", "Agriculture", 30.0, 18.0, 10.0, 17.0, 20.0, 18.5],
           [None, "из них:", None], [None, "Сельское хозяйство", None, 999.0, 99.0]]
    xb = _xlsx([("Титул", [[None, "БЮЛЛЕТЕНЬ"], [None, None, None, None, "№08/2026"]]), ("IV.2.19 ", g19)])
    nbx = nbkr_extract(xlsx_sheets(xb, ("Титул", NBKR_TABLE_NEW, NBKR_TABLE_PORT)), "b.xlsx")
    chk("Бюллетень: номер, годовые и месячные ставки из таблицы IV.2.19 (строки «из них» не берутся)",
        nbx["title"] == "Бюллетень НБКР №08/2026" and nbx["new"]["years"]["2025"] == {"total": [20.0, 100.0], "ind": [15.0, 10.0], "agri": [18.0, 30.0]}
        and nbx["new"]["months"]["2025-02"] == {"total": [19.5, 60.0], "agri": [18.5, 20.0]}, nbx)
    try:
        xlsx_sheets(b"\xd0\xcf\x11\xe0" + b"0" * 20, ("Титул",))
        chk("Старый формат .xls — понятная ошибка", False)
    except ValueError as e_:
        chk("Старый формат .xls — понятная ошибка", "сохраните как" in str(e_))
    mon = {"2025-%02d" % m: {"agri": [16.0 + m * 0.1, 10.0 * m]} for m in range(1, 13)}
    nbs = {"title": "Бюллетень НБКР №08/2026", "new": {"years": {"2025": {"agri": [17.35, 39686.0], "ind": [15.95, 5114.0]}}, "months": mon}}
    pz2 = dict(DEMO_CASES["problem"]["inputs"], fin_int=0)
    sb, _nb = normalize_settings({"nbkr": nbs})
    rb_ = compute(pz2, sb)
    chk("Бюллетень → животноводство берёт «сельское хозяйство» за 2025 год: 17,35%",
        rb_["b4"]["int"]["market_src"] == "nbkr" and abs(rb_["b4"]["int"]["market"] - 0.1735) < 1e-12 and "IV.2.19" in rb_["b4"]["int"]["market_note"])
    ltm = compute(dict(pz2, fy_type="ltm", bal_date="31.12.2025"), sb)
    avg12 = q(sum(16.0 + m * 0.1 for m in range(1, 13)) / 12.0, 2)
    chk("LTM: ставка = среднее помесячных ставок за 12 месяцев до даты баланса (как НБКР считает годовую)", abs(ltm["b4"]["int"]["market"] * 100 - avg12) < 1e-9, (ltm["b4"]["int"]["market"], avg12))
    itm = compute(dict(pz2, report_year=2024, fy_type="interim", interim_months=6, interim_typical=True, bal_date="30.06.2025"), sb)
    chk("Промежуточная отчётность 6 мес.: среднее за 01.2025–06.2025", abs(itm["b4"]["int"]["market"] * 100 - q(sum(16.0 + m * 0.1 for m in range(1, 7)) / 6.0, 2)) < 1e-9
        and "01.2025–06.2025" in itm["b4"]["int"]["market_note"], itm["b4"]["int"].get("market_note"))
    kw = compute(dict(pz2, key_rate=20), sb)
    chk("Рыночная ставка ниже ключевой → предупреждение о льготных программах", kw["b4"]["int"]["recompute"] and any("ниже ключевой ставки НБКР 20%" in w for w in kw["warnings"]))
    chk("Рыночная ставка выше ключевой → без такого предупреждения", not any("ниже ключевой ставки НБКР" in w for w in rb_["warnings"]))
    bd = compute(DEMO_CASES["dairy"]["inputs"])
    ef = bd["b4"]["int"]["eff"]
    sl, _n3 = normalize_settings({"market_rate": q(ef * 50, 2)})
    lw = compute(dict(DEMO_CASES["dairy"]["inputs"], key_rate=q(ef * 400, 2)), sl)
    chk("Пересчёт по рыночной ставке не уменьшает проценты: рыночная ставка ниже фактической → проценты фактические и предупреждение",
        not lw["b4"]["int"]["recompute"] and lw["b4"]["int"]["used"] == lw["b4"]["int"]["actual"] and any("проценты оставлены фактическими" in w for w in lw["warnings"]), lw["b4"]["int"])
    r24 = compute(dict(pz2, report_year=2024, bal_date="31.12.2024"), sb)
    chk("Нет ставки за отчётный год → общая ставка и предупреждение", r24["b4"]["int"]["market_src"] == "all" and any("нет годовой ставки за 2024 год" in w for w in r24["warnings"]))
    so2, _n2 = normalize_settings({"nbkr": nbs, "subsectors": {"PRM": {"market_rate": 19}}})
    chk("Своя ставка подсектора важнее бюллетеня", compute(pz2, so2)["b4"]["int"]["market_src"] == "sub")
    s_t, _n = normalize_settings({"nbkr": {"title": "Бюллетень НБКР", "new": {"years": {"2025": {"ind": [15.95, 5114.0], "total": [16.8, 90000.0]}}, "months": {}}}})
    r_t = compute(pz2, s_t)
    chk("Нет ставки отрасли в бюллетене → ставка НБКР по всем кредитам в сомах 16,8%", r_t["b4"]["int"]["market_src"] == "nbkr_total" and abs(r_t["b4"]["int"]["market"] - 0.168) < 1e-12, r_t["b4"]["int"]["market_src"])
    chk("Ставка аналитика с источником важнее бюллетеня", compute(dict(pz2, mkt_rate=14, s_mkt_rate="справка банка"), sb)["b4"]["int"]["market_src"] == "input")
    so3, _n3 = normalize_settings({"nbkr": nbs, "subsectors": {"PRM": {"nbkr_sector": "ind"}}})
    chk("Отрасль бюллетеня для подсектора меняется в настройках: животноводство → промышленность 15,95%", abs(compute(pz2, so3)["b4"]["int"]["market"] - 0.1595) < 1e-12)
    chB = build_ctx(DEMO_CASES["holding"]["inputs"], sb)
    chk("Агрохолдинг по сегментам из бюллетеня: 0,65 × 15,95 + 0,35 × 17,35 = 16,44%",
        chB["settings"]["market_src"] == "segments" and abs(chB["settings"]["market_rate"] - q(0.65 * 15.95 + 0.35 * 17.35, 4)) < 1e-9, chB["settings"]["market_rate"])
    sbad, nbad = normalize_settings({"nbkr": {"new": {"years": {"20x5": {"agri": [17, 1]}}, "months": {}}}})
    chk("Повреждённые данные бюллетеня не используются", sbad["nbkr"] is None and any("бюллетен" in x.lower() for x in nbad))
    # Пустой долг ≠ нулевой долг; предупреждения о погашениях
    dd = copy.deepcopy(DEMO_CASES["dairy"]["inputs"])
    for _k in DEBT_KEYS + ("debt_begin",):
        dd.pop(_k, None)
    r_nd = compute(dd)
    chk("Долг не введён → 4.1–4.4 без данных (факт, прогноз, стресс), оценка не присваивается (24% веса > 20%)",
        all(r_nd["sf"][c]["all_default"] for c in ("4.1", "4.2", "4.3", "4.4")) and NO_DEBT_MSG in r_nd["warnings"]
        and r_nd["status"] != "rated" and all(s_["s41"] == DEFAULT_SCORE for s_ in r_nd["stress"]["items"]),
        (r_nd["status"], [r_nd["sf"][c]["score"] for c in ("4.1", "4.2", "4.3", "4.4")]))
    dz = copy.deepcopy(dd)
    dz["debt_st"] = 0
    r_z = compute(dz)
    chk("Долг 0 введён явно → 4.1–4.4 считаются, предупреждения нет",
        not any(r_z["sf"][c]["all_default"] for c in ("4.1", "4.2", "4.3", "4.4")) and NO_DEBT_MSG not in r_z["warnings"]
        and r_z["sf"]["4.1"]["score"] == 0.5, r_z["sf"]["4.1"]["score"])
    dr = copy.deepcopy(DEMO_CASES["dairy"]["inputs"])
    dr.pop("repay12", None)
    dr.pop("repay6", None)
    w12 = NO_REPAY12_MSG in compute(dr)["warnings"]
    dr["repay12"] = 100 * M
    r6 = compute(dr)
    chk("Краткосрочный долг без погашений → предупреждение; погашение за 12 мес. без 6 мес. → предупреждение",
        w12 and NO_REPAY6_MSG in r6["warnings"] and NO_REPAY12_MSG not in r6["warnings"]
        and NO_REPAY12_MSG not in compute(DEMO_CASES["dairy"]["inputs"])["warnings"])
    ok = all(c[1] for c in checks)
    if verbose:
        for name, good, det in checks:
            print(("  ✓ " if good else "  ✗ ") + name + ("" if good else "  [" + str(det) + "]"))
        print("Проверок: %d, ошибок: %d" % (len(checks), sum(1 for c in checks if not c[1])))
    return ok, checks

# ════════════════════════════════════════════════════════════════════════════
# 16. АРХИВ ОЦЕНОК И НАСТРОЙКИ
# ════════════════════════════════════════════════════════════════════════════

ARCHIVE_FORMAT = "kyrgyz-rating-archive/2"
ARCHIVE_STATUSES = ARCHIVE_STATUSES_CFG
ARCHIVE_STATUS_VALUES = [x["value"] for x in ARCHIVE_STATUSES]

def _here():
    return os.path.dirname(os.path.abspath(__file__))

def default_archive_path():
    return os.path.join(_here(), "kyrgyz_rating_archive.json")

def legacy_archive_path():
    return os.path.join(_here(), "kg_agro_rating_archive.json")

def default_settings_path():
    return os.path.join(_here(), "kyrgyz_rating_settings.json")

def _now_iso():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")

def entry_summary(res, raw, settings):
    rated = res["status"] == "rated"
    sub = res.get("main")
    return {
        "model": MODEL_VERSION, "company": raw_str(raw.get("company")), "inn": raw_str(raw.get("inn")), "analyst": raw_str(raw.get("analyst")),
        "eval_date": raw_str(raw.get("eval_date")), "report_year": raw_str(raw.get("report_year")),
        "subsector": sub, "subsector_name": SUBSECTORS[sub]["name"] if sub in SUBSECTORS else "",
        "calc_status": res["status"], "message": res.get("message"),
        "agg": res.get("agg"), "base_national": res["rating_base"]["national"] if res.get("rating_base") else None,
        "notches": res["adj"]["notches"] if res.get("adj") else None,
        "final_index": res.get("index") if rated else None,
        "final_internal": res["rating"]["internal"] if rated else None,
        "final_national": res["rating"]["national"] if rated else None,
        "ind_model_national": res["rating_model"]["national"] if rated and res.get("rating_model") else None, "ind_notches": res.get("ind_notches", 0) if rated else 0,
        "outlook_code": res["outlook"]["code"] if rated else None, "outlook_label": res["outlook"]["label"] if rated else None,
        "input_hash": res["input_hash"], "result_hash": res["result_hash"],
        "inputs": raw, "settings": settings,
    }

def make_entry(raw, settings=None, status="draft", note="", saved_at=None, eid=None):
    st, _n2 = normalize_settings(settings) if settings is not None else (default_settings(), [])
    res = compute(raw, st)
    e = entry_summary(res, raw, st)
    saved_at = saved_at or _now_iso()
    e["saved_at"] = saved_at
    e["updated_at"] = _now_iso()
    e["id"] = eid or ("k" + "".join(ch for ch in saved_at if ch.isdigit())[:14] + "-" + e["input_hash"][:8])
    e["status"] = status if status in ARCHIVE_STATUS_VALUES else "draft"
    e["note"] = "" if note is None else str(note)
    return e

def load_archive(path=None):
    path = path or default_archive_path()
    if not os.path.exists(path):
        return {"format": ARCHIVE_FORMAT, "entries": []}
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, list):
        data = {"format": ARCHIVE_FORMAT, "entries": data}
    data.setdefault("entries", [])
    return data

def load_legacy_archive(path=None):
    """Оценки прежней программы: только для просмотра (пересчитать по новому скоркарду нельзя — другой набор данных)."""
    path = path or legacy_archive_path()
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception:
        return []
    entries = data.get("entries", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
    out = []
    for e in entries:
        if isinstance(e, dict):
            out.append({"id": e.get("id"), "company": e.get("company_name"), "saved_at": e.get("saved_at"), "subsector_name": e.get("subsector_name"),
                        "final_national": e.get("final_national"), "outlook_label": e.get("outlook_label"), "analyst": e.get("analyst"),
                        "period": e.get("period_label"), "status": e.get("status"), "note": e.get("note")})
    return out

def write_json_atomic(data, path):
    folder = os.path.dirname(os.path.abspath(path))
    if folder and not os.path.exists(folder):
        os.makedirs(folder)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    if os.path.exists(path):
        import shutil
        shutil.copyfile(path, path + ".bak")
    os.replace(tmp, path)

def _sort_entries(entries):
    return sorted(entries, key=lambda e: (e.get("saved_at") or "", e.get("id") or ""), reverse=True)

def archive_upsert(entries_in, path=None):
    """Сохраняет записи. Python пересчитывает каждую запись по её данным и настройкам и отмечает,
    совпал ли хэш результата с присланным интерфейсом (verified)."""
    data = load_archive(path)
    by_id = {}
    for e in data["entries"]:
        by_id[e["id"]] = e
    saved = []
    for ein in entries_in:
        if not isinstance(ein, dict) or not isinstance(ein.get("inputs"), dict):
            continue
        e = make_entry(ein["inputs"], ein.get("settings"), ein.get("status", "draft"), ein.get("note", ""), ein.get("saved_at"), ein.get("id"))
        client = ein.get("result_hash")
        e["verified"] = (client == e["result_hash"]) if client else None
        if isinstance(ein.get("process"), dict):
            e["process"] = ein["process"]
            ok, errs = process_verify(e)
            if ok is not None:
                e["process_ok"] = ok
                e["process_errors"] = errs
                if ok:
                    e["status"] = expected_status(e)
        by_id[e["id"]] = e
        saved.append(e["id"])
    data["entries"] = _sort_entries(list(by_id.values()))
    data["format"] = ARCHIVE_FORMAT
    write_json_atomic(data, path or default_archive_path())
    return data, saved

def archive_delete(eid, path=None):
    data = load_archive(path)
    data["entries"] = [e for e in data["entries"] if e.get("id") != eid]
    write_json_atomic(data, path or default_archive_path())
    return data

def archive_verify(path=None, deep_files=True):
    out = []
    folder = files_dir(path)
    for e in load_archive(path)["entries"]:
        r = compute(e["inputs"], e.get("settings"))
        docs = docs_of(e["inputs"])
        miss = [m.get("name") or m["id"][:12] for _k, m in docs if not file_ok(folder, m["id"], deep_files)]
        pok, perr = process_verify(e)
        out.append({"id": e["id"], "company": e.get("company"), "ok": r["result_hash"] == e.get("result_hash"),
                    "same_model": e.get("model") == MODEL_VERSION,
                    "final_now": r["rating"]["national"] if r["status"] == "rated" else r.get("message"), "final_saved": e.get("final_national") or e.get("message"),
                    "docs": len(docs), "docs_missing": miss, "process_ok": pok, "process_errors": perr})
    return out

def load_settings(path=None):
    path = path or default_settings_path()
    if not os.path.exists(path):
        return default_settings()
    with open(path, "r", encoding="utf-8") as fh:
        return normalize_settings(json.load(fh))[0]

def save_settings(raw, path=None):
    data = normalize_settings(raw)[0]
    write_json_atomic(data, path or default_settings_path())
    return data

def _csv_num(x, d=2):
    return "" if not is_num(x) else fmt_fixed(x, d).replace(".", ",")

def _csv_process(e):
    d = _d(_d(e.get("process")).get("decision"))
    ndocs = len(docs_of(e.get("inputs")))
    if not d.get("status"):
        return ["", "", "", "", "", "", ndocs or ""]
    return [d.get("decision_label"), d.get("protocol"), d.get("date"), d.get("final_national"), d.get("outlook_label"),
            deviation_text(d.get("deviation")), ndocs or ""]

def archive_csv(entries):
    status = {}
    for x in ARCHIVE_STATUSES:
        status[x["value"]] = x["label"]
    head = ["Дата сохранения", "Компания", "ИНН", "Подсектор", "Последний полный год", "Аналитик", "Дата оценки", "Балл скоркарда",
            "Оценка по баллу", "Корректировки, ступ.", "Итоговая оценка", "Итоговая (внутр.)", "Прогноз", "Результат расчёта",
            "Статус", "Комментарий", "Решение комитета", "Протокол", "Дата решения", "Оценка комитета", "Прогноз комитета",
            "Отклонение от программы", "Документов", "Код расчёта"]

    def cell(v):
        v = "" if v is None else str(v)
        if any(c in v for c in (";", '"', "\n", "\r")):
            v = '"' + v.replace('"', '""') + '"'
        return v
    rows = [";".join(head)]
    for e in entries:
        rows.append(";".join(cell(v) for v in [
            (e.get("saved_at") or "")[:19].replace("T", " "), e.get("company"), e.get("inn"), e.get("subsector_name"), e.get("report_year"),
            e.get("analyst"), e.get("eval_date"), _csv_num(e.get("agg"), 2), e.get("base_national"), e.get("notches"),
            e.get("final_national"), e.get("final_internal"), e.get("outlook_label"), e.get("message") or "Оценка рассчитана",
            status.get(e.get("status"), e.get("status")), e.get("note")] + _csv_process(e) + [e.get("result_hash")]))
    return "﻿" + "\r\n".join(rows) + "\r\n"

# ════════════════════════════════════════════════════════════════════════════
# 17. ЛОКАЛЬНЫЙ СЕРВЕР (стандартная библиотека)
# ════════════════════════════════════════════════════════════════════════════

def _slim(res):
    out = dict(res)
    return out

def serve(port=8765, html_path=None, archive_path=None):
    import threading
    from urllib.parse import urlparse, parse_qs
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    if not html_path:
        # рядом с движком: index.html (прежнее имя файла — kg_agro_rating.html)
        html_path = os.path.join(_here(), "index.html")
        if not os.path.exists(html_path) and os.path.exists(os.path.join(_here(), "kg_agro_rating.html")):
            html_path = os.path.join(_here(), "kg_agro_rating.html")
    archive_path = os.path.abspath(archive_path or default_archive_path())
    settings_path = os.path.join(os.path.dirname(archive_path), "kyrgyz_rating_settings.json")
    legacy_path = os.path.join(os.path.dirname(archive_path), "kg_agro_rating_archive.json")
    files_path = files_dir(archive_path)
    max_bytes = DOCS_CFG["max_mb"] * 1024 * 1024
    lock = threading.Lock()
    allowed_hosts = {"127.0.0.1:%d" % port, "localhost:%d" % port}
    allowed_origins = {"http://" + h for h in allowed_hosts}

    class H(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _json(self, code, obj):
            self._send(code, json.dumps(obj, ensure_ascii=False))

        # Сервер отвечает только самой программе: интерфейс загружается с этого же адреса,
        # запросы других сайтов (CORS) не разрешаются.
        def _host_ok(self):
            host = (self.headers.get("Host") or "").strip().lower()
            return host in allowed_hosts

        def _origin_ok(self):
            origin = (self.headers.get("Origin") or "").strip().lower()
            return not origin or origin in allowed_origins

        def _guard(self, write=False):
            if not self._host_ok():
                self._json(403, {"error": "запрос не к адресу программы"})
                return False
            if write:
                if not self._origin_ok():
                    self._json(403, {"error": "запрос с другого сайта отклонён"})
                    return False
                ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                if ctype not in ("application/json", "application/octet-stream"):
                    self._json(415, {"error": "неверный тип данных запроса"})
                    return False
            return True

        def do_OPTIONS(self):
            self._json(403, {"error": "запросы с других сайтов не разрешены"})

        def _file(self, u):
            fid = u.path[len("/api/files/"):]
            if not file_ok(files_path, fid):
                return self._json(404, {"error": "файл не найден"})
            q = parse_qs(u.query)
            name = (q.get("name") or ["document"])[0]
            ctype = (q.get("type") or [""])[0]
            inline = ctype in DOCS_CFG["inline_types"]
            if not inline:
                ctype = "application/octet-stream"
            from urllib.parse import quote
            with open(os.path.join(files_path, fid), "rb") as fh:
                data = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Disposition", "%s; filename*=UTF-8''%s" % ("inline" if inline else "attachment", quote(name, safe="")))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "sandbox")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self._guard():
                return
            u = urlparse(self.path)
            if u.path.startswith("/api/files/"):
                return self._file(u)
            if u.path == "/api/files":
                ids = [x for x in (parse_qs(u.query).get("ids") or [""])[0].split(",") if x]
                return self._json(200, {"present": [i for i in ids if file_ok(files_path, i)]})
            if self.path in ("/", "/index.html"):
                if os.path.exists(html_path):
                    with open(html_path, "rb") as fh:
                        self._send(200, fh.read(), "text/html; charset=utf-8")
                else:
                    self._send(404, "HTML-файл интерфейса не найден: " + html_path, "text/plain; charset=utf-8")
            elif self.path == "/api/health":
                self._json(200, {"engine": "python", "version": MODEL_VERSION, "archive": True, "archive_path": archive_path,
                                 "settings": True, "settings_path": settings_path, "files": True, "files_path": files_path})
            elif self.path == "/api/settings":
                with lock:
                    data = load_settings(settings_path)
                self._json(200, {"path": settings_path, "settings": data})
            elif self.path == "/api/archive":
                with lock:
                    data = load_archive(archive_path)
                self._json(200, {"path": archive_path, "entries": data["entries"]})
            elif self.path == "/api/archive-legacy":
                self._json(200, {"path": legacy_path, "entries": load_legacy_archive(legacy_path)})
            elif self.path == "/api/config":
                cx = dict(CONFIG)
                cx["golden"] = GOLDEN
                self._json(200, cx)
            else:
                self._json(404, {"error": "not found"})

        def do_DELETE(self):
            if not self._host_ok() or not self._origin_ok():
                return self._json(403, {"error": "запрос с другого сайта отклонён"})
            u = urlparse(self.path)
            if u.path != "/api/archive":
                return self._json(404, {"error": "not found"})
            eid = (parse_qs(u.query).get("id") or [""])[0]
            try:
                with lock:
                    data = archive_delete(eid, archive_path)
                self._json(200, {"path": archive_path, "entries": data["entries"]})
            except Exception as ex:
                self._json(400, {"error": str(ex)})

        def do_POST(self):
            if not self._guard(write=True):
                return
            try:
                n = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._json(400, {"error": "неверная длина запроса"})
            if n < 0:
                return self._json(400, {"error": "неверная длина запроса"})
            if self.path.split("?")[0] == "/api/files":
                if n > max_bytes:
                    left = n
                    while left > 0:
                        left -= len(self.rfile.read(min(left, 1 << 20)) or b"x" * left)
                    return self._json(413, {"error": "файл больше %d МБ" % DOCS_CFG["max_mb"]})
                data = self.rfile.read(n)
                with lock:
                    fid = file_store(data, files_path)
                want = self.headers.get("X-File-Id")
                if want and want != fid:
                    return self._json(400, {"error": "контрольная сумма файла не совпала — повторите загрузку"})
                return self._json(200, {"id": fid, "size": len(data)})
            try:
                payload = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            except Exception as ex:
                return self._json(400, {"error": "неверный JSON: " + str(ex)})
            try:
                if self.path == "/api/settings":
                    with lock:
                        data = save_settings(payload.get("settings") or {}, settings_path)
                    return self._json(200, {"path": settings_path, "settings": data})
                if self.path == "/api/archive":
                    items = payload.get("entries") if isinstance(payload.get("entries"), list) else [payload.get("entry")]
                    with lock:
                        data, saved = archive_upsert(items, archive_path)
                    return self._json(200, {"path": archive_path, "entries": data["entries"], "saved": saved})
                if self.path == "/api/rate":
                    inputs = payload.get("inputs") if isinstance(payload.get("inputs"), dict) else payload
                    return self._json(200, compute(inputs, payload.get("settings")))
                if self.path == "/api/report":
                    inputs = payload.get("inputs") if isinstance(payload.get("inputs"), dict) else payload
                    return self._send(200, committee_report_md(compute(inputs, payload.get("settings")), inputs), "text/markdown; charset=utf-8")
                return self._json(404, {"error": "not found"})
            except Exception as ex:
                self._json(400, {"error": str(ex)})

        def log_message(self, fmt, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    print("Kyrgyz Rating: http://127.0.0.1:%d  (Ctrl+C — остановить)" % port)
    print("Интерфейс: %s" % html_path)
    print("Архив оценок: %s" % archive_path)
    print("Настройки: %s" % settings_path)
    print("Документы: %s" % files_path)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass

# ════════════════════════════════════════════════════════════════════════════
# 18. КОМАНДНАЯ СТРОКА
# ════════════════════════════════════════════════════════════════════════════

def _arg(args, name, default=None):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
    return default

def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = argv[1]
    if cmd == "selftest":
        ok, _c = selftest(True)
        return 0 if ok else 1
    if cmd == "demo":
        key = argv[2] if len(argv) > 2 else "dairy"
        if key not in DEMO_CASES:
            print("Доступные примеры:", ", ".join(DEMO_ORDER))
            return 1
        print(committee_report_md(compute(DEMO_CASES[key]["inputs"]), DEMO_CASES[key]["inputs"]))
        return 0
    if cmd == "rate":
        if len(argv) < 3:
            print("Укажите JSON-файл с данными компании")
            return 1
        with open(argv[2], "r", encoding="utf-8") as fh:
            data = json.load(fh)
        settings = None
        if isinstance(data, dict) and isinstance(data.get("inputs"), dict):
            settings = data.get("settings")
            data = data["inputs"]
        sp = _arg(argv, "--settings")
        if sp:
            settings = load_settings(sp)
        res = compute(data, settings)
        md = committee_report_md(res, data)
        if _arg(argv, "--md"):
            with open(_arg(argv, "--md"), "w", encoding="utf-8") as fh:
                fh.write(md)
        if _arg(argv, "--json"):
            with open(_arg(argv, "--json"), "w", encoding="utf-8") as fh:
                json.dump(res, fh, ensure_ascii=False, indent=1)
        print(md)
        return 0
    if cmd == "export-config":
        cx = dict(CONFIG)
        cx["golden"] = GOLDEN
        txt = json.dumps(cx, ensure_ascii=False, indent=1)
        if len(argv) > 2:
            with open(argv[2], "w", encoding="utf-8") as fh:
                fh.write(txt)
        else:
            print(txt)
        return 0
    if cmd == "serve":
        serve(int(_arg(argv, "--port", "8765")), _arg(argv, "--html"), _arg(argv, "--archive"))
        return 0
    if cmd == "archive":
        path = _arg(argv, "--archive") or default_archive_path()
        entries = load_archive(path)["entries"]
        print("Архив: %s — записей: %d" % (path, len(entries)))
        st = {}
        for x in ARCHIVE_STATUSES:
            st[x["value"]] = x["label"]
        for e in entries:
            print("  %s  %-40s %-10s балл %-6s %-16s %s" % ((e.get("saved_at") or "")[:16].replace("T", " "), (e.get("company") or "—")[:40],
                  e.get("final_national") or "—", fmt_num(e.get("agg"), 2), e.get("outlook_label") or "—", st.get(e.get("status"), "")))
        return 0
    if cmd == "archive-csv":
        if len(argv) < 3 or argv[2].startswith("--"):
            print("Укажите файл: python kg_agro_rating.py archive-csv archive.csv [--archive путь]")
            return 1
        path = _arg(argv, "--archive") or default_archive_path()
        with open(argv[2], "w", encoding="utf-8", newline="") as fh:
            fh.write(archive_csv(load_archive(path)["entries"]))
        print("Сохранено:", argv[2])
        return 0
    if cmd == "archive-import":
        if len(argv) < 3:
            print("Укажите JSON-файл, выгруженный из интерфейса (Архив → Скачать JSON)")
            return 1
        path = _arg(argv, "--archive") or default_archive_path()
        with open(argv[2], "r", encoding="utf-8") as fh:
            src = json.load(fh)
        items = src.get("entries", []) if isinstance(src, dict) else src
        data, saved = archive_upsert(items, path)
        print("Импортировано записей: %d; всего в архиве: %d" % (len(saved), len(data["entries"])))
        return 0
    if cmd == "archive-verify":
        path = _arg(argv, "--archive") or default_archive_path()
        rows = archive_verify(path)
        bad = 0
        for r in rows:
            mark = "✓" if r["ok"] else ("~" if not r["same_model"] else "✗")
            if not r["ok"] and r["same_model"]:
                bad += 1
            extra = ""
            if r["docs"]:
                extra += "  документов %d%s" % (r["docs"], (", нет файлов: " + ", ".join(r["docs_missing"])) if r["docs_missing"] else "")
            if r["process_ok"] is not None:
                extra += "  протокол " + ("✓" if r["process_ok"] else "✗ " + "; ".join(r["process_errors"]))
            if r["docs_missing"] or r["process_ok"] is False:
                bad += 1
            print("  %s %-40s сохранено %-12s сейчас %-12s%s" % (mark, (r["company"] or "—")[:40], r["final_saved"], r["final_now"], extra))
        print("Записей: %d, с ошибками: %d" % (len(rows), bad))
        return 0 if bad == 0 else 1
    if cmd == "monitoring":
        import datetime
        path = _arg(argv, "--archive") or default_archive_path()
        t = _arg(argv, "--today")
        today = date_iso(t) if t else datetime.date.today().isoformat()
        if not today:
            print("Дата --today: формат ДД.ММ.ГГГГ")
            return 1
        mon = monitoring(load_archive(path)["entries"], today)
        c = mon["counts"]
        print("Мониторинг на %s: действующих оценок %d, пересмотр просрочен %d, скоро %d, отозвано %d" % (
            iso_ru(today), c["active"], c["overdue"], c["soon"], c["withdrawn"]))
        for a in mon["active"]:
            print("  %-12s %-40s %-8s %-14s решение %s, протокол %s; пересмотр до %s (%s)%s" % (
                a["review_label"][:12], (a["company"] or "—")[:40], a["national"], a["outlook_label"], a["date"], a["protocol"],
                a["next_review"], a["review_basis"], "; в работе: %d" % a["in_work"] if a["in_work"] else ""))
        print("Рейтинговые действия:")
        for a in reversed(mon["actions"]):
            print("  %s  %-40s %-22s %s%s" % (a["date"], (a["company"] or "—")[:40], a["action_label"],
                  ((a["prev_national"] or "") + " → " if a["prev_national"] and a["national"] and a["prev_national"] != a["national"] else ""),
                  a["national"] or (a["reason"] or "")))
        return 0
    if cmd == "nbkr":
        if len(argv) < 3 or argv[2].startswith("--"):
            print("Укажите файл бюллетеня НБКР (.xlsx / .xls)")
            return 1
        try:
            nb = nbkr_parse_file(argv[2])
        except (ValueError, KeyError, OSError) as e:
            print("Не удалось прочитать бюллетень: %s" % e)
            return 1
        st_raw = {}
        sp = _arg(argv, "--settings")
        if sp:
            with open(sp, "r", encoding="utf-8") as fh:
                st_raw = json.load(fh)
        st_raw["nbkr"] = nb
        st, notes = normalize_settings(st_raw)
        ys = sorted(nb["new"]["years"])
        ms = sorted(nb["new"]["months"])
        print("%s (%s): годовые ставки %s–%s, помесячные %s – %s" % (nb["title"], nb["file"], ys[0] if ys else "—", ys[-1] if ys else "—",
              ms[0] if ms else "—", ms[-1] if ms else "—"))
        print("Новые кредиты в сомах, средневзвешенная ставка, %:")
        print("  %-26s" % "Отрасль" + "".join("%9s" % y for y in ys[-3:]))
        for k, nm in NBKR_SECTORS:
            print("  %-26s" % NBKR_SECTOR_NAMES[k] + "".join("%9s" % (("%.2f" % nb["new"]["years"][y][k][0]).replace(".", ",") if k in nb["new"]["years"][y] else "—") for y in ys[-3:]))
        print("Подсекторы → отрасль бюллетеня:")
        for c in SUBSECTOR_ORDER:
            sec = nbkr_sector_of(st, c)
            print("  %-42s %s" % (SUBSECTORS[c]["name"], NBKR_SECTOR_NAMES[sec] if sec else "по долям сегментов"))
        for n_ in notes:
            print("! " + n_)
        out = _arg(argv, "--out")
        if out:
            with open(out, "w", encoding="utf-8") as fh:
                json.dump(st, fh, ensure_ascii=False, indent=1)
            print("Настройки с бюллетенем записаны: %s (загрузите их в программе: «Настройки» → «Загрузить настройки»)" % out)
        return 0
    if cmd == "next-year":
        import datetime
        if len(argv) < 3 or argv[2].startswith("--"):
            print("Укажите JSON-файл с данными оценки")
            return 1
        with open(argv[2], "r", encoding="utf-8") as fh:
            data = json.load(fh)
        settings = None
        if isinstance(data, dict) and isinstance(data.get("inputs"), dict):
            settings = data.get("settings")
            data = data["inputs"]
        t = _arg(argv, "--today")
        today = date_iso(t) if t else datetime.date.today().isoformat()
        if not today:
            print("Дата --today: формат ДД.ММ.ГГГГ")
            return 1
        ny, err = next_year_inputs(data, today)
        if err:
            print(err)
            return 1
        out = argv[3] if len(argv) > 3 and not argv[3].startswith("--") else None
        doc = {"model": MODEL_VERSION, "saved_at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "inputs": ny, "settings": settings}
        if out:
            with open(out, "w", encoding="utf-8") as fh:
                json.dump(doc, fh, ensure_ascii=False, indent=1)
        pi = period_info(ny)
        print("Новая оценка: %s, последний полный финансовый год %s, дата баланса %s, дата оценки %s" % (
            raw_str(ny.get("company")) or "—", ny["report_year"], ny.get("bal_date") or "—", ny["eval_date"]))
        print("Таблица «по годам»: %s — столбец %d пуст, прошлые годы перенесены" % (", ".join(str(y) for y in pi["years"]), pi["years"][0]))
        if out:
            print("Записано:", out)
        return 0
    print("Неизвестная команда:", cmd)
    print(__doc__)
    return 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
