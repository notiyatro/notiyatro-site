# Yayın öncesi kontrol: tüm sayfaları gerçek bir tarayıcıda açar.
# Gövdede açıkta kalan kod/metin, JavaScript hataları, CSP ihlalleri ve kırık iç bağlantılı dosyalar varsa
# hata koduyla çıkar; böylece build.sh başarısız olur ve hatalı sürüm yayına çıkmaz.
import functools, http.server, pathlib, sys, threading
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path('/home/claude/notiyatro')
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; "
       "frame-src https://www.youtube-nocookie.com blob:; form-action 'self' https:; base-uri 'self'; object-src 'none'; frame-ancestors 'none'")

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP); super().end_headers()

def main():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(ROOT)))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    pages = []
    for f in sorted(ROOT.rglob('index.html')):
        if {'tools', 'node_modules', '.git'} & set(f.parts): continue
        d = str(f.parent.relative_to(ROOT)); pages.append('/' if d == '.' else f'/{d}/')
    problems, broken = {}, set()
    # Statik iç bağlantı kontrolü: href ile gösterilen sayfa/dosya gerçekten var mı?
    import re
    from urllib.parse import urljoin
    for u in pages:
        f = ROOT / u.lstrip('/') / 'index.html'
        for h in set(re.findall(r'<a [^>]*href="([^"#?]*)(?:[#?][^"]*)?"', f.read_text())):
            if not h or h.startswith(('http', 'mailto:', 'tel:', '//', 'javascript')) or '${' in h: continue
            a = urljoin('https://x' + u, h)[9:]; t = ROOT / a.lstrip('/')
            if not ((t / 'index.html').exists() if a.endswith('/') else (t.exists() or (t / 'index.html').exists())):
                broken.add(f'{a} (bağlantı, {u})')
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = b.new_context(); ctx.add_init_script("try{sessionStorage.setItem('bgpop-seen','1')}catch(e){}")
        base = f'http://127.0.0.1:{port}'
        for u in pages:
            pg = ctx.new_page(); errs = []
            pg.on('console', lambda m, e=errs: m.type == 'error' and e.append(m.text[:200]))
            pg.on('pageerror', lambda x, e=errs: e.append('JS: ' + str(x)[:200]))
            pg.on('response', lambda r: r.status >= 400 and r.url.startswith(base) and '/api/' not in r.url and broken.add(r.url[len(base):] + f' ({r.status})'))
            try:
                pg.goto(base + u, wait_until='load', timeout=20000); pg.wait_for_timeout(250)
                if pg.evaluate("[...document.body.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>20)"): errs.append('Gövdede açıkta metin/kod var')
            except Exception as x:
                errs.append('Yüklenemedi: ' + str(x)[:120])
            # /api/ çağrıları yerelde yok; ağ hataları (dış fontlar) yok sayılır
            errs = [e for e in errs if '/api/' not in e and 'status of 404' not in e and 'net::ERR' not in e]
            if errs: problems[u] = errs
            pg.close()
        b.close()
    srv.shutdown()
    if problems or broken:
        print(f'KONTROL BAŞARISIZ: {len(problems)} sayfada sorun, {len(broken)} kırık dosya')
        for u, e in list(problems.items())[:20]: print(' ', u, '→', ' | '.join(e[:3]))
        for x in sorted(broken)[:20]: print('  kırık:', x)
        sys.exit(1)
    print(f'kontrol: {len(pages)} sayfa temiz')

if __name__ == '__main__':
    main()
