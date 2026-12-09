import React, { useState, useRef, useEffect, createContext, useContext } from 'react';
import { parseNum, parseMonths, MONTH_SHORT } from './engine.js';
import { catTone, isN } from './format.js';
import { fmtSize } from './docstore.js';
import { periodText } from './period.js';
import { SUB_ICONS } from './subicons.js';
import { tr } from './i18n.js';

const P = {
  grid: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z',
  trend: 'M3 17l6-6 4 4 8-8M15 7h6v6',
  book: 'M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2zM4 5v16M8 7h7',
  file: 'M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9zM14 3v6h6M8 13h8M8 17h5',
  shield: 'M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5 4.5-5',
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
  chev: 'M6 9l6 6 6-6',
  menu: 'M4 6h16M4 12h16M4 18h16',
  sun: 'M12 4V2M12 22v-2M4 12H2M22 12h-2M5.6 5.6 4.2 4.2M19.8 19.8l-1.4-1.4M5.6 18.4l-1.4 1.4M19.8 4.2l-1.4 1.4M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10z',
  moon: 'M20 14.5A8 8 0 1 1 9.5 4 6.5 6.5 0 0 0 20 14.5z',
  download: 'M12 4v11M7 10l5 5 5-5M5 20h14',
  upload: 'M12 20V9M7 14l5-5 5 5M5 4h14',
  lock: 'M6 11h12v9H6zM8 11V8a4 4 0 0 1 8 0v3',
  printer: 'M6 9V3h12v6M6 18H4v-7h16v7h-2M7 14h10v7H7z',
  trash: 'M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3',
  play: 'M7 4l12 8-12 8z',
  expand: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',
  collapse: 'M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5',
  spark: 'M12 3l2.2 5.8L20 11l-5.8 2.2L12 19l-2.2-5.8L4 11l5.8-2.2z',
  reset: 'M4 12a8 8 0 1 0 2.3-5.7M4 4v5h5',
  archive: 'M3 4h18v4H3zM5 8v12h14V8M10 12h4',
  save: 'M5 3h11l3 3v15H5zM8 3v6h8V3M8 21v-7h8v7',
  plus: 'M12 5v14M5 12h14',
  check: 'M5 12l5 5 9-10',
  briefcase: 'M4 8h16v11H4zM9 8V5h6v3M4 13h16',
  factory: 'M3 20V10l5 3V10l5 3V6h3l1 4h3v10zM7 17h2M12 17h2M17 17h1',
  chart: 'M4 20V4M4 20h16M8 16v-4M12 16V8M16 16v-6',
  scale: 'M12 4v16M6 20h12M5 8h14M5 8l-2 6a3 3 0 0 0 4 0zM19 8l-2 6a3 3 0 0 0 4 0z',
  doc: 'M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6',
  history: 'M4 12a8 8 0 1 0 2.3-5.7M4 4v5h5M12 8v4l3 2',
  help: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6V14M12 17.5v.01',
  gear: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z',
  school: 'M2 9l10-5 10 5-10 5zM6 11v5c3 2 9 2 12 0v-5',
  building: 'M4 21V5l8-3 8 3v16M9 21v-4h6v4M8 8h2M14 8h2M8 12h2M14 12h2',
  table: 'M3 5h18v14H3zM3 10h18M3 15h18M9 5v14M15 5v14',
  sliders: 'M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0M14 4v4M8 10v4M16 16v4',
  warn: 'M12 3l10 18H2zM12 10v5M12 18v.01',
  link: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
  copy: 'M8 8h12v12H8zM4 16V4h12',
  clip: 'M20.5 11.5l-8.2 8.2a5 5 0 0 1-7.1-7.1l8.6-8.6a3.4 3.4 0 0 1 4.8 4.8l-8.6 8.6a1.7 1.7 0 0 1-2.4-2.4l7.9-7.9',
  users: 'M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21v-1a6 6 0 0 1 12 0v1M16 3.5a4 4 0 0 1 0 7.5M22 21v-1a6 6 0 0 0-4-5.6',
  bell: 'M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 0 0 4 0',
  calendar: 'M4 6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2zM4 10h16M8 2v4M16 2v4',
  arrow: 'M5 12h14M13 6l6 6-6 6',
  gavel: 'M14 5l5 5M11 8l5 5M13 6l-6 6 3 3 6-6M8.5 13.5 3 19l2 2 5.5-5.5M14 21h7',
};
export function Icon({ name, size = 18, stroke = 1.8 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={P[name]} />
    </svg>
  );
}

