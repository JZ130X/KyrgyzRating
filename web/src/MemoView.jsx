// Аналитическая записка: аналитик (докладчик) представляет комитету все данные компании.
// Данные подставляются из введённого; текст аналитика пишется прямо в документе. Аналитик не член комитета и не голосует.
import React, { useRef } from 'react';
import { fbase } from './i18n.js';
import { renderToStaticMarkup } from 'react-dom/server';
import { cfg, fieldVisible, fieldLocked, inputContext, parseNum, parseMonths, MONTH_SHORT, rawStr, rawBool } from './engine.js';
import { LOGO_URL, BRAND_RU, BRAND_EN } from './brand.js';
import { Icon, srcText, PdfButton, Menu, MenuItem } from './ui.jsx';
import { num, isN, download } from './format.js';
import { mlnSom, subName } from './labels.js';

const str = (v) => (typeof v === 'string' ? v.trim() : isN(v) ? String(v) : '');
const MONTHS_FULL = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'];

// Разделы записки: текст аналитика + данные из программы (карточки ввода и таблицы)
export const MEMO_SECTIONS = [
  { key: 'business', title: 'Общие сведения о компании', cards: ['profile'], tables: [],
    hint: 'Чем занимается компания, история, место на рынке, собственники и группа, ключевые события последних лет.' },
  { key: 'market', title: 'Рынок, продукция и продажи', cards: ['b1'], tables: ['seg15'],
    hint: 'Рынок и конкуренты, ассортимент, крупнейшие покупатели и рынки сбыта, экспорт, изменения за последние годы.' },
  { key: 'production', title: 'Сырьё, производство и основные средства', cards: ['b2'], tables: ['equip', 'gardens'],
    hint: 'Источники сырья и договоры, мощности и режим работы, состояние оборудования, простои, сертификаты, защита от рисков.' },
  { key: 'finance', title: 'Финансовые показатели', cards: ['fin'], tables: [], years: true,
    hint: 'Динамика выручки, EBITDA и маржи, причины изменений, разовые доходы и расходы, качество отчётности и аудит.' },
  { key: 'debt', title: 'Долг, ликвидность и кредитная история', cards: ['b4', 'b6'], tables: ['loans', 'restr'],
    hint: 'Структура долга, кредиторы, графики погашения, сезонность долга, реструктуризации, платёжная дисциплина.' },
  { key: 'governance', title: 'Собственники, управление, отчётность, ПФПД/ЛПД', cards: ['b5', 'adj'], tables: [],
    hint: 'Финансовая политика, связанные стороны, выплаты владельцам, аудит, результаты проверки по ПФПД/ЛПД и санкциям.' },
  { key: 'forecast', title: 'Прогноз и стресс-сценарии', cards: ['fc'], tables: [],
    hint: 'Бизнес-план, инвестиции, новые кредиты и погашения, на чём основаны допущения, что может пойти не так.' },
];
const EXTRA = [
  { key: 'risks', title: 'Ключевые риски', hint: 'Главные риски компании, по данным, которые представлены выше.' },
  { key: 'questions', title: 'Вопросы и замечания для комитета', hint: 'Что требует обсуждения: спорные данные, допущения, недостающие документы.' },
];

