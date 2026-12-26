# GITIS: 5–7 Şubat 2027 → 19–21 Şubat 2027 (Serkan'ın kesinleşen kararı, 26.12.2026). İade son günü 45 gün kuralıyla 22.12.2026 → 5.1.2027.
import re, pathlib, collections
R = pathlib.Path('/home/claude/notiyatro-site')
MON = r'(Şubat|February|Feb|feb\.|февраля|февр\.|Φεβρουαρίου|Φεβ\.|février|févr\.|febbraio|de febrero|Februar)'
RANGE = re.compile(r'(?<![\d.])(5–7|5\.–7\.)(\s)' + MON)
REP = [('2027-02-05', '2027-02-19'), ('2027-02-07', '2027-02-21'),
       ('22 Aralık 2026’ya', '5 Ocak 2027’ye'), ('22 Aralık 2026', '5 Ocak 2027'),
       ('22 December 2026', '5 January 2027'), ('22. Dezember 2026', '5. Januar 2027'),
       ('22 декабря 2026', '5 января 2027'), ('22 décembre 2026', '5 janvier 2027'),
       ('22 de diciembre de 2026', '5 de enero de 2027'), ('22 dicembre 2026', '5 gennaio 2027'),
       ('22 Δεκεμβρίου 2026', '5 Ιανουαρίου 2027')]
c = collections.Counter()
for p in R.rglob('*'):
    if p.suffix not in ('.html', '.json', '.py', '.mjs', '.js', '.xml', '.txt', '.md') or not p.is_file(): continue
    if any(x in p.parts for x in ('.git', 'node_modules', 'arsiv')) or p.name == 'gitis_dates_2026_12_26.py' or 'changelog' in p.name: continue
    try: s = p.read_text()
    except Exception: continue
    o = s
    s = RANGE.sub(lambda m: ('19–21' if m.group(1) == '5–7' else '19.–21.') + m.group(2) + m.group(3), s)
    for a, b in REP: s = s.replace(a, b)
    if s != o: p.write_text(s); c[str(p.relative_to(R)).split('/')[0]] += 1
print(sum(c.values()), dict(c))
