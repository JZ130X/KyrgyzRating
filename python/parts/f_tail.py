
# ════════════════════════════════════════════════════════════════════════════
# 12. ОБУЧАЮЩИЕ ПРИМЕРЫ
# ════════════════════════════════════════════════════════════════════════════

def _demo_common(company, analyst="Абдыкадырова А. Т."):
    return {"company": company, "analyst": analyst, "eval_date": "16.11.2026", "report_year": 2025, "bal_date": "31.12.2025",
            "fy_type": "year", "currency": "KGS", "key_rate": 12}

def _years(d, key, vals):
    for i in range(len(vals)):
        if vals[i] is not None:
            d["%s_%d" % (key, i)] = vals[i]

def _src(d, keys, text):
    for k in keys:
        d[k] = text

M = 1000000

def demo_dairy():
    d = _demo_common("ОсОО «Ала-Тоо Сүт»")
    d.update({"inn": "02308201010123", "subsector": "DAI"})
    _years(d, "rev", [2450 * M, 2180 * M, 1960 * M, 1790 * M, 1650 * M])
    _years(d, "op", [268 * M, 221 * M, 205 * M, 160 * M, 150 * M])
    _years(d, "da", [96 * M, 88 * M, 80 * M, 75 * M, 70 * M])
    _years(d, "once", [0, 12 * M, 0, 0, 0])
    _years(d, "gain", [3 * M, 0, 0, 0, 0])
    _years(d, "np", [150 * M, 118 * M, 110 * M])
    _years(d, "div", [40 * M, 30 * M, 30 * M])
    d.update({"fin_int": 62 * M, "tax_cfs": 18 * M, "pbt": 170 * M,
              "debt_st": 180 * M, "debt_ltb": 300 * M, "debt_lto": 20 * M, "debt_lease": 20 * M, "debt_begin": 460 * M,
              "cash_end": 95 * M, "cash_begin": 70 * M, "cfs_change": 25 * M, "assets_end": 1900 * M, "liabeq_end": 1900 * M,
              "liab_total": 820 * M, "equity_end": 1080 * M, "oth_st": 30 * M, "oth_undisclosed": 15 * M, "undrawn": 120 * M, "adv_refund": 10 * M,
              "m12_share": 18, "m12_other": 24, "s12_type": "nsc", "s12": "Нацстатком, производство молочной продукции организациями, 2025 г.",
              "i13A": 55, "i13B": 70, "i14A": 14, "i14B": 41, "i14V": 46, "i14G": 12, "i14G_top": 80,
              "nat_DAI_milk": 48000, "r21_need_DAI": 48000, "r21_own_DAI": 6000, "r21_contr_DAI": 30000, "i21V_DAI": 22, "i21G_DAI": 0,
              "f22A_iso": True, "f22A_haccp": True, "f22A_export": True, "f22A_halal": True, "f22A_lab": True, "i22B": 1.5,
              "q_rev_1": 560 * M, "q_rev_2": 640 * M, "q_rev_3": 680 * M, "q_rev_4": 570 * M,
              "i22G_power": 60, "f22G_water": True, "f22G_prop": True, "i22G_bio": 0, "f22G_vet": True,
              "i23_cost": 1200 * M, "i23_accdep": 540 * M, "i23_capex3": 310 * M, "i23_dep3": 255 * M, "i23_down": 70, "i23_plan": 6000,
              "org_form": "osoo", "f51o_1": True, "f51o_2": True, "f51o_3": True, "f51o_4": True, "f51o_5": True, "i51_loans": 10 * M, "i51_recv": 25 * M, "i51_guar": 0,
              "i_undisclosed": 0, "r52_std": "ifrs", "r52_auditor": "licensed", "r52_years": 4, "r52_opinion": "unmod", "r52_days": 110,
              "r52_forms": True, "r52_diff": 2, "t3": "pass", "t4": "pass", "t5": "pass", "t6": "pass", "t7": "pass",
              "f53_benef": True, "i53_cash": 6, "i53_hr": 0, "d53": "10.11.2026",
              "r61_report": "yes", "i61_max36": 4, "i61_max5": 4, "i61_current": 0,
              "p62_sup": 220 * M, "p62_tax": 30 * M, "p62_soc": 15 * M, "p62_wage": 25 * M, "p62_oth": 10 * M, "i62_overdue": 24 * M,
              "i63A": 9, "i63B": 4, "i63V": 82, "i63G": 1,
              "fx_debt": 60 * M, "fx_rate": 9, "fx_rev": 294 * M,
              "bp_growth": 12, "bp_margin": 15, "infl_fc": 7, "new_loans": 100 * M, "repay12": 160 * M, "repay6": 90 * M,
              "div_policy": 45 * M, "div6": 0, "capex12": 150 * M,
              "v_share": 68, "raw_cost": 1150 * M, "imp_cost": 120 * M, "export_top": 235 * M, "float_debt": 150 * M})
    _src(d, ["s13A"], "Управленческая отчётность о продажах по ассортименту за 2025 г.; свидетельства Кыргызпатента")
    _src(d, ["s14A"], "Реестр продаж по покупателям и регионам за 2025 г.; ГТД")
    _src(d, ["s15"], "Сегментная отчётность за 2025 г.")
    _src(d, ["s21A_DAI"], "Журнал приёмки молока, договоры с поставщиками на 2025–2027 гг.")
    _src(d, ["s22A"], "Сертификат FSSC 22000 № 1123; аудит ХАССП 2025; реестр ЕАЭС; сертификат «Халал»; договор с лабораторией")
    _src(d, ["s22B"], "Акты ветслужбы за 2021–2025 гг.")
    _src(d, ["s22V"], "Квартальная отчётность за 2025 г.")
    _src(d, ["s22G"], "Паспорт ДГУ; договор водопользования; страховой полис имущества; план ветмероприятий")
    _src(d, ["s23A", "s23G"], "Ведомость основных средств на 31.12.2025; журнал простоев")
    _src(d, ["s51A", "s51B", "s51V"], "Решения общего собрания; примечание «Связанные стороны»")
    _src(d, ["s53"], "Перечни ГСФР, СБ ООН, OFAC, ЕС, Великобритании; выписка из реестра юрлиц")
    _src(d, ["s63A"], "Кредитные отчёты бюро «Ишеним» от 05.11.2026")
    d["seg15"] = [{"group": "milk", "name": "Молоко, кисломолочная продукция, сыры, масло", "rev": 2300 * M, "cogs": 1830 * M},
                  {"group": "other", "name": "Соки и напитки", "rev": 150 * M, "cogs": 128 * M}]
    d["equip"] = [{"name": "Линия розлива UHT", "year": 2019, "cost": 380 * M}, {"name": "Сыроварня", "year": 2016, "cost": 260 * M},
                  {"name": "Сепараторы и пастеризаторы", "year": 2012, "cost": 190 * M}, {"name": "Холодильное оборудование", "year": 2018, "cost": 140 * M},
                  {"name": "Автомобили-молоковозы", "year": 2014, "cost": 120 * M}, {"name": "Прочее оборудование", "year": 2010, "cost": 110 * M}]
    d["restr"] = [{"date": "15.03.2024", "reason": "technical", "old_rate": 15, "new_rate": 15, "nbkr_rate": 16.2, "docs": True}]
    # Аналитическая записка, заполненная аналитиком (пример): на расчёт и код данных не влияет
    d["memo"] = {
        "summary": "ОсОО «Ала-Тоо Сүт» — второй по объёму переработчик молока в Кыргызстане (18% рынка по данным Нацстаткома; у лидера — 24%). Выручка 2025 г. — 2,45 млрд сом, за пять лет выросла почти в полтора раза (1,65 млрд в 2021 г.); EBITDA — 361 млн сом, маржа устойчиво держится на уровне 13–15%.\n\nСильные стороны: стабильная прибыльность, умеренный долг (долг / EBITDA 1,44×, EBITDA / проценты 5,8×), полный набор сертификатов (FSSC 22000, ХАССП, «Халал», допуск к экспорту в ЕАЭС), аудированная отчётность по МСФО без оговорок, собственные товарные знаки дают 70% выручки.\n\nСлабые стороны: компания по сути моновидовая — 94% выручки приходится на молочную продукцию; запас ликвидности на 6 месяцев небольшой (покрытие 1,36×); сырьё зависит от закупок у фермеров, в том числе у мелких хозяйств; есть просроченная кредиторская задолженность (24 млн сом свыше 30 дней).\n\nМнение аналитика: кредитоспособность компании высокая; главный риск — резкое подорожание или нехватка сырого молока (стресс-сценарий С1 снижает EBITDA до 199 млн сом и оценку до kgBBB+). Считаю, что оценка программы kgA со стабильным прогнозом отражает положение компании; оснований для отклонения не вижу.",
        "business": "Компания работает с 2009 г., завод расположен в Чуйской области. Перерабатывает около 48 тыс. т сырого молока в год (≈131 т в сутки). Ассортимент: питьевое молоко, кефир и айран, сыры, сливочное масло, ультрапастеризованное молоко длительного хранения; с 2022 г. — соки и напитки (6% выручки).\n\nУчастники — два физических лица, резиденты КР; бенефициары раскрыты и подтверждены. Компания не входит в группу, связанных компаний с существенными оборотами нет (займы связанным лицам — 10 млн сом, дебиторская задолженность связанных сторон — 25 млн сом).",
        "market": "Рынок переработки молока в КР растёт вслед за доходами населения и экспортом в Казахстан и Россию. Компания занимает второе место (18%), лидер — 24%, далее идут несколько средних заводов и много мелких цехов.\n\nПродажи хорошо распределены: крупнейший покупатель (торговая сеть) — 14% выручки, пять крупнейших — 41%. Крупнейший рынок сбыта — Бишкек (46%). Экспорт — 12% выручки, но 80% экспорта идёт в одну страну (Казахстан), поэтому программа понизила индикатор экспорта на одну категорию. 55% продаж — продукция с добавленной стоимостью (сыры, масло, фасованная продукция длительного хранения).",
        "production": "Годовая потребность — 48 тыс. т молока: 6 тыс. т дают собственные фермы участников, 30 тыс. т закуплены по договорам на 2025–2027 гг. с фиксированным объёмом, остальное — разовые закупки у фермеров. Крупнейший внешний поставщик — 22% закупок. Импортного сырья нет.\n\nОборудование в удовлетворительном состоянии: износ 45%, средний возраст основного оборудования 8,3 года, за три года вложено 310 млн сом (121% амортизации), в 2019 г. запущена линия UHT. Аварийные простои — 70 ч за год (1,2% рабочего времени), завод работает круглый год. Потери от биологических и санитарных событий за 5 лет — не больше 1,5% выручки в год. Резервное электроснабжение покрывает 60% критической нагрузки; страхования поголовья у поставщиков нет.",
        "finance": "Выручка растёт ежегодно на 8–12%, EBITDA — с 220 до 361 млн сом за пять лет. Маржа EBITDA: 13,3% (2021), 13,1%, 14,5%, 13,6%, 14,7% (2025) — максимальное падение за год небольшое, ряд стабильный. Разовых доходов почти нет: субсидия 12 млн сом в 2024 г. исключена из EBITDA.\n\nЧистая прибыль 2025 г. — 150 млн сом, дивиденды — 40 млн сом (27% прибыли). Собственный капитал — 1,08 млрд сом, 57% активов. Отчётность по МСФО, аудит лицензированной организацией 4 года подряд, заключение без оговорок; все тесты целостности пройдены.",
        "debt": "Финансовый долг на 31.12.2025 — 520 млн сом: банковские кредиты 480 млн (из них краткосрочные 180 млн), прочие займы 20 млн, лизинг 20 млн. Денежные средства — 95 млн сом, неиспользованные кредитные линии — 120 млн сом. Долг / EBITDA — 1,44×, EBITDA / проценты — 5,8×.\n\nВалютный долг — 60 млн сом (12% долга), он покрыт валютной экспортной выручкой (294 млн сом). Долг с плавающей ставкой — 150 млн сом.\n\nКредитная история — 9 лет, 4 кредитора; наибольшая просрочка за 5 лет — 4 дня, текущей просрочки нет. В марте 2024 г. график одного кредита перенесён под сезон без изменения ставки (техническая реструктуризация, документы банка есть). Просроченная кредиторская задолженность поставщикам — 24 млн сом (8% всей кредиторской задолженности); налоги и взносы в Соцфонд платятся вовремя.",
        "governance": "Финансовая политика утверждена общим собранием участников: лимиты долга, порядок выплаты дивидендов, сделки со связанными сторонами — только с одобрения участников. Внутренний контроль ведёт главный бухгалтер, отдельной службы внутреннего аудита нет.\n\nПроверка по ПФПД/ЛПД и санкциям проведена 10.11.2026: совпадений в перечнях ГСФР, СБ ООН, OFAC, ЕС и Великобритании нет; наличная выручка — 6% (молочная продукция частично продаётся через рынки), операций со странами высокого риска нет.",
        "forecast": "Бизнес-план на 2026 г. предполагает рост выручки на 12% (до 2,74 млрд сом) за счёт новых позиций сыров и экспорта; маржа — 15%. Программа приняла рост 12% (не выше инфляции + 5 п.п.), маржу ограничила средней за 3 года — 14,3%; прогнозная EBITDA — 392 млн сом.\n\nНа 12 месяцев запланированы новые кредиты 100 млн сом и погашения 160 млн сом, капитальные вложения — 150 млн сом (вторая линия фасовки). Долг к концу периода снизится до 460 млн сом.\n\nСамый тяжёлый стресс — С1 (дефицит и рост цены молока): EBITDA снижается до 199 млн сом, оценка — kgBBB+. Девальвация сома (С2) компании скорее выгодна из-за экспортной выручки.",
        "risks": "1. Сырьё: дефицит молока в засушливый год или вспышка болезней скота у поставщиков; 25% потребности закупается без договоров.\n2. Концентрация: 94% выручки — молочная продукция, диверсификация по сегментам слабая.\n3. Ликвидность: покрытие потребностей на 6 месяцев — 1,36×; при сбое продаж компания будет зависеть от кредитных линий банков.\n4. Экспорт идёт в основном в одну страну; ограничение ввоза в Казахстан снизит выручку примерно на 10%.\n5. Просроченная задолженность перед поставщиками — сигнал напряжённости в оборотном капитале.",
        "questions": "1. Учитывать ли, что собственные фермы участников (6 тыс. т молока) формально не входят в компанию? Договоров между ними нет — программа засчитала это сырьё как собственное по данным компании.\n2. Просроченная кредиторская задолженность 24 млн сом: компания объясняет её спором о качестве партии молока; документы о споре запрошены, срок предоставления — до 20.11.2026.\n3. Покрытие ликвидности 1,36× близко к нижней границе; стоит ли запросить у банка подтверждение продления кредитной линии 120 млн сом?",
    }
    return d