export function SubIcon({ code, size = 20, tile = true }) {
  const ic = SUB_ICONS[code];
  if (!ic) return null;
  const svg = <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={ic.d} /></svg>;
  return <span className={'subic' + (tile ? ' tile' : '')} style={{ color: ic.c, '--subic-bg': ic.c + '1f' }}>{svg}</span>;
}

export function Tag({ cat, children }) {
  return <span className={'tag t-' + catTone(cat)}>{children ?? cat ?? '—'}</span>;
}

export function Toggle({ value, onChange, label, id }) {
  return (
    <div id={id} className={'toggle' + (value ? ' on' : '')} role="switch" aria-checked={!!value} tabIndex={0}
      onClick={() => onChange(!value)} onKeyDown={(e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); onChange(!value); } }}>
      <span className="sw" />
      {label && <span className="t">{label}</span>}
    </div>
  );
}

export function HintBox({ def, extra, title, refNote, scale, imp }) {
  const syn = def.syn || [];
  if (!def.hint && !def.doc && !extra && !syn.length && !def.imp && !def.calc && !scale && !def.lim) return null;
  return (
    <div className="hint" role="tooltip">
      {title && <div className="hint-title">{title}</div>}
      {def.imp && <div className="hint-imp"><span className={'imp-mark' + (imp && imp.ok ? ' ok' : '')}>!</span><div><b>Важно для итога.</b> {def.imp}{imp && imp.text ? <div className={imp.ok ? 'imp-ok-t' : 'imp-bad-t'}>{imp.text}</div> : null}</div></div>}
      {syn.length > 0 && <div className="hint-syn"><span>Как может называться в отчётности:</span><div>{syn.map((x) => <i key={x}>{x}</i>)}</div></div>}
      {def.hint && <div className="hint-txt">{def.hint}</div>}
      {def.calc && <div className="hint-calc"><em>Как считается</em>{def.calc}</div>}
      {def.lim && <div className="hint-calc lim"><em>Порог и последствия</em>{def.lim}</div>}
      {scale && <div className="hint-calc"><em>{scale.title}</em><div className="hint-scale">{scale.items.map(([c, r]) => <span key={c}><b>{c}</b> {r}</span>)}</div></div>}
      {refNote && <div className="row">Подтверждает: <span>{refNote}</span></div>}
      {def.doc && <div className="row">Где искать: <span>{def.doc}</span></div>}
      {extra}
    </div>
  );
}

// Подпись поля: основная часть и пояснение в скобках в конце — второй строкой
export function splitLabel(label) {
  const m = /^(.{12,}?)\s*\(([^()]+)\)$/.exec(label || '');
  return m && m[2].length >= 14 ? [m[1], m[2]] : [label, ''];
}
export function LabelText({ def, num, refNote, imp }) {
  const [main, note] = splitLabel(def.label);
  return (
    <span className="lbl-t">
      {def.type === 'source'
        ? <span className="fnum src" title={num ? 'Документ к полю ' + num : 'Документ-источник'}><Icon name="clip" size={11} />{num}</span>
        : num && <span className={'fnum' + (def.parent ? ' sub' : '')}>{num}</span>}
      <span className="lbl-body">
        <span className="lbl-main">{main}{def.per && <PeriodChip code={def.per} />}</span>
        {(note || refNote) && <span className="lbl-note">{[note, refNote].filter(Boolean).join(' · ')}</span>}
        {def.auto && def.auto.short && <span className="lbl-note auto-t">{def.auto.short}</span>}
        {def.lim && <span className="lbl-lim">{def.lim}</span>}
      </span>
      {def.imp && <span className={'imp-mark' + (imp && imp.ok ? ' ok' : '')} data-imp={imp && imp.ok ? 'ok' : 'need'} title={(imp && imp.text ? imp.text + '\n' : '') + 'Важно для итога: ' + def.imp}>!</span>}
      {(def.hint || def.doc || def.calc || (def.syn && def.syn.length > 0)) ? <span className="info" aria-hidden="true">i</span> : null}
    </span>
  );
}

