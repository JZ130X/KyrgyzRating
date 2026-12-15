import React, { useContext, useMemo, useRef, useState } from 'react';
import { cfg, fieldVisible, fieldLocked, inputContext, parseNum, gardenPhase, isNum, fmtPct, fmtNum, rawStr, rawBool, MARKET_SRC, loansRate } from './engine.js';
import { Field, Icon, SubIcon, Tag, Toggle, DocsPanel, PeriodContext, PeriodChip, HintBox, LabelText, useHlEmpty, EmptyFieldsBar } from './ui.jsx';
import { periodChecks, downPlanHours, workTime, MONTH_SHORT, pctAutoRaw, pctAutoValue, pctDen } from './engine.js';
import { periodText, groupPeriod } from './period.js';
import { isoRu } from './process.js';
import { num, isN, catTone, ratingTone } from './format.js';
import { SF, IND, FIELDS, subName, fmtVal, mlnSom, indValue, sfValue, indicatorGroups, POINT_LABELS, DEBT_MODE, TAX_SRC, RESTR_TYPE, adjText, blockStats, STATUS_TEXT, ratingMeaning } from './labels.js';
import { BlockBars } from './charts.jsx';
import { SubsectorProfile } from './SubsectorView.jsx';
import { indRanges } from './RulesView.jsx';

const sfOfGroup = (g) => { const m = /^(\d\.\d)/.exec(g || ''); return m ? m[1] : null; };
const groupsOf = (card) => {
  const out = [];
  for (const f of cfg.fields) if (f.card === card && !out.includes(f.group)) out.push(f.group);
  if (card === 'profile' && out.includes('Подсектор') && out.includes('Выручка по видам деятельности')) {
    // доли выручки агрохолдинга — сразу под выбором подсектора
    out.splice(out.indexOf('Выручка по видам деятельности'), 1);
    out.splice(out.indexOf('Подсектор') + 1, 0, 'Выручка по видам деятельности');
  }
  return out;
};
const matches = (f, q) => q && (f.label.toLowerCase().includes(q) || (f.hint || '').toLowerCase().includes(q) || (f.doc || '').toLowerCase().includes(q) || (f.syn || []).some((x) => x.toLowerCase().includes(q)));

// Номера полей в порядке ввода: 1, 2, 3…; подпункты «из них» — 3.1, 3.2.
// Поле «Источник» своего номера не получает: у него номер поля (или полей), к которому нужен документ — «1» или «1–5»
// источник, который относится не ко всем полям над ним
const SRC_COVERS = { s_mkt_rate: ['mkt_rate'] };
export function numberFields(fields, start = 1) {
  const out = {};
  let n = start - 1;
  const kids = {};
  let since = [];
  for (const f of fields) {
    if (f.type === 'source') {
      const cov = SRC_COVERS[f.key] ? since.filter((k) => SRC_COVERS[f.key].includes(k)) : since.slice();
      const tops = cov.filter((k) => !out[k].num.includes('.')).map((k) => Number(out[k].num));
      out[f.key] = { num: tops.length ? (tops.length > 1 ? tops[0] + '–' + tops[tops.length - 1] : String(tops[0])) : '', src: true, covers: cov };
      since = [];
      continue;
    }
    if (f.parent && out[f.parent]) {
      kids[f.parent] = (kids[f.parent] || 0) + 1;
      out[f.key] = { num: out[f.parent].num + '.' + kids[f.parent] };
    } else {
      n += 1;
      out[f.key] = { num: String(n) };
    }
    since.push(f.key);
  }
  return { map: out, next: n + 1 };
}

export // Шкала категорий индикатора для подсказки поля (кроме 2.2.В: её шкала зависит от подсектора)
const scaleOf = (f) => {
  const ind = f.ind && IND[f.ind];
  if (!ind || f.type !== 'num' || ind.code === '2.2.В' || !ind.rules) return null;
  const rs = indRanges(ind);
  const items = cfg.categories.map((c, i) => [c, rs[i]]).filter(([, r]) => r && r !== '—');
  return { title: `Шкала индикатора ${ind.code}${ind.unit ? ', ' + ind.unit : ''}`, items };
};

