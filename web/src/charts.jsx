import React, { useState } from 'react';
import { num, isN } from './format.js';
import { useTooltip } from './ui.jsx';
import { cfg } from './engine.js';

// Вклад блоков в итоговый балл — одна величина, один оттенок (горизонтальные полосы)
export function BlockBars({ blocks, total }) {
  const [tipNode, show, hide] = useTooltip();
  const max = Math.max(0.0001, ...blocks.map((b) => (isN(b.weighted) ? b.weighted : 0)));
  return (
    <div className="hbars" onMouseLeave={hide}>
      {blocks.map((b) => (
        <div key={b.id} className="hbar" onMouseMove={(e) => show(e, (
          <div>
            <b>{b.name}</b>
            <div>Вес блока: {num(b.weight, 0)}%</div>
            <div>Средний балл: {isN(b.avg_score) ? num(b.avg_score, 2) + ' (' + b.category + ')' : 'не заполнен'}</div>
            <div>Вклад в итог: {isN(b.weighted) ? num(b.weighted, 3) : '—'}{isN(total) && isN(b.weighted) ? ` (${num((b.weighted / total) * 100, 0)}%)` : ''}</div>
          </div>
        ))}>
          <span className="t">{b.short || b.name}</span>
          <div className="track"><div className="fill" style={{ width: (isN(b.weighted) ? (b.weighted / max) * 100 : 0) + '%' }} /></div>
          <span className="v">{isN(b.weighted) ? num(b.weighted, 2) : '—'}</span>
        </div>
      ))}
      {tipNode}
    </div>
  );
}

