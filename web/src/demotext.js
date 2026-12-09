// Тексты обучающих примеров на английском: при английском языке примеры открываются с английскими текстами
// (записка аналитика, источники, названия сегментов, оборудования, садов, имя аналитика). Название компании
// не меняется — оно переводится на экране. Расчёт не зависит от этих текстов.
import { cfg } from './engine.js';
import DEMO_EN from './demo_en.json';

function getPath(o, path) {
  return path.replace(/\[(\d+)\]/g, '.$1').split('.').reduce((a, k) => (a == null ? undefined : a[k]), o);
}
function setPath(o, path, v) {
  const ks = path.replace(/\[(\d+)\]/g, '.$1').split('.');
  let a = o;
  for (let i = 0; i < ks.length - 1; i++) { if (a[ks[i]] == null) return; a = a[ks[i]]; }
  if (a && typeof a === 'object' && ks[ks.length - 1] in a) a[ks[ks.length - 1]] = v;
}
const clone = (o) => JSON.parse(JSON.stringify(o));
export function localizeDemo(inputs, key, lang) {
  const o = clone(inputs);
  if (lang === 'en' && DEMO_EN[key]) for (const [p, v] of Object.entries(DEMO_EN[key])) setPath(o, p, v);
  return o;
}
// пары «русский текст ↔ английский текст» всех примеров
const RU2EN = new Map();
const EN2RU = new Map();
for (const d of cfg.demos) {
  const m = DEMO_EN[d.key]; if (!m) continue;
  for (const [p, v] of Object.entries(m)) {
    const ru = getPath(d.inputs, p);
    if (typeof ru !== 'string' || ru === v) continue;
    if (!RU2EN.has(ru)) RU2EN.set(ru, v);
    if (!EN2RU.has(v)) EN2RU.set(v, ru);
  }
}
// смена языка: тексты примеров, которые аналитик не менял, заменяются на тексты другого языка
export function swapDemoText(form, lang) {
  const map = lang === 'en' ? RU2EN : EN2RU;
  let changed = false;
  const walk = (v) => {
    if (typeof v === 'string') { const t = map.get(v); if (t !== undefined) { changed = true; return t; } return v; }
    if (Array.isArray(v)) return v.map(walk);
    if (v && typeof v === 'object') { const o = {}; for (const [k, x] of Object.entries(v)) o[k] = walk(x); return o; }
    return v;
  };
  const out = {};
  for (const [k, v] of Object.entries(form)) out[k] = k === 'company' || k === 'docs' ? v : walk(v);
  return changed ? out : form;
}
export const demoVariants = () => cfg.demos.flatMap((d) => [d.inputs, localizeDemo(d.inputs, d.key, 'en')]);