const fmtCache = {};
const isMoney = (def) => !!def.money || def.unit === 'сом';
function fmtInput(v, money) {
  if (!isN(v)) return v ?? '';
  const k = money ? 'm' : Math.abs(v) >= 10000 ? 'g' : 'n';
  if (!fmtCache[k]) fmtCache[k] = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: money ? 2 : 4, useGrouping: k !== 'n' });
  return fmtCache[k].format(v).replace('-', '−');
}

// Документы-основания: прикрепление файлов к полям «Источник» (контекст задаёт App)
export const DocsContext = createContext(null);
// Отчётный период формы (periodInfo): по нему поля показывают конкретный год или даты
export const PeriodContext = createContext(null);
export function PeriodChip({ code }) {
  const P = useContext(PeriodContext);
  const t = periodText(code, P);
  if (!t) return null;
  return <span className="per" title="Год или даты взяты из блока «Отчётный период» в профиле компании">{t}</span>;
}

export function DocChips({ k, list }) {
  const docs = useContext(DocsContext);
  if (!docs || !list || !list.length) return null;
  return (
    <div className="doc-chips">
      {list.map((m) => {
        const miss = docs.present && !docs.present.has(m.id);
        return (
          <span key={m.id} className={'doc-chip' + (miss ? ' miss' : '')} title={miss ? 'Файл не найден в хранилище документов этого компьютера' : `${m.name} · ${fmtSize(m.size || 0)} · добавлен ${m.added || ''}`}>
            <button type="button" className="doc-open" onClick={() => docs.open(m)}><Icon name={miss ? 'warn' : 'doc'} size={13} /><span className="nm">{m.name}</span></button>
            <span className="sz">{fmtSize(m.size || 0)}</span>
            {!docs.readOnly && <button type="button" className="doc-x" onClick={() => docs.remove(k, m.id, m.line || 0)} aria-label={'Открепить ' + m.name} title="Открепить документ">×</button>}
          </span>
        );
      })}
    </div>
  );
}

// Счётчик прикреплённых документов: по нажатию — список файлов поверх формы (высота поля не меняется)
// строки поля «Источник» (несколько документов-источников в одном поле)
export function srcLines(v) {
  const t = v === null || v === undefined ? '' : String(v);
  const ls = t.split('\n');
  return ls.length ? ls : [''];
}
export function srcText(v) {
  return (v === null || v === undefined ? '' : String(v)).split('\n').map((x) => x.trim()).filter(Boolean).join('; ');
}

export function DocsPop({ k, list }) {
  const docs = useContext(DocsContext);
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  useOutside(ref, () => setOpen(false));
  if (!list.length) return null;
  const miss = docs && docs.present ? list.filter((m) => !docs.present.has(m.id)).length : 0;
  return (
    <span className="src-pop-wrap" ref={ref}>
      <button type="button" className={'src-count' + (open ? ' on' : '') + (miss ? ' miss' : '')} title={'Прикреплено: ' + list.map((m) => m.name).join(', ') + (miss ? `. Не найдено в хранилище этого компьютера: ${miss}` : '') + '. Нажмите, чтобы открыть или открепить'}
        aria-label={'Прикреплённые документы: ' + list.length} aria-expanded={open} onClick={() => setOpen(!open)}>{list.length}</button>
      {open && <div className="doc-pop"><div className="small muted">Прикреплённые документы</div><DocChips k={k} list={list} /></div>}
    </span>
  );
}