// Линия балла модели по сценариям: «сейчас → 12 → 18 мес.». Ось Y одна (балл), инвертирована: вверху лучше.
export function ForecastChart({ current, scenarios, scale }) {
  const [hoverX, setHoverX] = useState(null);
  const [tipNode, show, hide] = useTooltip();
  const W = 640, H = 300, L = 66, R = 104, T = 18, B = 34;
  const keys = [['base', 'var(--series-1)'], ['stress', 'var(--series-2)'], ['optimistic', 'var(--series-3)']];
  const xs = [0, 12, 18];
  const vals = [current];
  for (const [k] of keys) for (const h of ['12', '18']) { const t = scenarios[k].points[h].total; if (isN(t)) vals.push(t); }
  let lo = Math.floor(Math.min(...vals) - 0.6), hi = Math.ceil(Math.max(...vals) + 0.6);
  lo = Math.max(0.5, lo); hi = Math.min(20.5, hi);
  if (hi - lo < 3) { hi = Math.min(20.5, lo + 3); }
  const xPos = (m) => L + (m / 18) * (W - L - R);
  const yPos = (s) => T + ((s - lo) / (hi - lo)) * (H - T - B);
  const bands = scale.filter((r) => r.upper !== null && r.upper > lo && r.upper < hi);
  const series = keys.map(([k, color]) => ({
    k, color, name: scenarios[k].name,
    pts: [[0, current], [12, scenarios[k].points['12'].total], [18, scenarios[k].points['18'].total]].filter((p) => isN(p[1])),
    fin: [null, scenarios[k].points['12'].final_rating, scenarios[k].points['18'].final_rating],
  }));
  // прямые подписи справа с разведением по вертикали
  const ends = series.map((s) => ({ name: s.name, color: s.color, y: yPos(s.pts[s.pts.length - 1][1]) })).sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
  const onMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const px = ((e.clientX - rect.left) / rect.width) * W;
    let best = 0, bd = 1e9;
    for (const m of xs) { const d = Math.abs(xPos(m) - px); if (d < bd) { bd = d; best = m; } }
    setHoverX(best);
    const idx = xs.indexOf(best);
    show(e, (
      <div>
        <b>{best === 0 ? 'Сейчас' : best + ' мес.'}</b>
        {best === 0 ? <div>Текущий балл: {num(current, 2)}</div> : series.map((s) => {
          const p = s.pts.find((q) => q[0] === best);
          const fr = s.fin[idx];
          return (
            <div key={s.k} className="tt-row"><i className="sw" style={{ background: s.color }} />{s.name}: {p ? num(p[1], 2) : '—'}{fr ? ` · ${fr.national}` : ''}</div>
          );
        })}
      </div>
    ));
  };
  return (
    <div>
      <div className="legend" style={{ marginBottom: 6 }}>
        {series.map((s) => <span key={s.k}><i style={{ background: s.color }} />{s.name}</span>)}
        <span className="muted">меньше балл — выше рейтинг</span>
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="Прогноз балла модели по сценариям"
        onMouseMove={onMove} onMouseLeave={() => { setHoverX(null); hide(); }} style={{ display: 'block' }}>
        {bands.map((r) => (
          <g key={r.internal}>
            <line x1={L} x2={W - R} y1={yPos(r.upper)} y2={yPos(r.upper)} stroke="var(--border)" strokeWidth="1" />
          </g>
        ))}
        {scale.map((r, i) => {
          const up = r.upper ?? 21, low = i > 0 ? scale[i - 1].upper : 0.5;
          const mid = (Math.max(low, lo) + Math.min(up, hi)) / 2;
          if (up <= lo || low >= hi || Math.min(up, hi) - Math.max(low, lo) < 0.45) return null;
          return <text key={'b' + i} x={L - 8} y={yPos(mid) + 4} textAnchor="end" fontSize="10.5" fill="var(--muted)">{r.national}</text>;
        })}
        {xs.map((m) => (
          <g key={m}>
            <line x1={xPos(m)} x2={xPos(m)} y1={T} y2={H - B} stroke={hoverX === m ? 'var(--text-2)' : 'var(--border)'} strokeDasharray={hoverX === m ? '' : '3 4'} />
            <text x={xPos(m)} y={H - 12} textAnchor="middle" fontSize="11.5" fill="var(--text-2)">{m === 0 ? 'Сейчас' : m + ' мес.'}</text>
          </g>
        ))}
        {series.map((s) => (
          <g key={s.k}>
            <polyline points={s.pts.map((p) => `${xPos(p[0])},${yPos(p[1])}`).join(' ')} fill="none" stroke={s.color} strokeWidth="2" strokeLinejoin="round" />
            {s.pts.map((p) => <circle key={p[0]} cx={xPos(p[0])} cy={yPos(p[1])} r="4.5" fill={s.color} stroke="var(--surface)" strokeWidth="2" />)}
          </g>
        ))}
        {ends.map((e) => <text key={e.name} x={xPos(18) + 12} y={e.y + 4} fontSize="11.5" fontWeight="500" fill="var(--text-2)">{e.name}</text>)}
      </svg>
      {tipNode}
    </div>
  );
}

const ZONES = (i) => (i <= 6 ? 'good' : i <= 9 ? 'ok' : i <= 12 ? 'mid' : i <= 15 ? 'weak' : 'bad');
export function ScaleStrip({ scale, finalIdx, scIdx }) {
  return (
    <div>
      <div className="scale" aria-label="Положение на шкале рейтинга">
        {scale.map((r, i) => (
          <i key={i} title={`${r.internal} / ${r.national}`} className={'zone-' + ZONES(i) + (i === finalIdx ? ' cur' : '') + (i === scIdx && scIdx !== finalIdx ? ' sc' : '')} />
        ))}
      </div>
      <div className="scale-l" style={{ display: 'grid', gridTemplateColumns: 'repeat(21, 1fr)' }}>
        <span style={{ gridColumn: '1 / 5' }}>kgAAA</span>
        <span style={{ gridColumn: '9 / 14' }}>kgBBB−</span>
        <span style={{ gridColumn: '15 / 19' }}>kgB−</span>
        <span style={{ gridColumn: '19 / 22', textAlign: 'right' }}>kgC</span>
      </div>
    </div>
  );
}

