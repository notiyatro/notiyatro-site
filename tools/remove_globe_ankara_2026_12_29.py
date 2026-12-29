# Shakespeare's Globe Summer School — Ankara Intensive programı siteden kaldırılır (29.12.2026).
# Sayfalardaki program listelerinden (JS nesnesi {.. id:'globe-ankara-2027-08' ..} ve JSON {"pid": "globe-ankara-2027-08", ..})
# ilgili öğe virgülüyle birlikte silinir. Fiyat/görsel eşlemelerindeki anahtarlar zararsızdır, dokunulmaz.
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
ANCH = re.compile(r"""id:\s*'globe-ankara-2027-08'|"pid":\s*"globe-ankara-2027-08"|"id":\s*"globe-ankara-2027-08\"""")

def obj_bounds(s, pos):
    # pos içindeki en yakın kapsayan { ... } (dize farkındalıklı)
    def scan_forward(i):
        depth = 0; q = None; j = i
        while j < len(s):
            ch = s[j]
            if q:
                if ch == '\\': j += 2; continue
                if ch == q: q = None
            elif ch in '\'"`': q = ch
            elif ch == '{': depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0: return j
            j += 1
        return -1
    k = pos
    while k >= 0:
        k = s.rfind('{', 0, k)
        if k < 0: return None
        e = scan_forward(k)
        if e >= pos: return k, e
    return None

def remove(s):
    n = 0
    while True:
        m = ANCH.search(s)
        if not m: break
        b = obj_bounds(s, m.start())
        if not b: break
        a, e = b; e += 1
        # virgülü ve boşluğu temizle
        after = re.match(r'\s*,', s[e:])
        if after: e += after.end()
        else:
            before = re.search(r',\s*$', s[:a])
            if before: a = before.start()
        s = s[:a] + s[e:]; n += 1
    return s, n

tot = 0; files = 0
for p in ROOT.rglob('*.html'):
    if any(x in p.parts for x in ('node_modules', 'dist', '.git')): continue
    s = p.read_text(encoding='utf-8')
    if 'globe-ankara-2027-08' not in s: continue
    s2, n = remove(s)
    if n: p.write_text(s2, encoding='utf-8'); tot += n; files += 1
print('sayfa', files, 'öğe', tot)
