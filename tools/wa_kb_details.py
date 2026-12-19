# WhatsApp asistanı için: her programın Türkçe sayfasındaki ayrıntılı metni (konaklama, yaş grupları, dil, program akışı vb.)
# data/wa_kb.json'daki programlara "detay" olarak ekler. make_wa_kb.py'den sonra çalışır.
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = f'{ROOT}/data/wa_kb.json'
STOP = ('E-bülten', 'Yeni atölyeleri ilk sen duy', 'Özel Sanat Kulübü · Since 2017')

def page_text(pid):
    f = f'{ROOT}/program/{pid}/index.html'
    if not pid or not os.path.exists(f): return ''
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<(script|style|nav|header|footer|svg|noscript)[\s\S]*?</\1>', ' ', s, flags=re.I)
    m = re.search(r'<main[\s\S]*?</main>', s, re.I)
    s = m.group(0) if m else s
    s = re.sub(r'<br\s*/?>|</(p|li|h\d|div|tr|section)>', '\n', s, flags=re.I)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', s))
    lines = [re.sub(r'[ \t]+', ' ', l).strip() for l in t.split('\n')]
    out = []
    for l in lines:
        if not l or re.fullmatch(r'\d+ (gün|saat|dk|sn)', l): continue
        if any(l.startswith(x) for x in STOP): break
        if out and out[-1] == l: continue
        out.append(l)
    return '\n'.join(out)[:4500]

kb = json.load(open(KB, encoding='utf-8'))
n = 0
for p in kb['programs']:
    d = page_text(p.get('id'))
    if d: p['detay'] = d; n += 1
json.dump(kb, open(KB, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wa_kb detay:', n, 'program')