// Сценарии (правая панель «Прогноз и стресс»): x — годы (факт) и прогнозные 12 месяцев, y — значение показателя.
// Три линии своими цветами: базовый (факт по годам, дальше без изменений), прогноз и стресс (худший сценарий) — от последнего факта.
function niceTicks(lo, hi, n = 5) {
  const span = hi - lo || Math.abs(hi) || 1;
  const raw = span / n;
  const p = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].map((k) => k * p).find((x) => x >= raw) || 10 * p;
  const a = Math.floor(lo / step) * step, b = Math.ceil(hi / step) * step;
  const out = [];
  for (let v = a; v <= b + step / 2; v += step) out.push(Math.round(v / step) * step);
  return out;
}
export function ScenarioChart({ labels, base, branches, unit, fmt }) {
  const [hoverI, setHoverI] = useState(null);
  const [tipNode, show, hide] = useTooltip();
  const n = labels.length;
  const W = 360, H = 270, L = 40, R = 66, T = 22, B = 30;
  const vals = [...base.values, ...branches.map((b) => b.value)].filter(isN);
  if (n < 2 || !vals.length) return null;
  const ticks = niceTicks(Math.min(0, ...vals), Math.max(...vals));
  const lo = ticks[0], hi = ticks[ticks.length - 1];
  const xPos = (i) => L + (i / (n - 1)) * (W - L - R);
  const yPos = (v) => T + (1 - (v - lo) / (hi - lo || 1)) * (H - T - B);
  const last = n - 2; // последний фактический год
  const series = [
    { k: 'base', name: base.name, color: base.color, pts: base.values.map((v, i) => [i, v]).filter((p) => isN(p[1])) },
    ...branches.filter((b) => isN(b.value) && isN(base.values[last])).map((b) => ({ k: b.k, name: b.name, color: b.color, pts: [[last, base.values[last]], [n - 1, b.value]] })),
  ];
  // подписи названий у правого края: разводятся, чтобы не налезали
  const ends = series.map((s) => ({ k: s.k, name: s.name, color: s.color, y: yPos(s.pts[s.pts.length - 1][1]) })).sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 24) ends[i].y = ends[i - 1].y + 24;
  const valAt = (s, i) => { const p = s.pts.find((q) => q[0] === i); return p ? p[1] : null; };
  const onMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const px = ((e.clientX - rect.left) / rect.width) * W;
    let best = 0, bd = 1e9;
    for (let i = 0; i < n; i++) { const d = Math.abs(xPos(i) - px); if (d < bd) { bd = d; best = i; } }
    setHoverI(best);
    show(e, (
      <div>
        <b>{labels[best]}</b>
        {series.map((s) => { const v = valAt(s, best); return v === null ? null : <div key={s.k} className="tt-row"><i className="sw" style={{ background: s.color }} />{s.name}: {fmt(v)} {unit}</div>; })}
      </div>
    ));
  };
  return (
    <div className="scn-chart">
      <div className="legend" style={{ marginBottom: 4 }}>
        {series.map((s) => <span key={s.k}><i style={{ background: s.color }} />{s.name}</span>)}
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label={'Сценарии: ' + series.map((s) => s.name).join(', ')}
        onMouseMove={onMove} onMouseLeave={() => { setHoverI(null); hide(); }} style={{ display: 'block' }}>
        {ticks.map((t) => (
          <g key={t}>
            <line x1={L} x2={W - R + 6} y1={yPos(t)} y2={yPos(t)} stroke={t === 0 ? 'var(--border-strong)' : 'var(--border)'} strokeWidth="1" />
            <text x={L - 6} y={yPos(t) + 3.5} textAnchor="end" fontSize="10" fill="var(--muted)">{num(t, Number.isInteger(t) ? 0 : 1)}</text>
          </g>
        ))}
        {/* зона прогноза */}
        <rect x={xPos(last)} y={T} width={xPos(n - 1) - xPos(last)} height={H - T - B} fill="var(--surface-2)" opacity="0.7" />
        {labels.map((lb, i) => (
          <g key={i}>
            {hoverI === i && <line x1={xPos(i)} x2={xPos(i)} y1={T} y2={H - B} stroke="var(--text-2)" strokeWidth="1" />}
            <text x={xPos(i)} y={H - 10} textAnchor="middle" fontSize="10.5" fill="var(--text-2)" fontWeight={i === n - 1 ? 600 : 400}>{lb}</text>
          </g>
        ))}
        {series.map((s) => (
          <g key={s.k}>
            <polyline points={s.pts.map((p) => `${xPos(p[0])},${yPos(p[1])}`).join(' ')} fill="none" stroke={s.color} strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round"
              />
            {s.pts.filter((p) => s.k === 'base' || p[0] === n - 1).map((p) => (
              <circle key={p[0]} cx={xPos(p[0])} cy={yPos(p[1])} r={hoverI === p[0] ? 5.5 : 4.5} fill={s.color} stroke="var(--surface)" strokeWidth="2" />
            ))}
          </g>
        ))}
        {/* значения у точек базовой линии (факт) и у концов прогноза и стресса */}
        {series[0].pts.filter((p) => p[0] < n - 1).map((p) => (
          <text key={'v' + p[0]} x={xPos(p[0])} y={yPos(p[1]) - 9} textAnchor="middle" fontSize="10" fill="var(--text-2)">{fmt(p[1])}</text>
        ))}
        {ends.map((e) => {
          const s = series.find((x) => x.k === e.k);
          const v = s.pts[s.pts.length - 1][1];
          return (
            <g key={e.k}>
              <text x={xPos(n - 1) + 9} y={e.y + 4} fontSize="10.5" fontWeight="600" fill="var(--text)">{fmt(v)}</text>
              <text x={xPos(n - 1) + 9} y={e.y + 14} fontSize="9.5" fill="var(--muted)">{e.name.charAt(0).toLowerCase() + e.name.slice(1)}</text>
            </g>
          );
        })}
      </svg>
      {tipNode}
    </div>
  );
}