// подписи вариантов без значков (эмодзи подсекторов)
const clean = (t) => String(t).replace(/^[^\p{L}\p{N}«"(]+/u, '').trim();
// значение поля → текст для записки (пустое → null)
function fieldText(f, v, form0 = {}) {
  if (v === null || v === undefined || v === '') return null;
  if (f.type === 'bool') return rawBool(v) ? 'да' : null;
  if (f.type === 'select') { const o = (f.options || []).find((x) => String(x.value) === String(v)); return o && o.value !== '' ? clean(o.label) : null; }
  if (f.type === 'months') { const m = parseMonths(v); return m.length ? m.map((x) => MONTHS_FULL[x - 1]).join(', ') : null; }
  if (f.type === 'num') {
    const n = parseNum(v);
    if (n === null) return null;
    if (f.money || f.unit === 'сом') return mlnSom(n);
    if (/year/.test(f.key) && Number.isInteger(n)) return String(n);
    if (f.units) { const x = f.units.find((y) => y.value === rawStr(form0[f.key + '_u'])) || f.units[0]; return num(n, Number.isInteger(n) ? 0 : 1) + ' ' + x.label.replace(/ \(.*$/, ''); }
    const d = Number.isInteger(n) ? 0 : Math.abs(n) < 10 ? 2 : 1;
    return num(n, d) + (f.unit === '%' ? '%' : f.unit ? ' ' + f.unit : '');
  }
  const s = str(v);
  return s || null;
}

function groupsOf(card, form, ctx, lctx) {
  const out = [];
  for (const f of cfg.fields) {
    if (f.card !== card || f.type === 'source' || f.unit_of) continue;
    if (card === 'fin' && /_[0-4]$/.test(f.key) && cfg.year_rows.some((r) => f.key.startsWith(r.key + '_'))) continue;
    if (!fieldVisible(ctx, f) || fieldLocked(lctx, f)) continue;
    const t = fieldText(f, form[f.key], form);
    if (t === null) continue;
    const g = f.group || '';
    let G = out.find((x) => x.g === g);
    if (!G) { G = { g, rows: [], src: [] }; out.push(G); }
    G.rows.push([f.label, t]);
  }
  // источники групп
  for (const f of cfg.fields) {
    if (f.card !== card || f.type !== 'source') continue;
    const G = out.find((x) => x.g === f.group);
    const t = srcText(form[f.key]);
    if (G && t) G.src.push(t);
  }
  return out;
}

function DataGroups({ cards, form, ctx, lctx }) {
  const gs = cards.flatMap((c) => groupsOf(c, form, ctx, lctx));
  if (!gs.length) return <p className="memo-empty">Данные не введены.</p>;
  return gs.map((G, i) => (
    <div key={i} className={'memo-block' + (G.rows.length + G.src.length > 5 ? ' flow' : '')}>
      {G.g && <h3>{G.g.replace(/^\d\.\d\s*/, '')}</h3>}
      <table className={'tbl memo-kv' + (G.rows.length + G.src.length > 5 ? ' tbl-flow' : '')}><tbody>
        {G.rows.map(([l, v], k) => <tr key={k}><td>{l}</td><td>{v}</td></tr>)}
        {G.src.map((s, k) => <tr key={'s' + k} className="memo-src"><td>Источник</td><td>{s}</td></tr>)}
      </tbody></table>
    </div>
  ));
}

function DataTable({ name, form }) {
  const t = cfg.tables[name];
  const rows = Array.isArray(form[name]) ? form[name].filter((r) => r && typeof r === 'object' && t.cols.some((c) => r[c.key] !== null && r[c.key] !== undefined && r[c.key] !== '' && r[c.key] !== false)) : [];
  if (!t || !rows.length) return null;
  const cell = (c, v) => {
    if (c.type === 'bool') return rawBool(v) ? 'да' : '—';
    if (c.type === 'select') { const o = (c.options || []).find((x) => String(x.value) === String(v)); return o ? clean(o.label) : str(v) || '—'; }
    if (c.type === 'num') { const n = parseNum(v); return n === null ? '—' : c.money ? num(n / 1e6, 1) + ' млн' : num(n, Number.isInteger(n) ? 0 : 1); }
    return str(v) || '—';
  };
  // широкие таблицы (больше 6 колонок) — построчно: «поле — значение», чтобы шрифт оставался 12 и таблица не выходила за поля
  if (t.cols.length > 6) {
    return (
      <div className="memo-block">
        <h3>{t.title}</h3>
        {rows.map((r, i) => (
          <table key={i} className="tbl memo-kv" style={{ marginBottom: 8 }}><tbody>
            <tr><td colSpan={2}><b>Строка {i + 1}</b></td></tr>
            {t.cols.map((c) => <tr key={c.key}><td>{c.label}</td><td>{cell(c, r[c.key])}</td></tr>)}
          </tbody></table>
        ))}
      </div>
    );
  }
  return (
    <div className="memo-block">
      <h3>{t.title}</h3>
      <table className="tbl"><thead><tr><th>№</th>{t.cols.map((c) => <th key={c.key}>{c.label}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i}><td>{i + 1}</td>{t.cols.map((c) => <td key={c.key} className={c.type === 'num' ? 'r nowrap' : ''}>{cell(c, r[c.key])}</td>)}</tr>)}</tbody></table>
    </div>
  );
}

function YearTable({ form }) {
  const ry = Number(form.report_year);
  const rows = cfg.year_rows.filter((r) => [0, 1, 2, 3, 4].some((y) => y < r.years && parseNum(form[r.key + '_' + y]) !== null));
  if (!rows.length) return null;
  const ys = [4, 3, 2, 1, 0];
  const lab = (y) => (Number.isFinite(ry) && ry > 1990 ? String(ry - y) : cfg.year_labels[y]);
  return (
    <div className="memo-block">
      <h3>Показатели по годам, млн сом</h3>
      <table className="tbl"><thead><tr><th>Показатель</th>{ys.map((y) => <th key={y} className="r">{lab(y)}</th>)}</tr></thead>
        <tbody>{rows.map((r) => <tr key={r.key}><td>{r.label}</td>{ys.map((y) => { const v = y < r.years ? parseNum(form[r.key + '_' + y]) : null; return <td key={y} className="r nowrap">{v === null ? '—' : num(v / 1e6, 1)}</td>; })}</tr>)}</tbody></table>
    </div>
  );
}

// Текст аналитика: на экране — поле ввода, при печати и в выгрузке — текст
function Text({ k, memo, onEdit, hint }) {
  const v = typeof memo[k] === 'string' ? memo[k] : '';
  return (
    <>
      {onEdit && <textarea className="inp memo-ta no-print" rows={Math.max(3, v.split('\n').length + 1)} placeholder={'Текст аналитика. ' + hint} value={v} onChange={(e) => onEdit(k, e.target.value)} />}
      <div className={'memo-text' + (onEdit ? ' print-only' : '')}>{v.trim() ? v : <span className="memo-empty">Текст аналитика не заполнен.</span>}</div>
    </>
  );
}

export function MemoDoc({ form, result, onEdit }) {
  const r = result;
  const ctx = inputContext(form);
  const memo = form.memo && typeof form.memo === 'object' ? form.memo : {};
  const comp = str(form.company) || 'Компания без названия';
  const today = new Date();
  const p2 = (n) => String(n).padStart(2, '0');
  const made = `${p2(today.getDate())}.${p2(today.getMonth() + 1)}.${today.getFullYear()}`;
  let n = 0;
  const H = (t) => <h2>{++n}. {t}</h2>;
  return (
    <div className="report doc memo-doc">
      <div className="rep-head">
        <img src={LOGO_URL} alt="" />
        <div><b>{BRAND_EN}</b> · {BRAND_RU}<div className="small muted">Сформирована программой {made}</div></div>
      </div>
      <div className="rep-marking">{cfg.marking}</div>
      <div className="rep-doctype">Аналитическая записка для рейтингового комитета</div>
      <h1>{comp}</h1>
      <table className="rep-meta-t"><tbody>
        {str(form.inn) && <tr><td>ИНН</td><td>{str(form.inn)}</td></tr>}
        <tr><td>Вид деятельности</td><td>{r.main ? (r.is_int ? 'Интегрированный агрохолдинг' : subName(r.main)) : '—'}</td></tr>
        <tr><td>Дата оценки</td><td>{str(form.eval_date) || '—'}</td></tr>
        <tr><td>Последний полный финансовый год</td><td>{str(form.report_year) || '—'}{str(form.bal_date) ? `, дата баланса ${str(form.bal_date)}` : ''}</td></tr>
        <tr><td>Аналитик (докладчик)</td><td>{str(form.analyst) || '—'}</td></tr>
      </tbody></table>
      <div className="memo-role"><b>Роль аналитика.</b> Аналитик готовит записку по введённым им данным и представляет комитету все данные рейтингуемой компании. Аналитик не является членом рейтингового комитета и не имеет права голоса.</div>

      <section className="rep-sec">{H('Резюме и мнение аналитика')}<Text k="summary" memo={memo} onEdit={onEdit} hint="Кто компания, главные цифры, сильные и слабые стороны, ваше мнение о кредитоспособности и о том, что важно для решения." /></section>

      {MEMO_SECTIONS.map((s) => (
        <section key={s.key} className="rep-sec flow">
          {H(s.title)}
          <Text k={s.key} memo={memo} onEdit={onEdit} hint={s.hint} />
          {s.years && <YearTable form={form} />}
          <DataGroups cards={s.cards} form={form} ctx={ctx} lctx={ctx} />
          {s.tables.map((t) => <DataTable key={t} name={t} form={form} />)}
        </section>
      ))}

      {EXTRA.map((s) => <section key={s.key} className="rep-sec">{H(s.title)}<Text k={s.key} memo={memo} onEdit={onEdit} hint={s.hint} /></section>)}

      <div className="memo-sign rep-sec">
        <div>Аналитик (докладчик): {str(form.analyst) || '____________________'}</div>
        <div>Подпись, дата</div>
      </div>
      <div className="rep-foot small muted">Записка подготовлена аналитиком — докладчиком без права голоса. Расчёт программы (скоркард, индикаторы, корректировки, прогноз и стресс-сценарии, полнота источников) — в отчёте для рейтингового комитета; в записке он не повторяется. {cfg.marking}.</div>
    </div>
  );
}

export function memoHtml(form, result, title) {
  const css = Array.from(document.querySelectorAll('style')).map((s) => s.textContent).join('\n');
  const body = renderToStaticMarkup(<MemoDoc form={form} result={result} />);
  return `<!DOCTYPE html><html lang="ru" data-theme="light"><head><meta charset="utf-8"><title>${title}</title><style>${css}</style><style>body{background:#eef2f8;padding:24px}.report{margin:0 auto 24px}@media print{body{padding:0;background:#fff}.report{margin:0}}</style></head><body>${body}</body></html>`;
}

export default function MemoView({ form, set, result }) {
  const ref = useRef(null);
  const memo = form.memo && typeof form.memo === 'object' ? form.memo : {};
  const onEdit = (k, v) => set('memo', { ...memo, [k]: v });
  const name = (str(form.company) || 'company').replace(/[^\wа-яёөүң\-]+/gi, '_');
  const filled = [...['summary'], ...MEMO_SECTIONS.map((s) => s.key), ...EXTRA.map((s) => s.key)].filter((k) => typeof memo[k] === 'string' && memo[k].trim()).length;
  const total = 1 + MEMO_SECTIONS.length + EXTRA.length;
  return (
    <>
      <div className="callout no-print report-help">
        <b>Аналитическая записка готовится аналитиком, который вводил данные.</b> Записка дополняет отчёт для комитета и не повторяет его: в записке — исходные данные компании, как их ввёл аналитик (с источниками), и мнение аналитика; в отчёте — расчёт программы. Данные программа подставляет сама; аналитик пишет пояснения и мнение прямо в документе — в полях под заголовками разделов. Аналитик представляет записку комитету как докладчик: <b>членом комитета не является и права голоса не имеет</b>. Текст сохраняется вместе с оценкой в архиве. Заполнено разделов: {filled} из {total}.
      </div>
      <div className="doc-actions no-print">
        <button className="btn" onClick={() => window.print()} title="Отправить записку на принтер"><Icon name="printer" size={16} />Печать</button>
        <PdfButton id="btn-memo-pdf" target={ref} file={`${fbase('zapiska', 'memo', str(form.company))}.pdf`} label="Скачать записку (PDF)" primary />
        <Menu id="btn-memo-more" label="Другие форматы" icon="download">
          <MenuItem id="btn-memo-html" icon="download" onClick={() => download(`${fbase('zapiska', 'memo', str(form.company))}.html`, memoHtml(form, result, 'Аналитическая записка — ' + (str(form.company) || '')), 'text/html')} hint="открывается в браузере, можно переслать">Записка (HTML)</MenuItem>
        </Menu>
      </div>
      <div ref={ref}><MemoDoc form={form} result={result} onEdit={onEdit} /></div>
    </>
  );
}
