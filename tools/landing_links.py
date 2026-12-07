# Dil bağlantılarını sayfanın karşılığına yönlendirir:
#  - "Oyunculuk Eğitimi" bağlantısı her sayfada o sayfanın diline göre
#  - açılış ve program sayfalarında dil seçici (hreflang) aynı sayfanın diğer dildeki sürümüne
import re, pathlib
ROOT = pathlib.Path('/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
def land(l): return '/oyunculuk-egitimi/' if l == 'tr' else f'/{l}/acting-training/'
def pre(l): return '/' if l == 'tr' else f'/{l}/'
RX = re.compile(r'href="(?:/oyunculuk-egitimi/|/[a-z]{2}/acting-training/)"(?![^>]*hreflang)')
HL = re.compile(r'<a href="[^"]*"( hreflang="([a-z]{2})")')
n = 0
for f in ROOT.rglob('index.html'):
    if 'tools' in f.parts: continue
    s = f.read_text()
    m = re.search(r'<html lang="([a-z]{2})"', s)
    if not m: continue
    t = RX.sub(f'href="{land(m.group(1))}"', s)
    rel = f.relative_to(ROOT).parts
    if rel and rel[0] in LANGS[1:]: rel = rel[1:]
    eq = None
    if rel[:1] == ('oyunculuk-egitimi',) or rel[:1] == ('acting-training',): eq = land
    elif len(rel) == 3 and rel[0] == 'program': eq = lambda l, pid=rel[1]: f'{pre(l)}program/{pid}/'
    if eq: t = HL.sub(lambda x: f'<a href="{eq(x.group(2))}"{x.group(1)}', t)
    if eq: t = t.replace('href="#bulten"', f'href="{eq(m.group(1))}#bulten"').replace(f'href="{pre(m.group(1))}#bulten"', f'href="{eq(m.group(1))}#bulten"')
    if t != s: f.write_text(t); n += 1
print('landing links', n)
