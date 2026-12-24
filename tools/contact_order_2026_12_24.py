# İletişim sayfası: Frankfurt ofisi üste, başlığına "(Merkez)" (8 dil). İdempotent.
import re, pathlib
R = pathlib.Path('/home/claude/notiyatro-site')
HQ = {'tr':'Merkez','en':'Headquarters','de':'Hauptsitz','ru':'штаб-квартира','fr':'Siège','es':'Sede central','it':'Sede centrale','el':'Έδρα'}
n = 0
for l, hq in HQ.items():
    p = R / ('iletisim/index.html' if l == 'tr' else f'{l}/iletisim/index.html')
    s = p.read_text()
    m = re.search(r'(<div class="ctc"><h3>[^<]*</h3><p>Hüseyinağa[^\n]*?</div>)\n(<div class="ctc"><h3>([^<]*)</h3><p>Neue Mainzer[^\n]*?</div>)', s)
    if not m: print('skip', l); continue
    ist, fra, h = m.group(1), m.group(2), m.group(3)
    fra = fra.replace(f'<h3>{h}</h3>', f'<h3>{h} ({hq})</h3>', 1)
    s = s[:m.start()] + fra + '\n' + ist + s[m.end():]
    p.write_text(s); n += 1
print('changed', n)