def demo_garden():
    d = _demo_common("КФХ «Ысык-Көл Бак»", "Мамытов Б. К.")
    d.update({"subsector": "CRP", "crp_perennial_share": 70, "harvest_year": 2026})
    _years(d, "rev", [420 * M, 365 * M, 398 * M, 300 * M])
    _years(d, "op", [92 * M, 60 * M, 95 * M, 50 * M])
    _years(d, "da", [38 * M, 35 * M, 33 * M, 30 * M])
    _years(d, "bio", [14 * M, -6 * M, 10 * M, 0])
    _years(d, "once", [0, 15 * M, 0, 0])
    _years(d, "young", [6 * M, 7 * M, 5 * M, 4 * M])
    _years(d, "np", [70 * M, 45 * M, 75 * M])
    _years(d, "div", [10 * M, 10 * M, 0])
    d.update({"fin_int": 26 * M, "tax_exempt": True, "tax_basis": "Справка ГНС о применении льготы сельхозпроизводителя от 20.01.2026",
              "debt_st": 60 * M, "debt_ltb": 140 * M, "debt_begin": 180 * M, "cash_end": 25 * M, "cash_begin": 18 * M, "cfs_change": 7 * M,
              "assets_end": 560 * M, "liabeq_end": 560 * M, "liab_total": 250 * M, "equity_end": 310 * M, "oth_st": 8 * M, "undrawn": 40 * M,
              "garden_book": 120 * M, "garden_value": 110 * M,
              "f_q_conf": True, "q_debt_1": 240 * M, "q_st_1": 95 * M, "q_debt_2": 260 * M, "q_st_2": 110 * M, "q_debt_3": 170 * M, "q_st_3": 30 * M,
              "m12_share": 4, "m12_other": 9, "s12_type": "assoc", "s12": "Ассоциация садоводов КР, обзор рынка яблок 2025",
              "i13A": 35, "i13B": 10, "i14A": 28, "i14B": 70, "i14V": 45, "i14G": 30, "i14G_top": 85,
              "crp_area_annual": 80, "crp_area_secure": 32, "i21Bp": 70, "i21Vp": 35, "i21Gp": 40,
              "g_harv_0": 2800, "g_harv_1": 1790, "g_harv_2": 2140, "g_cold": 800,
              "f22A_iso": True, "f22A_export": True, "f22A_lab": True, "i22B": 18,
              "q_rev_1": 20 * M, "q_rev_2": 35 * M, "q_rev_3": 190 * M, "q_rev_4": 175 * M,
              "i22G_power": 0, "i22G_water_crp": 85, "f22G_prop": True, "i22G_bio": 40, "f22G_vet": True,
              "i23_cost": 260 * M, "i23_accdep": 150 * M, "i23_capex3": 70 * M, "i23_dep3": 80 * M,
              "f51_3": True, "f51_4": True, "i51_loans": 5 * M, "i51_recv": 3 * M, "i_undisclosed": 0,
              "r52_std": "ifrs_sme", "r52_auditor": "licensed", "r52_years": 2, "r52_opinion": "unmod", "r52_days": 140, "r52_forms": True,
              "r52_diff": 0, "t3": "pass", "t4": "pass", "t5": "pass", "t6": "explain", "t7": "pass",
              "f53_benef": True, "i53_cash": 25, "i53_hr": 0, "d53": "12.11.2026",
              "r61_report": "yes", "i61_max36": 18, "i61_max5": 18, "i61_current": 0,
              "p62_sup": 28 * M, "p62_tax": 4 * M, "p62_soc": 3 * M, "p62_wage": 5 * M, "i62_overdue": 2 * M,
              "i63A": 6, "i63B": 3, "i63V": 70, "i63G": 2,
              "bp_growth": 8, "bp_margin": 30, "infl_fc": 7, "infl_0": 6.4, "infl_1": 7.3, "garden_price": 32000,
              "new_loans": 50 * M, "repay12": 70 * M, "repay6": 30 * M, "div_policy": 10 * M, "capex12": 60 * M,
              "stone_share": 30, "crp_water_share": 60, "crp_water_doc": "Договор водопользования № 17 от 01.03.2024 с лимитом",
              "imp_cost": 15 * M, "export_top": 107 * M})
    _src(d, ["s13A"], "Реестр продаж по видам продукции за 2025 г.")
    _src(d, ["s14A"], "Реестр продаж по покупателям и регионам за 2025 г.; ГТД")
    _src(d, ["s15"], "Управленческая отчётность по направлениям за 2025 г.")
    _src(d, ["s21Ap", "s21Bp"], "Госакты на землю, договоры аренды; договоры на ресурсы сезона 2026")
    _src(d, ["s21g"], "Акт инвентаризации насаждений от 05.10.2026; приходные документы склада за 2024–2026 гг.")
    _src(d, ["s22A"], "Сертификат GlobalG.A.P.; реестр экспортёров ЕАЭС; договор с аккредитованной лабораторией")
    _src(d, ["s22B"], "Акт МЧС о заморозках 2025 г.")
    _src(d, ["s22V"], "Квартальная отчётность за 2025 г.")
    _src(d, ["s22G"], "Договор водопользования; полис страхования имущества; полис агрострахования; план фитосанитарной защиты")
    _src(d, ["s23A"], "Ведомость основных средств на 31.12.2025")
    _src(d, ["s51A", "s51B", "s51V"], "Устав; примечание «Связанные стороны»; решения собраний")
    _src(d, ["s53"], "Перечни ГСФР, СБ ООН, OFAC, ЕС, Великобритании")
    _src(d, ["s63A"], "Кредитный отчёт бюро «Ишеним» от 08.11.2026")
    d["gardens"] = [
        {"kind": "apple_int", "name": "Голден Делишес / М9", "year": 2017, "area": 40, "trees": 114280, "lost": 3380, "sick": 1200, "land": "own", "drip": True, "net": True, "cert": True},
        {"kind": "apple_int", "name": "Гала / М9", "year": 2023, "area": 30, "trees": 85710, "lost": 900, "sick": 0, "land": "own", "drip": True, "cert": True},
        {"kind": "apricot", "name": "Исфарак", "year": 2004, "area": 30, "trees": 12000, "lost": 600, "sick": 150, "land": "lease", "lease_end": 2040},
        {"kind": "pear_trad", "name": "Лесная красавица", "year": 1985, "area": 20, "trees": 5560, "lost": 700, "sick": 0, "land": "lease", "lease_end": 2027}]
    d["seg15"] = [{"group": "fruitveg", "name": "Яблоки, абрикосы, груши", "rev": 294 * M, "cogs": 190 * M},
                  {"group": "grain", "name": "Пшеница, ячмень", "rev": 126 * M, "cogs": 100 * M}]
    d["equip"] = [{"name": "Тракторы МТЗ-1221 (3 шт.)", "year": 2015, "cost": 75 * M}, {"name": "Опрыскиватели", "year": 2019, "cost": 40 * M},
                  {"name": "Комбайн", "year": 2008, "cost": 55 * M}, {"name": "Холодильная камера: оборудование", "year": 2020, "cost": 60 * M},
                  {"name": "Прочая техника", "year": 2005, "cost": 30 * M}]
    d["restr"] = [{"date": "10.06.2025", "reason": "system", "old_rate": 14, "new_rate": 14, "nbkr_rate": 15.8, "docs": True}]
    return d

