# Kayıt açılışı 31 Aralık 16:00 yerine 28 Aralık 2026 12:00 TSİ (Serkan, 27.12.2026 16:13). Üretilmiş dosyaları günceller.
import re, json, pathlib
src = open('/home/claude/notiyatro-site/tools/bolero_2026_12_27.py').read()
ns = {}; exec(src.split('# 1) Program sayfaları')[0], ns)
sec2 = src.split('# 2) ')[1].split('\n', 1)[1].split('n = {')[0]; exec(sec2, ns)
R, T, PID, OPEN, GXH, lang_of = ns['R'], ns['T'], ns['PID'], ns['OPEN'], ns['GXH'], ns['lang_of']
OLD = '2026-12-31T13:00:00Z'
c = {'open': 0, 'gx': 0, 'gxh': 0}
for p in R.rglob('*'):
    if not p.is_file() or '.git' in p.parts or p.suffix not in ('.html', '.json') or 'arsiv' in p.parts: continue
    s = p.read_text(); o = s
    s = s.replace(OLD, OPEN); c['open'] += o.count(OLD)
    if p.suffix == '.html':
        l = lang_of(p); t = T[l]
        s, k = re.subn(r'(<div class="gx" id="gx" data-open="%s"><h3>)[^<]*(</h3><p class="gx-when">)[^<]*(</p>)' % OPEN, lambda m: m.group(1) + t['gx'][0] + m.group(2) + t['gx'][1] + m.group(3), s); c['gx'] += k
        if f'program/{PID}' in s and 'id="gxh-js"' in s:
            s, k = re.subn(r'<script id="gxh-js">.*?</script>', lambda m: f'<script id="gxh-js">{GXH(l)}</script>', s, count=1, flags=re.S); c['gxh'] += k
    if p.name == 'wa_kb.json': s = s.replace('Kayıtlar 31 Aralık 2026 saat 16:00’da açılıyor', 'Kayıtlar 28 Aralık 2026 saat 12:00’de açılıyor')
    if s != o: p.write_text(s)
print(c)
