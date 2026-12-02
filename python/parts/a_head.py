#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kyrgyz Rating (Кыргыз Рейтинг), модуль АПК — движок предварительной индикативной оценки
кредитоспособности компаний агропромышленного комплекса Кыргызстана.

Все показатели измеримы: аналитик вводит только данные из документов (числа, отметки «да/нет»,
таблицы по годам), программа сама переводит их в баллы, применяет ограничения и корректировки,
строит базовый прогноз, стресс-сценарии и отчёт для рейтингового комитета.

Python-движок — единственный источник правил: подсекторы, веса, пороги, поля ввода и обучающие
примеры выгружаются в config.json для интерфейса. Логика расчёта повторена в web/src/engine.js
строка в строку; совпадение проверяется кодом расчёта (хэшем результата).

Команды:
  python kg_agro_rating.py selftest                 # самопроверка (примеры методики, повторяемость, архив, настройки)
  python kg_agro_rating.py demo [ключ]              # отчёт по обучающему примеру
  python kg_agro_rating.py rate case.json [--md отчёт.md] [--json результат.json]
  python kg_agro_rating.py export-config [файл]     # конфиг для интерфейса (единый источник правил)
  python kg_agro_rating.py serve [--port 8765] [--archive файл.json]
  python kg_agro_rating.py archive | archive-csv файл.csv | archive-import файл.json | archive-verify
  python kg_agro_rating.py monitoring [--today ДД.ММ.ГГГГ]  # сроки пересмотра и рейтинговые действия
  python kg_agro_rating.py next-year данные.json [новые.json] [--today ДД.ММ.ГГГГ]  # перенос на следующий отчётный год
  python kg_agro_rating.py nbkr бюллетень.xls [--settings настройки.json] [--out настройки.json]  # ставки НБКР по отраслям