def demo_mill():
    d = _demo_common("ОАО «Нан-Ата Мельница»", "Абдыкадырова А. Т.")
    d.update({"subsector": "FLR"})
    _years(d, "rev", [3200 * M, 2900 * M, 2750 * M, 2400 * M, 2300 * M])
    _years(d, "op", [190 * M, 150 * M, 175 * M, 120 * M, 130 * M])
    _years(d, "da", [55 * M, 50 * M, 48 * M, 45 * M, 42 * M])
    _years(d, "gain", [8 * M, 0, 0, 0, 0])
    _years(d, "np", [80 * M, 52 * M, 70 * M])
    _years(d, "div", [20 * M, 15 * M, 20 * M])
    d.update({"fin_int": 105 * M, "tax_cfs": 22 * M, "pbt": 125 * M,
              "debt_st": 820 * M, "debt_ltb": 150 * M, "debt_lease": 30 * M, "debt_begin": 900 * M,
              "cash_end": 60 * M, "cash_begin": 48 * M, "cfs_change": 12 * M, "assets_end": 2600 * M, "liabeq_end": 2600 * M,
              "liab_total": 1350 * M, "equity_end": 1250 * M, "oth_st": 40 * M, "oth_undisclosed": 10 * M, "undrawn": 300 * M,
              "f_q_conf": True, "q_debt_1": 780 * M, "q_st_1": 600 * M, "q_debt_2": 520 * M, "q_st_2": 340 * M, "q_debt_3": 690 * M, "q_st_3": 510 * M,
              "q_inv_0": 900 * M, "q_inv_1": 700 * M, "q_inv_2": 300 * M, "q_inv_3": 650 * M, "f_inv_doc": True, "f_inv_ins": True, "f_inv_12m": True,
              "m12_share": 22, "m12_other": 15, "s12_type": "nsc", "s12": "Нацстатком, производство муки, 2025 г.",
              "i13A": 48, "i13B": 40, "i14A": 9, "i14B": 30, "i14V": 38, "i14G": 4, "i14G_top": 100,
              "nat_FLR": 245, "r21_need_FLR": 260000, "r21_own_FLR": 0, "r21_contr_FLR": 120000, "i21B_FLR": 3.5, "i21V_FLR": 35, "f21Gi2_FLR": True,
              "f22A_haccp": True, "f22A_export": True, "f22A_halal": True, "f22A_lab": True, "i22B": 0,
              "q_rev_1": 760 * M, "q_rev_2": 720 * M, "q_rev_3": 820 * M, "q_rev_4": 900 * M,
              "i22G_power": 30, "f22G_water": True, "f22G_prop": True, "i22G_bio": 0, "i22G_storage": 3,
              "i23_cost": 1400 * M, "i23_accdep": 880 * M, "i23_capex3": 180 * M, "i23_dep3": 210 * M, "i23_down": 260, "i23_plan": 7800,
              "org_form": "oao", "f51_1": True, "f51_2": True, "f51_3": True, "f51_4": True, "f51_5": True, "f51_6": True,
              "i51_loans": 0, "i51_recv": 40 * M, "i51_guar": 60 * M, "i_undisclosed": 0,
              "r52_std": "ifrs", "r52_auditor": "ifac", "r52_years": 6, "r52_opinion": "unmod", "r52_days": 100, "r52_forms": True, "r52_diff": 1,
              "t3": "pass", "t4": "pass", "t5": "pass", "t6": "pass", "t7": "pass",
              "f53_benef": True, "i53_cash": 12, "i53_hr": 0, "d53": "11.11.2026",
              "r61_report": "yes", "i61_max36": 0, "i61_max5": 0, "i61_current": 0,
              "p62_sup": 180 * M, "p62_tax": 25 * M, "p62_soc": 12 * M, "p62_wage": 18 * M, "p62_oth": 15 * M, "i62_overdue": 6 * M,
              "i63A": 14, "i63B": 6, "i63V": 92, "i63G": 0, "regulated_share": 35,
              "bp_growth": 10, "bp_margin": 8, "infl_fc": 7, "new_loans": 200 * M, "repay12": 250 * M, "repay6": 180 * M,
              "div_policy": 25 * M, "div6": 10 * M, "capex12": 120 * M,
              "v_share": 82, "raw_cost": 2300 * M, "imp_cost": 1300 * M, "export_top": 100 * M, "float_debt": 400 * M, "flr_regulated": True,
              "fx_debt": 0, "fx_rev": 128 * M})
    _src(d, ["s13A", "s14A"], "Реестр продаж по ассортименту, покупателям и регионам за 2025 г.")
    _src(d, ["s15"], "Сегментная отчётность за 2025 г.")
    _src(d, ["s21A_FLR", "s21G_FLR"], "Договоры поставки зерна, складские справки, ГТД за 2025 г.")
    _src(d, ["s22A", "s22B", "s22V", "s22G"], "Сертификаты, реестр экспортёров, квартальная отчётность, полисы")
    _src(d, ["s23A", "s23G"], "Ведомость основных средств; журнал простоев")
    _src(d, ["s51A", "s51B", "s51V", "s53"], "Политики, утверждённые советом директоров; примечание «Связанные стороны»; проверка по перечням")
    _src(d, ["s63A"], "Кредитные отчёты бюро «Ишеним» и «Сэйф энд Саунд» от 04.11.2026")
    d["seg15"] = [{"group": "flour", "name": "Мука, макаронные изделия", "rev": 2720 * M, "cogs": 2390 * M},
                  {"group": "feed", "name": "Комбикорм и отруби", "rev": 480 * M, "cogs": 430 * M}]
    d["equip"] = [{"name": "Мельница Bühler (2 секции)", "year": 2011, "cost": 760 * M}, {"name": "Элеватор: оборудование", "year": 2008, "cost": 280 * M},
                  {"name": "Фасовочные линии", "year": 2018, "cost": 180 * M}, {"name": "Линия макаронных изделий", "year": 2016, "cost": 120 * M},
                  {"name": "Прочее", "year": 2006, "cost": 60 * M}]
    return d

