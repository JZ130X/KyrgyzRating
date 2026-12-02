# Скриншоты для руководства пользователя: экраны программы с пронумерованными метками
import asyncio, os, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML = 'file://' + os.path.abspath(os.path.join(ROOT, '..', 'web', 'dist', 'index.html'))
OUT = os.path.join(ROOT, 'img')
os.makedirs(OUT, exist_ok=True)
W = 1680
ONLY = set(sys.argv[1:])

ANN_JS = r"""
(items) => {
  let L = document.getElementById('ann-layer');
  if (L) L.remove();
  L = document.createElement('div'); L.id = 'ann-layer';
  L.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;z-index:99999;pointer-events:none';
  document.body.appendChild(L);
  const sx = window.scrollX, sy = window.scrollY;
  for (const it of items) {
    const x = it.x + sx, y = it.y + sy;
    if (it.box) {
      const b = document.createElement('div');
      b.style.cssText = `position:absolute;left:${x - 3}px;top:${y - 3}px;width:${it.width + 6}px;height:${it.height + 6}px;border:2px solid #E11D48;border-radius:9px;box-sizing:border-box`;
      L.appendChild(b);
    }
    const s = 24; let bx, by;
    switch (it.at) {
      case 'tr': bx = x + it.width - s + 8; by = y - 10; break;
      case 'l': bx = x - s - 6; by = y + it.height / 2 - s / 2; break;
      case 'r': bx = x + it.width + 6; by = y + it.height / 2 - s / 2; break;
      case 'in': bx = x + 4; by = y + 4; break;
      case 'ir': bx = x + it.width - s - 4; by = y + it.height / 2 - s / 2; break;
      case 'bl': bx = x - 10; by = y + it.height - s + 10; break;
      default: bx = x - 10; by = y - 10;
    }
    const d = document.createElement('div');
    d.textContent = it.n;
    d.style.cssText = `position:absolute;left:${bx}px;top:${by}px;min-width:${s}px;height:${s}px;padding:0 5px;box-sizing:border-box;border-radius:${s}px;background:#E11D48;color:#fff;font:700 13px/24px Inter,Arial,sans-serif;text-align:center;box-shadow:0 0 0 2px #fff,0 2px 6px rgba(0,0,0,.35)`;
    L.appendChild(d);
  }
}
"""


async def mark(pg, specs):
    items = []
    for s in specs:
        loc = s['loc']
        if await loc.count() == 0:
            print('  ! нет элемента для метки', s['n'])
            continue
        bb = await loc.first.bounding_box()
        if not bb:
            print('  ! нет элемента для метки', s['n'])
            continue
        items.append({**bb, 'n': str(s['n']), 'box': s.get('box', True), 'at': s.get('at', 'tl')})
    await pg.evaluate(ANN_JS, items)


async def unmark(pg):
    await pg.evaluate("() => { const L = document.getElementById('ann-layer'); if (L) L.remove(); }")


async def shot(pg, name, locs, pad=16, pad_top=None, extra_h=0, extra_w=0):
    if not isinstance(locs, list):
        locs = [locs]
    bbs = [await l.first.bounding_box() for l in locs if await l.count()]
    bbs = [b for b in bbs if b]
    x0 = min(b['x'] for b in bbs); y0 = min(b['y'] for b in bbs)
    x1 = max(b['x'] + b['width'] for b in bbs); y1 = max(b['y'] + b['height'] for b in bbs)
    pt = pad if pad_top is None else pad_top
    vp = pg.viewport_size
    clip = {'x': max(0, x0 - pad), 'y': max(0, y0 - pt)}
    clip['width'] = min(vp['width'], x1 + pad + extra_w) - clip['x']
    clip['height'] = min(vp['height'], y1 + pad + extra_h) - clip['y']
    path = os.path.join(OUT, name + '.png')
    await pg.screenshot(path=path, clip=clip)
    print('  ✓', name, int(clip['width']), '×', int(clip['height']))


async def tab(pg, text):
    await pg.click(f'.sidebar .nav-btn:has-text("{text}")')
    await pg.wait_for_timeout(350)
    await pg.evaluate('window.scrollTo(0,0)')


async def dismiss(pg):
    if await pg.locator('.modal-back').count():
        b = pg.locator('.modal-f button:has-text("Продолжить без сохранения")')
        if await b.count():
            await b.click()
        else:
            await pg.keyboard.press('Escape')
        await pg.wait_for_timeout(250)


async def demo(pg, text):
    await tab(pg, 'Примеры')
    await pg.click(f'.demo-card:has-text("{text}") button:has-text("Открыть пример")')
    await pg.wait_for_timeout(300)
    await dismiss(pg)
    await pg.wait_for_timeout(200)


async def save(pg, status=None, note=None):
    await pg.click('#btn-save'); await pg.wait_for_selector('#btn-save-confirm')
    if status: await pg.select_option('#save-status', status)
    if note: await pg.fill('#save-note', note)
    await pg.click('#btn-save-confirm'); await pg.wait_for_timeout(300)


async def top(pg, loc, offset=90):
    await loc.scroll_into_view_if_needed()
    await pg.evaluate('(o) => window.scrollBy(0, -o)', 0)
    bb = await loc.bounding_box()
    await pg.evaluate('(d) => window.scrollBy(0, d)', bb['y'] - offset)
    await pg.wait_for_timeout(150)


def want(name):
    return not ONLY or name in ONLY