// Ряд EBITDA для графика сценариев: годы факта (от старого к новому) и прогнозные 12 месяцев
export function scenarioSeries(result, form) {
  const b4 = result && result.b4;
  if (!b4 || !b4.fc || result.status === 'error') return null;
  const ser = (result.series || []).filter((y) => isN(y.ebitda)).slice().sort((a, b) => b.year - a.year);
  if (!ser.length) return null;
  const ry = Number(form.report_year);
  const labels = ser.map((y) => (Number.isFinite(ry) && ry > 1990 ? String(ry - y.year) : cfg.year_labels[y.year])).concat(['+12 мес.']);
  const base = ser.map((y) => y.ebitda / 1e6);
  base.push(base[base.length - 1]);
  const w = result.stress && result.stress.worst ? b4.stress.find((x) => x.id === result.stress.worst.id) : null;
  return { labels, base, fc: isN(b4.fc.E) ? b4.fc.E / 1e6 : null, st: w && isN(w.E) ? w.E / 1e6 : null, sid: w ? w.id : '' };
}
// График сценариев с пояснением (вкладка «Прогноз и стресс» и отчёт для комитета)
export function ScenarioBlock({ scn, result }) {
  return (
    <>
      <ScenarioChart labels={scn.labels} unit="млн сом" fmt={(v) => num(v, Math.abs(v) >= 100 ? 0 : 1)}
        base={{ name: 'Базовый', color: 'var(--series-1)', values: scn.base }}
        branches={[
          { k: 'fc', name: 'Прогноз', color: 'var(--series-3)', value: scn.fc },
          { k: 'stress', name: 'Стресс' + (scn.sid ? ' ' + scn.sid : ''), color: 'var(--series-2)', value: scn.st },
        ]} />
      <div className="small muted" style={{ marginTop: 4 }}>Факт по годам и следующие 12 месяцев (выделены фоном). Базовый — EBITDA без изменений; прогноз — базовый сценарий на 12 месяцев; стресс — худший из сценариев С1–С4. Оценки: текущая {result.rating.national}, прогнозная {result.forecast.rating.national}, стрессовая {result.stress.worst ? result.stress.worst.rating.national : '—'}.</div>
    </>
  );
}
