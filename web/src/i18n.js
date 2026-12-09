// Язык интерфейса: русский (исходный) и английский.
// Программа пишет все тексты по-русски; в английском режиме переводчик подменяет текст на экране
// (и в отчёте, записке, PDF, скачиваемых HTML) по словарю i18n_en.json. Расчёт и данные не меняются.
// Ключ словаря — русский текст, в котором числа заменены на {#}, а текст в кавычках «…» — на «{Q}»
// (он переводится отдельно). Коды индикаторов 2.1.А … 2.1.Д пишутся латиницей (A, B, C, D, E).
import EN from './i18n_en.json';

const KEY = 'kr_lang';
let lang = 'ru';
try { const v = localStorage.getItem(KEY); if (v === 'en' || v === 'ru') lang = v; } catch (e) { /* хранилище недоступно */ }
const listeners = new Set();
const MISS = new Map();
const CYR = /[А-Яа-яЁё]/;
const CODE_LAT = { 'А': 'A', 'Б': 'B', 'В': 'C', 'Г': 'D', 'Д': 'E' };
const NUM_RX = /\d{1,3}(?:[   ]\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?/g;
const RX_RULES = [
  [/^Код расчёта: данные ([0-9a-f]{8,}) · результат ([0-9a-f]{8,})\.(.*)$/, 'Calculation code: data $1 · result $2.$3'],
  [/^Код расчёта: данные ([0-9a-f]{8,})$/, 'Calculation code: data $1'],
];

export const getLang = () => lang;
export function setLang(l) {
  if (l !== 'ru' && l !== 'en') return;
  lang = l;
  try { localStorage.setItem(KEY, l); } catch (e) { /* ничего */ }
  document.documentElement.lang = l;
  listeners.forEach((f) => f(l));
}
export function onLang(f) { listeners.add(f); return () => listeners.delete(f); }
export const missing = () => Array.from(MISS.entries());

function codesLat(s) {
  return s.replace(/(\d\.\d\.)([АБВГД])(?![а-яё])/g, (m, a, b) => a + CODE_LAT[b]);
}
export function enNum(t) {
  // 1 234,5 → 1,234.5; 12,5 → 12.5
  if (/^\d{1,3}(?:[   ]\d{3})+/.test(t)) {
    const [i, d] = t.split(',');
    return i.replace(/[   ]/g, ',') + (d !== undefined ? '.' + d : '');
  }
  return t.replace(',', '.');
}
// коды оценок (kgA−, kgBBB+) и категории шкалы в скобках ((Aa), (Ba2)) – переменная часть ключа: {K}
const KG_RX = /kg(?:AAA|AA|A|BBB|BB|B|CCC|CC|C|RD|SD|D)(?:[+−-](?![\d]))?|\((?:Aaa|Aa|A|Baa|Ba|B|Caa|Ca|C)[1-3]?\)/g;
export function normKey(s) {
  const nums = [];
  const quotes = [];
  const codes = [];
  let k = codesLat(s).replace(/«([^«»]*)»/g, (m, q) => { quotes.push(q); return '«{Q}»'; });
  k = k.replace(KG_RX, (m) => { codes.push(m); return m[0] === '(' ? '({K})' : '{K}'; });
  k = k.replace(NUM_RX, (m) => { nums.push(m); return '{#}'; });
  return { k, nums, quotes, codes };
}
function fill(tpl, nums, quotes, codes = []) {
  let i = 0; let j = 0; let c = 0;
  return tpl.replace(/\{#\}|\{Q\}|\(\{K\}\)|\{K\}/g, (m) => {
    if (m === '{#}') return i < nums.length ? enNum(nums[i++]) : '';
    if (m === '{Q}') return j < quotes.length ? trCore(quotes[j++]) : '';
    return c < codes.length ? codes[c++] : '';
  });
}
// словарь: точные ключи и обобщённые (коды оценок заменены на {K})
const DICT = new Map(Object.entries(EN));
for (const [k, v] of Object.entries(EN)) {
  const ck = k.match(KG_RX); if (!ck) continue;
  const cv = v.match(KG_RX) || [];
  if (ck.join('|') !== cv.join('|')) continue;
  const gk = k.replace(KG_RX, (m) => (m[0] === '(' ? '({K})' : '{K}'));
  const gv = v.replace(KG_RX, (m) => (m[0] === '(' ? '({K})' : '{K}'));
  if (!DICT.has(gk)) DICT.set(gk, gv);
}
// прежние ключи с категорией шкалы вида «(A{#})» – тоже обобщаются до «({K})»
const CAT_RX = /\((?:Aaa|Aa|A|Baa|Ba|B|Caa|Ca|C)(?:\{#\})?\)/g;
for (const [k, v] of Object.entries(EN)) {
  const ck = k.match(CAT_RX); if (!ck) continue;
  const cv = v.match(CAT_RX) || [];
  if (ck.length !== cv.length) continue;
  const gk = k.replace(CAT_RX, '({K})');
  const gv = v.replace(CAT_RX, '({K})');
  if (!DICT.has(gk)) DICT.set(gk, gv);
}
const fmtNums = (s) => s.replace(NUM_RX, (m) => (/,\d/.test(m) || /\d[   ]\d{3}/.test(m) ? enNum(m) : m));
// Разбиение длинного текста: строки → предложения → «; » → « · » → « — » → «: » → «, ». Перевод засчитывается,
// только если переведены все части с кириллицей (иначе пробуется следующий способ).
const SEPS = [/(\n+)/, /((?<=[.!?])\s+(?=[А-ЯЁA-Z0-9«(−–\-•№]))/, /(;\s+)/, /(\s·\s)/, /(\s—\s)/, /(:\s+)/, /(,\s+)/, /(\s\+\s)/];
const CACHE = new Map();
// деление только вне скобок и кавычек
function splitTop(body, rx) {
  const g = new RegExp(rx.source, 'g');
  const out = [];
  let last = 0; let m;
  while ((m = g.exec(body)) !== null) {
    if (m[0] === '') { g.lastIndex++; continue; }
    const pre = body.slice(0, m.index);
    const depth = (pre.match(/\(/g) || []).length - (pre.match(/\)/g) || []).length;
    const q = (pre.match(/«/g) || []).length - (pre.match(/»/g) || []).length;
    if (depth !== 0 || q !== 0) continue;
    out.push(body.slice(last, m.index), m[0]);
    last = m.index + m[0].length;
  }
  out.push(body.slice(last));
  return out;
}
// «текст (пояснение)» с учётом вложенных скобок
function parenSplit(body) {
  const m = body.match(/\)([.;:,]?)$/);
  if (!m) return null;
  const end = body.length - m[0].length;
  let d = 0;
  for (let i = end; i >= 0; i--) {
    if (body[i] === ')') d++;
    else if (body[i] === '(') { d--; if (d === 0) return i > 0 ? [body.slice(0, i), body.slice(i + 1, end), m[1]] : null; }
  }
  return null;
}
function lookup1(body) {
  const ex = DICT.get(body);
  if (ex !== undefined) return ex;
  const { k, nums, quotes, codes } = normKey(body);
  const t = DICT.get(k);
  if (t !== undefined) return fill(t, nums, quotes, codes);
  return null;
}
function lookup(body) {
  const r = lookup1(body);
  if (r !== null) return r;
  for (const suf of [':', '.', ' —', ';']) { // ключ записан со знаком в конце
    const t = lookup1(body + suf);
    const e = suf.trim();
    if (t !== null && t.endsWith(e)) return t.slice(0, t.length - e.length).trimEnd();
  }
  return null;
}
function strict(s) {
  if (!CYR.test(s)) return fmtNums(s);
  if (CACHE.has(s)) return CACHE.get(s);
  const lead = s.match(/^\s*/)[0];
  const tail = s.match(/\s*$/)[0];
  const body = s.slice(lead.length, s.length - tail.length);
  let r = lookup(body);
  if (r === null) {
    for (const [rx, to] of RX_RULES) { if (rx.test(body)) { const x = strict(body.replace(rx, to)); if (x !== null) { r = x; break; } } }
  }
  if (r === null) { // знак в конце предложения
    const m = body.match(/^(.*?)([.;:,]+)$/);
    if (m && m[1]) { const x = lookup(m[1]); if (x !== null) r = x + m[2]; }
  }
  if (r === null) {
    for (const rx of SEPS) {
      const parts = splitTop(body, rx);
      if (parts.length < 3) continue;
      const out = parts.map((p, i) => (i % 2 ? p : strict(p)));
      if (out.every((p) => p !== null)) { r = out.join(''); break; }
    }
  }
  if (r === null) { // «текст (пояснение)»
    const m = parenSplit(body);
    if (m) {
      const a = m[0].trimEnd(); const sp = m[0].slice(a.length);
      const x = strict(a); const y = strict(m[1]);
      if (x !== null && y !== null) r = `${x}${sp}(${y})${m[2]}`;
    }
  }
  if (r === null) {
    const { k } = normKey(body);
    if (!SEPS.some((rx) => splitTop(body, rx).length > 2) && !parenSplit(body) && !MISS.has(k)) MISS.set(k, body);
    CACHE.set(s, null);
    return null;
  }
  const res = lead + r + tail;
  if (CACHE.size > 30000) CACHE.clear();
  CACHE.set(s, res);
  return res;
}
// лучший возможный перевод, если строгий не удался: переводятся те части, которые есть в словаре
function partial(s) {
  for (const rx of SEPS) {
    const parts = splitTop(s, rx);
    if (parts.length < 3) continue;
    return parts.map((p, i) => (i % 2 ? p : trCore(p))).join('');
  }
  return s;
}
function trCore(s) {
  if (!s) return s;
  const r = strict(s);
  return r !== null ? r : partial(s);
}
// для проверки полноты: какие неделимые части строки не переведены
export function atoms(s) {
  const saved = new Map(MISS); MISS.clear(); CACHE.clear();
  strict(s);
  const r = Array.from(MISS.entries());
  MISS.clear(); saved.forEach((v, k) => MISS.set(k, v)); CACHE.clear();
  return r;
}
// имя файла для скачивания: в английском режиме — английская приставка и название компании латиницей
export function fbase(ru, en, company) {
  const c = lang === 'en' ? trCore(company || '') : (company || '');
  const safe = (c || 'company').replace(/[^\p{L}\p{N}_-]+/gu, '_').replace(/^_+|_+$/g, '') || 'company';
  return `${lang === 'en' ? en : ru}_${safe}`;
}
export function tr(s) {
  if (lang !== 'en' || typeof s !== 'string') return s;
  return trCore(s);
}
export function trAlways(s) { return typeof s === 'string' ? trCore(s) : s; }

// ── Перевод DOM ─────────────────────────────────────────────────────────
const RU = new WeakMap(); // текстовый узел → русский текст
const OUT = new WeakMap(); // текстовый узел → что записал переводчик
const ATTRS = ['title', 'placeholder', 'aria-label', 'data-tip'];
const ATTR_RU = new WeakMap();
const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT']);
const NOTEXT = new Set(['TEXTAREA', 'INPUT', 'SELECT']);

function skipEl(el) {
  for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
    if (SKIP.has(e.tagName) || e.isContentEditable || (e.dataset && e.dataset.notr !== undefined)) return true;
  }
  return false;
}
function ruOf(n) {
  const v = n.nodeValue;
  if (!RU.has(n) || OUT.get(n) !== v) { RU.set(n, v); OUT.delete(n); }
  return RU.get(n);
}
function translateRuns(el, on) {
  if (!el || el.nodeType !== 1 || skipEl(el)) return;
  let run = [];
  const noText = NOTEXT.has(el.tagName) && el.tagName !== 'SELECT';
  const flush = () => {
    if (!run.length) return;
    if (noText) { run = []; return; }
    const ru = run.map(ruOf);
    const joined = ru.join('');
    let outs;
    if (!on) outs = ru;
    else {
      const t = strict(joined);
      if (t !== null) outs = [t, ...run.slice(1).map(() => '')];
      else if (run.length === 1) outs = [partial(joined)];
      else {
        const each = ru.map((x) => strict(x));
        outs = each.every((x) => x !== null) ? each : ru.map((x) => trCore(x));
      }
    }
    run.forEach((n, i) => {
      if (n.nodeValue !== outs[i]) n.nodeValue = outs[i];
      if (on) OUT.set(n, outs[i]); else { OUT.delete(n); RU.delete(n); }
    });
    run = [];
  };
  for (const c of el.childNodes) {
    if (c.nodeType === 3) run.push(c);
    else flush();
  }
  flush();
  for (const a of ATTRS) {
    if (!el.hasAttribute(a)) continue;
    const v = el.getAttribute(a);
    let m = ATTR_RU.get(el);
    if (!m) { m = {}; ATTR_RU.set(el, m); }
    if (!m[a] || m[a].out !== v) m[a] = { ru: v, out: null };
    const out = on ? trCore(m[a].ru) : m[a].ru;
    m[a].out = out;
    if (v !== out) el.setAttribute(a, out);
  }
}
function walkTree(root, on) {
  if (root.nodeType === 3) { translateRuns(root.parentElement, on); return; }
  if (root.nodeType !== 1 || skipEl(root)) return;
  translateRuns(root, on);
  const it = (root.ownerDocument || document).createTreeWalker(root, NodeFilter.SHOW_ELEMENT, { acceptNode: (n) => (SKIP.has(n.tagName) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
  let n = it.nextNode();
  while (n) { translateRuns(n, on); n = it.nextNode(); }
}
export function translateTree(root, on = lang === 'en') { walkTree(root, on); }

let obs = null;
export function startDomTranslator(root = document.body) {
  if (obs) return;
  obs = new MutationObserver((recs) => {
    if (lang !== 'en') return;
    const els = new Set();
    for (const r of recs) {
      if (r.type === 'characterData') { if (r.target.parentElement) els.add(r.target.parentElement); }
      else if (r.type === 'childList') {
        els.add(r.target);
        r.addedNodes.forEach((n) => { if (n.nodeType === 1) walkTree(n, true); });
      } else if (r.type === 'attributes') els.add(r.target);
    }
    els.forEach((e) => translateRuns(e, true));
    obs.takeRecords();
  });
  obs.observe(root, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  const apply = () => { walkTree(root, lang === 'en'); obs.takeRecords(); document.title = lang === 'en' ? 'Kyrgyz Rating — agribusiness credit scoring' : document.title; };
  onLang(apply);
  document.documentElement.lang = lang;
  if (lang === 'en') apply();
  const a0 = window.alert.bind(window); const c0 = window.confirm.bind(window); const p0 = window.prompt.bind(window);
  window.alert = (m) => a0(tr(m));
  window.confirm = (m) => c0(tr(m));
  window.prompt = (m, d) => p0(tr(m), d);
}

// перевод HTML-документа (скачиваемые отчёт, записка, протокол)
export function trHtml(html) {
  if (lang !== 'en' || typeof html !== 'string') return html;
  const doc = new DOMParser().parseFromString(html, 'text/html');
  walkTree(doc.body, true);
  doc.title = trCore(doc.title);
  doc.documentElement.lang = 'en';
  return '<!DOCTYPE html>' + doc.documentElement.outerHTML;
}
if (typeof window !== 'undefined') window.__krI18n = { missing, setLang, getLang, normKey, tr: trAlways, atoms };