export function AttachButton({ k, label, children, className = 'clip-btn', title, line }) {
  const docs = useContext(DocsContext);
  const ref = useRef(null);
  if (!docs || docs.readOnly) return null;
  const busy = docs.busy === k;
  return (
    <>
      <button type="button" className={className + (busy ? ' busy' : '')} title={title || 'Прикрепить документы: PDF, скан, Excel, Word — можно выбрать несколько файлов сразу'} aria-label={'Прикрепить документ: ' + label}
        onClick={() => ref.current && ref.current.click()} disabled={busy}><Icon name="clip" size={15} />{children}</button>
      <input ref={ref} type="file" multiple style={{ display: 'none' }} data-doc-key={k} data-doc-line={line || 0} onChange={(e) => { const f = Array.from(e.target.files || []); e.target.value = ''; if (f.length) docs.attach(k, f, line || 0); }} />
    </>
  );
}

const dropProps = (docs, k, line = 0) => (docs && !docs.readOnly ? {
  onDragOver: (e) => { if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) { e.preventDefault(); e.currentTarget.classList.add('drop'); } },
  onDragLeave: (e) => e.currentTarget.classList.remove('drop'),
  onDrop: (e) => { e.currentTarget.classList.remove('drop'); const f = Array.from((e.dataTransfer && e.dataTransfer.files) || []); if (f.length) { e.preventDefault(); docs.attach(k, f, line); } },
} : {});

export function DocsPanel({ k, hint }) {
  const docs = useContext(DocsContext);
  if (!docs) return null;
  const list = (docs.docs && docs.docs[k]) || [];
  return (
    <div className="docs-panel" {...dropProps(docs, k)}>
      <div className="docs-panel-h">
        <AttachButton k={k} label="документы компании" className="btn sm">Прикрепить файлы</AttachButton>
        <span className="small muted">{hint || 'или перетащите файлы сюда'}{docs.busy === k ? ' · загрузка…' : ''}</span>
      </div>
      {list.length ? <DocChips k={k} list={list} /> : <div className="small muted">Файлов пока нет.</div>}
    </div>
  );
}

