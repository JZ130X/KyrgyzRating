"""Проверка встроенного сервера: программа работает, запросы других сайтов отклоняются."""
import json, os, subprocess, sys, tempfile, time, urllib.request, urllib.error
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PORT = 8799
tmp = tempfile.mkdtemp()
p = subprocess.Popen([sys.executable, os.path.join(ROOT, 'kg_agro_rating.py'), 'serve', '--port', str(PORT), '--archive', os.path.join(tmp, 'kyrgyz_rating_archive.json')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
err = 0
def req(method, path, body=None, headers=None):
    h = dict(headers or {})
    r = urllib.request.Request('http://127.0.0.1:%d%s' % (PORT, path), data=body, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=5) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()
def ok(name, cond):
    global err
    print(('  ✓ ' if cond else '  ✗ ') + name)
    err += 0 if cond else 1
try:
    for _ in range(50):
        try:
            if req('GET', '/api/health')[0] == 200: break
        except Exception: time.sleep(0.1)
    J = {'Content-Type': 'application/json'}
    s, h, b = req('GET', '/api/health'); ok('Программа: /api/health отвечает', s == 200)
    ok('Нет разрешения для других сайтов (Access-Control-Allow-Origin)', not any(k.lower() == 'access-control-allow-origin' for k in h))
    s, h, b = req('GET', '/'); ok('Интерфейс открывается', s == 200 and b'<html' in b[:500].lower())
    ok('Интерфейс нельзя встроить в чужую страницу', h.get('X-Frame-Options') == 'DENY')
    entry = {'entry': {'id': 'sec-test', 'company': 'Тест', 'inputs': {}, 'result': {}}}
    s, *_ = req('POST', '/api/archive', json.dumps(entry).encode(), dict(J, Origin='http://127.0.0.1:%d' % PORT)); ok('Программа сохраняет в архив (с заголовком своего адреса)', s == 200)
    s, h, b = req('POST', '/api/files', b'%PDF-1.4 test', {'Content-Type': 'application/octet-stream'}); fid = json.loads(b).get('id') if s == 200 else ''
    ok('Программа сохраняет документ компании', s == 200)
    s, *_ = req('GET', '/api/files/%s?name=a.pdf&type=application/pdf' % fid); ok('Документ открывается', s == 200)
    s, *_ = req('GET', '/api/files/..%2F..%2Fetc%2Fpasswd'); ok('Путь за пределы папки документов отклонён', s == 404)
    s, *_ = req('POST', '/api/settings', b'{"settings":{}}', J); ok('Программа сохраняет настройки (без заголовка Origin)', s == 200)
    s, *_ = req('POST', '/api/settings', b'{"settings":{}}', dict(J, Origin='http://evil.example')); ok('Запись с чужого сайта отклонена (403)', s == 403)
    s, *_ = req('POST', '/api/settings', b'{"settings":{}}', {'Content-Type': 'text/plain'}); ok('Запись в виде простой формы отклонена (415)', s == 415)
    s, *_ = req('DELETE', '/api/archive?id=sec-test', None, {'Origin': 'http://evil.example'}); ok('Удаление с чужого сайта отклонено (403)', s == 403)
    s, *_ = req('OPTIONS', '/api/archive', None, {'Origin': 'http://evil.example', 'Access-Control-Request-Method': 'DELETE'}); ok('Предварительный запрос CORS отклонён', s == 403)
    s, *_ = req('GET', '/api/archive', None, {'Host': 'evil.example:%d' % PORT}); ok('Запрос через чужое имя сервера отклонён (403)', s == 403)
finally:
    p.terminate(); p.wait()
print('Ошибок:', err)
sys.exit(1 if err else 0)
