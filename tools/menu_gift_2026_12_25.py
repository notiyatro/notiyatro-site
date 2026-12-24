# Üst bardaki "Hediyeler" açılır düğmesi kaldırılır; "Bir atölye hediye et" ana menüye (Bizi destekleyin'in yanına) eklenir. 8 dil, idempotent.
import re, pathlib, collections
R = pathlib.Path('/home/claude/notiyatro-site')
LBL = {'tr':'Bir atölye hediye et','en':'Gift a workshop','de':'Einen Workshop verschenken','ru':'Подарить мастер-класс','fr':'Offrir un atelier','es':'Regalar un taller','it':'Regala un workshop','el':'Χάρισε ένα εργαστήριο'}
DD = re.compile(r'<details class="hshopd">.*?</details>', re.S)
cnt = collections.Counter(); miss = []
for p in R.rglob('*.html'):
    if '.git' in p.parts or 'node_modules' in p.parts: continue
    s = p.read_text(); o = s
    m0 = re.search(r'<html[^>]*\blang="([a-z]{2})', s); l = m0.group(1) if m0 else 'tr'
    gift = '/hediye/' if l == 'tr' else '/en/gift/'
    d = DD.search(s)
    if d:
        g = re.findall(r'<a href="([^"]+)">([^<]+)</a>', d.group(0))
        if len(g) > 1: gift = g[1][0]
        s = s[:d.start()] + s[d.end():]
    if 'class="nvgift"' not in s:
        nv = re.search(r'<nav\b.*?</nav>', s, re.S)
        if nv and 'class="ftsup"' in nv.group(0):
            blk = nv.group(0)
            blk2 = re.sub(r'(<a class="ftsup"[^>]*>[^<]*</a>)', lambda m: m.group(1) + f'<a class="nvgift" href="{gift}">{LBL.get(l, LBL["en"])}</a>', blk, count=1)
            s = s[:nv.start()] + blk2 + s[nv.end():]
        elif d: miss.append(str(p.relative_to(R)))
    if s != o: p.write_text(s); cnt[l] += 1
print(dict(cnt), 'nav-miss', len(miss), miss[:15])