def demo_holding():
    d = _demo_common("ОсОО «Агрохолдинг Сары-Өзөн»", "Мамытов Б. К.")
    d.update({"subsector": "INT", "sh_DAI": 40, "sh_FED": 25, "sh_PRM": 20, "sh_CRP": 15, "crp_perennial_share": 0, "in_group": True, "consolidated": True})
    _years(d, "rev", [5100 * M, 4600 * M, 4300 * M, 3900 * M])
    _years(d, "op", [520 * M, 470 * M, 455 * M, 380 * M])
    _years(d, "da", [210 * M, 190 * M, 180 * M, 170 * M])
    _years(d, "bio", [25 * M, 15 * M, 10 * M, 5 * M])
    _years(d, "np", [260 * M, 215 * M, 230 * M])
    _years(d, "div", [90 * M, 80 * M, 70 * M])
    d.update({"fin_int": 230 * M, "tax_cfs": 21 * M, "pbt": 290 * M,
              "debt_st": 650 * M, "debt_ltb": 1350 * M, "debt_lto": 120 * M, "debt_lease": 80 * M, "debt_begin": 1900 * M,
              "cash_end": 210 * M, "cash_begin": 160 * M, "cfs_change": 50 * M, "assets_end": 6100 * M, "liabeq_end": 6100 * M,
              "liab_total": 2900 * M, "equity_end": 3200 * M, "oth_st": 90 * M, "oth_undisclosed": 40 * M, "undrawn": 250 * M, "adv_refund": 30 * M,
              "m12_share": 14, "m12_other": 18, "s12_type": "nsc", "s12": "Нацстатком, производство молочной продукции, 2025 г.",
              "i13A": 46, "i13B": 52, "i14A": 11, "i14B": 33, "i14V": 41, "i14G": 6, "i14G_top": 100,
              "nat_DAI_milk": 36000, "nat_FED": 60, "ls_cows": 900, "ls_cattle": 600, "ls_sheep": 2000, "crp_area_annual": 3200, "crp_area_green": 0,
              "r21_need_DAI": 36000, "r21_own_DAI": 25000, "r21_contr_DAI": 6000, "i21V_DAI": 15, "i21G_DAI": 0,
              "r21_need_FED": 90000, "r21_own_FED": 30000, "r21_contr_FED": 20000, "i21B_FED": 4, "i21V_FED": 25, "f21Gi1_FED": True, "f21Gi2_FED": True,
              "r21_need_PRM": 30000, "r21_own_PRM": 25000, "r21_contr_PRM": 0, "i21B_PRM": 5, "i21V_PRM": 30, "i21G_PRM": 10,
              "crp_area_secure": 2600, "i21Bp": 90, "i21Vp": 25, "i21Gp": 50,
              "f22A_iso": True, "f22A_haccp": True, "f22A_export": True, "f22A_lab": True, "i22B": 3,
              "q_rev_1": 1150 * M, "q_rev_2": 1230 * M, "q_rev_3": 1450 * M, "q_rev_4": 1270 * M,
              "i22G_power": 70, "f22G_water": True, "f22G_prop": True, "i22G_bio": 55, "f22G_vet": True,
              "i23_cost": 3100 * M, "i23_accdep": 1350 * M, "i23_capex3": 620 * M, "i23_dep3": 480 * M, "i23_down": 90, "i23_plan": 7200,
              "org_form": "osoo", "f51o_1": True, "f51o_2": True, "f51o_3": True, "f51o_4": True, "f51o_5": True,
              "i51_loans": 40 * M, "i51_recv": 60 * M, "i51_guar": 150 * M, "i_undisclosed": 0,
              "r52_std": "ifrs", "r52_auditor": "ifac", "r52_years": 4, "r52_opinion": "unmod", "r52_days": 118, "r52_forms": True, "r52_diff": 0,
              "t3": "pass", "t4": "pass", "t5": "pass", "t6": "pass", "t7": "fail",
              "f53_benef": True, "i53_cash": 8, "i53_hr": 0, "d53": "13.11.2026",
              "r61_report": "yes", "i61_max36": 9, "i61_max5": 9, "i61_current": 0,
              "p62_sup": 420 * M, "p62_tax": 60 * M, "p62_soc": 30 * M, "p62_wage": 45 * M, "p62_oth": 25 * M, "i62_overdue": 22 * M,
              "i63A": 11, "i63B": 7, "i63V": 86, "i63G": 1,
              "fx_debt": 900 * M, "fx_rate": 8.5, "fx_rev": 300 * M,
              "bp_growth": 9, "bp_margin": 15, "infl_fc": 7, "infl_0": 6.4, "infl_1": 7.3, "new_loans": 350 * M, "repay12": 420 * M, "repay6": 230 * M,
              "div_policy": 100 * M, "div6": 50 * M, "capex12": 400 * M,
              "seg_raw_DAI": 450 * M, "seg_raw_FED": 600 * M, "seg_raw_PRM": 150 * M, "seg_raw_CRP": 120 * M,
              "imp_cost": 380 * M, "export_top": 210 * M, "float_debt": 700 * M, "crp_water_share": 40, "crp_water_doc": "Договоры водопользования с РУВХ, 2024 г."})
    _src(d, ["s13A", "s14A"], "Консолидированный реестр продаж за 2025 г.")
    _src(d, ["s15"], "Сегментная отчётность (примечание 5 к консолидированной отчётности по МСФО)")
    for c in ["DAI", "FED", "PRM"]:
        _src(d, ["s21A_" + c] + (["s21G_" + c] if c in IMPORT_SUBS else []), "Производственная отчётность сегмента, договоры поставки")
    _src(d, ["s21Ap", "s21Bp"], "Госакты на землю, договоры аренды, договоры на ресурсы сезона")
    _src(d, ["s22A", "s22B", "s22V", "s22G", "s23A", "s23G"], "Сертификаты, акты, квартальная отчётность, полисы, ведомость ОС")
    _src(d, ["s51A", "s51B", "s51V", "s53"], "Политики группы; примечание «Связанные стороны»; проверка по перечням")
    _src(d, ["s63A"], "Кредитные отчёты бюро по всем компаниям группы")
    d["seg15"] = [{"group": "milk", "name": "Молочная продукция", "rev": 2040 * M, "cogs": 1580 * M},
                  {"group": "feed", "name": "Комбикорма (внешние продажи)", "rev": 1275 * M, "cogs": 1080 * M},
                  {"group": "beef", "name": "Говядина, живой скот", "rev": 1020 * M, "cogs": 840 * M},
                  {"group": "grain", "name": "Зерно", "rev": 765 * M, "cogs": 640 * M}]
    d["equip"] = [{"name": "Молочный завод: линии", "year": 2017, "cost": 1100 * M}, {"name": "Комбикормовый завод", "year": 2013, "cost": 800 * M},
                  {"name": "Доильные залы и фермы", "year": 2019, "cost": 600 * M}, {"name": "Сельхозтехника", "year": 2015, "cost": 400 * M},
                  {"name": "Автотранспорт", "year": 2012, "cost": 200 * M}]
    return d

