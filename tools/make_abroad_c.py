# Yurt dışı eğitim ülke sayfaları: /yurt-disi-egitim/{ingiltere,almanya,fransa}/ ve /{lang}/study-abroad/{uk,germany,france}/.
# make_abroad.py'den sonra çalışır: ana yurt dışı sayfasını kabuk olarak kullanır ve ana sayfaya "Hangi ülke?" bölümünü ekler.
import re, sys, pathlib, datetime
sys.path.insert(0, '/home/claude/build/i18n')
from abroad_c import SLUG, IMG, SCHOOLS, NAME, G, P, LOC
from abroad_v2 import V2
from make_abroad import C, url, CSS as ABCSS, FORM, WA, LANGS, B
ROOT = pathlib.Path('/home/claude/notiyatro')
CO = ['uk', 'de', 'fr']
def curl(l, c): return url(l) + SLUG[c][0 if l == 'tr' else 1] + '/'

CSS2 = ('<style id="abc-css">.absch{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.absch div{border:1.5px solid #000;border-radius:16px;padding:14px 16px;background:#fff}.absch b{display:block;font-size:15.5px;line-height:1.3}.absch span{display:block;margin-top:4px;font-size:13px;color:#666}'
  '.abco{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.abco a{position:relative;display:flex;flex-direction:column;justify-content:flex-end;min-height:220px;border-radius:22px;overflow:hidden;color:#fff;text-decoration:none;border:1.5px solid #000;background:#000}'
  '.abco img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.62;transition:transform .4s,opacity .3s}.abco a:hover img{transform:scale(1.04);opacity:.5}.abco span{position:relative;padding:20px 22px;font:800 30px/1.05 "Trim Web","Trim",Urbanist,sans-serif}.abco small{display:block;margin-top:6px;font:700 14px Urbanist,system-ui,sans-serif;color:#FFE42B}'
  '@media(max-width:900px){.absch{grid-template-columns:1fr 1fr}.abco{grid-template-columns:1fr}}</style>')

def chooser(l, skip=None):
    g = G[l]
    cards = ''.join(f'<a href="{curl(l, c)}"><img src="{IMG[c]}" alt="" loading="lazy"><span>{NAME[l][c]}<small>{g["more"]} →</small></span></a>' for c in CO if c != skip)
    return cards

def page(l, c, shell):
    g, p, v = G[l], P[c][l], V2[l]
    cn = NAME[l][c]
    a = shell.index('<main'); b = shell.index('</main>') + 7
    acts = f'<a class="btn solid" href="{FORM}" target="_blank" rel="noopener">{C[l]["form"]}</a><a class="btn ghost" href="{WA}" target="_blank" rel="noopener">{C[l]["wa"]}</a>'
    main = f'''<main id="abroad" class="abc">
<section class="band pg"><div class="wrap">
  <a class="pgback" href="{url(l)}">{g["back"]}</a>
  <div class="pghead">
    <div class="pgimg"><img src="{IMG[c]}" alt="" loading="eager"></div>
    <div class="pgtxt">
      <div class="pgtags"><span class="tag">{g["tag"]}</span></div>
      <h1>{cn}</h1>
      <p class="pglead">{p["lead"]}</p>
      <div class="pgacts">{acts}</div>
    </div>
  </div>
</div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 22px">{g["why"].format(c=cn)}</h2><div class="abgrid">{"".join(f'<div class="abcard"><span class="abn">{i+1:02d}</span><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(p["why"]))}</div></div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 22px">{g["sys"]}</h2><ol class="absteps">{"".join(f"<li><b>{t}</b>{d}</li>" for t, d in p["sys"])}</ol></div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 10px">{g["sch"]}</h2><p style="margin:0 0 20px;max-width:860px">{g["sch_p"]}</p><div class="absch">{"".join(f"<div><b>{n}</b><span>{city}</span></div>" for n, city in SCHOOLS[c])}</div></div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 22px">{g["tl"]}</h2><ol class="abtl">{"".join(f"<li><b>{t}</b>{d}</li>" for t, d in p["tl"])}</ol></div></section>
<section class="band"><div class="wrap abfaq"><h2 style="margin:0 0 10px">{g["faq"]}</h2>{"".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in p["faq"])}</div></section>
<section class="band"><div class="wrap"><div class="abcta"><h2>{v["cta_h"]}</h2><p>{v["cta_p"]}</p><div class="pgacts">{acts}</div><p class="abnote">{C[l]["note"]}</p></div></div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 22px">{g["other"]}</h2><div class="abco">{chooser(l, c)}</div></div></section>
</main>'''
    s = shell[:a] + main + shell[b:]
    cl = LOC.get(l, {}).get(c, cn); title = g['title'].format(c=cn, cl=cl); desc = g['desc'].format(c=cn, cl=cl); u = curl(l, c)
    s = re.sub(r'<title>.*?</title>', f'<title>{title} — NO Tiyatro</title>', s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{u}">', s)
    s = re.sub(r'<link rel="alternate" hreflang="([a-z-]+)" href="[^"]*">', lambda m: f'<link rel="alternate" hreflang="{m.group(1)}" href="{B}{curl("en" if m.group(1) == "x-default" else m.group(1), c)}">', s)
    s = re.sub(r'(<meta property="og:(title|url|description)" content=")[^"]*(">)', lambda m: m.group(1) + {'title': title, 'url': B + u, 'description': desc}[m.group(2)] + m.group(3), s)
    # dil seçici: aynı ülkenin diğer dillerdeki sayfası
    s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + curl(m.group(3), c) + m.group(2), s)
    s = s.replace('</style>', '</style>' + CSS2, 1)
    return s

def build():
    n = 0
    for l in LANGS:
        f = ROOT / url(l).strip('/') / 'index.html'
        shell = f.read_text()
        for c in CO:
            out = ROOT / curl(l, c).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(l, c, shell)); n += 1
        # ana yurt dışı sayfasına "Hangi ülke?" bölümü (ilk bandın ardından)
        if 'id="abco"' not in shell:
            g = G[l]
            sec = f'\n<section class="band" id="abco"><div class="wrap"><h2 style="margin:0 0 10px">{g["choose_h"]}</h2><p style="margin:0 0 22px;max-width:860px">{g["choose_p"]}</p><div class="abco">{chooser(l)}</div></div></section>'
            i = shell.index('</section>', shell.index('<main')) + len('</section>')
            shell = shell[:i] + sec + shell[i:]
            shell = shell.replace('</style>', '</style>' + CSS2, 1)
            f.write_text(shell)
    return n

def sitemap():
    sm = ROOT / 'sitemap.xml'; s = sm.read_text()
    if '/yurt-disi-egitim/ingiltere/' in s: return 0
    d = datetime.date.today().isoformat(); add = ''
    for c in CO:
        alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{B}{curl(l, c)}"/>' for l in LANGS)
        add += ''.join(f'<url><loc>{B}{curl(l, c)}</loc><lastmod>{d}</lastmod>{alt}<priority>0.6</priority></url>\n' for l in LANGS)
    sm.write_text(s.replace('</urlset>', add + '</urlset>')); return 24

if __name__ == '__main__':
    print('abroad country pages:', build(), 'sitemap:', sitemap())