// ── Автозаполнение: значения, которые программа берёт сама (calc) или предлагает подставить одним нажатием (offer)
// Годовая потребность в ключевом сырье = объём сырья на входе из п. 1.6 (те же единицы)
const NEED_FROM_NAT = { DAI: ['nat_DAI_milk'], FLR: ['nat_FLR'], OIL: ['nat_OIL_seed', 'nat_OIL_oil'], SUG: ['nat_SUG_beet', 'nat_SUG_raw'], CTN: ['nat_CTN'], FRU: ['nat_FRU_fresh'] };
const pn = (v) => parseNum(v);
export function suggestFor(f, form) {
  if (!form) return f;
  if (f.key === 'tax_cfs' || f.key === 'tax_pl') {
    const pbt = pn(form.pbt);
    if (pn(form.tax_cfs) === null && pn(form.tax_pl) === null && pbt !== null) {
      const ex = rawBool(form.tax_exempt);
      const v = ex ? 0 : 0.1 * Math.max(pbt, 0);
      return { ...f, suggest: { calc: true, value: v,
        short: ex ? 'авто: 0 — компания освобождена от налога' : 'авто: 10% × прибыль до налогообложения (п. 4)',
        note: (ex ? 'Компания освобождена от налога на прибыль — программа берёт налог 0.' : 'Оба поля налога пусты — программа сама берёт налог 10% от прибыли до налогообложения (поле 4); при убытке — 0.') + ' Если в отчётности есть сумма налога, введите её: она заменит расчёт.' } };
    }
  }
  if (f.key === 'liabeq_end') {
    const lt = pn(form.liab_total), eq = pn(form.equity_end);
    if (pn(form.liabeq_end) === null && lt !== null && eq !== null) {
      return { ...f, suggest: { value: lt + eq, short: 'можно подставить: обязательства + капитал', note: 'Итого обязательства + собственный капитал. Нажмите, чтобы подставить; лучше сверить с итогом пассива баланса (стр. 599).' } };
    }
  }
  if (f.key === 'm12_share' && pn(form.m12_share) === null) {
    const ur = pctAutoRaw(form);
    const cv = pn(ur.m12_cvol), mv = pn(ur.m12_mvol);
    if (cv !== null && mv !== null && mv > 0) {
      const v = (cv / mv) * 100;
      return { ...f, suggest: { calc: true, value: v, short: 'авто: объём компании / объём рынка × 100',
        note: 'Готовой доли нет — программа считает её сама: объём продаж компании в сегменте / объём рынка Кыргызстана × 100. Если источник даёт готовую долю, введите её: она заменит расчёт.' } };
    }
  }
  if (f.pct && pn(form[f.key]) === null) {
    const v = pctAutoRaw(form)[f.key];
    if (isNum(v)) return { ...f, suggest: { calc: true, value: Math.round(v * 100) / 100, short: 'авто: из суммы', note: 'Процент посчитан из суммы, введённой под полем: ' + (/^[A-ZА-ЯЁ]{2}/.test(f.pct.label) ? f.pct.label : f.pct.label.toLowerCase()) + ' / ' + f.pct.den_text + '. Введённый вручную процент заменит расчёт.' } };
  }
  if (f.key === 'i23_plan' && pn(form.i23_plan) === null) {
    const [v, auto] = downPlanHours(form);
    if (auto) {
      const byStop = pn(form.i23_stop) !== null;
      return { ...f, suggest: { calc: true, value: v, short: byStop ? 'авто: 8 760 ч − плановые остановки' : 'авто: по режиму работы',
        note: byStop ? 'Плановые рабочие часы не введены — программа считает их сама: 8 760 ч в году минус плановые остановки. Аварийные простои делятся на эти часы. Если есть свой расчёт по графику, введите его: он заменит расчёт.'
          : 'Посчитано по режиму работы: рабочие дни по календарю × смены × часы в смене, минус ремонты, дополнительные нерабочие дни и переналадки. Введённое вручную значение заменит расчёт.' } };
    }
  }
  if (f.key === 'i23_stop' && pn(form.i23_stop) === null && pn(form.i23_plan) === null) {
    const wt = workTime(form);
    if (wt && isNum(wt.stop)) {
      return { ...f, suggest: { calc: true, value: wt.stop, short: 'авто: по режиму работы',
        note: 'Все часы периода (' + fmtNum(wt.cal_days * 24, 0) + ' ч) минус плановые рабочие часы по режиму работы: выходные, праздники, нерабочие смены, сезонная остановка, ремонты, переналадки.' } };
    }
  }
  if ((f.key === 'w23_shifts' || f.key === 'w23_hours') && pn(form[f.key]) === null && ['d5', 'd6', 'd7', 'custom'].includes(rawStr(form.w23_sched))) {
    const v = f.key === 'w23_shifts' ? 1 : 8;
    return { ...f, suggest: { calc: true, value: v, short: 'авто: ' + v, note: f.key === 'w23_shifts' ? 'Не заполнено — программа берёт одну смену.' : 'Не заполнено — программа берёт смену 8 часов.' } };
  }
  const m = /^r21_need_([A-Z]{3})$/.exec(f.key);
  if (m && NEED_FROM_NAT[m[1]] && pn(form[f.key]) === null) {
    const ks = NEED_FROM_NAT[m[1]].filter((k) => pn(form[k]) !== null);
    if (ks.length) {
      // покупное масло и сахар-сырец пересчитываются в эквивалент сырья, как в 1.6: масло × 2,5; сахар-сырец × 8
      const K = { nat_OIL_oil: 2.5, nat_SUG_raw: 8 };
      const v = ks.reduce((a, k) => a + pn(form[k]) * (K[k] || 1), 0);
      const u = (FIELDS[ks[0]] || {}).unit || '';
      return { ...f, suggest: { value: v, short: `можно подставить из п. 1.6: ${fmtNum(v, 0)} ${u}`, note: `Сырьё на входе за 12 месяцев из подфактора 1.6 (${u}). Нажмите, чтобы подставить; собственное сырьё и закупки по договорам вводите в тех же единицах.` } };
    }
  }
  return f;
}
// Форма собственности по началу наименования
export function guessOrgForm(name) {
  const t = String(name || '').trim().replace(/^[«"']+/, '').toUpperCase();
  if (/^(ОСОО|ООО|ОСОО\b)/.test(t) || t.startsWith('ОБЩЕСТВО С ОГРАНИЧЕННОЙ')) return 'osoo';
  if (/^(ОАО|ЗАО|АО|ПАО)(\s|«|"|$)/.test(t) || t.startsWith('АКЦИОНЕРНОЕ ОБЩЕСТВО') || t.startsWith('ОТКРЫТОЕ АКЦИОНЕРНОЕ')) return 'oao';
  return null;
}

// Раскладка полей:
// · поле (с подпунктами «из них») и его «Источник» — одна строка: значения слева, источник справа;
// · поля без своего источника — ряды на всю ширину блока (ячейки растягиваются, пустот справа нет);
// · переключатели «да/нет» — список; общий источник к нескольким пунктам — строка на всю ширину.
export function FieldList({ fields, form, set, search, wide, start = 1 }) {
  // поля сумм («или суммой») показываются под своим процентом, отдельной строкой не выводятся
  fields = fields.filter((f) => !f.amt_of && !f.unit_of);
  // поля, которые не нужны для расчёта при выбранном подсекторе, блокируются (need)
  const lctx = useMemo(() => (fields.some((f) => f.need && f.need.length) ? inputContext(form) : null), [fields, form]);
  fields = fields.map((f) => suggestFor(f, form));
  const { map } = numberFields(fields, start);
  const keys = new Set(fields.map((x) => x.key));
  const byKey = Object.fromEntries(fields.map((f) => [f.key, f]));
  function render(f, extraCls = '') {
    const m = map[f.key] || {};
    const lk = lctx ? fieldLocked(lctx, f) : null;
    const onCh = f.pct ? (v) => { set(f.key, v); if (!isBlank(v) && FIELD_BY_KEY[f.pct.num] && FIELD_BY_KEY[f.pct.num].amt_of && !isBlank(form[f.pct.num])) set(f.pct.num, null); } : (v) => set(f.key, v);
    return <Field key={f.key} def={f} value={form[f.key]} onChange={onCh} highlight={matches(f, search)} num={m.num} scale={scaleOf(f)} locked={lk}
      unitSel={f.units ? { value: form[f.key + '_u'], options: f.units, onChange: (v) => set(f.key + '_u', v || null) } : undefined}
      below={f.pct && !lk ? <PctAmount f={f} form={form} set={set} /> : f.units ? <UnitConv f={f} form={form} /> : undefined}
      className={[f.type === 'source' ? 'src-field' : '', f.role ? 'role-' + f.role : '', f.type === 'bool' && f.parent ? 'bool-solo' : '', extraCls].join(' ').trim()} />;
  }
  const isListBool = (f) => f.type === 'bool' && !(f.parent && keys.has(f.parent));
  const out = [];
  let flow = [], bools = [];
  // число колонок ряда подбирается так, чтобы ряды были ровными (5 полей → 3 + 2, 7 → 4 + 3), последний ряд растягивается
  const colsFor = (n) => (n <= 4 ? n : [4, 3].reduce((b, c) => ((n % c || c) > (n % b || b) ? c : b), 4));
  const flushFlow = () => {
    if (flow.length) {
      const n = flow.filter((f) => f.type !== 'bool' || f.parent).length || 1;
      out.push(<div key={'w_' + flow[0].key} className="fflow" style={{ '--cols': colsFor(n) }}>{flow.map((f) => render(f))}</div>);
      flow = [];
    }
  };
  const flushBools = () => { if (bools.length) { out.push(<div key={'b_' + bools[0].key} className="bool-list">{bools.map((f) => render(f))}</div>); bools = []; } };
  let sub = '';
  for (let i = 0; i < fields.length; i++) {
    const f = fields[i];
    if (f.sub && f.sub !== sub) { flushFlow(); flushBools(); sub = f.sub; out.push(<div key={'s_' + f.key} className="fsub">{f.sub}</div>); }
    if (f.type === 'source') {
      // источник к одному полю (вместе с его подпунктами) — в одну строку с этим полем
      const cov = (map[f.key].covers || []).map((k) => byKey[k]);
      const tops = cov.filter((x) => !(x.parent && keys.has(x.parent)));
      const inFlow = cov.length > 0 && cov.length <= 3 && tops.length >= 1 && cov.every((x) => flow.includes(x)) && cov.every((x) => x.type !== 'bool' || (x.parent && keys.has(x.parent)));
      if (inFlow) {
        flow = flow.filter((x) => !cov.includes(x));
        flushFlow();
        out.push(
          <div key={'p_' + f.key} className={'fpair n' + cov.length}>
            {cov.map((x) => render(x))}
            {render(f)}
          </div>,
        );
      } else {
        flushFlow(); flushBools();
        out.push(<div key={'r_' + f.key} className="fsrc-row">{render(f)}</div>);
      }
      continue;
    }
    if (f.type === 'months') { flushFlow(); flushBools(); out.push(<div key={'m_' + f.key} className="fsrc-row">{render(f)}</div>); continue; }
    if (isListBool(f)) { flushFlow(); bools.push(f); continue; }
    flushBools();
    flow.push(f);
  }
  flushFlow(); flushBools();
  return <div className={'flist' + (wide ? ' wide' : '')}>{out}</div>;
}

const FIELD_BY_KEY = Object.fromEntries(cfg.fields.map((x) => [x.key, x]));
const isBlank = (v) => v === null || v === undefined || (typeof v === 'string' && v.trim() === '');
// Пересчёт объёма в единицу шкалы (если выбрана другая единица); строка есть всегда — поля не сдвигаются
const RU_MONTHS = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'];
function nbLastMonth(nb) {
  const ks = Object.keys((nb && nb.new && nb.new.months) || {}).filter((k) => /^\d{4}-\d{2}$/.test(k)).sort();
  if (!ks.length) return '';
  const k = ks[ks.length - 1];
  return RU_MONTHS[Number(k.slice(5, 7)) - 1] + ' ' + k.slice(0, 4);
}

function UnitConv({ f, form }) {
  const u = rawStr(form[f.key + '_u']);
  const x = (f.units || []).find((y) => y.value === u);
  const v = pn(form[f.key]);
  const base = f.units[0];
  const txt = x && x.f !== 1 && v !== null ? `= ${fmtNum(v * x.f, v * x.f < 10 ? 3 : 1)} ${base.label} в шкале${x.note ? ' (' + x.note + ')' : ''}` : '';
  return <div className="u-conv" title={txt}>{txt || '\u00a0'}</div>;
}

// «или суммой»: под процентом — поле суммы (и год, если нужен); программа сама переводит сумму в процент
function PctAmount({ f, form, set }) {
  const sp = f.pct;
  const ad = FIELD_BY_KEY[sp.num];
  if (!ad) return null;
  const sd = sp.sel ? FIELD_BY_KEY[sp.sel] : null;
  const amt = pn(form[sp.num]);
  const raw = pctAutoRaw(form);
  const den = pctDen(raw, sp.den);
  const manual = pn(form[f.key]) !== null;
  const v = amt !== null ? pctAutoValue(raw, f) : null;
  const denTxt = den === null ? '' : sp.unit === 'сом' ? mlnSom(den) : fmtNum(den, Number.isInteger(den) ? 0 : 1) + (sp.unit && sp.unit !== 'сом' ? ' ' + sp.unit : '');
  const onAmt = (val) => { set(sp.num, val); if (!isBlank(val) && ad.amt_of && pn(form[f.key]) !== null) set(f.key, null); };
  const res = amt === null ? <span className="muted">процент посчитается сам</span>
    : manual ? <span className="muted">процент введён вручную — сумма не используется</span>
    : v === null ? <span className="warn-t">нет базы: {sp.den_text}</span>
    : <>= <b>{fmtNum(v, 1)}%</b> от {sp.den_text}</>;
  const tip = sp.label + (sp.unit ? ', ' + sp.unit : '') + '. Процент = сумма / ' + sp.den_text + (denTxt ? ' (' + denTxt + ')' : '') + '.';
  return (
    <div className="pct-amt" title={tip}>
      <div className="pct-amt-h">↳ или суммой: <span>{/^[A-ZА-ЯЁ]{2}/.test(sp.label) ? sp.label : sp.label.charAt(0).toLowerCase() + sp.label.slice(1)}</span></div>
      <div className="pct-amt-row">
        <div className="pct-amt-in"><Field def={{ ...ad, label: sp.label, hint: '', imp: '' }} value={form[sp.num]} onChange={onAmt} bare
          unitSel={ad.units ? { value: form[sp.num + '_u'], options: ad.units, onChange: (x) => set(sp.num + '_u', x || null) } : undefined} /></div>
        {sd && <div className="pct-amt-in sel"><Field def={{ ...sd, hint: '', imp: '' }} value={form[sp.sel]} onChange={(x) => set(sp.sel, x)} bare /></div>}
      </div>
      <div className="pct-amt-r">{res}</div>
    </div>
  );
}

// Итог калькулятора режима работы (2.3.Г)
function WorkTimeSummary({ form }) {
  const wt = workTime(form);
  if (!wt) return <div className="wt-sum muted">Выберите рабочую неделю — расчёт появится здесь.</div>;
  if (wt.plan === null || wt.plan === undefined) return <div className="wt-sum"><span className="warn-t">{wt.note}</span></div>;
  const ru = (iso) => iso ? `${iso.slice(8, 10)}.${iso.slice(5, 7)}.${iso.slice(0, 4)}` : '';
  const ppr = pn(form.w23_ppr) || 0, ext = pn(form.w23_extra) || 0;
  const manual = pn(form.i23_plan) !== null ? 'плановые рабочие часы введены вручную' : pn(form.i23_stop) !== null ? 'плановые остановки введены вручную' : null;
  return (
    <div className="wt-sum" id="wt-sum">
      {wt.from && <div>Период: {ru(wt.from)}–{ru(wt.to)} ({wt.cal_days} дн.).</div>}
      {wt.sched === 'custom'
        ? <div>Рабочих дней по своему графику: <b>{fmtNum(wt.days_cal, 0)}</b>.</div>
        : <div>Рабочих дней по календарю: <b>{fmtNum(wt.days_cal, 0)}</b>{wt.holidays ? <> (без {wt.holidays} праздничных)</> : null}{wt.season.length ? <>; сезонная остановка: {wt.season.map((m) => MONTH_SHORT[m - 1]).join(', ')} ({wt.season_days} дн.)</> : null}.</div>}
      {(ppr > 0 || ext > 0) && <div>Минус остановка на плановый ремонт и техобслуживание {fmtNum(ppr, 0)} дн. и дополнительные нерабочие дни {fmtNum(ext, 0)} → <b>{fmtNum(wt.days, 0)}</b> дн.</div>}
      <div>{fmtNum(wt.days, 0)} дн. × {fmtNum(wt.hpd, 1)} ч в сутки{wt.chg_hours > 0 ? <> − переналадки {fmtNum(wt.chg_hours, 0)} ч</> : null} = плановые рабочие часы <b>{fmtNum(wt.plan, 0)} ч</b>; плановые остановки <b>{fmtNum(wt.stop, 0)} ч</b>.</div>
      {wt.over24 && <div className="warn-t">Смены × часы больше 24 — взято 24 часа в сутки.</div>}
      {wt.note && <div className="warn-t">{wt.note}</div>}
      {manual && <div className="muted">Расчёт не используется: {manual} (введённое вручную важнее расчёта).</div>}
    </div>
  );
}

export function IndicatorTable({ inds, compact }) {
  return (
    <div className="tbl-wrap">
      <table className="tbl ind-tbl">
        <thead><tr><th>Индикатор</th><th className="r">Вес</th><th className="r">Значение</th><th>Категория</th><th className="r">Балл</th>{!compact && <th>Примечание</th>}</tr></thead>
        <tbody>
          {inds.map((i) => (
            <tr key={i.code} className={i.na ? 'muted' : ''}>
              <td><span className="mono small">{i.code}</span> {i.name}</td>
              <td className="r">{i.w}%</td>
              <td className="r nowrap">{indValue(i)}</td>
              <td>{i.na ? '—' : i.missing ? <span className="tag t-none">нет данных</span> : <Tag cat={i.cat} />}</td>
              <td className="r">{i.na ? '—' : num(i.score, 0)}</td>
              {!compact && <td className="small">{i.note || (i.na ? '' : !i.src && !i.missing ? '' : i.missing && !i.src ? 'нет источника' : i.missing ? 'нет значения' : '')}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function CapList({ caps }) {
  const act = (caps || []).filter((c) => !c.inactive);
  if (!act.length) return null;
  return (
    <div className="caplist">
      {act.map((c, i) => <div key={i} className="capnote"><Icon name="warn" size={14} /> {c.text}</div>)}
    </div>
  );
}

// Название подфактора: при наведении — формула расчёта и коротко, что он показывает
export function SfTitle({ d }) {
  const [hover, setHover] = useState(false);
  return (
    <span className="sf-name" onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)} tabIndex={0} onFocus={() => setHover(true)} onBlur={() => setHover(false)}>
      <b>{d.name}</b>{d.formula && <span className="fx-mark" aria-hidden="true">ƒ</span>}
      {hover && d.formula && (
        <span className="sf-pop" role="tooltip">
          <span className="sf-pop-t">{d.code} {d.name}</span>
          <span className="sf-pop-f"><em>Формула</em>{d.formula}</span>
          <span className="sf-pop-a">{d.about}</span>
        </span>
      )}
    </span>
  );
}

function SfBox({ code, result, children, extra, tools }) {
  const s = result.sf[code];
  const d = SF[code];
  const isMetric = d.type === 'metric';
  return (
    <section className="sfbox" id={'sf-' + code}>
      <div className="sfbox-h">
        <span className="sf-code">{code}</span>
        <div className="sf-title"><SfTitle d={d} /><span className="muted small"> · вес {num(s.weight, 0)}% · {d.type === 'quant' ? 'количественный' : d.type === 'decision' ? 'таблица решений' : 'метрический'}</span></div>
        <div className="sf-score">
          {s.all_default && <span className="tag t-none" title="Нет данных — балл по умолчанию">нет данных</span>}
          <span className={'score-pill t-' + catTone(s.cat_score)}>{num(s.score, 2)} · {s.cat_score}</span>
        </div>
      </div>
      {tools && <div className="sfbox-tools">{tools}</div>}
      <div className="sfbox-b">
        {children}
        {extra}
        {isMetric && indicatorGroups(s).map(([lbl, inds], k) => (
          <div key={k} className="ind-group">{lbl && <div className="group-t">{lbl}</div>}<IndicatorTable inds={inds} /></div>
        ))}
        <CapList caps={s.caps} />
      </div>
    </section>
  );
}

// ── Таблица «по годам»
function YearTable({ form, set, ctx, result }) {
  const ry = parseNum(form.report_year);
  const of = rawStr(form.org_form);
  const rows = cfg.year_rows.filter((r) => !r.when || r.when.every((t) => (t === 'garden' ? ctx.garden : true)))
    .map((r) => (of && r['label_' + of] ? { ...r, label: r['label_' + of] } : r));
  const colLabel = (y) => {
    const base = isN(ry) ? String(ry - y) : cfg.year_labels[y];
    if (y === 0 && ctx.fy_type === 'interim') return base + ' (промежут.)';
    if (y === 0 && ctx.fy_type === 'ltm') return 'LTM';
    return base;
  };
  const series = result.series || [];
  return (
    <div className="tbl-wrap yt-wrap">
      <table className="tbl yt">
        <thead>
          <tr><th>Показатель, сом</th>{[0, 1, 2, 3, 4].map((y) => <th key={y} className="r">{colLabel(y)}<div className="small muted">{cfg.year_labels[y]}</div></th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.key}>
              <RowLabel r={r} n={rows.indexOf(r) + 1} locked={fieldLocked(ctx, FIELDS[r.key + '_0'])} />
              {[0, 1, 2, 3, 4].map((y) => (
                <td key={y}>{y < r.years ? <Field bare def={FIELDS[r.key + '_' + y]} value={form[r.key + '_' + y]} onChange={(v) => set(r.key + '_' + y, v)} noUnit placeholder="" locked={fieldLocked(ctx, FIELDS[r.key + '_' + y])} /> : <span className="muted small">—</span>}</td>
              ))}
            </tr>
          ))}
          <tr className="calc">
            <td><b>EBITDA</b><div className="small muted">операционная прибыль + амортизация − переоценка − разовые доходы{ctx.garden ? ' + затраты на молодые сады' : ''}</div></td>
            {[0, 1, 2, 3, 4].map((y) => { const s = series.find((x) => x.year === y); return <td key={y} className="r mono">{s ? num(s.ebitda / 1e6, 1) + ' млн' : '—'}</td>; })}
          </tr>
          <tr className="calc">
            <td><b>Маржа EBITDA</b><div className="small muted">для 3.1 и 3.2: годы подряд от последнего</div></td>
            {[0, 1, 2, 3, 4].map((y) => { const s = series.find((x) => x.year === y); return <td key={y} className="r mono">{s ? num(s.margin, 1) + '%' : '—'}</td>; })}
          </tr>
        </tbody>
      </table>
      {ctx.annualized && <div className="small muted" style={{ marginTop: 6 }}>Суммы последнего периода умножаются на {num(ctx.ann, 2)} (пересчёт промежуточной отчётности в годовую). Вводите фактические суммы за период.</div>}
    </div>
  );
}

function RowLabel({ r, n, locked }) {
  const [hover, setHover] = useState(false);
  return (
    <td className={'yt-lbl' + (locked ? ' is-locked' : '')} onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}>
      <div className="field"><span className="lbl"><LabelText def={r} num={String(n)} /></span>{locked && <div className="lock-note"><Icon name="lock" size={12} />не нужно для подсектора</div>}{hover && <HintBox def={locked ? { ...r, hint: '🔒 ' + locked + (r.hint ? ' ' + r.hint : '') } : r} />}</div>
    </td>
  );
}

// ── Доли выручки по видам деятельности
function Shares({ form, set, ctx, search }) {
  const raw = pctAutoRaw(form);
  const tot = cfg.segment_subs.reduce((a, c) => a + (parseNum(raw['sh_' + c]) || 0), 0);
  // ввод суммами (сом): доли считаются от суммы выручки по видам деятельности
  const [byAmt, setByAmt] = useState(() => cfg.segment_subs.some((c) => parseNum(form['sh_' + c + '_amt']) !== null));
  const amtDef = (c) => FIELDS['sh_' + c + '_amt'];
  return (
    <div>
      <div className="seg-mode" role="group" aria-label="Как вводить доли">
        <button type="button" className={'btn sm' + (!byAmt ? ' primary' : '')} onClick={() => setByAmt(false)}>Доли, %</button>
        <button type="button" id="btn-shares-amt" className={'btn sm' + (byAmt ? ' primary' : '')} onClick={() => setByAmt(true)}>Суммами, сом</button>
        <span className="small muted">{byAmt ? 'Введите выручку каждого вида деятельности — программа сама посчитает доли от их суммы.' : 'Можно ввести и суммами выручки — доли посчитаются сами.'}</span>
      </div>
      <div className="shares">
        {cfg.segment_subs.map((c) => (
          <div key={c} className={'share-cell' + (ctx.segs.includes(c) ? ' on' : '')}>
            <span className="share-ic"><SubIcon code={c} size={18} tile={false} /></span>
            <span className="share-name">{cfg.subsectors[c].name}</span>
            {byAmt && amtDef(c) ? (
              <div className="share-amt">
                <Field bare def={{ ...amtDef(c), hint: '' }} value={form['sh_' + c + '_amt']} placeholder="0"
                  onChange={(v) => { set('sh_' + c + '_amt', v); if (!isBlank(v) && pn(form['sh_' + c]) !== null) set('sh_' + c, null); }} />
                <span className="small muted">{pn(form['sh_' + c]) !== null ? `${fmtNum(pn(form['sh_' + c]), 1)}% (вручную)` : isNum(raw['sh_' + c]) ? `= ${fmtNum(raw['sh_' + c], 1)}%` : ''}</span>
              </div>
            ) : (
              <Field bare def={FIELDS['sh_' + c]} value={form['sh_' + c]} placeholder={isNum(raw['sh_' + c]) && pn(form['sh_' + c]) === null ? fmtNum(raw['sh_' + c], 1) : '0'}
                onChange={(v) => { set('sh_' + c, v); if (!isBlank(v) && pn(form['sh_' + c + '_amt']) !== null) set('sh_' + c + '_amt', null); }} highlight={matches(FIELDS['sh_' + c], search)} />
            )}
          </div>
        ))}
      </div>
      <div className={'callout ' + (ctx.main ? '' : 'warn')} style={{ marginTop: 10 }}>
        {ctx.sub_selected === 'INT' ? (
          ctx.main ? <>Сумма долей: <b>{num(tot, 1)}%</b>. Подсекторные шкалы применяются к сегментам от 10% выручки: {ctx.segs.map((c) => `${cfg.subsectors[c].name} (${num(ctx.shares[c], 1)}%)`).join(', ')}. Группа маржи — смешанная по долям групп{ctx.seasonal ? '; действует правило сезонного долга' : ''}.</>
            : <>Укажите доли выручки по видам деятельности (без продаж внутри группы): по ним выделяются сегменты агрохолдинга и смешиваются шкалы.</>
        ) : ctx.main ? <>Подсектор не выбран. По долям выручки (правило А.2) компания относится к подсектору <b>{ctx.main === 'INT' ? 'Интегрированный агрохолдинг' : cfg.subsectors[ctx.main].name}</b>. Выберите подсектор в поле выше.</>
          : null}
      </div>
    </div>
  );
}

// ── Подсектор: выбор и что подобрано автоматически
function SubsectorGroup({ form, set, ctx, settings, search }) {
  const f = FIELDS.subsector;
  return (
    <div>
      <div className="fgrid"><Field def={f} value={form.subsector} onChange={(v) => set('subsector', v)} highlight={matches(f, search)} className="sub-select" /></div>
      {ctx.sub_selected ? <SubsectorProfile code={ctx.sub_selected} settings={settings} ctx={ctx} />
        : <div className="callout warn" style={{ marginTop: 10 }}>Выберите подсектор — от него программа сама подберёт веса и пороги из «Настроек», шкалы натурального объёма, маржи и сезонности, перечень продукции с добавленной стоимостью, ключевое сырьё, правило сезонного долга и параметры стресс-сценария.</div>}
    </div>
  );
}

// ── Таблица со строками
function TableEditor({ name, form, set, ctx, rowExtra }) {
  const t = cfg.tables[name];
  const stored = Array.isArray(form[name]) ? form[name] : [];
  // таблица с минимальным числом строк (кредиты): пустая строка показывается сразу, запись появляется при вводе
  const minRows = t.min_rows || 0;
  const rows = stored.length >= minRows ? stored : [...stored, ...Array.from({ length: minRows - stored.length }, () => ({}))];
  const upd = (i, k, v) => { const next = rows.map((r, j) => (j === i ? { ...r, [k]: v } : r)); set(name, next); };
  const add = () => set(name, [...rows, {}]);
  const del = (i) => set(name, rows.filter((_, j) => j !== i));
  const canDel = rows.length > minRows;
  return (
    <div className="tedit">
      <div className="small muted" style={{ marginBottom: 6 }}>{t.hint}</div>
      <div className="tbl-wrap">
        <table className="tbl te">
          <thead><tr><th>№</th>{t.cols.map((c) => <th key={c.key} className={c.type === 'bool' ? 'c' : ''}>{c.label}{c.imp && <span className="imp-mark" title={'Важно для итога: ' + c.imp}>!</span>}</th>)}{rowExtra && <th>Расчёт программы</th>}<th /></tr></thead>
          <tbody>
            {rows.length === 0 && <tr><td colSpan={t.cols.length + 3} className="muted small">Строк нет — нажмите «Добавить строку».</td></tr>}
            {rows.map((r, i) => (
              <tr key={i}>
                <td className="muted">{i + 1}</td>
                {t.cols.map((c) => (
                  <td key={c.key} className={c.type === 'bool' ? 'c' : ''}>
                    {c.type === 'bool'
                      ? <input type="checkbox" checked={!!r[c.key]} onChange={(e) => upd(i, c.key, e.target.checked)} aria-label={c.label} />
                      : <Field bare def={{ key: `${name}_${i}_${c.key}`, label: c.label, type: c.type === 'num' ? 'num' : c.type === 'date' ? 'date' : c.type, options: c.options, money: c.money }}
                        value={r[c.key]} onChange={(v) => upd(i, c.key, v)} noUnit placeholder={c.type === 'num' ? '' : undefined} inputId={`t_${name}_${i}_${c.key}`} />}
                  </td>
                ))}
                {rowExtra && <td className="small">{rowExtra(r, i)}</td>}
                <td>{canDel ? <button className="icon-btn" title="Удалить строку" onClick={() => del(i)}><Icon name="trash" size={15} /></button> : null}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <button className="btn sm" id={'add-' + name} onClick={add} style={{ marginTop: 6 }} title={t.add_label || 'Добавить строку'}><Icon name="plus" size={14} />{t.add_label || 'Добавить строку'}</button>
    </div>
  );
}

const gardenExtra = (ctx) => (r) => {
  const y = parseNum(r.year);
  if (!r.kind || !isN(y) || ctx.harvest_year === null) return '—';
  const age = ctx.harvest_year - Math.trunc(y);
  const [ph, k] = gardenPhase(r.kind, age);
  const name = cfg.garden_phases.find((p) => p.key === ph).name;
  return `${age} лет · ${name.toLowerCase()} · коэфф. ${num(k, 2)}`;
};
const equipExtra = (form) => {
  const rows = (Array.isArray(form.equip) ? form.equip : []).map((r, i) => ({ i, cost: parseNum(r.cost), year: parseNum(r.year) })).filter((r) => isN(r.cost) && r.cost > 0 && isN(r.year));
  rows.sort((a, b) => b.cost - a.cost);
  const tot = rows.reduce((a, r) => a + r.cost, 0);
  const chosen = new Set();
  let acc = 0;
  for (const r of rows) { if (acc >= 0.8 * tot) break; chosen.add(r.i); acc += r.cost; }
  return (r, i) => (chosen.has(i) ? 'основное (входит в 80% стоимости)' : '—');
};

// ── Карточки блоков
function Block1({ form, set, setMany, result, ctx, search }) {
  const vis = (f) => fieldVisible(ctx, f);
  const fieldsOf = (code) => cfg.fields.filter((f) => f.card === 'b1' && sfOfGroup(f.group) === code && vis(f));
  const s16 = result.sf['1.6'];
  return (
    <>
      <SfBox code="1.1" result={result} extra={<div className="calcline">Выручка последнего года из раздела «Финансовая отчётность»: <b>{isN(result.sf['1.1'].value) ? num(result.sf['1.1'].value, 0) + ' млн сом' : 'не введена'}</b>. Балл — линейная интерполяция между границами шкалы (вкладка «Шкалы и правила»).</div>} />
      {['1.2', '1.3', '1.4'].map((c) => (
        <SfBox key={c} code={c} result={result}>
          <FieldList fields={fieldsOf(c)} form={form} set={set} search={search} />
          {c === '1.2' && result.sf['1.2'].note && <div className="capnote"><Icon name="warn" size={14} /> {result.sf['1.2'].note}</div>}
        </SfBox>
      ))}
      <SfBox code="1.5" result={result}>
        <TableEditor name="seg15" form={form} set={set} ctx={ctx} />
        <FieldList fields={fieldsOf('1.5')} form={form} set={set} search={search} />
        {(result.sf['1.5'].segments || []).length > 0 && (
          <div className="calcline">После объединения по сырью: {result.sf['1.5'].segments.map((s, i) => <span key={i} className={'chip ' + (s.key_seg ? 'green' : '')}>{s.labels.join(' + ')} — {num(s.share, 1)}% выручки, валовая прибыль {mlnSom(s.gp)}{s.key_seg ? ' · ключевой' : ''}</span>)}
            <div className="small muted">Лет с отрицательной EBITDA из последних 3: {result.sf['1.5'].neg_years}.</div></div>
        )}
      </SfBox>
      <SfBox code="1.6" result={result} extra={
        <div className="calcline">{(s16.parts || [s16]).map((p, i) => (
          <div key={i}>{cfg.subsectors[p.sub || ctx.main] ? cfg.subsectors[p.sub || ctx.main].nat.label : 'Натуральный объём'}: <b>{isN(p.value) ? fmtVal(p.value, p.unit, 1) : 'нет данных'}</b> → балл {num(p.score, 2)}{s16.parts ? ` · вес сегмента ${num(p.w * 100, 0)}%` : ''}</div>
        ))}</div>}>
        <FieldList fields={fieldsOf('1.6')} form={form} set={set} search={search} />
        {ctx.garden && <div className="small muted">Сады добавляются из таблицы кварталов (блок 2): в полном плодоношении интенсивные × 5, прочие × 2, в других фазах × 1.</div>}
      </SfBox>
    </>
  );
}

function Block2({ form, set, setMany, result, ctx, search }) {
  const vis = (f) => fieldVisible(ctx, f);
  const groups = groupsOf('b2');
  const fieldsG = (g) => cfg.fields.filter((f) => f.card === 'b2' && f.group === g && vis(f));
  const s22 = result.sf['2.2'];
  const gardenPart = (() => {
    const s = result.sf['2.1'];
    const all = [s, ...(s.segments || [])];
    for (const x of all) for (const p of x.parts || []) if (p.garden) return p.garden;
    return null;
  })();
  return (
    <>
      <SfBox code="2.1" result={result}>
        {groups.filter((g) => sfOfGroup(g) === '2.1').map((g) => {
          const fs = fieldsG(g);
          const tb = cfg.table_order.filter((t) => cfg.tables[t].group === g && (cfg.tables[t].when || []).every((w) => fieldVisible(ctx, { when: [w] })));
          if (!fs.length && !tb.length) return null;
          return (
            <div key={g} className="group">
              <div className="group-t">{g.replace('2.1 ', '')}</div>
              {tb.map((t) => <TableEditor key={t} name={t} form={form} set={set} ctx={ctx} rowExtra={t === 'gardens' ? gardenExtra(ctx) : null} />)}
              <FieldList fields={fs} form={form} set={set} search={search} />
            </div>
          );
        })}
        {gardenPart && gardenPart.area > 0 && (
          <div className="calcline">Насаждения: {num(gardenPart.area, 1)} га; нормативный сбор по годам {gardenPart.norms.map((x) => num(x, 0)).join(' / ')} т; фактический {gardenPart.harvests.map((x) => (isN(x) ? num(x, 0) : '—')).join(' / ')} т.
            {gardenPart.points_list && <div className="small">Защита сада: {gardenPart.points_list.map((p) => <span key={p.key} className={'chip ' + (p.ok ? 'green' : '')}>{POINT_LABELS[p.key]}{isN(p.share) ? ` (${num(p.share, 0)}%)` : ''}</span>)}</div>}
          </div>
        )}
        {ctx.crp && <div className="small muted">Однолетние и многолетние направления: доля многолетних {num(ctx.crp_p, 0)}% выручки. Если каждое направление даёт 15% и больше, балл 2.1 взвешивается по долям; иначе применяется вариант большего направления.</div>}
      </SfBox>
      <SfBox code="2.2" result={result}
        extra={<div className="calcline small">Защита: {(s22.g_points || []).map((p) => <span key={p.key} className={'chip ' + (p.ok ? 'green' : '')}>{POINT_LABELS[p.key]}</span>)}
          <div className="muted">Шкала сезонности: {ctx.g3 >= 1 ? 'первичное производство (сдвинута на 15 п.п.)' : ctx.g3 > 0 ? `смешанная (доля первичного производства ${num(ctx.g3 * 100, 0)}%)` : 'переработка'}.</div></div>}>
        {groups.filter((g) => sfOfGroup(g) === '2.2').map((g) => {
          const fs = fieldsG(g);
          if (!fs.length) return null;
          return <div key={g} className="group"><div className="group-t">{g.replace('2.2 Производственные риски: ', '')}</div><FieldList fields={fs} form={form} set={set} search={search} /></div>;
        })}
      </SfBox>
      <SfBox code="2.3" result={result}>
        {(() => {
          // 2.3.А–В: стоимость, износ, обновление и перечень оборудования подтверждаются одним источником (ведомость ОС);
          // 2.3.Г (простои) — отдельный блок со своим источником (журнал простоев, график плановых остановок)
          const fs = fieldsG(groups.find((g) => sfOfGroup(g) === '2.3'));
          const k = fs.findIndex((f) => f.key === 's23A');
          if (k < 0) return <><FieldList fields={fs} form={form} set={set} search={search} /><TableEditor name="equip" form={form} set={set} ctx={ctx} rowExtra={equipExtra(form)} /></>;
          const a = fs.slice(0, k + 1), rest = fs.slice(k + 1);
          const n1 = numberFields(a).next;
          return (
            <>
              <FieldList fields={a} form={form} set={set} search={search} />
              <TableEditor name="equip" form={form} set={set} ctx={ctx} rowExtra={equipExtra(form)} />
              {rest.length > 0 && (() => {
                const calc = rest.filter((f) => f.key.startsWith('w23_'));
                const down = rest.filter((f) => !f.key.startsWith('w23_'));
                const n2 = numberFields(calc, n1).next;
                return (
                  <div className="group"><div className="group-t">Простои основного оборудования (2.3.Г)</div>
                    {calc.length > 0 && (
                      <div className="wt-box" id="wt-box">
                        <div className="wt-t">Режим работы оборудования — калькулятор</div>
                        <div className="small muted">Настройте график: программа сама посчитает рабочие дни по календарю Кыргызстана (выходные и праздники), плановые рабочие часы и плановые остановки и подставит их в поля ниже. Аварийные простои вводятся вручную.</div>
                        <FieldList fields={calc} form={form} set={set} search={search} start={n1} />
                        <WorkTimeSummary form={form} />
                      </div>
                    )}
                    <FieldList fields={down} form={form} set={set} search={search} start={n2} />
                  </div>
                );
              })()}
            </>
          );
        })()}
      </SfBox>
    </>
  );
}

function Block3({ result, ctx }) {
  const s31 = result.sf['3.1'], s32 = result.sf['3.2'];
  return (
    <>
      <SfBox code="3.1" result={result} extra={<div className="calcline">Средняя маржа EBITDA {s31.how === 'min' ? '(меньше 3 лет — берётся наименьшая)' : 'за 3 года'}: <b>{isN(s31.value) ? num(s31.value, 1) + '%' : 'нет данных'}</b>. Шкала группы {ctx.group === 'MIX' ? 'смешанная по долям выручки' : ctx.group}: Aaa от {num(s31.bounds[1], 1)}%, Ba от {num(s31.bounds[5], 1)}%. Данные — из таблицы «по годам».</div>} />
      <SfBox code="3.2" result={result} extra={<div className="calcline">{s32.years >= 2 ? <>Ряд {s32.years} {s32.years < 5 ? 'года' : 'лет'}; наибольшее снижение маржи за год {num(s32.max_drop, 1)} п.п. при средней марже {num(s32.avg, 1)}% → МПМ <b>{isN(s32.value) ? num(s32.value, 1) + '%' : '—'}</b>.</> : (s32.note || 'Нужно минимум 2 года подряд.')}</div>} />
    </>
  );
}

function Block4({ form, set, result, ctx, search }) {
  const b4 = result.b4;
  if (!b4) return null;
  const d = b4.debt, I = b4.int;
  const fs = cfg.fields.filter((f) => f.card === 'b4' && fieldVisible(ctx, f));
  const row = (code) => {
    const s = result.sf[code];
    return <SfBox key={code} code={code} result={result} extra={
      <div className="calcline">Факт: <b>{isN(s.fact.value) ? fmtVal(s.fact.value, s.unit) : s.fact.note || '—'}</b> → {num(s.fact.score, 2)}; прогноз (базовый сценарий): <b>{isN(s.fc.value) ? fmtVal(s.fc.value, s.unit) : s.fc.note || '—'}</b> → {num(s.fc.score, 2)}. Балл = 0,5 × факт + 0,5 × прогноз.</div>} />;
  };
  const s44 = result.sf['4.4'];
  return (
    <>
      <div className="callout small">Данные блока 4 берутся из раздела «Финансовая отчётность» и вкладки «Прогноз и стресс». Долг в 4.1: {DEBT_MODE[d.mode]} = <b>{mlnSom(d.d41)}</b>; в 4.3: <b>{mlnSom(d.d43)}</b>. Проценты в расчёте: <b>{mlnSom(I.used)}</b>{I.recompute ? <> — <b>пересчитаны</b> по рыночной ставке {fmtPct(I.market * 100)}% ({MARKET_SRC[I.market_src]}; {I.why}); фактические {mlnSom(I.actual)}{isN(I.ic_actual) ? `, покрытие по ним справочно ${num(I.ic_actual, 2)}×` : ''}</> : isN(I.eff) ? <> (эффективная ставка {num(I.eff * 100, 1)}%; {isN(I.threshold) && I.eff < I.threshold ? 'ниже порога, но рыночная ставка не выше — проценты фактические' : 'пересчёт не нужен'})</> : ''}. Налог на прибыль: {mlnSom(b4.tax)} ({TAX_SRC[b4.tax_src]}).</div>
      {ctx.seasonal && (
        <div className="group">
          <div className="group-t">Сезонный долг и ликвидные запасы</div>
          <FieldList fields={fs} form={form} set={set} search={search} />
          {isN(b4.fact_nod) && <div className="small muted">Справочно: Debt/EBITDA без вычета запасов {num(b4.fact_nod, 2)}×.</div>}
        </div>
      )}
      {['4.1', '4.2', '4.3'].map(row)}
      <SfBox code="4.4" result={result} extra={<div className="calcline">(деньги + неиспользованные линии + FFO прогнозного года) / (краткосрочный долг{ctx.seasonal ? ' — наибольший квартальный' : ''} + капзатраты + дивиденды + возвратные авансы) = {mlnSom(s44.num)} / {mlnSom(s44.den)} = <b>{isN(s44.value) ? num(s44.value, 2) + '×' : s44.note || '—'}</b></div>} />
    </>
  );
}

function Block5({ form, set, setMany, result, ctx, search }) {
  const groups = groupsOf('b5');
  const fieldsG = (g) => cfg.fields.filter((f) => f.card === 'b5' && f.group === g && fieldVisible(ctx, f));
  const s52 = result.sf['5.2'], s53 = result.sf['5.3'];
  return (
    <>
      <SfBox code="5.1" result={result}
        extra={<div className="calcline small">Выплаты владельцам и чистая прибыль за 3 года берутся из таблицы «по годам». {result.sf['5.1'].equity_cut > 0 ? `Из капитала исключена переоценка насаждений ${mlnSom(result.sf['5.1'].equity_cut)}.` : ''}</div>}>
        <div className={'callout small' + (rawStr(form.org_form) ? '' : ' warn')} id="org-form-note">
          {ctx.org_form === 'osoo'
            ? <>Форма — <b>ОсОО</b>. Вопросы формализации политики составлены по Закону КР «О хозяйственных товариществах и обществах»: общее собрание участников, Совет директоров, служба внутреннего аудита, распределение прибыли, выход участника. Баллы и веса те же, что для акционерного общества.</>
            : rawStr(form.org_form)
              ? <>Форма — <b>ОАО / ЗАО</b>. Вопросы формализации политики составлены по Закону КР «Об акционерных обществах».</>
              : <>Форма собственности не выбрана — показаны вопросы для акционерного общества. Выберите форму в профиле компании (поле «Организационно-правовая форма»); для ОсОО вопросы другие.</>}
        </div>
        {groups.filter((g) => sfOfGroup(g) === '5.1').map((g) => <div key={g} className="group"><div className="group-t">{g.replace('5.1 Финансовая политика и собственность: ', '').replace(/^формализация политики$/, ctx.org_form === 'osoo' ? 'формализация политики (ОсОО)' : 'формализация политики (ОАО / ЗАО)')}</div><FieldList fields={fieldsG(g)} form={form} set={set} search={search} /></div>)}
      </SfBox>
      <SfBox code="5.2" result={result} extra={
        <div className="calcline">Категория по таблице решений: <b>{s52.cat || 'нет данных'}</b>{s52.why ? ` — ${s52.why}` : ''}. Тесты целостности: {s52.tests.map((t) => <span key={t.id} title={cfg.integrity_tests[t.id - 1].criterion + '. Допуск: ' + cfg.integrity_tests[t.id - 1].tol + '.'} className={'chip ' + (t.result === 'pass' ? 'green' : t.result === 'fail' ? 'red' : '')}>№{t.id} {cfg.integrity_tests[t.id - 1].name}: {t.result === 'pass' ? 'пройден' : t.result === 'fail' ? 'не пройден' : t.result === 'explain' ? 'требует пояснений' : 'не проверен'}{t.auto ? ` (авто${isN(t.diff) ? `: расхождение ${num(t.diff, 2)}%` : ''}; допуск ${t.id === 1 ? '0,5% активов' : '1%'})` : ''}</span>)}
          <div className="small">Допустимо: 0–1 проваленный тест — без последствий; 2 провала — 5.2 не лучше B (15); 3 и более — не лучше Caa (18); провал тестов 1 и 2 одновременно — оценка не присваивается.</div></div>}>
        {groups.filter((g) => sfOfGroup(g) === '5.2').map((g) => <div key={g} className="group"><div className="group-t">{g.replace('5.2 Качество и прозрачность отчётности', 'Отчётность и аудит').replace('Отчётность и аудит: ', '')}</div><FieldList fields={fieldsG(g)} form={form} set={set} search={search} /></div>)}
        <div className="small muted">Тесты 1 (баланс сходится: расхождение активов и пассивов до 0,5% активов) и 2 (движение денег совпадает с балансом: расхождение до 1%) программа проверяет сама по данным раздела «Финансовая отчётность».</div>
      </SfBox>
      <SfBox code="5.3" result={result} extra={<div className="calcline small">Баллы проверки: {(s53.points_list || []).map((p) => <span key={p.key} className={'chip ' + (p.ok ? 'green' : '')}>{POINT_LABELS[p.key]}</span>)}</div>}>
        {groups.filter((g) => sfOfGroup(g) === '5.3').map((g) => <div key={g} className="group"><div className="group-t">{g.replace('5.3 ПФПД/ЛПД и санкции: ', '')}</div><FieldList fields={fieldsG(g)} form={form} set={set} search={search} /></div>)}
        {result.stops && result.stops.length > 0 && <div className="capnote bad"><Icon name="warn" size={14} /> Стоп-фактор: {result.stops.join('; ')} — оценка не присваивается.</div>}
      </SfBox>
    </>
  );
}

function Block6({ form, set, setMany, result, ctx, search }) {
  const groups = groupsOf('b6');
  const fieldsG = (g) => cfg.fields.filter((f) => f.card === 'b6' && f.group === g && fieldVisible(ctx, f));
  const ev = result.credit;
  return (
    <>
      <SfBox code="6.1" result={result} extra={
        <div className="calcline">{ev && ev.default ? <span className="red-t">Дефолт за 5 лет: {ev.default_reasons.join('; ')}.</span> : <>Максимальная просрочка за 36 месяцев: <b>{isN(result.sf['6.1'].value) ? num(result.sf['6.1'].value, 0) + ' дней' : '—'}</b>.</>}
          {(result.restr || []).length > 0 && <div className="small">Реструктуризации: {result.restr.map((r) => <span key={r.n} className={'chip ' + (r.type >= 3 ? (r.type === 4 ? 'red' : 'yellow') : 'green')}>№{r.n} {r.date || 'без даты'}: вид {r.type} — {RESTR_TYPE[r.type]}{!r.in5 ? ' (старше 5 лет, не учитывается)' : r.type === 3 && !r.in36 ? ' (старше 36 мес.)' : ''}</span>)}</div>}
        </div>}>
        <FieldList fields={fieldsG(groups.find((g) => sfOfGroup(g) === '6.1'))} form={form} set={set} search={search} />
        <TableEditor name="restr" form={form} set={set} ctx={ctx} />
      </SfBox>
      <SfBox code="6.2" result={result} extra={<div className="calcline">{result.sf['6.2'].note || <>Просрочено {isN(result.sf['6.2'].value) ? num(result.sf['6.2'].value, 1) + '%' : '—'} всей кредиторской задолженности ({mlnSom(result.sf['6.2'].total)}).</>}</div>}>
        <FieldList fields={fieldsG(groups.find((g) => sfOfGroup(g) === '6.2'))} form={form} set={set} search={search} />
      </SfBox>
      <SfBox code="6.3" result={result}>
        <FieldList fields={fieldsG(groups.find((g) => sfOfGroup(g) === '6.3'))} form={form} set={set} search={search} />
      </SfBox>
    </>
  );
}

// ── Отчётный период: первым в профиле. От него программа сама ставит годы и даты во всех полях
function PeriodGroup({ form, set, ctx, search, onNextYear }) {
  const P = useContext(PeriodContext) || {};
  const fs = cfg.fields.filter((f) => f.card === 'profile' && f.group === 'Отчётный период' && fieldVisible(ctx, f));
  const evY = P.eval ? Number(P.eval.slice(0, 4)) : new Date().getFullYear();
  const ph = { report_year: String(evY - 1), bal_date: '31.12.' + (P.report_year !== null && P.report_year !== undefined ? P.report_year : evY - 1) };
  const pw = { warnings: [], raw: form, report_year: ctx.report_year, bal_date: ctx.bal_date, eval_date: ctx.eval_date, fy_type: ctx.fy_type };
  periodChecks(pw);
  const ry = P.report_year;
  const has = ry !== null && ry !== undefined;
  return (
    <div id="period-group">
      <div className="fgrid">
        {fs.map((f, i) => <Field key={f.key} def={f} value={form[f.key]} onChange={(v) => set(f.key, v)} highlight={matches(f, search)} num={String(i + 1)}
          placeholder={ph[f.key]} className={f.type === 'bool' ? 'span-all bool-solo' : ''} />)}
      </div>
      <div className="period-box" id="period-summary">
        <div className="period-h"><Icon name="calendar" size={15} /><b>Программа сама ставит годы и даты</b>
          {has && <button id="btn-next-year" className="btn sm" style={{ marginLeft: 'auto' }} onClick={onNextYear}
            title="Новая оценка этой компании за следующий год: таблица «по годам» сдвигается, профиль и реестры сохраняются">Следующий отчётный год ({ry + 1}) <Icon name="arrow" size={14} /></button>}
        </div>
        {has ? (
          <div className="period-grid">
            <span>Таблица «по годам»</span><b>{P.years.join(' · ')}</b>
            <span>Отчётный период</span><b>{P.begin ? `${isoRu(P.begin)} – ${isoRu(P.bal_eff)}` : '—'}{P.bal_assumed ? ' (дата баланса не указана — взят конец года)' : ''}</b>
            <span>Прогноз и стресс</span><b>{P.fc_from ? (P.bal_eff.slice(5) === '12-31' ? `${periodText('f12', P)} (${isoRu(P.fc_from)} – ${isoRu(P.fc_to)})` : `${isoRu(P.fc_from)} – ${isoRu(P.fc_to)}`) : '—'}</b>
            <span>Кредитная история и события</span><b>{P.eval ? <>36 месяцев: {periodText('e36', P)} · 5 лет: {periodText('e60', P)}</> : 'укажите дату оценки'}</b>
          </div>
        ) : <div className="small">Укажите последний полный финансовый год — например, {evY - 1}. Программа сама подставит дату баланса 31.12.{evY - 1}, годы в таблице «по годам» ({evY - 1}, {evY - 2}, {evY - 3}…) и годы в подписях полей.</div>}
        {pw.warnings.map((w, i) => <div key={i} className="capnote" style={{ marginTop: 6 }}><Icon name="warn" size={14} /> {w}</div>)}
      </div>
    </div>
  );
}

function GroupTitle({ g, children }) {
  const code = groupPeriod(g);
  return <div className="group-t">{children || g}{code && <PeriodChip code={code} />}</div>;
}

function PlainCard({ card, form, set, ctx, result, search, settings, onNextYear, onLoadBulletin }) {
  const groups = groupsOf(card);
  const out = groups.map((g) => {
    if (card === 'profile' && g === 'Отчётный период') return <div key={g} className="group"><div className="group-t">{g}</div><PeriodGroup form={form} set={set} ctx={ctx} search={search} onNextYear={onNextYear} /></div>;
    if (card === 'profile' && g === 'Подсектор') return <div key={g} className="group"><div className="group-t">{g}</div><SubsectorGroup form={form} set={set} ctx={ctx} settings={settings} search={search} /></div>;
    if (card === 'profile' && g === 'Выручка по видам деятельности') {
      if (!fieldVisible(ctx, FIELDS['sh_' + cfg.segment_subs[0]])) return null;
      return <div key={g} className="group"><div className="group-t">{ctx.sub_selected === 'INT' ? 'Доли выручки агрохолдинга по видам деятельности' : g}</div><Shares form={form} set={set} ctx={ctx} search={search} /></div>;
    }
    if (card === 'profile' && g === 'Валюта, ключевая и рыночная ставки') {
      // ставка по таблице кредитов: с источником она сама подставляется в поле рыночной ставки
      const LL = ctx && ctx.raw ? loansRate({ ...ctx, warnings: [] }) : null;
      const all = cfg.fields.filter((f) => f.card === card && f.group === g && fieldVisible(ctx, f))
        .map((f) => {
          if (f.key === 'mkt_rate') {
            if (LL && LL.used) return { ...f, auto: { value: LL.rate, short: 'авто: из таблицы кредитов', note: `Подставлено из таблицы кредитов: средневзвешенная ставка по кредитам компании (${LL.n} кред., ${fmtNum(LL.total, 0)} сом). Чтобы изменить — измените таблицу кредитов ниже.` } };
            if (LL && LL.n) return { ...f, placeholder: `по таблице кредитов: ${fmtPct(LL.rate)} — нужен источник данных о кредитах` };
            return ctx.settings ? { ...f, placeholder: 'по настройкам: ' + fmtPct(ctx.settings.market_rate) } : f;
          }
          if (f.key === 's_mkt_rate' && LL && LL.used) { const { imp, ...rest } = f; return { ...rest, optional: true, placeholder: 'не нужен: ставка взята из таблицы кредитов (источник — ниже)' }; }
          return f;
        });
      const fs = all.filter((f) => f.key !== 's_loans');
      const fl = all.filter((f) => f.key === 's_loans');
      return (
        <div key={g} className="group">
          <GroupTitle g={g} />
          <FieldList fields={fs} form={form} set={set} search={search} />
          <BulletinBox settings={settings} ctx={ctx} onLoadBulletin={onLoadBulletin} />
          <div className="fsub" id="loans-title">Кредиты и кредитные линии компании — средневзвешенная ставка</div>
          <TableEditor name="loans" form={form} set={set} ctx={ctx} />
          <LoansLine ctx={ctx} />
          <FieldList fields={fl} form={form} set={set} search={search} start={fs.length + 1} />
          <RateNote result={result} ctx={ctx} />
        </div>
      );
    }
    if (card === 'fin' && g === 'Данные по годам') return <div key={g} className="group"><GroupTitle g={g}>Данные по годам — сначала последний год, затем прошлые</GroupTitle><YearTable form={form} set={set} ctx={ctx} result={result} /></div>;
    const fs = cfg.fields.filter((f) => f.card === card && f.group === g && fieldVisible(ctx, f));
    if (!fs.length) return null;
    return <div key={g} className="group"><GroupTitle g={g} /><FieldList fields={fs} form={form} set={set} search={search} /></div>;
  });
  if (card === 'profile') {
    out.push(
      <div key="_docs" className="group" id="docs-general">
        <div className="group-t">Документы компании</div>
        <div className="small muted" style={{ marginBottom: 6 }}>Устав, свидетельство о регистрации, лицензии, аудиторские заключения, отчётность — всё, на что опирается оценка. Документ к конкретному показателю прикрепляйте скрепкой в его поле «Источник». Файлы хранятся вместе с оценкой и попадают в отчёт и досье, но на расчёт не влияют.</div>
        <DocsPanel k="_general" />
      </div>,
    );
  }
  return out;
}

// Какая рыночная ставка действует и пересчитаны ли проценты
// Бюллетень НБКР прямо в профиле: загрузка файла и ставка за отчётный период компании
function BulletinBox({ settings, ctx, onLoadBulletin }) {
  const ref = useRef(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);
  const nb = settings && settings.nbkr;
  const st = ctx && ctx.settings;
  const pick = async (f) => {
    if (!onLoadBulletin) return;
    setBusy(true); setErr(null);
    const e = await onLoadBulletin(f);
    if (e) setErr(e);
    setBusy(false);
  };
  return (
    <div className="calcline" id="nbkr-profile">
      <input ref={ref} type="file" id="nbkr-file-profile" accept=".xls,.xlsx" style={{ display: 'none' }} onChange={(e) => { const f = e.target.files && e.target.files[0]; if (f) pick(f); e.target.value = ''; }} />
      {nb
        ? <>Бюллетень НБКР: <b>{nb.title}</b>{nbLastMonth(nb) ? <> (последний месяц в данных: {nbLastMonth(nb)})</> : null}. Новый бюллетень загружается ежемесячно, не позднее 25-го числа. {st && (st.market_src === 'nbkr' || st.market_src === 'nbkr_total') ? <>За отчётный период компании программа сама взяла ставку <b>{fmtPct(st.market_rate)}%</b> ({st.market_note}).</> : st ? <>Сейчас действует {MARKET_SRC[st.market_src]} — {fmtPct(st.market_rate)}%{st.market_src === 'all' ? ' (в бюллетене нет ставки за отчётный период или не выбран подсектор)' : ''}.</> : null}{' '}</>
        : <>Бюллетень НБКР не загружен — действует ставка из «Настроек» ({st ? fmtPct(st.market_rate) : '16'}%). Загрузите файл бюллетеня с сайта НБКР: программа сама найдёт ставку по новым кредитам в сомах для отрасли компании за её отчётный период.{' '}</>}
      <button type="button" className="btn sm" id="btn-nbkr-profile" onClick={() => ref.current && ref.current.click()} disabled={busy || !onLoadBulletin}>{busy ? 'Читаю файл…' : nb ? 'Загрузить другой бюллетень' : 'Загрузить бюллетень НБКР'}</button>
      {err && <div className="callout warn small" style={{ marginTop: 8 }}>✕ {err}</div>}
    </div>
  );
}

// Средневзвешенная ставка по таблице кредитов (тот же расчёт, что в движке)
function LoansLine({ ctx }) {
  const L = ctx && ctx.raw ? loansRate({ ...ctx, warnings: [] }) : null;
  if (!L || !L.n) return <div className="calcline small muted" id="loans-calc">Средневзвешенная ставка = Σ (сумма × ставка) / Σ сумм — появится, когда введены сумма и ставка хотя бы одного кредита.</div>;
  return (
    <div className="calcline" id="loans-calc">
      Средневзвешенная ставка по кредитам: <b>{fmtPct(L.rate)}%</b> = Σ (сумма × ставка) / Σ сумм; кредитов: {L.n}, сумма {fmtNum(L.total, 0)} сом, льготных {fmtNum(L.soft_share, 1)}%
      {L.mode === 'market' && L.soft_share > 0 ? `; льготные — по рыночной ставке ${fmtPct(L.base)}% (по своим ставкам было бы ${fmtPct(L.rate_own)}%)` : ''}.{' '}
      {L.used ? <b>Используется как рыночная ставка для пересчёта процентов (4.2–4.4) и процентов прогноза.</b>
        : L.rate < 0.1 ? 'Ниже 0,1% — не учитывается.' : 'Не учитывается, пока не записан источник (поле ниже).'}
      {L.bad ? ` Не учтено строк: ${L.bad} (нет суммы или ставки).` : ''}
    </div>
  );
}

function RateNote({ result, ctx }) {
  const I = result && result.b4 ? result.b4.int : null;
  if (!I && !(ctx && ctx.settings)) return null;
  const rate = I ? I.market * 100 : ctx.settings.market_rate;
  const src = I ? I.market_src : ctx.settings.market_src;
  return (
    <div className="calcline" id="rate-note">
      Пересчёт процентов по рыночной ставке (4.2–4.4): действует рыночная ставка <b>{fmtPct(rate)}%</b> — {MARKET_SRC[src]}{I && I.market_note ? ` (источник: ${I.market_note})` : ''}.{' '}
      {!I ? 'Проверка выполняется, когда введены долг и проценты.'
        : I.recompute ? <>Проценты <b>пересчитаны по рыночной ставке</b>: {I.why}; в расчёте {mlnSom(I.used)} вместо фактических {mlnSom(I.actual)}.</>
          : isN(I.threshold) && isN(I.eff) && I.eff < I.threshold ? <>Проценты <b>не пересчитываются</b>: эффективная ставка {num(I.eff * 100, 1)}% ниже порога {num(I.threshold * 100, 1)}%, но рыночная ставка не выше её — пересчёт не может уменьшать проценты. Проверьте рыночную ставку.</>
          : isN(I.threshold) && isN(I.eff) ? <>Проценты не пересчитываются: эффективная ставка {num(I.eff * 100, 1)}% не ниже порога {num(I.threshold * 100, 1)}% ({fmtPct(ctx.settings.low_rate_share)}% ключевой ставки).</>
            : I.avg_debt > 0 && !isN(I.threshold) ? 'Ключевая ставка не указана — проверка не выполнена.' : 'Долг не введён или равен нулю — пересчёт не требуется.'}
    </div>
  );
}

function AdjPreview({ result }) {
  if (!result.adj) return null;
  return (
    <div className="calcline">
      {result.adj.items.length === 0 ? 'Корректировки не применяются.' : result.adj.items.map((it, i) => {
        const t = adjText(it);
        return <div key={i}><span className={'chip ' + (it.notches < 0 ? 'red' : it.notches > 0 ? 'green' : '')}>{it.notches > 0 ? '+' : ''}{it.notches} ступ.{it.notches > 0 ? ' — лучше' : it.notches < 0 ? ' — хуже' : ' — без изменения'}</span> <b>{t.name}</b>: {t.value}</div>;
      })}
    </div>
  );
}

// ── Панель результата
export function ResultPanel({ result, onGo }) {
  if (result.status === 'error') return <div className="card"><div className="card-b"><div className="capnote bad">{result.message}</div></div></div>;
  const r = result.rating, rb = result.rating_base;
  const rated = result.status === 'rated';
  const bs = blockStats(result);
  return (
    <div className="result-col">
      <div className={'card rating-card t-' + (rated ? ratingTone(r.index) : 'none')}>
        <div className="card-b">
          <div className="eyebrow">Итоговая оценка</div>
          {rated ? (
            <>
              <div className="big-rating">{r.national}<span>{r.internal}</span></div>
              <div className="small">{ratingMeaning(r.national)}</div>
              <div className="outlook-pill">Прогноз: <b>{result.outlook.label}</b></div>
            </>
          ) : (
            <div className="capnote bad" style={{ marginTop: 6 }}><b>{result.message}</b>
              <ul>{[...(result.stops || []), ...(result.insufficient || [])].map((x, i) => <li key={i}>{x}</li>)}</ul></div>
          )}
          <div className="kv"><span>Балл скоркарда</span><b>{num(result.agg, 2)} → {rb.national}</b></div>
          <div className="kv"><span>Запас до ступени ниже</span><b>{num(rb.headroom, 2)} балла</b></div>
          <div className="kv"><span>Корректировки</span><b>{result.adj.notches > 0 ? '+' : ''}{result.adj.notches} ступ.{result.capped ? ' · ограничение B1' : ''}</b></div>
          <div className="kv"><span>Прогнозная / стрессовая</span><b>{result.forecast.rating.national} / {result.stress.worst ? result.stress.worst.rating.national : '—'}</b></div>
          <div className="marking">{cfg.marking}</div>
        </div>
      </div>
      <div className="card">
        <div className="card-h"><h3>Блоки</h3></div>
        <div className="card-b"><BlockBars blocks={bs} total={result.agg} /></div>
      </div>
      <div className="card">
        <div className="card-h"><h3>Подфакторы</h3><span className="muted small" style={{ marginLeft: 'auto' }}>нажмите, чтобы перейти</span></div>
        <div className="card-b sf-list">
          {cfg.subfactors.map((s) => {
            const x = result.sf[s.code];
            return (
              <button key={s.code} className="sf-row" onClick={() => onGo(s.code)} title={s.code + ' ' + s.name + (s.formula ? '\nФормула: ' + s.formula + '\n' + s.about : '')}>
                <span className="mono">{s.code}</span><span className="nm">{s.name}</span>
                {x.all_default && <span className="dot warn" title="нет данных" />}
                {x.caps.some((c) => !c.inactive) && <span className="dot bad" title="действует ограничение" />}
                <span className={'tag t-' + catTone(x.cat_score)}>{num(x.score, 1)}</span>
              </button>
            );
          })}
          <div className="small muted" style={{ marginTop: 8 }}>Без данных: {num(result.default_weight, 1)}% веса (допустимо не больше 20%).</div>
        </div>
      </div>
      {result.warnings.length > 0 && <div className="card"><div className="card-b small">{result.warnings.map((w, i) => <div key={i} className="capnote">{w}</div>)}</div></div>}
    </div>
  );
}

const CARD_IDS = cfg.cards.filter((c) => c.id !== 'fc').map((c) => c.id);

export default function InputView({ form, set, setMany, result, ctx, settings, onNextYear, onLoadBulletin }) {
  const [open, setOpen] = useState(() => Object.fromEntries(CARD_IDS.map((c) => [c, c === 'profile' || c === 'fin'])));
  const [search, setSearch] = useState('');
  const q = search.trim().toLowerCase();
  const hits = useMemo(() => {
    if (!q) return {};
    const h = {};
    for (const f of cfg.fields) if (f.card !== 'fc' && matches(f, q) && fieldVisible(ctx, f)) h[f.card] = (h[f.card] || 0) + 1;
    return h;
  }, [q, ctx]);
  const go = (code) => {
    const card = 'b' + code[0];
    const target = card === 'b3' ? 'fin' : card;
    setOpen((o) => ({ ...o, [target]: true }));
    setTimeout(() => { const el = document.getElementById('sf-' + code); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 80);
  };
  // наименование компании → форма собственности (только при вводе наименования и если форма ещё не выбрана)
  const setX = (k, v) => {
    if (k === 'company' && !rawStr(form.org_form)) {
      const g = guessOrgForm(v);
      if (g) { setMany({ company: v, org_form: g }); return; }
    }
    set(k, v);
  };
  const props = { form, set: setX, setMany, result, ctx, settings, search: q, onNextYear, onLoadBulletin };
  const [hlEmpty, setHlEmpty] = useHlEmpty();
  const mainRef = useRef(null);
  const body = (id) => {
    if (result.status === 'error' && !['profile', 'fin'].includes(id)) return <div className="callout warn">Сначала заполните профиль: {result.errors.join(' ')}</div>;
    switch (id) {
      case 'profile': return <PlainCard card="profile" {...props} />;
      case 'fin': return <><PlainCard card="fin" {...props} />{result.sf && <div className="group"><div className="group-t">Блок 3. Прибыльность и стабильность (считается из данных по годам)</div><Block3 result={result} ctx={ctx} /></div>}</>;
      case 'b1': return <Block1 {...props} />;
      case 'b2': return <Block2 {...props} />;
      case 'b4': return <Block4 {...props} />;
      case 'b5': return <Block5 {...props} />;
      case 'b6': return <Block6 {...props} />;
      case 'adj': return <><div className="callout small adj-note"><b>Что такое «ступень».</b> Один шаг шкалы оценки: … kgBBB → kgBBB− → kgBB+ → kgBB → kgBB− … <b>«+1 ступень» — итоговая оценка на шаг лучше</b> (например, kgBB → kgBB+), <b>«−1 ступень» — на шаг хуже</b> (kgBB → kgBB−). Корректировки применяются к оценке по баллу скоркарда. Наведите курсор на поле — там написано, при каком значении и в какую сторону меняется оценка.</div>
        <PlainCard card="adj" {...props} /><div className="group"><div className="group-t">Корректировки итоговой оценки: количественные считаются автоматически, качественные и индивидуальная — по выбору аналитика с обоснованием</div><AdjPreview result={result} /></div></>;
      default: return null;
    }
  };
  return (
    <div className={'work' + (hlEmpty ? ' hl-empty' : '')}>
      <div className="work-main" ref={mainRef}>
        <div className="toolbar">
          <div className="search"><Icon name="search" size={16} /><input placeholder="Найти поле: например, «аудит», «запасы», «покупатель»" value={search} onChange={(e) => setSearch(e.target.value)} /></div>
          <button className="btn sm" onClick={() => setOpen(Object.fromEntries(CARD_IDS.map((c) => [c, true])))}><Icon name="expand" size={14} />Раскрыть всё</button>
          <button className="btn sm" onClick={() => setOpen(Object.fromEntries(CARD_IDS.map((c) => [c, false])))}><Icon name="collapse" size={14} />Свернуть всё</button>
        </div>
        <div className="empty-strip"><EmptyFieldsBar on={hlEmpty} setOn={setHlEmpty} scope={mainRef} deps={open} /></div>
        {cfg.cards.filter((c) => c.id !== 'fc').map((c) => {
          const isOpen = open[c.id] || (q && hits[c.id]);
          const block = c.block ? cfg.blocks.find((b) => b.id === c.block) : null;
          return (
            <div key={c.id} className={'card incard' + (isOpen ? ' open' : '')} id={'card-' + c.id}>
              <button className="card-h incard-h" onClick={() => setOpen((o) => ({ ...o, [c.id]: !isOpen }))} aria-expanded={!!isOpen}>
                <Icon name={c.icon} /><h3>{c.title}</h3>
                {q && hits[c.id] ? <span className="chip yellow">найдено: {hits[c.id]}</span> : null}
                {block && result.sf && <CardScore result={result} block={c.block} />}
                <span className="chev" style={{ marginLeft: block ? 8 : 'auto' }}><Icon name="chev" /></span>
              </button>
              {block && isOpen && <div className="block-desc">{block.desc}</div>}
              {isOpen && <div className="card-b">{body(c.id)}</div>}
            </div>
          );
        })}
      </div>
      <aside className="work-side">{result.sf ? <ResultPanel result={result} onGo={go} /> : <ResultPanel result={result} onGo={go} />}</aside>
    </div>
  );
}

function CardScore({ result, block }) {
  const sfs = cfg.subfactors.filter((s) => s.block === block);
  let w = 0, s = 0, nd = 0;
  for (const x of sfs) { const r = result.sf[x.code]; w += r.weight; s += r.weight * r.score; if (r.all_default) nd += 1; }
  const avg = w > 0 ? s / w : null;
  return (
    <span style={{ marginLeft: 'auto', display: 'flex', gap: 6, alignItems: 'center' }}>
      {nd > 0 && <span className="tag t-none">без данных: {nd}</span>}
      <span className="muted small">вес {num(w, 0)}% · средний балл</span>
      <span className={'tag t-' + catTone(avg !== null ? cfgCat(avg) : null)}>{num(avg, 2)}</span>
    </span>
  );
}
const cfgCat = (score) => { let i = 0; for (const c of [1.5, 4.5, 7.5, 10.5, 13.5, 16.5, 19.5]) if (score > c) i += 1; return cfg.categories[i]; };
