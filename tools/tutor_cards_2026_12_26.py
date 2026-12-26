# Eğitmen tanıtımları: metindeki "EĞİTMEN(LER):" bölümünü bilgi alanında kartlara taşır (GITIS tasarımı). 2027 programları, 8 dil.
import re, pathlib, unicodedata
R = pathlib.Path('/home/claude/notiyatro-site')
PAGES = ['central-2027-02','moraitis-2027-05','frantic-2027-03','pfs-2027-01','gitis-2027-02']
LANGS = ['','en/','de/','ru/','fr/','es/','it/','el/']
CSS = '<style id="gtut-css">.gtut{margin:28px 0 8px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}.gtut h2{grid-column:1/-1;margin:0 0 2px}.gtut article{border:2px solid #000;border-radius:18px;padding:18px 20px;background:#fff}.gtut b{display:block;font:700 22px/1.1 "Trim Web",Gilroy,Arial,sans-serif}.gtut article p b{display:inline;font:inherit;font-weight:700}.gtut i{display:inline-block;margin:6px 0 10px;font:800 12px Gilroy,Arial,sans-serif;font-style:normal;letter-spacing:.06em;text-transform:uppercase;color:#E4452F}.gtut p{margin:0;font-size:15px;line-height:1.55}.gtut p+p{margin-top:10px}.gtut b+p{margin-top:10px}</style>'
def norm(t):
    t = t.replace('İ','i').replace('I','ı') if False else t
    t = unicodedata.normalize('NFKD', t.lower()); t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^\w]', '', t)
for pg in PAGES:
  for l in LANGS:
    p = R/f'{l}program/{pg}/index.html'
    if not p.exists(): print('YOK', l, pg); continue
    s = p.read_text()
    if pg == 'gitis-2027-02':
        # özet satırı kartlarla tekrar ediyor: kaldır
        s2 = re.sub(r'<h5>[^<]*</h5><p>[^<]*GITIS International[^<]*Trifonova[^<]*</p>', '', s, count=1)
        if s2 == s: s2 = re.sub(r'<h5>[^<]*</h5><p>[^<]*(Трифонова)[^<]*</p>', '', s, count=1)
        print('gitis', l or 'tr', 'özet kaldırıldı' if s2 != s else 'özet YOK'); p.write_text(s2); continue
    if 'class="gtut"' in s: print('skip', l, pg); continue
    dt = re.search(r'<dl class="ifacts"><div><dt>([^<]*)</dt>', s).group(1)
    m = None
    for h in re.finditer(r'<h5>([^<]*)</h5>(?=<p><b>)', s):
        a, b = norm(h.group(1)), norm(dt)
        if a and b and (a == b or a.startswith(b[:5]) or any(a.startswith(r) for r in ('formateur','profesor','docente','εκπαιδευτ','διδασκ','intervenant','tutor','eğitmen','egitmen','dozent','педагог','insegnant'))): m = h; break
    if not m: print('BAŞLIK YOK', l or 'tr', pg, dt); continue
    i = m.end(); paras = []
    while True:
        pm = re.match(r'\s*<p>(.*?)</p>', s[i:], re.S)
        if not pm: break
        paras.append(pm.group(1)); i += pm.end()
    tutors = []
    for x in paras:
        nm = re.match(r'<b>([^<]+)</b>\s*[:：—–-]\s*', x)
        if nm: tutors.append([nm.group(1).strip(), [x[nm.end():]]])
        elif tutors: tutors[-1][1].append(x)
    if not tutors: print('EĞİTMEN YOK', l, pg); continue
    s = s[:m.start()] + s[i:]
    arts = ''.join(f'<article><b>{n}</b>' + ''.join(f'<p>{b}</p>' for b in bs) + '</article>' for n, bs in tutors)
    blk = f'<section class="gtut" aria-label="{dt}"><h2>{dt}</h2>{arts}</section>'
    j = s.find('</dl>', s.find('<dl class="ifacts">')) + 5
    s = s[:j] + blk + s[j:]
    if 'id="gtut-css"' not in s: s = s.replace('</head>', CSS + '</head>', 1)
    p.write_text(s); print('ok', l or 'tr', pg, [t[0] for t in tutors])
