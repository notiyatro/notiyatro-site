# İç bağlantı onarımı: ana sayfadan kopyalanan üst menü ve alt bilgi, alt sayfalarda göreli bağlantılarla
# kalabiliyor ("atolyeler/" -> /yurt-disi-egitim/atolyeler/ gibi). Bu adım her sayfadaki bozuk iç bağlantıyı
# o dilin ana sayfasına göre çözer; yalnızca hash olan (#partner) bağlantılar sayfada yoksa ana sayfaya yönlenir.
# "English" ve dil bağlantıları sayfanın hreflang karşılıklarına göre düzeltilir.
import re
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path('/home/claude/notiyatro')
SKIP = {'tools', 'node_modules', '.git'}
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
home = lambda l: '/' if l == 'tr' else f'/{l}/'

def exists(u):
    p = u.split('#')[0].split('?')[0]
    if not p.startswith('/'): return False
    f = ROOT / p.lstrip('/')
    return (f / 'index.html').exists() if p.endswith('/') else (f.exists() or (f / 'index.html').exists())

def ids(s): return set(re.findall(r'\sid="([^"]+)"', s))

def main():
    pages = [p for p in ROOT.rglob('index.html') if not SKIP & set(p.parts)]
    home_ids = {}
    for l in LANGS:
        f = ROOT / home(l).lstrip('/') / 'index.html'
        if f.exists(): home_ids[l] = ids(f.read_text())
    fixed = 0; left = {}
    for f in pages:
        s = f.read_text()
        rel = f.parent.relative_to(ROOT).as_posix()
        base = '/' if rel == '.' else f'/{rel}/'
        m = re.search(r'<html lang="([a-z]{2})', s); l = m.group(1) if m and m.group(1) in LANGS else 'tr'
        H = home(l); own = ids(s)
        alts = dict(re.findall(r'<link rel="alternate" hreflang="([a-z]{2})" href="https://notiyatro\.com([^"]*)"', s))
        def fix(m):
            nonlocal fixed
            pre, h, post = m.group(1), m.group(2), m.group(3)
            if not h or h.startswith(('http:', 'https:', 'mailto:', 'tel:', '//', 'javascript:', 'data:')) or '${' in h:
                return m.group(0)
            new = None
            if h.startswith('#'):
                if h[1:] and h[1:] not in own and h[1:] in home_ids.get(l, set()) and base != H: new = H + h
            else:
                path, _, frag = h.partition('#')
                absu = urljoin('https://x' + base, path)[len('https://x'):]
                if path and not exists(absu):
                    cand = urljoin('https://x' + H, path)[len('https://x'):]
                    if exists(cand): new = cand + (('#' + frag) if frag else '')
                    elif absu.rstrip('/').endswith('/program'): new = H + '#sezon'
                    else: left.setdefault(absu, set()).add(base)
                elif path in ('./', '.') and base != H and not frag: new = H
            if new and new != h:
                fixed += 1
                return f'{pre}{new}{post}'
            return m.group(0)
        t = re.sub(r'(<a\b[^>]*?\bhref=")([^"]*)(")', fix, s)
        # Dil bağlantıları: hreflang karşılığı varsa ona yönlendir
        if alts:
            # Alt bilgideki "English" / "Türkçe" bağlantısı
            other = 'en' if l != 'en' else 'tr'
            label = 'English' if other == 'en' else 'Türkçe'
            if other in alts and base != '/':  # kök index.html kaynak dosyadır, ona dokunma
                t = re.sub(r'(<a\b[^>]*?href=")[^"]*("[^>]*>)(' + label + r')(</a>)', lambda m: m.group(1) + alts[other] + m.group(2) + m.group(3) + m.group(4), t)
        if t != s: f.write_text(t)
    print('links fixed', fixed, '· unresolved', len(left))
    for u, b in list(left.items())[:10]: print('  ?', u, sorted(b)[:2])

if __name__ == '__main__':
    main()