"""

import copy
import hashlib
import json
import math
import os
import re
import sys

MODEL_VERSION = "KR-AGRO/2026-12-02"  # внутренний идентификатор правил расчёта (в интерфейсе не показывается)
MODEL_TITLE = "Скоркард АПК Кыргызстана"
MARKING = "Предварительная индикативная оценка. Не является кредитным рейтингом"

# ════════════════════════════════════════════════════════════════════════════
# 1. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ (детерминированные, совпадают с JS 1:1)
# ════════════════════════════════════════════════════════════════════════════

def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)

def nz(x):
    return x if is_num(x) else 0

def q(x, digits):
    """Округление «половина вверх» — одинаково в Python и JS."""
    if not is_num(x):
        return None
    m = 10 ** digits
    r = math.floor(x * m + 0.5 + 1e-9) / m
    if r == 0:
        r = 0.0
    return r

def fmt_fixed(x, digits):
    if not is_num(x):
        return None
    r = q(x, digits)
    return "%.*f" % (digits, r)

def fmt_num(x, d=2):
    if not is_num(x):
        return "—"
    s = fmt_fixed(x, d)
    neg = s.startswith("-")
    if neg:
        s = s[1:]
    if "." in s:
        ip, fp = s.split(".")
    else:
        ip, fp = s, ""
    grp = ""
    while len(ip) > 3:
        grp = " " + ip[-3:] + grp
        ip = ip[:-3]
    out = ip + grp + ("," + fp if fp else "")
    return ("−" if neg else "") + out

def canon_num(x):
    """Каноническая запись числа (6 знаков после запятой, целочисленная арифметика — одинаково в Python и JS)."""
    if float(x).is_integer() and abs(x) < 1e15:
        return str(int(x))
    m = math.floor(x * 1e6 + 0.5)
    if m == 0:
        return "0"
    neg = m < 0
    s = str(abs(int(m))).rjust(7, "0")
    ip = s[:-6]
    fp = s[-6:].rstrip("0")
    return ("-" if neg else "") + ip + ("." + fp if fp else "")

def canonical(obj):
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, (int, float)):
        if not math.isfinite(obj):
            return "null"
        return canon_num(obj)
    if isinstance(obj, str):
        return json.dumps(obj, ensure_ascii=False)
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(canonical(v) for v in obj) + "]"
    if isinstance(obj, dict):
        return "{" + ",".join(json.dumps(str(k), ensure_ascii=False) + ":" + canonical(obj[k]) for k in sorted(obj.keys())) + "}"
    return json.dumps(str(obj), ensure_ascii=False)

def sha256_hex(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

_NUM_RE = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")

def parse_num(v):
    """Число из ввода: допускает пробелы, неразрывные пробелы и запятую."""
    if v is None:
        return None
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v if math.isfinite(v) else None
    s = str(v).strip().replace(" ", "").replace(" ", "").replace(" ", "").replace(",", ".")
    s = s.replace("−", "-")
    if s == "" or s in ("-", "."):
        return None
    if not _NUM_RE.match(s):
        return None
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None

_DATE_RE = re.compile(r"^\s*(\d{1,2})\.(\d{1,2})\.(\d{4})\s*$")

def parse_date(s):
    """ДД.ММ.ГГГГ → (год, месяц, день) или None."""
    if not isinstance(s, str):
        return None
    m = _DATE_RE.match(s)
    if not m:
        return None
    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if mo < 1 or mo > 12 or d < 1 or d > 31:
        return None
    return (y, mo, d)

def months_between(a, b):
    """Полных месяцев от даты a до даты b (обе — кортежи год, месяц, день)."""
    m = (b[0] - a[0]) * 12 + (b[1] - a[1])
    if b[2] < a[2]:
        m = m - 1
    return m

def text_ok(s):
    return isinstance(s, str) and s.strip() != ""

# ════════════════════════════════════════════════════════════════════════════
# 2. ШКАЛЫ
# ════════════════════════════════════════════════════════════════════════════

CATEGORIES = ["Aaa", "Aa", "A", "Baa", "Ba", "B", "Caa", "Ca"]
# балл метрического индикатора по категории (раздел В.2)
CATEGORY_SCORES = {"Aaa": 1, "Aa": 3, "A": 6, "Baa": 9, "Ba": 12, "B": 15, "Caa": 18, "Ca": 20}
# баллы на границах категорий количественных показателей (раздел В.1)
BOUNDARY_SCORES = [0.5, 1.5, 4.5, 7.5, 10.5, 13.5, 16.5, 19.5, 20.5]
DEFAULT_SCORE = 12  # индикатор без данных (раздел В.3)

CATEGORY_INFO = {
    "Aaa": "наилучший уровень", "Aa": "очень высокий уровень", "A": "высокий уровень",
    "Baa": "средний уровень", "Ba": "ниже среднего", "B": "слабый уровень",
    "Caa": "очень слабый уровень", "Ca": "критический уровень",
}

RATING_SCALE = [
    {"internal": "Aaa", "national": "kgAAA", "upper": 1.5},
    {"internal": "Aa1", "national": "kgAA+", "upper": 2.5},
    {"internal": "Aa2", "national": "kgAA", "upper": 3.5},
    {"internal": "Aa3", "national": "kgAA−", "upper": 4.5},
    {"internal": "A1", "national": "kgA+", "upper": 5.5},
    {"internal": "A2", "national": "kgA", "upper": 6.5},
    {"internal": "A3", "national": "kgA−", "upper": 7.5},
    {"internal": "Baa1", "national": "kgBBB+", "upper": 8.5},
    {"internal": "Baa2", "national": "kgBBB", "upper": 9.5},
    {"internal": "Baa3", "national": "kgBBB−", "upper": 10.5},
    {"internal": "Ba1", "national": "kgBB+", "upper": 11.5},
    {"internal": "Ba2", "national": "kgBB", "upper": 12.5},
    {"internal": "Ba3", "national": "kgBB−", "upper": 13.5},
    {"internal": "B1", "national": "kgB+", "upper": 14.5},
    {"internal": "B2", "national": "kgB", "upper": 15.5},
    {"internal": "B3", "national": "kgB−", "upper": 16.5},
    {"internal": "Caa1", "national": "kgCCC+", "upper": 17.5},
    {"internal": "Caa2", "national": "kgCCC", "upper": 18.5},
    {"internal": "Caa3", "national": "kgCCC−", "upper": 19.5},
    {"internal": "Ca", "national": "kgCC", "upper": 20.5},
    {"internal": "C", "national": "kgC", "upper": None},
]
CAP_B1_INDEX = 13  # «итоговая оценка не лучше B1»

RATING_GROUP_INFO = {
    "AAA": "Наивысшая кредитоспособность среди заёмщиков Кыргызстана.",
    "AA": "Очень высокая кредитоспособность, незначительно ниже высшей.",
    "A": "Высокая кредитоспособность; некоторая чувствительность к неблагоприятным условиям.",
    "BBB": "Умеренная кредитоспособность; неблагоприятные условия могут ослабить способность платить.",
    "BB": "Существенный кредитный риск; способность платить зависит от благоприятных условий.",
    "B": "Высокий кредитный риск; запас прочности ограничен.",
    "CCC": "Очень высокий кредитный риск; дефолт реален.",
    "CC": "Дефолт вероятен или близок; ожидается частичное восстановление.",
    "C": "Дефолт или крайне близко к нему.",
}