export function Field({ def: def0, value, onChange, extra, highlight, className = '', bare, inputId, noUnit, placeholder, warn, num, refNote, scale, locked, below, unitSel }) {
  // locked — причина, по которой поле не нужно для расчёта при выбранном подсекторе: поле недоступно для ввода
  const def = locked ? { ...def0, imp: '', lim: '', calc: '', hint: '🔒 ' + locked + (def0.hint ? ' ' + def0.hint : '') } : def0;
  const docs = useContext(DocsContext);
  const [focus, setFocus] = useState(false);
  const [hover, setHover] = useState(false);
  const [text, setText] = useState('');
  const showHint = focus || hover;
  const isNumT = def.type === 'num';
  const money = isMoney(def);
  const id = inputId || 'f_' + def.key;
  const unit = noUnit ? '' : def.unit;
  const filled = value !== null && value !== undefined && value !== '' && value !== false && !(def.type === 'source' && typeof value === 'string' && value.trim() === '');
  const invalid = isNumT && typeof value === 'string' && value.trim() !== '' && parseNum(value) === null;
  // «!» у поля «Источник»: зелёный, когда файл прикреплён и источник записан — введённые аналитиком данные учитываются в расчёте
  const nDocs = def.type === 'source' && docs && docs.docs && Array.isArray(docs.docs[def.key]) ? docs.docs[def.key].length : 0;
  const imp = !locked && def.imp && def.type === 'source'
    ? (nDocs > 0 && filled ? { ok: true, text: `Файл прикреплён (${nDocs}) — данные, введённые аналитиком, учитываются в расчёте.` }
      : nDocs > 0 ? { ok: false, text: 'Файл прикреплён, но поле «Источник» пустое — данные не учитываются. Запишите документ: название, №, дату.' }
      : filled ? { ok: false, text: 'Источник записан, файл не прикреплён — прикрепите документ, чтобы подтвердить данные.' }
      : { ok: false, text: 'Источник не записан и файл не прикреплён — данные не учитываются (индикатор без данных).' })
    : null;
  // незаполненное поле (кроме необязательных) — подсвечивается, если включена «Подсветка пустых полей»
  const emptyCls = !filled && def.placeholder !== 'необязательно' && !def.optional && !def.auto ? ' is-empty' : '';

  let control;
  if (locked) {
    const shown = filled ? (isNumT ? fmtInput(value, money) : String(value)) : '';
    control = (
      <div className="inp-wrap">
        <input id={id} className="inp locked" disabled value={shown} placeholder={bare ? 'не нужно' : 'не нужно для подсектора'} title={locked}
          aria-label={bare ? def.label : undefined} />
        <span className="lock-ic" aria-hidden="true"><Icon name="lock" size={13} /></span>
      </div>
    );
  } else if (isNumT && def.auto) {
    // значение подставлено программой (например, рыночная ставка из таблицы кредитов): только для чтения
    control = (
      <div className="inp-wrap">
        <input id={id} className="inp num filled auto" readOnly value={fmtInput(def.auto.value, money)} title={def.auto.note}
          style={unitSel ? { paddingRight: 80 } : unit ? { paddingRight: 16 + unit.length * 6.6 } : undefined} aria-label={bare ? def.label : undefined} />
        {unit && <span className="unit">{unit}</span>}
      </div>
    );
  } else if (isNumT) {
    // def.suggest: значение, которое программа берёт сама (calc) или предлагает подставить (offer), пока поле пустое
    const sg = def.suggest && !filled && isN(def.suggest.value) ? def.suggest : null;
    const showCalc = sg && sg.calc && !focus;
    const shown = focus ? text : showCalc ? fmtInput(sg.value, money) : fmtInput(value, money);
    const sgCls = showCalc ? ' sugg-calc' : '';
    control = (
      <div className="inp-wrap">
        {/* пометка «авто» / «подсказка» — на рамке поля, чтобы поля не сдвигались, когда она появляется */}
        {sg && sg.short && <span className={'inp-tag ' + (sg.calc ? 'auto' : 'sugg')} title={sg.note}>{sg.short}</span>}
        {sg && !sg.calc && !focus && <button type="button" className="sugg-btn" title={sg.note} onMouseDown={(e) => e.preventDefault()} onClick={() => onChange(sg.value)}>↵ {fmtInput(sg.value, money)}</button>}
        <input id={id} title={sg ? sg.note : undefined} className={'inp num' + (filled ? ' filled' : '') + (sg && sg.calc ? '' : emptyCls) + sgCls + (invalid ? ' err' : '')}
          style={unitSel ? { paddingRight: 80 } : unit ? { paddingRight: 16 + unit.length * 6.6 } : undefined} aria-label={bare ? def.label : undefined}
          inputMode="decimal" autoComplete="off" placeholder={sg && !sg.calc ? '' : placeholder ?? (def.placeholder || 'введите число')} value={shown}
          onFocus={() => { setFocus(true); setText(fmtInput(value, money)); }}
          onChange={(e) => { setText(e.target.value); onChange(e.target.value); }}
          onBlur={() => { setFocus(false); const x = parseNum(text); if (x !== null) onChange(x); else if (text.trim() === '') onChange(null); }} />
        {unitSel ? (
          <select className="usel" aria-label="Единица измерения" title="Единица измерения: программа переведёт в единицу шкалы" value={unitSel.options.some((o) => o.value === unitSel.value) ? unitSel.value : unitSel.options[0].value}
            onChange={(e) => unitSel.onChange(e.target.value === unitSel.options[0].value ? null : e.target.value)}>
            {unitSel.options.map((o) => <option key={o.value} value={o.value} title={o.note || undefined}>{o.label}</option>)}
          </select>
        ) : unit && <span className="unit">{unit}</span>}
      </div>
    );
  } else if (def.type === 'text' || def.type === 'source' || def.type === 'date') {
    const ph = placeholder ?? (def.placeholder || (def.type === 'source' ? 'документ: название, №, дата' : def.type === 'date' ? 'ДД.ММ.ГГГГ' : ''));
    const badDate = def.type === 'date' && typeof value === 'string' && value.trim() !== '' && !/^\s*\d{1,2}\.\d{1,2}\.\d{4}\s*$/.test(value);
    const short = def.min_len && typeof value === 'string' && value.trim() !== '' && value.trim().length < def.min_len;
    control = def.multi
      ? <><textarea id={id} rows={3} className={'inp inp-multi' + (filled ? ' filled' : '') + emptyCls + (short ? ' err' : '')} placeholder={ph || 'Факты, даты, суммы; документы: название, №, дата'} value={value ?? ''}
          aria-label={bare ? def.label : undefined} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)} onChange={(e) => onChange(e.target.value)} />
        {def.min_len ? <div className={'small ' + (short || !filled ? 'warn-t' : 'muted')}>{(typeof value === 'string' ? value.trim().length : 0)} из {def.min_len} знаков минимум{short || !filled ? ' — пока корректировка не применяется' : ''}</div> : null}</>
      : <input id={id} className={'inp' + (filled ? ' filled' : '') + emptyCls + (badDate || warn ? ' err' : '') + (def.type === 'source' ? ' src-inp' : '')} placeholder={ph} value={value ?? ''}
      aria-label={bare ? def.label : undefined} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)} onChange={(e) => onChange(e.target.value)} />;
    if (def.type === 'source' && docs) {
      // несколько источников: каждая строка — свой документ (название, №, дата) и свои файлы; в данных — строки через перевод строки
      const list = (docs.docs && docs.docs[def.key]) || [];
      const lines = srcLines(value);
      const setLine = (i, t) => { const nx = [...lines]; nx[i] = t; onChange(nx.join('\n')); };
      const addLine = () => { onChange([...lines, ''].join('\n')); setTimeout(() => { const el = document.getElementById(id + '__' + lines.length); if (el) el.focus(); }, 30); };
      const delLine = (i) => { docs.dropLine && docs.dropLine(def.key, i); const nx = lines.filter((_, j) => j !== i); onChange(nx.join('\n')); };
      const lineDocs = (i) => list.filter((m) => (m.line || 0) === i || (i === lines.length - 1 && (m.line || 0) >= lines.length));
      control = (
        <div className="src-wrap" {...dropProps(docs, def.key, lines.length - 1)}>
          {lines.map((ln, i) => {
            const ld = lineDocs(i);
            const lid = i === 0 ? id : id + '__' + i;
            return (
              <div key={i} className={'src-row' + (docs.readOnly ? '' : ' has-clip') + (ld.length ? ' has-docs' : '') + (lines.length > 1 ? ' multi' : '')}>
                <input id={lid} className={'inp src-inp' + (ln.trim() ? ' filled' : '') + (i === 0 ? emptyCls : '')} placeholder={i === 0 ? ph : 'ещё документ: название, №, дата'} value={ln}
                  aria-label={def.label + (i ? ` (источник ${i + 1})` : '')} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)} onChange={(e) => setLine(i, e.target.value)} readOnly={docs.readOnly} />
                <AttachButton k={def.key} label={def.label} line={i} /><DocsPop k={def.key} list={ld} />
                {lines.length > 1 && !docs.readOnly && <button type="button" className="src-del" title="Убрать этот источник (его файлы открепятся)" aria-label={'Убрать источник ' + (i + 1)} onClick={() => delLine(i)}>×</button>}
              </div>
            );
          })}
          {!docs.readOnly && <button type="button" className="src-add" onClick={addLine} title="Добавить ещё один документ-источник со своими файлами">+ Добавить источник</button>}
        </div>
      );
    }
  } else if (def.type === 'months') {
    // месяцы (например, сезонной остановки): 12 переключателей; значение — «6,7,8»
    const sel = parseMonths(value);
    const toggle = (m) => { const nx = sel.includes(m) ? sel.filter((x) => x !== m) : [...sel, m].sort((x, y) => x - y); onChange(nx.length ? nx.join(',') : null); };
    control = (
      <div id={id} className="months-pick" role="group" aria-label={def.label} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)}>
        {MONTH_SHORT.map((nm, i) => (
          <button key={i} type="button" className={'mchip' + (sel.includes(i + 1) ? ' on' : '')} aria-pressed={sel.includes(i + 1)} onClick={() => toggle(i + 1)}>{nm}</button>
        ))}
      </div>
    );
  } else if (def.type === 'select') {
    const opts = def.options || [];
    const cur = value === null || value === undefined ? '' : String(value);
    const has = opts.some((o) => String(o.value) === cur);
    control = (
      <select id={id} className={'inp' + (has && cur !== '' ? ' filled' : (def.optional ? '' : ' is-empty'))} value={has ? cur : ''} onFocus={() => setFocus(true)} onBlur={() => setFocus(false)}
        aria-label={bare ? def.label : undefined} onChange={(e) => onChange(e.target.value)}>
        {!has && cur === '' && !opts.some((o) => o.value === '') && <option value="">— выберите —</option>}
        {opts.map((o) => <option key={String(o.value)} value={String(o.value)}>{o.label}</option>)}
      </select>
    );
  } else if (def.type === 'bool') {
    return (
      <div className={'field field-bool ' + className + (def.parent ? ' child' : '') + (def.imp ? ' is-imp' : '') + (highlight ? ' hl-search' : '')} onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}>
        <div onFocus={() => setFocus(true)} onBlur={() => setFocus(false)}>
          <Toggle id={id} value={!!value} onChange={onChange} label={<LabelText def={def} num={num} refNote={refNote} />} />
        </div>
        {showHint && <HintBox def={def} extra={extra} refNote={refNote} scale={scale} />}
      </div>
    );
  }
  if (bare) {
    return (
      <div className={'field bare ' + className + (highlight ? ' hl-search' : '')} onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}>
        {control}
        {showHint && <HintBox def={def} extra={extra} title={def.label} />}
      </div>
    );
  }
  return (
    <div className={'field ' + className + (def.parent ? ' child' : '') + (def.imp ? ' is-imp' : '') + (highlight ? ' hl-search' : '')} onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}>
      <label htmlFor={id} className="lbl"><LabelText def={def} num={num} refNote={refNote} imp={imp} /></label>
      {control}
      {below}
      {showHint && <HintBox def={def} extra={extra} refNote={refNote} scale={scale} imp={imp} />}
    </div>
  );
}

