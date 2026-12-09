// Сохранение отчёта для комитета и аналитической записки в PDF (без интернета).
// Документ копируется во внеэкранный блок шириной печатной области A4, делится на страницы по тем же правилам,
// что и при печати (раздел не разрывается, если помещается; длинные разделы и таблицы делятся по строкам;
// заголовок остаётся со своим содержанием), каждая страница рисуется в картинку и добавляется в PDF.
import html2canvas from 'html2canvas';
import { jsPDF } from 'jspdf';

const PAGE = { w: 210, h: 297, ml: 20, mr: 15, mt: 18, mb: 18 };
const MM2PX = 96 / 25.4;

function collectUnits(root, H) {
  const top0 = root.getBoundingClientRect().top;
  const rect = (el) => { const r = el.getBoundingClientRect(); return { top: r.top - top0, bottom: r.bottom - top0 }; };
  const out = [];
  const flowable = (el) => el.matches('.rep-sec.flow, .memo-block.flow, table.tbl-flow');
  const walk = (el) => {
    const r = rect(el);
    if (r.bottom - r.top <= 0.5) return;
    const tall = r.bottom - r.top > H;
    if (el.tagName === 'TABLE' && (flowable(el) || tall)) {
      el.querySelectorAll(':scope > thead > tr, :scope > tbody > tr, :scope > tr, :scope > tfoot > tr').forEach((tr) => {
        const q = rect(tr);
        if (q.bottom - q.top > 0.5) out.push({ ...q, head: tr.parentElement && tr.parentElement.tagName === 'THEAD' });
      });
      return;
    }
    if ((flowable(el) || tall) && el.children.length) {
      Array.from(el.children).forEach(walk);
      return;
    }
    out.push({ ...r, head: /^H[1-6]$/.test(el.tagName) });
  };
  Array.from(root.children).forEach(walk);
  out.sort((a, b) => a.top - b.top);
  // заголовок (и шапка таблицы) держится со следующим блоком
  const merged = [];
  for (let i = 0; i < out.length; i++) {
    let u = { ...out[i] };
    while (u.head && i + 1 < out.length) {
      const n = out[++i];
      u = { top: u.top, bottom: Math.max(u.bottom, n.bottom), head: n.head };
    }
    merged.push(u);
  }
  return merged;
}

function paginate(units, H, total) {
  const pages = [];
  let start = 0;
  for (const u of units) {
    if (u.bottom - start <= H) continue;
    if (u.top > start + 1) { pages.push([start, u.top]); start = u.top; }
    while (u.bottom - start > H) { pages.push([start, start + H]); start += H; }
  }
  if (total - start > 1 || !pages.length) pages.push([start, Math.max(total, start + 1)]);
  return pages;
}

function footerImage(text) {
  const c = document.createElement('canvas');
  c.width = 600; c.height = 40;
  const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
  g.fillStyle = '#555'; g.font = '26px "Times New Roman", Times, serif'; g.textAlign = 'right'; g.textBaseline = 'middle';
  g.fillText(text, c.width - 2, c.height / 2);
  return c.toDataURL('image/png');
}

export async function saveElementPdf(srcEl, filename, { pageLabel = (n, m) => `Стр. ${n} из ${m}`, onProgress } = {}) {
  const cw = PAGE.w - PAGE.ml - PAGE.mr;
  const chh = PAGE.h - PAGE.mt - PAGE.mb;
  const W = Math.round(cw * MM2PX);
  const H = Math.floor(chh * MM2PX);
  const host = document.createElement('div');
  host.className = 'pdf-host';
  host.style.cssText = `position:absolute;left:0;top:0;width:${W}px;background:#fff;z-index:-1000;pointer-events:none`;
  const clone = srcEl.cloneNode(true);
  host.appendChild(clone);
  document.body.appendChild(host);
  try {
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    await new Promise((r) => requestAnimationFrame(() => r()));
    const root = clone.matches('.report') ? clone : clone.querySelector('.report') || clone;
    const total = root.getBoundingClientRect().height;
    const pages = paginate(collectUnits(root, H), H, total);
    const pdf = new jsPDF({ unit: 'mm', format: 'a4', compress: true });
    const box = root.getBoundingClientRect();
    const x0 = box.left + window.scrollX;
    const y0 = box.top + window.scrollY;
    for (let i = 0; i < pages.length; i++) {
      if (onProgress) onProgress(i + 1, pages.length);
      const [a, b] = pages[i];
      const h = Math.max(1, Math.ceil(b - a));
      const canvas = await html2canvas(root, { x: x0, y: y0 + a, width: W, height: h, scale: 2, backgroundColor: '#ffffff', logging: false, useCORS: true, windowWidth: Math.max(W, document.documentElement.clientWidth) });
      if (i > 0) pdf.addPage('a4', 'portrait');
      pdf.addImage(canvas.toDataURL('image/jpeg', 0.88), 'JPEG', PAGE.ml, PAGE.mt, cw, (h / W) * cw, undefined, 'FAST');
      pdf.addImage(footerImage(pageLabel(i + 1, pages.length)), 'PNG', PAGE.w - PAGE.mr - 60, PAGE.h - PAGE.mb + 6, 60, 4);
    }
    pdf.save(filename);
    return pages.length;
  } finally {
    host.remove();
  }
}