def demo_problem():
    d = _demo_common("КФХ «Талас Мал Чарба»", "Мамытов Б. К.")
    d.update({"subsector": "PRM", "bal_date": "31.12.2025"})
    _years(d, "rev", [180 * M, 150 * M])
    _years(d, "op", [18 * M, -5 * M])
    _years(d, "da", [12 * M, 11 * M])
    _years(d, "bio", [4 * M, -2 * M])
    _years(d, "np", [6 * M, -14 * M])
    _years(d, "div", [8 * M, 0])
    d.update({"fin_int": 9 * M, "tax_pl": 0, "pbt": 6 * M,
              "debt_st": 90 * M, "debt_ltb": 50 * M, "debt_begin": 130 * M, "cash_end": 5 * M, "cash_begin": 9 * M, "cfs_change": -4 * M, "undrawn": 20 * M,
              "assets_end": 270 * M, "liabeq_end": 262 * M, "liab_total": 200 * M, "equity_end": 70 * M, "oth_st": 30 * M, "oth_undisclosed": 25 * M,
              "m12_share": 1.5, "m12_other": 6, "s12_type": "company", "s12": "Оценка самой компании",
              "i13A": 5, "i13B": 0, "i14A": 45, "i14B": 85, "i14V": 75, "i14G": 0,
              "ls_cows": 260, "ls_cattle": 300, "ls_sheep": 1500, "ls_horses": 40,
              "r21_need_PRM": 3500, "r21_own_PRM": 1400, "r21_contr_PRM": 0, "i21B_PRM": 2, "i21V_PRM": 60,
              "i22B": 9, "i22G_power": 0, "f22G_water": True, "f22G_prop": False, "i22G_bio": 0, "f22G_vet": True,
              "i23_cost": 90 * M, "i23_accdep": 68 * M, "i23_capex3": 8 * M, "i23_dep3": 24 * M,
              "i51_loans": 6 * M, "i51_recv": 10 * M, "i_undisclosed": 10,
              "r52_std": "nas", "r52_auditor": "none", "r52_years": 0, "r52_forms": True, "r52_diff": 4,
              "t3": "fail", "t4": "pass", "t5": "explain", "t6": "pass", "t7": "pass",
              "f53_benef": False, "i53_cash": 45, "i53_hr": 0, "d53": "14.11.2026",
              "r61_report": "yes", "i61_max36": 45, "i61_max5": 45, "i61_current": 0,
              "p62_sup": 12 * M, "p62_tax": 6 * M, "p62_soc": 3 * M, "p62_wage": 2 * M, "i62_overdue": 7 * M, "f62_tax90": True,
              "i63A": 4, "i63B": 2, "i63V": 40, "i63G": 4,
              "pledge_owners": 30 * M,
              "bp_none": True, "infl_fc": 7, "infl_0": 6.4, "infl_1": 7.3, "repay12": 35 * M, "repay6": 15 * M, "capex12": 10 * M})
    _src(d, ["s13A", "s14A"], "Книга продаж 2025 г.")
    _src(d, ["s21A_PRM"], "Журнал учёта кормов 2025 г.")
    _src(d, ["s22B", "s22G"], "Акт ветслужбы о падеже 2024 г.; договор водопользования")
    _src(d, ["s23A"], "Инвентарные карточки ОС")
    _src(d, ["s51B", "s53"], "Пояснения руководителя; проверка по перечням")
    _src(d, ["s63A"], "Кредитный отчёт бюро «Ишеним» от 06.11.2026")
    d["restr"] = [{"date": "20.03.2025", "reason": "distress", "old_rate": 18, "new_rate": 18, "nbkr_rate": 16.5, "docs": True}]
    return d

