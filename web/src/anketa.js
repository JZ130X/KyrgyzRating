// Загрузка анкеты компании (Excel по шаблону «Анкета компании»): лист «_map» описывает, в какой ячейке какое поле.
// Значения переносятся в поля программы; из таблиц продаж программа сама считает 1.3.А/Б, 1.4.А–Г и сегменты 1.5.
import { xlsxSheets } from './xlsx.js';
import CFG from './config.json';

const FIELDS = Object.fromEntries(CFG.fields.map((f) => [f.key, f]));
const r2 = (x) => Math.round(x * 100) / 100;
const cap = (s) => String(s).charAt(0).toUpperCase() + String(s).slice(1);

function addr(a) {
  const m = /^([A-Z]+)(\d+)$/.exec(String(a || '').trim());
  if (!m) return null;
  let c = 0;
  for (const ch of m[1]) c = c * 26 + (ch.charCodeAt(0) - 64);
  return [parseInt(m[2], 10) - 1, c - 1];
}
const cellOf = (grid, a) => {
  const p = addr(a);
  if (!p || !grid) return null;
  const row = grid[p[0]];
  const v = row ? row[p[1]] : null;
  return v === undefined ? null : v;
};
const blank = (v) => v === null || v === undefined || String(v).trim() === '';

export function parseNumber(v) {
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  if (blank(v)) return null;
  let s = String(v).replace(/[\s  ']/g, '').replace(/%$/, '').replace(/^\((.*)\)$/, '-$1').replace('−', '-');
  if (/^-?\d+,\d+$/.test(s)) s = s.replace(',', '.');
  else s = s.replace(/,/g, '');
  const n = Number(s);
  return Number.isFinite(n) ? n : NaN;
}
function parseBool(v) {
  if (typeof v === 'boolean') return v;
  const s = String(v).trim().toLowerCase();
  if (['да', 'yes', 'true', '1', 'истина', 'ооба'].includes(s)) return true;
  if (['нет', 'no', 'false', '0', 'ложь', 'жок'].includes(s)) return false;
  return undefined;
}
function excelDate(n) {
  const d = new Date(Date.UTC(1899, 11, 30) + Math.round(n) * 86400000);
  const p = (x) => String(x).padStart(2, '0');
  return `${p(d.getUTCDate())}.${p(d.getUTCMonth() + 1)}.${d.getUTCFullYear()}`;
}
function parseDate(v) {
  if (typeof v === 'number') return excelDate(v);
  const s = String(v).trim();
  let m = /^(\d{1,2})[./-](\d{1,2})[./-](\d{4})$/.exec(s);
  if (m) return `${m[1].padStart(2, '0')}.${m[2].padStart(2, '0')}.${m[3]}`;
  m = /^(\d{4})-(\d{2})-(\d{2})/.exec(s);
  if (m) return `${m[3]}.${m[2]}.${m[1]}`;
  return undefined;
}
function matchOption(options, v) {
  const s = String(v).trim().toLowerCase();
  for (const o of options || []) {
    if (o.value === '' || o.value === null) continue;
    if (String(o.label).trim().toLowerCase() === s || String(o.value).toLowerCase() === s) return o.value;
  }
  return undefined;
}
// значение ячейки → значение поля; undefined — не распознано
function convert(kind, v, options) {
  if (blank(v)) return null;
  if (kind === 'num') { const n = parseNumber(v); return Number.isNaN(n) ? undefined : n; }
  if (kind === 'bool') return parseBool(v);
  if (kind === 'select') return matchOption(options, v);
  if (kind === 'date') return parseDate(v);
  return String(v).trim();
}

const formNo = (sheet) => { const m = /^Ф(\d+)/.exec(sheet || ''); return m ? m[1] : '?'; };
const colName = (n) => { let s = ''; n += 1; while (n > 0) { const m = (n - 1) % 26; s = String.fromCharCode(65 + m) + s; n = Math.floor((n - 1) / 26); } return s; };
const SINGLE = 'Анкета';
// Один лист «Анкета»: служебная разметка в скрытой колонке A → строки карты в прежнем виде
let SHEETNAME = SINGLE;
function inlineMap(grid) {
  const out = [];
  const tbl = {};
  grid.forEach((line, i) => {
    const spec = line && line[0];
    if (typeof spec !== 'string' || !/^[mt]=/.test(spec)) return;
    const kv = Object.fromEntries(spec.split('|').map((x) => { const j = x.indexOf('='); return [x.slice(0, j), x.slice(j + 1)]; }));
    const row = i + 1;
    const where = kv.w || ('Шаблон ' + (kv.n || '?') + (kv.r ? ', стр. ' + kv.r : ''));
    if (kv.m !== undefined) {
      for (const it of kv.m.split(',').filter(Boolean)) {
        const [col, key, type] = it.split(':');
        out.push(['f', SHEETNAME, col + row, key, type, kv.s || '', kv.d ? kv.d + row : '', where]);
      }
    } else if (kv.t !== undefined) {
      const id = kv.t + '|' + (kv.d || '');
      if (!tbl[id]) { tbl[id] = { kv, first: row, last: row }; } else tbl[id].last = row;
    }
  });
  for (const { kv, first, last } of Object.values(tbl)) {
    const cols = kv.k.split(',');
    const c0 = kv.c || 'C';
    const ci = c0.charCodeAt(0) - 65;
    out.push(['tbl', SHEETNAME, `${c0}${first}:${colName(ci + cols.length - 1)}${last}`, kv.t, kv.k, kv.s || '', kv.d || '', kv.y, kv.w || ('Шаблон ' + (kv.n || '?'))]);
  }
  return out;
}

export async function readAnketa(buffer) {
  const first = await xlsxSheets(buffer, ['_map', SINGLE, 'Заявка']);
  if (!first[SINGLE] && first['Заявка']) first[SINGLE] = first['Заявка'];
  SHEETNAME = first['Заявка'] ? 'Заявка' : SINGLE;
  if (first['Заявка']) first['Заявка'] = first['Заявка'];
  let map, orgForm = null, single = false;
  if (first._map && first._map.length && first._map[0][0] === 'meta' && first._map[0][3] === 'anketa') {
    map = first._map.slice(1);
    orgForm = first._map[0][5] === 'oao' ? 'oao' : 'osoo';
  } else if (first[SINGLE] && first[SINGLE].length && /^anketa\|/.test(String((first[SINGLE][0] || [])[0] || ''))) {
    map = inlineMap(first[SINGLE]);
    single = true;
  } else {
    throw new Error('Это не анкета компании: в файле нет разметки шаблона. Используйте файл «Шаблоны анкеты компании» из меню «Анкета».');
  }
  const names = [...new Set(map.map((r) => r[1]).filter(Boolean))];
  const sh = single ? first : await xlsxSheets(buffer, names);
  const whereOf = (r) => (single ? r[r[0] === 'tbl' ? 8 : 7] : 'форма ' + formNo(r[1]));
  const values = {};
  const warnings = [];
  const srcDocs = {};      // ключ источника → [тексты документов]
  const srcUsed = {};      // ключ источника → номер формы (есть значения)
  const addDoc = (src, text, form) => {
    if (!src) return;
    for (const s of String(src).split(',').filter(Boolean)) {
      srcUsed[s] = srcUsed[s] || form;
      if (!blank(text)) { srcDocs[s] = srcDocs[s] || []; const t = String(text).trim(); if (!srcDocs[s].includes(t)) srcDocs[s].push(t); }
    }
  };
  const tables = {};
  let nf = 0;
  for (const row of map) {
    const [kind, sheet, cell, key, type, src, docCell] = row.map((x) => (x === undefined ? null : x));
    const grid = sh[sheet];
    if (kind === 'f' || kind === 'y') {
      const raw = cellOf(grid, cell);
      if (blank(raw)) continue;
      const f = FIELDS[key];
      if (!f) continue;
      const v = convert(type || f.type, raw, f.options);
      if (v === undefined) { warnings.push(`${cap(whereOf(row))}, ячейка ${cell} («${f.label}»): значение «${raw}» не распознано — поле пропущено.`); continue; }
      if (v === null) continue;
      values[key] = v; nf++;
      addDoc(src, docCell ? cellOf(grid, docCell) : null, whereOf(row));
    } else if (kind === 'tbl') {
      const [a, b] = String(cell).split(':');
      const pa = addr(a), pb = addr(b);
      const cols = String(row[4] || '').split(',');
      const kinds = String(row[7] || '').split(',');
      const wtab = whereOf(row);
      const rows = [];
      for (let r = pa[0]; r <= pb[0]; r++) {
        const line = (grid && grid[r]) || [];
        const o = {};
        let any = false;
        cols.forEach((k, j) => {
          const raw = line[pa[1] + j];
          if (blank(raw)) return;
          const tc = (CFG.tables[key] && CFG.tables[key].cols.find((c) => c.key === k)) || null;
          let kd = kinds[j] || 'text', opts = tc ? tc.options : null;
          if (!tc && kd === 'select') {
            if (key === 'products' && k === 'group') opts = CFG.tables.seg15.cols.find((c) => c.key === 'group').options;
            else kd = 'text';
          }
          const v = convert(kd, raw, opts);
          if (v === undefined) { warnings.push(`Лист «${sheet}», строка ${r + 1}: значение «${raw}» в графе «${tc ? tc.label : k}» не распознано.`); return; }
          o[k] = v; any = true;
        });
        if (any) rows.push(o);
      }
      tables[key] = { rows, sheet, src, where: wtab, doc: docCell ? cellOf(grid, docCell) : null };
    }
  }
  // ── таблицы программы
  const tabOut = {};
  for (const t of ['loans', 'gardens', 'equip', 'restr']) {
    const T = tables[t];
    if (!T || !T.rows.length) continue;
    const keep = new Set(CFG.tables[t].cols.map((c) => c.key));
    tabOut[t] = T.rows.map((o) => Object.fromEntries(Object.entries(o).filter(([k]) => keep.has(k))));
    addDoc(T.src, T.doc, T.where);
    if (t === 'loans') {
      const fl = T.rows.filter((o) => o.float === true && typeof o.amount === 'number').reduce((s, o) => s + o.amount, 0);
      if (values.float_debt === undefined && T.rows.some((o) => o.float !== undefined)) values.float_debt = fl;
    }
  }
  // ── продажи по покупателям → 1.4.А–Г
  const B = tables.buyers;
  if (B && B.rows.length) {
    const rs = B.rows.filter((o) => typeof o.rev === 'number');
    const total = rs.reduce((s, o) => s + o.rev, 0);
    if (total > 0) {
      const byGrp = {}, byMkt = {}, byCountry = {};
      let exp = 0;
      for (const o of rs) {
        const isExp = String(o.region || '').toLowerCase() === 'экспорт';
        const mkt = isExp ? 'экспорт: ' + (o.country || '?').trim().toLowerCase() : String(o.region || '?');
        byMkt[mkt] = (byMkt[mkt] || 0) + o.rev;
        if (isExp) { exp += o.rev; const c = (o.country || '?').trim().toLowerCase(); byCountry[c] = (byCountry[c] || 0) + o.rev; }
        if (o.pooled === true) continue;
        const g = String(o.grp || o.name || '').trim().toLowerCase() || '?';
        byGrp[g] = (byGrp[g] || 0) + o.rev;
      }
      const top = Object.values(byGrp).sort((a, b) => b - a);
      values.i14A = r2(((top[0] || 0) / total) * 100);
      values.i14B = r2((top.slice(0, 5).reduce((s, x) => s + x, 0) / total) * 100);
      values.i14V = r2((Math.max(...Object.values(byMkt)) / total) * 100);
      values.i14G = r2((exp / total) * 100);
      if (exp > 0) values.i14G_top = r2((Math.max(...Object.values(byCountry)) / exp) * 100);
      if (rs.some((o) => !o.region)) warnings.push(cap(B.where) + ': не у всех строк указано, куда поставлялась продукция, — такие продажи считаются отдельным рынком «?».');
      const rev0 = values.rev_0;
      if (typeof rev0 === 'number' && rev0 > 0 && Math.abs(total - rev0) / rev0 > 0.01) {
        warnings.push(`${cap(B.where)}: сумма продаж по покупателям (${Math.round(total).toLocaleString('ru-RU')}) отличается от выручки последнего года (${Math.round(rev0).toLocaleString('ru-RU')}) больше чем на 1% — доли посчитаны от суммы таблицы.`);
      }
      for (const s of ['s14A', 's14B', 's14V', 's14G']) addDoc(s, B.doc, B.where);
    }
  }
  // ── продажи по продукции → 1.3.А, 1.3.Б, сегменты 1.5
  const P = tables.products;
  if (P && P.rows.length) {
    const rs = P.rows.filter((o) => typeof o.rev === 'number');
    const total = rs.reduce((s, o) => s + o.rev, 0);
    if (total > 0) {
      if (rs.some((o) => o.va !== undefined)) values.i13A = r2((rs.filter((o) => o.va === true).reduce((s, o) => s + o.rev, 0) / total) * 100);
      if (rs.some((o) => o.tm !== undefined)) values.i13B = r2((rs.filter((o) => o.tm === true).reduce((s, o) => s + o.rev, 0) / total) * 100);
      const seg = {};
      for (const o of rs) {
        const g = o.group || 'other';
        if (!o.group) warnings.push(`${cap(P.where)}: у продукции «${o.name || '?'}» не выбрана товарная группа — отнесена к «Прочее».`);
        const k = g === 'other' ? 'other:' + (o.name || '') : g;
        seg[k] = seg[k] || { group: g, names: [], rev: 0, cogs: 0, hasCogs: false };
        seg[k].rev += o.rev;
        if (typeof o.cogs === 'number') { seg[k].cogs += o.cogs; seg[k].hasCogs = true; }
        if (o.name) seg[k].names.push(o.name);
      }
      tabOut.seg15 = Object.values(seg).map((s) => {
        const o = { group: s.group, name: s.names.join(', ').slice(0, 200), rev: s.rev };
        if (s.hasCogs) o.cogs = s.cogs;
        return o;
      });
      const rev0 = values.rev_0;
      if (typeof rev0 === 'number' && rev0 > 0 && Math.abs(total - rev0) / rev0 > 0.01) {
        warnings.push(`${cap(P.where)}: сумма продаж по продукции (${Math.round(total).toLocaleString('ru-RU')}) отличается от выручки последнего года (${Math.round(rev0).toLocaleString('ru-RU')}) больше чем на 1%.`);
      }
      for (const s of ['s13A', 's13B', 's15']) addDoc(s, P.doc, P.where);
    }
  }
  // ── источники: только из графы «Документ»; значение без документа не учитывается в расчёте
  const sources = {};
  const noDoc = [];
  for (const [s, form] of Object.entries(srcUsed)) {
    if (!FIELDS[s]) continue;
    if (srcDocs[s] && srcDocs[s].length) sources[s] = srcDocs[s].join('; ') + ` (анкета компании, ${String(form).replace(/, стр\. \d+$/, '').replace(/^Ш/, 'ш')})`;
    else noDoc.push(s);
  }
  if (noDoc.length) {
    warnings.push(`Без документа в графе «Документ»: ${noDoc.length} ${noDoc.length === 1 ? 'источник' : 'источников'} (${noDoc.slice(0, 8).map((s) => (FIELDS[s].ind || s)).join(', ')}${noDoc.length > 8 ? '…' : ''}). Такие значения загружены, но без источника не учитываются в расчёте: впишите документ в поле «Источник».`);
  }
  if (single && values.org_form) orgForm = values.org_form === 'osoo' ? 'osoo' : 'oao';
  return { orgForm, values, sources, tables: tabOut, warnings, stats: { fields: nf, sources: Object.keys(sources).length, tables: Object.fromEntries(Object.entries(tabOut).map(([k, v]) => [k, v.length])), buyers: B ? B.rows.length : 0, products: P ? P.rows.length : 0 } };
}

// Применение к форме: replace — новая компания (форма очищается, кроме полей агентства), иначе — дополнение
export function applyAnketa(form, an, replace, keepKeys = []) {
  const base = {};
  if (replace) { for (const k of keepKeys) if (form[k] !== undefined) base[k] = form[k]; } else Object.assign(base, form);
  const out = { ...base, ...an.values, ...an.sources, ...an.tables };
  if (an.orgForm) out.org_form = an.orgForm;
  return out;
}

export const TABLE_TITLES = { loans: 'кредиты', gardens: 'кварталы садов', equip: 'оборудование', restr: 'реструктуризации', seg15: 'сегменты 1.5' };
