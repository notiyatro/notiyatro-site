# Yeni Perde Çarkı siteden kaldırıldı (30.12.2026, süresi doldu). Buton ve pencere devre dışı; betik kendiliğinden çıkar.
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
n = 0
for p in ROOT.rglob('index.html'):
    if any(x in p.parts for x in ('node_modules', 'dist', '.git')): continue
    s = p.read_text(encoding='utf-8')
    if 'id="whl-b"' not in s: continue
    s = s.replace('id="whl-b"', 'id="whl-b-off" hidden style="display:none"', 1).replace('<div id="whl" ', '<div id="whl-off" hidden style="display:none" ', 1)
    p.write_text(s, encoding='utf-8'); n += 1
print('pages', n)