DEMO_CASES = {
    "dairy": {"title": "Молочный завод «Ала-Тоо Сүт»", "desc": "Крупный переработчик молока с полным набором данных и аудитом.", "inputs": demo_dairy()},
    "garden": {"title": "Сады и зерно «Ысык-Көл Бак»", "desc": "Растениеводство и садоводство: 70% выручки — сады (пример 2.1.7 скоркарда), 30% — зерновые.", "inputs": demo_garden()},
    "mill": {"title": "Мельница «Нан-Ата»", "desc": "Мукомольное производство: сезонный долг, вычет запасов зерна, регулируемые цены.", "inputs": demo_mill()},
    "holding": {"title": "Агрохолдинг «Сары-Өзөн»", "desc": "Холдинг: молоко 40%, комбикорма 25%, животноводство 20%, зерно 15%; валютный долг.", "inputs": demo_holding()},
    "problem": {"title": "Животноводство «Талас Мал Чарба»", "desc": "Проблемный случай: вынужденная реструктуризация, нет аудита, короткий ряд, нераскрытые обязательства.", "inputs": demo_problem()},
}
DEMO_ORDER = ["dairy", "garden", "mill", "holding", "problem"]

# ════════════════════════════════════════════════════════════════════════════
# 13. КОНФИГ ДЛЯ ИНТЕРФЕЙСА (единый источник правил)
# ════════════════════════════════════════════════════════════════════════════

def build_config():
    return {
        "model_version": MODEL_VERSION, "model_title": MODEL_TITLE, "marking": MARKING,
        "categories": CATEGORIES, "category_scores": CATEGORY_SCORES, "boundary_scores": BOUNDARY_SCORES, "default_score": DEFAULT_SCORE,
        "category_info": CATEGORY_INFO, "rating_scale": RATING_SCALE, "cap_b1_index": CAP_B1_INDEX, "rating_group_info": RATING_GROUP_INFO,
        "subsectors": SUBSECTORS, "subsector_order": SUBSECTOR_ORDER, "segment_subs": SEGMENT_SUBS, "seasonal_subs": SEASONAL_SUBS,
        "margin_groups": MARGIN_GROUPS, "seasonality_scales": SEASONALITY_SCALES, "v_default": V_DEFAULT, "c_default": C_DEFAULT,
        "blocks": BLOCKS, "subfactors": SUBFACTORS, "sf_codes": SF_CODES, "metrics": METRICS, "indicators": INDICATORS,
        "garden_kinds": GARDEN_KINDS, "data_sources": data_sources_named(), "garden_zone": GARDEN_ZONE, "garden_phases": GARDEN_PHASES, "livestock": LIVESTOCK, "commodity_groups": COMMODITY_GROUPS,
        "integrity_tests": INTEGRITY_TESTS, "test_options": TEST_OPTIONS, "caps": CAPS, "adjustment_rules": ADJUSTMENT_RULES, "qual_adj": QUAL_ADJ, "qual_limit": QUAL_LIMIT, "ind_adj": IND_ADJ,
        "sufficiency_rules": SUFFICIENCY_RULES, "outlooks": OUTLOOKS, "outlook_rules": OUTLOOK_RULES, "stress_scenarios": STRESS_SCENARIOS,
        "archive_statuses": ARCHIVE_STATUSES_CFG, "committee": COMMITTEE_CFG, "docs_cfg": DOCS_CFG, "fields": FIELDS, "year_rows": YEAR_ROWS, "year_labels": YEAR_LABELS,
        "group_periods": GROUP_PERIODS, "next_year": NEXT_YEAR_CFG,
        "tables": TABLES, "table_order": TABLE_ORDER, "cards": CARDS, "independent_sources": INDEPENDENT_SOURCES, "import_subs": IMPORT_SUBS, "src_legacy": SRC_LEGACY,
        "haircut_keys": HAIRCUT_KEYS, "default_settings": default_settings(), "bound_keys": BOUND_KEYS, "nbkr_sectors": NBKR_SECTORS, "nbkr_sector_names": NBKR_SECTOR_NAMES, "nbkr_default_map": NBKR_DEFAULT_MAP,
        "demos": [{"key": k, "title": DEMO_CASES[k]["title"], "desc": DEMO_CASES[k]["desc"], "inputs": DEMO_CASES[k]["inputs"]} for k in DEMO_ORDER],
    }

