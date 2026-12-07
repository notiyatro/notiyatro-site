# "Oyunculuk Eğitimi" bağlantısını her sayfada o sayfanın diline göre düzeltir.
import re, pathlib
ROOT = pathlib.Path('/home/claude/notiyatro')
def url(l): return '/oyunculuk-egitimi/' if l == 'tr' else f'/{l}/acting-training/'
RX = re.compile(r'href="(?:/oyunculuk-egitimi/|/[a-z]{2}/acting-training/)"')
n = 0
for f in ROOT.rglob('index.html'):
    if 'tools' in f.parts: continue
    s = f.read_text()
    m = re.search(r'<html lang="([a-z]{2})"', s)
    if not m: continue
    t = RX.sub(f'href="{url(m.group(1))}"', s)
    if t != s: f.write_text(t); n += 1
print('landing links', n)