// Подсветка пустых полей: включена по умолчанию, выбор запоминается в браузере
const LS_HL_EMPTY = 'kg-hl-empty';
export function useHlEmpty() {
  const [on, setOn] = useState(() => { try { return localStorage.getItem(LS_HL_EMPTY) !== '0'; } catch (e) { return true; } });
  const set = (v) => { setOn(v); try { localStorage.setItem(LS_HL_EMPTY, v ? '1' : '0'); } catch (e) { /* */ } };
  return [on, set];
}

// Переключатель подсветки, счётчик пустых полей на экране и переход к следующему пустому полю
export function EmptyFieldsBar({ on, setOn, scope, deps }) {
  const [n, setN] = useState(0);
  useEffect(() => {
    const el = scope.current;
    if (!el) return;
    const count = () => setN(el.querySelectorAll('.inp.is-empty').length);
    count();
    const mo = new MutationObserver(count);
    mo.observe(el, { subtree: true, childList: true, attributes: true, attributeFilter: ['class'] });
    return () => mo.disconnect();
  }, [scope, deps]);
  const next = () => {
    const el = scope.current;
    if (!el) return;
    const list = Array.from(el.querySelectorAll('.inp.is-empty'));
    if (!list.length) return;
    const cur = document.activeElement;
    let i = list.indexOf(cur);
    if (i < 0) {
      const y = cur && cur.getBoundingClientRect ? cur.getBoundingClientRect().top : -Infinity;
      i = list.findIndex((x) => x.getBoundingClientRect().top > y) - 1;
    }
    const t = list[(i + 1) % list.length];
    t.scrollIntoView({ behavior: 'smooth', block: 'center' });
    setTimeout(() => t.focus({ preventScroll: true }), 250);
  };
  return (
    <span className="empty-bar">
      <label className="empty-toggle" title="Незаполненные поля выделяются розовым фоном и пунктирной рамкой. Пустое поле индикатора считается «нет данных» (12 баллов).">
        <input type="checkbox" id="hl-empty-toggle" checked={on} onChange={(e) => setOn(e.target.checked)} />
        <span>Подсветить пустые поля</span>
      </label>
      {on && <span className={'chip ' + (n ? 'orange' : 'green')} id="empty-count" title="Считаются поля в раскрытых разделах">{n ? `пустых на экране: ${n}` : 'пустых полей на экране нет'}</span>}
      {on && n > 0 && <button className="btn sm" id="empty-next" onClick={next}><Icon name="arrow" size={14} />Следующее пустое</button>}
    </span>
  );
}