CONFIG = build_config()

# ════════════════════════════════════════════════════════════════════════════
# 14. ОТЧЁТ ДЛЯ КОМИТЕТА (Markdown)
# ════════════════════════════════════════════════════════════════════════════

def _n(x, d=2):
    return fmt_num(x, d) if is_num(x) else "—"

def _money(x):
    if not is_num(x):
        return "—"
    return fmt_num(x / 1e6, 1) + " млн сом"

def _ind_value(i):
    if i["value"] is None:
        return "—"
    u = i["unit"]
    v = fmt_num(i["value"], i["dec"])
    if u == "%":
        return v + "%"
    if u == "x":
        return v + "x"
    return (v + " " + u).strip()

def _sf_value(ctx_res, code):
    s = ctx_res["sf"][code]
    if code in ("4.1", "4.2", "4.3"):
        f = s["fact"]["value"]
        g = s["fc"]["value"]
        u = METRICS[s["metric"]]["unit"]
        return "факт %s; прогноз %s" % (_n(f, 2 if u == "x" else 1) + (u if f is not None else ""), _n(g, 2 if u == "x" else 1) + (u if g is not None else ""))
    v = s.get("value")
    if v is None:
        return "—"
    m = METRICS.get(s.get("metric"), {})
    u = s.get("unit") or m.get("unit", "")
    d = m.get("dec", 2)
    return (fmt_num(v, d) + ("%" if u == "%" else ("x" if u == "x" else (" " + u if u else "")))).strip()

