# Oyuncular Gelmedi butonu: yazı her dilde aynı kalır; TR dışındaki dillerde üzerine gelince çeviri görünür (title). İdempotent.
import re, pathlib, collections
R = pathlib.Path('/home/claude/notiyatro-site')
TT = {'en':"The Actors Didn't Show Up",'de':'Die Schauspieler sind nicht gekommen','ru':'Актёры не пришли','fr':'Les acteurs ne sont pas venus','es':'Los actores no vinieron','it':'Gli attori non sono venuti','el':'Οι ηθοποιοί δεν ήρθαν'}
c = collections.Counter()
for p in R.rglob('*.html'):
    if '.git' in p.parts or 'arsiv' in p.parts: continue
    s = p.read_text()
    if 'class="btn ogb" href' not in s: continue
    m = re.search(r'<html[^>]*\blang="([a-z]{2})', s); l = m.group(1) if m else 'tr'
    if l not in TT: continue
    t = TT[l].replace("'", '&#39;')
    s2 = s.replace('<a class="btn ogb" href="/oyuncular-gelmedi/">', f'<a class="btn ogb" href="/oyuncular-gelmedi/" title="{t}">', 1)
    if s2 != s: p.write_text(s2); c[l] += 1
print(dict(c))