export function useTooltip() {
  const [tip, setTip] = useState(null);
  const node = tip ? (
    <div className="tooltip" style={{ left: Math.min(tip.x + 14, window.innerWidth - 320), top: tip.y + 14 }}>{tip.content}</div>
  ) : null;
  return [node, (e, content) => setTip({ x: e.clientX, y: e.clientY, content }), () => setTip(null)];
}

export function useOutside(ref, fn) {
  useEffect(() => {
    const h = (e) => { if (ref.current && !ref.current.contains(e.target)) fn(); };
    document.addEventListener('mousedown', h);
    return () => document.removeEventListener('mousedown', h);
  }, [ref, fn]);
}

export function Menu({ label, children, icon, id, cls = '', wide, title, caret = true }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);
  useOutside(ref, () => setOpen(false));
  useEffect(() => {
    if (!open) return undefined;
    const h = (e) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('keydown', h);
    return () => document.removeEventListener('keydown', h);
  }, [open]);
  return (
    <div className={'menu' + (open ? ' open' : '')} ref={ref}>
      <button id={id} className={'btn ' + cls} onClick={() => setOpen(!open)} title={title} aria-haspopup="menu" aria-expanded={open}>
        {icon && <Icon name={icon} size={16} />}{label}{caret && <span className="caret" aria-hidden="true">▾</span>}
      </button>
      {open && <div className={'menu-pop' + (wide ? ' wide' : '')} role="menu" onClick={(e) => { if (e.target.closest('button')) setOpen(false); }}>{children}</div>}
    </div>
  );
}
// раздел выпадающего меню: заголовок и пункты
export function MenuSec({ title, children }) {
  return <div className="menu-sec"><div className="menu-sec-h">{title}</div>{children}</div>;
}
// пункт меню: значок, название и пояснение
export function MenuItem({ id, icon, onClick, children, hint }) {
  return (
    <button id={id} role="menuitem" onClick={onClick}>
      {icon && <span className="mi-ic"><Icon name={icon} size={16} /></span>}
      <span className="mi-t">{children}{hint && <small>{hint}</small>}</span>
    </button>
  );
}