def committee_report_md(res, raw=None):
    raw = raw or {}
    L = []
    comp = raw_str(raw.get("company")) or "Компания без названия"
    L.append("# Отчёт об оценке кредитоспособности: %s" % comp)
    L.append("")
    L.append("**%s.**" % MARKING)
    L.append("")
    L.append("Дата оценки: %s · Аналитик: %s · Последний полный финансовый год: %s · Дата баланса: %s" % (
        raw_str(raw.get("eval_date")) or "—", raw_str(raw.get("analyst")) or "—", raw_str(raw.get("report_year")) or "—",
        raw_str(raw.get("bal_date")) or "—"))
    L.append("")
    if res["status"] == "error":
        L.append("## Расчёт невозможен")
        for e in res["errors"]:
            L.append("- " + e)
        return "\n".join(L) + "\n"
    main = res["main"]
    L.append("## 1. Итог")
    if res["status"] == "rated":
        r = res["rating"]
        L.append("- **Итоговая оценка: %s (%s)**" % (r["national"], r["internal"]))
        L.append("- Прогноз по оценке: **%s** — %s" % (res["outlook"]["label"], "; ".join(res["outlook"]["reasons"])))
    else:
        L.append("- **%s**" % res["message"])
        for x in res["stops"]:
            L.append("  - стоп-фактор: " + x)
        for x in res["insufficient"]:
            L.append("  - " + x)
    rb = res["rating_base"]
    L.append("- Агрегированный балл скоркарда: %s → %s (%s); запас до границы со ступенью ниже: %s балла" % (
        _n(res["agg"]), rb["national"], rb["internal"], _n(rb["headroom"])))
    L.append("- Корректировки: %s ступ.%s" % (fmt_num(res["adj"]["notches"], 0), ("; " + "; ".join(res["adj"]["caps"])) if res["adj"]["caps"] else ""))
    L.append("- Прогнозная оценка (4.1–4.3 по базовому сценарию): %s; стрессовая (худший сценарий %s): %s" % (
        res["forecast"]["rating"]["national"], res["stress"]["worst"]["id"] if res["stress"]["worst"] else "—",
        res["stress"]["worst"]["rating"]["national"] if res["stress"]["worst"] else "—"))
    if res.get("ref30"):
        L.append("- Справочно: данные аннуализированы; при выручке и EBITDA на 30%% ниже оценка была бы %s (на баллы не влияет)" % res["ref30"]["rating"]["national"])
    L.append("")
    L.append("## 2. Профиль")
    if res["is_int"]:
        segs = ", ".join("%s %s%%" % (SUBSECTORS[c]["name"], fmt_num(res["shares"][c], 1)) for c in res["segs"])
        L.append("- Подсектор: **Интегрированный агрохолдинг**; сегменты от 10%% выручки: %s" % segs)
    else:
        how = "выбран в профиле компании" if res.get("sub_source") == "selected" else "определён по долям выручки (правило А.2)"
        L.append("- Подсектор: **%s** (%s); группа маржи %s" % (SUBSECTORS[main]["name"], how, res["group"]))
    L.append("- Валюта отчётности: %s%s" % (res["currency"], (" (средний курс %s, на дату баланса %s сом)" % (_n(res["rate_avg"], 4), _n(res["rate_end"], 4))) if res["fx"] else ""))
    if res["annualized"]:
        L.append("- Промежуточная отчётность пересчитана в годовую (множитель %s)" % _n(res["ann"], 2))
    L.append("")
    L.append("## 3. Скоркард")
    L.append("| Код | Подфактор | Вес | Значение | Балл | Категория | Ограничения |")
    L.append("|---|---|---|---|---|---|---|")
    for s in SUBFACTORS:
        x = res["sf"][s["code"]]
        caps = "; ".join(c["text"] for c in x["caps"] if not c.get("inactive"))
        if x["all_default"]:
            caps = ("нет данных (балл по умолчанию)" + ("; " + caps if caps else ""))
        L.append("| %s | %s | %s%% | %s | %s | %s | %s |" % (s["code"], s["name"], fmt_num(x["weight"], 0), _sf_value(res, s["code"]),
                                                            _n(x["score"]), x["cat_score"], caps or "—"))
    L.append("| | **Итого** | 100%% | | **%s** | %s | |" % (_n(res["agg"]), rb["internal"]))
    L.append("")
    L.append("## 4. Индикаторы метрических подфакторов")
    for s in SUBFACTORS:
        x = res["sf"][s["code"]]
        groups = []
        if "indicators" in x:
            groups.append(("", x["indicators"]))
        for p in x.get("parts", []):
            if "indicators" in p:
                groups.append((p.get("label", ""), p["indicators"]))
        for sg in x.get("segments", []):
            if "indicators" in sg:
                groups.append((sg.get("label", ""), sg["indicators"]))
            for p in sg.get("parts", []):
                groups.append((sg.get("label", "") + ": " + p.get("label", ""), p["indicators"]))
        if not groups:
            continue
        L.append("### %s %s" % (s["code"], s["name"]))
        for lbl, inds in groups:
            if lbl:
                L.append("*%s*" % lbl)
            L.append("| Индикатор | Вес | Значение | Категория | Балл | Примечание |")
            L.append("|---|---|---|---|---|---|")
            for i in inds:
                if i["na"]:
                    L.append("| %s %s | %s%% | не применяется | — | — | %s |" % (i["code"], i["name"], i["w"], i["note"] or ""))
                    continue
                L.append("| %s %s | %s%% | %s | %s | %s | %s |" % (i["code"], i["name"], i["w"], _ind_value(i), i["cat"] or "нет данных",
                                                               _n(i["score"], 0), i["note"] or ("" if i["src"] else "нет источника")))
        L.append("")
    b4 = res["b4"]
    fc = b4["fc"]
    L.append("## 5. Долговая нагрузка: факт и базовый сценарий")
    L.append("- Финансовый долг на дату баланса: %s; в 4.1: %s; в 4.3: %s (режим «%s»)" % (_money(b4["debt"]["bal"]), _money(b4["debt"]["d41"]), _money(b4["debt"]["d43"]), b4["debt"]["mode"]))
    if b4.get("fact_nod") is not None:
        L.append("- Справочно: Debt/EBITDA без вычета запасов %s" % _n(b4["fact_nod"]))
    I = b4["int"]
    L.append("- EBITDA последнего года: %s; проценты в расчёте: %s%s; налог на прибыль: %s" % (
        _money(b4["E0"]), _money(I["used"]), (" — пересчитаны по рыночной ставке %s%% (%s; причина: %s); фактические %s" % (
            fmt_pct(I["market"] * 100), MARKET_SRC[I["market_src"]], I["why"], _money(I["actual"]))) if I["recompute"] else "", _money(b4["tax"])))
    if I["recompute"] and I.get("ic_actual") is not None:
        L.append("- Справочно: EBITDA / фактические проценты %s" % _n(I["ic_actual"]))
    L.append("- Рыночная ставка для пересчёта процентов и прогноза: %s%% — %s%s" % (
        fmt_pct(I["market"] * 100), MARKET_SRC[I["market_src"]], (" (источник: %s)" % I["market_note"]) if I["market_note"] else ""))
    L.append("- Базовый сценарий: выручка %s (рост %s%%), маржа %s%%, EBITDA %s, долг на конец %s, проценты %s, дивиденды %s, налог %s" % (
        _money(fc.get("B")), _n(fc.get("g"), 1), _n(fc.get("m"), 1), _money(fc.get("E")), _money(fc.get("debt_end")), _money(fc.get("interest")),
        _money(fc.get("div")), _money(fc.get("tax"))))
    L.append("")
    L.append("## 6. Стресс-сценарии")
    L.append("| Сценарий | ΔEBITDA | 4.1 | 4.2 | 4.3 | 4.4 | Балл | Оценка |")
    L.append("|---|---|---|---|---|---|---|---|")
    for i in range(len(res["stress"]["items"])):
        it = res["stress"]["items"][i]
        sc = b4["stress"][i]
        L.append("| %s %s | %s | %s | %s | %s | %s | %s | %s |" % (it["id"], STRESS_SCENARIOS[i]["name"], _money(sc["dE"]), _n(it["s41"]), _n(it["s42"]),
                                                                _n(it["s43"]), _n(it["s44"]), _n(it["agg"]), it["rating"]["national"]))
    L.append("")
    L.append("## 7. Корректировки")
    names = {a["id"]: a["name"] for a in ADJUSTMENT_RULES}
    if not res["adj"]["items"]:
        L.append("Корректировки не применяются.")
    for it in res["adj"]["items"]:
        val = ""
        if it.get("value") is not None:
            val = " (%s %s)" % (_n(it["value"], 2 if it.get("unit") == "x" else 1), it.get("unit", ""))
        if it["id"] == "ind":
            val = " — " + it["level"] + ({"no_what": " (не применена: не названо обстоятельство)", "no_check": " (не применена: не подтверждено, что его нет в скоркарде)", "no_why": " (не применена: обоснование короче 100 знаков)"}.get(it["skip"], "") or (". Обстоятельство: " + it["what"] + ". Обоснование: " + it["why"]))
        elif it.get("qual") and it["id"] not in ("q_limit", "ind_limit"):
            val = " — " + it["level"] + ({"no_why": " (не применена: нет обоснования)", "dup": " (не применена: уже учтено)"}.get(it["skip"], "") or (". Обоснование: " + it["why"]))
        L.append("- %s: %s ступ.%s" % (names[it["id"]], fmt_num(it["notches"], 0), val))
    L.append("")
    if res["restr"]:
        L.append("## 8. Реструктуризации за 5 лет")
        for it in res["restr"]:
            L.append("- №%d от %s: вид %d%s" % (it["n"], it["date"] or "—", it["type"], (" — " + "; ".join(it["reasons"])) if it["reasons"] else ""))
        L.append("")
    L.append("## 9. Тесты целостности отчётности")
    tl = {"pass": "пройден", "fail": "не пройден", "explain": "требует пояснений", "": "не проверен"}
    for t in res["tests"]:
        L.append("- Тест %d. %s: %s" % (t["id"], INTEGRITY_TESTS[t["id"] - 1]["name"], tl.get(t["result"], t["result"])))
    L.append("")
    src_rows = []
    docs = raw.get("docs") if isinstance(raw, dict) and isinstance(raw.get("docs"), dict) else {}
    for f in FIELDS:
        if f["type"] != "source":
            continue
        txt = raw_str(raw.get(f["key"])) if isinstance(raw, dict) else ""
        lst = [m for m in (docs.get(f["key"]) or []) if isinstance(m, dict)]
        if txt or lst:
            src_rows.append((f["group"].split(":")[0], txt or "—", "; ".join(str(m.get("name") or "") for m in lst) or "—"))
    gen = [m for m in (docs.get("_general") or []) if isinstance(m, dict)]
    if src_rows or gen:
        L.append("## 10. Источники и документы")
        if src_rows:
            L.append("| Раздел | Источник | Документы |")
            L.append("|---|---|---|")
            for g, t, d in src_rows:
                L.append("| %s | %s | %s |" % (g, t.replace("|", "/"), d.replace("|", "/")))
        if gen:
            L.append("Общие документы компании: " + "; ".join(str(m.get("name") or "") for m in gen) + ".")
        L.append("")
    if res["warnings"]:
        L.append("## Замечания")
        for w in res["warnings"]:
            L.append("- " + w)
        L.append("")
    L.append("Код расчёта: ввод %s · результат %s" % (res["input_hash"][:16], res["result_hash"][:16]))
    return "\n".join(L) + "\n"
