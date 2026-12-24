# Altbilgi: Frankfurt ofisi üste, başlığına "(Merkez)" (8 dil). İdempotent.
import re, pathlib, collections
R = pathlib.Path('/home/claude/notiyatro-site')
HQ = {'tr':'Merkez','en':'Headquarters','de':'Hauptsitz','ru':'штаб-квартира','fr':'Siège','es':'Sede central','it':'Sede centrale','el':'Έδρα'}
PAT = re.compile(r'(?P<i1>[ \t]*)<h4>(?P<ih>[^<]*)</h4>(?P<ib>\s*<p>Hüseyinağa.*?</a>)\s*<h4 class="fh2">(?P<fh>[^<]*)</h4>(?P<fb>\s*<p>Neue Mainzer.*?</a>)', re.S)
cnt = collections.Counter(); miss = []
for p in R.rglob('*.html'):
    if any(x in p.parts for x in ('node_modules', '.git')): continue
    s = p.read_text()
    if 'class="fh2"' not in s: continue
    m0 = re.search(r'<html[^>]*\blang="([a-z]{2})', s); l = m0.group(1) if m0 else 'tr'
    hq = HQ.get(l, 'Merkez')
    def rep(m):
        if '(' in m['fh']: return m[0]
        i = m['i1']
        return f'{i}<h4>{m["fh"]} ({hq})</h4>{m["fb"]}\n{i}<h4 class="fh2">{m["ih"]}</h4>{m["ib"]}'
    s2, n = PAT.subn(rep, s)
    if s2 != s: p.write_text(s2); cnt[l] += 1
    elif n == 0: miss.append(str(p.relative_to(R)))
print(dict(cnt), 'miss', len(miss), miss[:10])