export function Modal({ title, children, onClose, actions, wide }) {
  useEffect(() => {
    const h = (e) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', h);
    return () => document.removeEventListener('keydown', h);
  }, [onClose]);
  return (
    <div className="modal-back" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className={'modal card' + (wide ? ' wide' : '')} role="dialog" aria-modal="true" aria-label={title}>
        <div className="card-h"><h3>{title}</h3><button className="icon-btn" style={{ marginLeft: 'auto' }} onClick={onClose} aria-label="Закрыть">✕</button></div>
        <div className="card-b">{children}</div>
        {actions && <div className="modal-f">{actions}</div>}
      </div>
    </div>
  );
}

export function PdfButton({ id, target, file, label, primary }) {
  const [busy, setBusy] = useState(null);
  const run = async () => {
    if (busy || !target.current) return;
    setBusy('…');
    try {
      const { saveElementPdf } = await import('./pdf.js');
      await saveElementPdf(target.current, file, { pageLabel: (n, m) => tr(`Стр. ${n} из ${m}`), onProgress: (n, m) => setBusy(`${n} / ${m}`) });
    } catch (e) {
      alert(tr('Не удалось сохранить PDF: ') + (e && e.message ? e.message : e));
    } finally { setBusy(null); }
  };
  return <button id={id} className={'btn' + (primary ? ' primary' : '')} onClick={run} disabled={!!busy}><Icon name="download" size={16} />{busy ? tr('Готовится PDF… ') + busy : label}</button>;
}
