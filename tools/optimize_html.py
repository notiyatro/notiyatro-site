# Hız iyileştirmeleri (her build sonunda, tekrar çalıştırılsa da güvenli):
# 1) Google Fonts stil dosyası sayfanın açılmasını bekletmesin (yalnızca küçük öğelerde kullanılıyor).
# 2) Ana marka fontları (Gilroy, Trim Web) erkenden yüklensin.
# 3) Tembel yüklenen görseller ana iş parçacığını meşgul etmesin (decoding="async").
import os, re

ROOT = '/home/claude/notiyatro'
GF_RE = re.compile(r'<link href="(https://fonts\.googleapis\.com/css2\?[^"]+)" rel="stylesheet">')
PRELOAD = ('<link rel="preload" href="/img/fonts/gilroy-extrabold.woff2" as="font" type="font/woff2" crossorigin>'
           '<link rel="preload" href="/img/fonts/trim-web-bold.woff2" as="font" type="font/woff2" crossorigin>')

def gf(m):
    u = m.group(1)
    return (f'<link href="{u}" rel="stylesheet" media="print" onload="this.media=\'all\'">'
            f'<noscript><link href="{u}" rel="stylesheet"></noscript>')

n = 0
for d, ds, fs in os.walk(ROOT):
    ds[:] = [x for x in ds if x not in ('tools', 'node_modules', '.git', 'data', 'netlify')]
    if 'index.html' not in fs:
        continue
    p = os.path.join(d, 'index.html')
    s = open(p, encoding='utf-8').read()
    o = s
    s = GF_RE.sub(gf, s)
    if 'gilroy-extrabold.woff2' in s and 'rel="preload" href="/img/fonts/gilroy-extrabold.woff2"' not in s:
        s = s.replace('</title>', '</title>' + PRELOAD, 1)
    s = re.sub(r'<img\b(?![^>]*\bdecoding=)([^>]*\bloading="lazy")', r'<img decoding="async"\1', s)
    if s != o:
        open(p, 'w', encoding='utf-8').write(s)
        n += 1
print('optimize', n)
