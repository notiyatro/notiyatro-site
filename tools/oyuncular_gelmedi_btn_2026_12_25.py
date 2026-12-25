# Üst menüye, Vajra Theatre butonunun yanına "Oyuncular Gelmedi" butonu (8 dilde aynı yazı, tek sayfa). İdempotent.
import re, pathlib, collections
R = pathlib.Path('/home/claude/notiyatro-site')
BTN = '<a class="btn ogb" href="/oyuncular-gelmedi/">Oyuncular Gelmedi</a>'
CSS = '<style id="ogb-css">.portals .btn.ogb{background:#fff;border-color:#000;color:#000;gap:8px}.portals .btn.ogb::before{content:"";width:11px;height:11px;border-radius:50%;background:#D68092;flex:none;transition:transform .2s}.portals .btn.ogb:hover,.portals .btn.ogb:focus-visible{background:#D68092;border-color:#D68092;color:#000}.portals .btn.ogb:hover::before,.portals .btn.ogb:focus-visible::before{background:#FFF6D6;transform:scale(1.15)}@media(max-width:600px){.portals .btn.ogb{gap:0}.portals .btn.ogb::before{display:none}}</style>'
PAT = re.compile(r'(<div class="portals">\s*<a class="btn ghost"[^>]*>.*?</a>)', re.S)
c = collections.Counter(); miss = []
for p in R.rglob('*.html'):
    if '.git' in p.parts or p.parts[len(R.parts)] == 'oyuncular-gelmedi': continue
    s = p.read_text()
    if 'class="portals"' not in s or 'class="btn ogb"' in s: continue
    s2, n = PAT.subn(lambda m: m.group(1) + BTN, s, count=1)
    if not n: miss.append(str(p.relative_to(R))); continue
    if 'id="ogb-css"' not in s2: s2 = s2.replace('</head>', CSS + '</head>', 1)
    p.write_text(s2); c['ok'] += 1
print(c, miss[:10])
