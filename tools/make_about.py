# "Hakkımızda" sayfası: /hakkimizda/ (TR) ve /{lang}/about/ (7 dil). Metinler about_content.py'de.
# Şablon: ilgili dilin program sayfası (make_support.py ile aynı yöntem). build.sh'ta make_support.py'den sonra çalışır.
import re, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from about_content import C
ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
def pre(l): return '/' if l == 'tr' else f'/{l}/'
def url(l): return '/hakkimizda/' if l == 'tr' else f'/{l}/about/'
def wk(l): return '/atolyeler/' if l == 'tr' else f'/{l}/workshops/'
def pl(l): return pre(l) + '#oyunlar'
IG = 'https://www.instagram.com/notiyatro/'
PARTNERS = ['RADA', 'LAMDA', 'Royal Central School of Speech and Drama', 'Shakespeare’s Globe', 'Guildhall School of Music & Drama',
            'École Internationale de Théâtre Jacques Lecoq', 'Prague Film School', 'Frantic Assembly', 'Pina Bausch Foundation']
ROMAN = ['I', 'II', 'III', 'IV']

CSS = ('<style id="ab-css">'
  '@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-latin-600-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212,U+FEFF,U+FFFD}'
  '@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-latin-ext-600-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}'
  '@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-cyrillic-600-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}'
  '#about .abtag{display:block;font-weight:800;color:#E4452F;letter-spacing:.02em;margin:22px 0 0}'
  '#about .abh1{font-family:"Trim Web",Gilroy,sans-serif;font-size:clamp(44px,7.4vw,104px);line-height:.98;letter-spacing:-.035em;margin:14px 0 26px;max-width:15ch}'
  '#about .ablead{font-size:clamp(18px,1.6vw,22px);line-height:1.6;max-width:780px;margin:0;color:#222}'
  '.abfacts{display:grid;grid-template-columns:repeat(5,1fr);gap:16px;margin-top:56px}.abfacts div{border-top:2px solid #000;padding-top:14px}.abfacts b{display:block;font:800 clamp(30px,3.4vw,44px)/1.05 "Trim Web",Gilroy,sans-serif;letter-spacing:-.02em}.abfacts span{font-size:14px;color:#444}'
  '.abstory{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:clamp(24px,5vw,80px);align-items:start}.abstory p{font-size:18px;line-height:1.75;margin:0 0 18px;color:#222}'
  '.abh2{font-family:"Trim Web",Gilroy,sans-serif;font-size:clamp(32px,4vw,52px);line-height:1;letter-spacing:-.02em;margin:0 0 28px}'
  '.abwhat{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.abcard{display:flex;flex-direction:column;gap:12px;background:#fff;border:1.5px solid #000;border-radius:22px;padding:26px;text-decoration:none;color:#000;transition:transform .2s,box-shadow .2s}'
  '.abfest{background:#000;color:#E0DBBA;border-color:#000}.abfest p{color:#E0DBBA!important;opacity:.85}.abfest span{color:#E4452F}div.abcard:hover{transform:none;box-shadow:none}.abcard:hover{transform:translateY(-4px);box-shadow:0 14px 34px rgba(0,0,0,.12)}.abcard h3{margin:0;font-size:24px}.abcard p{margin:0;line-height:1.6;flex:1;color:#333}.abcard span{font-weight:800;color:#E4452F}'
  '.abvals{display:grid;grid-template-columns:repeat(2,1fr);gap:0 56px}.abval{display:grid;grid-template-columns:56px 1fr;gap:4px 18px;padding:26px 0;border-top:1.5px solid #000}.abval i{font:800 15px Gilroy,sans-serif;font-style:normal;color:#E4452F;padding-top:6px}.abval h3{margin:0;font-size:24px}.abval p{grid-column:2;margin:6px 0 0;line-height:1.65;color:#333}'
  '.abpart{display:flex;flex-wrap:wrap;gap:12px}.abpart span{border:1.5px solid #000;border-radius:999px;padding:12px 22px;font-weight:800;font-size:16px;background:#fff}'
  '.abfnd{background:#F3EFD8;border-radius:28px;padding:clamp(32px,5vw,72px);display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,5vw,72px);align-items:center;border-left:6px solid #E4452F}'
  '.abfnd .abq{font-size:clamp(19px,1.7vw,23px);line-height:1.7;margin:0;color:#1a1a1a}'
  '#about .abhand{font-family:"Caveat",cursive!important;font-weight:600;font-size:clamp(40px,4.6vw,64px);line-height:1.08;color:#1a1a1a;margin:0;transform:rotate(-2deg);transform-origin:left center}'
  '#about .abhand::after{content:"";display:block;width:62%;height:10px;margin-top:6px;background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 300 12%27%3E%3Cpath d=%27M2 8 C 60 2, 120 11, 180 6 S 270 3, 298 7%27 fill=%27none%27 stroke=%27%23E4452F%27 stroke-width=%273%27 stroke-linecap=%27round%27/%3E%3C/svg%3E") no-repeat left/100% 100%}'
  '.abtr{margin:14px 0 0;font-size:15px;color:#555;font-style:italic}.absig{margin:26px 0 0;font-weight:800;font-size:17px}.absig small{display:block;font-weight:600;color:#666;font-size:14px;margin-top:2px}'
  '.abcta{background:#000;color:#E0DBBA;border-radius:28px;padding:clamp(32px,5vw,64px);display:flex;justify-content:space-between;align-items:center;gap:24px;flex-wrap:wrap}.abcta h2{color:#E0DBBA;margin:0 0 8px;font-family:"Trim Web",Gilroy,sans-serif;font-size:clamp(30px,3.6vw,46px)}.abcta p{color:#fff;margin:0;max-width:560px;line-height:1.6}'
  '.abcta .btn.solid{background:#E0DBBA;color:#000;border-color:#E0DBBA}.abcta .btn.ghost{color:#E0DBBA;border-color:#E0DBBA}.abcta .pgacts{margin:0}'
  '.abact{font:800 13px Gilroy,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#E4452F}.abfest .abact{color:#E4452F}'
  '#about .abcta .abhand{color:#E0DBBA;font-size:clamp(34px,3.6vw,48px);margin:0 0 10px}#about .abcta .abhand::after{display:none}'
  '#about .abscriptw{position:relative;max-width:980px;margin:6px 0 0}'
  '#about .abscript{font-family:"Caveat",cursive!important;font-weight:600;font-size:clamp(28px,3.1vw,42px);line-height:1.28;color:#1a1a1a;margin:0;transform:rotate(-1.2deg);transform-origin:left top}'
  '#about .abscript *{font-family:"Caveat",cursive!important;font-weight:600}#about .abscript .sc,#about .abscript .sl{position:relative;display:inline-block}#about .abscript .sr{color:#E4452F}'
  '#about .abscript svg{position:absolute;pointer-events:none;overflow:visible}#about .abscript svg.o{left:-12px;right:-12px;top:-10px;width:calc(100% + 24px);height:calc(100% + 18px)}#about .abscript svg.u{left:0;bottom:-2px;width:100%;height:12px}'
  '#about .abarrow{position:absolute;left:-74px;top:-34px;width:70px;height:56px;display:none}@media(min-width:1380px){#about .abarrow{display:block}}'
  '#about svg path[pathLength]{stroke-dasharray:1;stroke-dashoffset:0}'
  '#about .abnote{font-family:"Caveat",cursive!important;font-weight:600;color:#E4452F;font-size:.5em;letter-spacing:0;display:inline-block;transform:rotate(-4deg) translateY(-.25em);margin-left:.4em;white-space:nowrap}'
  '#about .abval i{font-family:"Caveat",cursive!important;font-size:30px;font-weight:600;transform:rotate(-6deg);padding-top:0;display:inline-block}'
  '.abcard{will-change:transform}.abwhat .abcard:nth-child(odd):hover{transform:translateY(-6px) rotate(-1.4deg)}.abwhat .abcard:nth-child(even):hover{transform:translateY(-6px) rotate(1.4deg)}'
  '.abjs .rv,.abjs .rvs>*{opacity:0;transform:translateY(34px);transition:opacity .8s ease,transform .8s cubic-bezier(.2,.8,.2,1)}.abjs .rv.in,.abjs .rvs.in>*{opacity:1;transform:none}'
  '.abjs .rvs.in>*:nth-child(2){transition-delay:.12s}.abjs .rvs.in>*:nth-child(3){transition-delay:.24s}.abjs .rvs.in>*:nth-child(4){transition-delay:.36s}'
  '.abjs .abscript{clip-path:inset(-20% 100% -20% 0)}.abjs .abscriptw.in .abscript{animation:abwrite 2.6s steps(60,end) .2s forwards}@keyframes abwrite{to{clip-path:inset(-20% -5% -20% 0)}}'
  '.abjs svg path[pathLength]{stroke-dashoffset:1}.abjs .abscriptw.in svg path[pathLength]{animation:abdraw .9s ease forwards 2.4s}.abjs .abscriptw.in .abarrow path{animation-delay:.1s}@keyframes abdraw{to{stroke-dashoffset:0}}'
  '.abjs .abh1{animation:abpop .9s cubic-bezier(.2,1.4,.4,1) both}@keyframes abpop{from{opacity:0;transform:translateY(30px) rotate(-2deg) scale(.96)}}'
  '.abjs .abcta.in .abhand{animation:abwiggle 2.4s ease-in-out 1s infinite}@keyframes abwiggle{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(1.5deg) translateY(-2px)}}'
  '@media(prefers-reduced-motion:reduce){.abjs .rv,.abjs .rvs>*{opacity:1!important;transform:none!important;transition:none}.abjs .abscript{clip-path:none!important;animation:none!important}.abjs svg path[pathLength]{stroke-dashoffset:0!important;animation:none!important}.abjs .abh1,.abjs .abhand{animation:none!important}}'
  '@media(max-width:980px){.abwhat{grid-template-columns:1fr 1fr}.abfacts{grid-template-columns:repeat(3,1fr)}.abstory,.abfnd{grid-template-columns:1fr}.abvals{grid-template-columns:1fr}}'
  '@media(max-width:560px){.abwhat{grid-template-columns:1fr}.abfacts{grid-template-columns:repeat(2,1fr)}}'
  '</style>')

O_SVG = '<svg class="o" viewBox="0 0 200 60" preserveAspectRatio="none" aria-hidden="true"><path d="M30 8 C 90 -2, 190 6, 194 28 S 120 58, 60 54 S 2 40, 10 22 S 60 4, 120 6" fill="none" stroke="#E4452F" stroke-width="2.6" stroke-linecap="round" pathLength="1"/></svg>'
U_SVG = '<svg class="u" viewBox="0 0 200 12" preserveAspectRatio="none" aria-hidden="true"><path d="M2 7 C 40 2, 80 11, 120 6 S 180 3, 198 7" fill="none" stroke="#E4452F" stroke-width="2.4" stroke-linecap="round" pathLength="1"/></svg>'
JS = r'''<script id="ab-js">(()=>{const R=document.getElementById('about');if(!R)return;R.classList.add('abjs');
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);if(e.target.classList.contains('abfacts'))count(e.target)}}),{threshold:.18,rootMargin:'0px 0px -6% 0px'});
R.querySelectorAll('.rv,.rvs').forEach(el=>io.observe(el));
const red=matchMedia('(prefers-reduced-motion: reduce)').matches;
function count(box){if(red)return;box.querySelectorAll('b').forEach(b=>{const t=b.textContent,m=t.match(/^([\d.,  ]*\d)(.*)$/);if(!m)return;const raw=m[1],suf=m[2],sep=(raw.match(/[.,  ]/)||[''])[0],n=parseInt(raw.replace(/\D/g,''),10),from=n>1900?n-17:0,t0=performance.now(),d=1600;
const fmt=v=>sep?String(v).replace(/\B(?=(\d{3})+(?!\d))/g,sep):String(v);
const step=now=>{const p=Math.min(1,(now-t0)/d),e=1-Math.pow(1-p,3);b.textContent=fmt(Math.round(from+(n-from)*e))+suf;if(p<1)requestAnimationFrame(step)};requestAnimationFrame(step)})}})()</script>'''
def script(t):
    t = re.sub(r'\*\*(.+?)\*\*', lambda m: f'<span class="sc">{m.group(1)}{O_SVG}</span>', t)
    t = re.sub(r'__(.+?)__', lambda m: f'<span class="sl">{m.group(1)}{U_SVG}</span>', t)
    t = re.sub(r'~~(.+?)~~', lambda m: f'<span class="sr">{m.group(1)}</span>', t)
    return t

def build():
    n = 0
    for lg in LANGS:
        c = C[lg]
        T = ROOT / ('program/isc-winter-2027/index.html' if lg == 'tr' else f'{lg}/program/isc-winter-2027/index.html')
        s = T.read_text(); a = s.index('<main'); b = s.index('</main>') + 7
        href = {'wk': wk(lg), 'pl': pl(lg), 'ig': IG}
        facts = ''.join(f'<div><b>{v}</b><span>{f}</span></div>' for v, f in zip(c['fv'], c['facts']))
        cards = []
        for i, (t, p, k, more) in enumerate(c['what']):
            lab = f'<span class="abact">{c["act"]} {ROMAN[i]}</span>'
            if k:
                ext = ' target="_blank" rel="noopener"' if k == 'ig' else ''
                cards.append(f'<a class="abcard" href="{href[k]}"{ext}>{lab}<h3>{t}</h3><p>{p}</p><span>{more} →</span></a>')
            else:
                cards.append(f'<div class="abcard abfest">{lab}<h3>{t}</h3><p>{p}</p><span>{more}</span></div>')
        vals = ''.join(f'<div class="abval"><i>0{i + 1}</i><h3>{t}</h3><p>{p}</p></div>' for i, (t, p) in enumerate(c['vals']))
        main = f'''<main id="about">
<section class="band pg"><div class="wrap">
  <a class="pgback" href="{pre(lg)}">{c["back"]}</a>
  <p class="abtag">{c["tag"]}</p>
  <h1 class="abh1">{c["h1"]}</h1>
  <div class="abscriptw rv"><svg class="abarrow" viewBox="0 0 120 90" aria-hidden="true"><path d="M8 10 C 40 2, 78 18, 70 46 S 40 76, 96 80" fill="none" stroke="#E4452F" stroke-width="3" stroke-linecap="round" pathLength="1"/><path d="M84 70 L98 80 L84 88" fill="none" stroke="#E4452F" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/></svg><p class="abscript">{script(c["lead"])}</p></div>
  <div class="abfacts rv">{facts}</div>
</div></section>
<section class="band"><div class="wrap abstory"><h2 class="abh2 rv">{c["story_h"]}<span class="abnote">{c["note"]}</span></h2><div>{"".join(f'<p class="rv">{p}</p>' for p in c["story"])}</div></div></section>
<section class="band"><div class="wrap"><h2 class="abh2 rv">{c["what_h"]}</h2><div class="abwhat rvs">{"".join(cards)}</div></div></section>
<section class="band"><div class="wrap"><h2 class="abh2 rv">{c["val_h"]}</h2><div class="abvals rvs">{vals}</div></div></section>
<section class="band"><div class="wrap"><div class="abcta rv"><div><p class="abhand">{c["hand"]}</p><h2>{c["cta_h"]}</h2><p>{c["cta_p"]}</p></div><div class="pgacts"><a class="btn solid" href="{wk(lg)}">{c["cta1"]}</a><a class="btn ghost" href="mailto:hello@notiyatro.com">{c["cta2"]}</a></div></div></div></section>
</main>'''
        s = s[:a] + main + s[b:]
        s = re.sub(r'<title>.*?</title>', f'<title>{c["title"]} — NO Tiyatro</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{c["desc"]}">', s, count=1)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(lg)}">', s)
        s = re.sub(r'<link rel="alternate" hreflang="([a-z-]+)" href="[^"]*">', lambda m: f'<link rel="alternate" hreflang="{m.group(1)}" href="{B}{url("en" if m.group(1) == "x-default" else m.group(1))}">', s)
        s = re.sub(r'(<meta property="og:(?:title|url|description)" content=")[^"]*(">)', lambda m: m.group(1) + {'title': c['title'], 'url': B + url(lg), 'description': c['desc']}[re.search(r'og:(\w+)', m.group(0)).group(1)] + m.group(2), s)
        s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
        s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
        s = s.replace('</style>', '</style>' + CSS, 1)
        s = s.replace('</body>', JS + '</body>', 1)
        out = ROOT / url(lg).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
    return n

# Altbilgi: marka sütunundaki kısa tanıtımın altına "Hakkımızda" bağlantısı (tüm sayfalar, tekrar çalıştırılabilir).
def footer():
    n = 0
    rx = re.compile(r'(<p class="fabout">[^<]*</p>)(?:<a class="farr fabl"[^>]*>[^<]*</a>)?')
    for f in ROOT.rglob('index.html'):
        if any(x in f.parts for x in ('node_modules', 'yonetim', 'tools')): continue
        s = f.read_text()
        m = re.search(r'<html lang="([a-z]{2})', s); lg = m.group(1) if m and m.group(1) in C else 'tr'
        t = rx.sub(lambda m: m.group(1) + f'<a class="farr fabl" href="{url(lg)}">{C[lg]["title"]}</a>', s)
        # Üst menü: "İletişim"in hemen önüne "Hakkımızda" (bir kez)
        def nav(m):
            n = re.sub(r'<a class="nvab"[^>]*>[^<]*</a>\s*', '', m.group(0))
            cur = ' aria-current="page"' if f.parent.as_posix().endswith(url(lg).rstrip('/')) else ''
            return re.sub(r'(<a href="[^"]*#iletisim")', f'<a class="nvab" href="{url(lg)}"{cur}>{C[lg]["title"]}</a>\n      \\1', n, count=1)
        t = re.sub(r'<nav class="main".*?</nav>', nav, t, count=1, flags=re.S)
        if t != s: f.write_text(t); n += 1
    return n

def sitemap():
    sm = ROOT / 'sitemap.xml'; s = sm.read_text()
    if '/hakkimizda/' in s: return 0
    import datetime; d = datetime.date.today().isoformat()
    alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{B}{url(l)}"/>' for l in LANGS)
    add = ''.join(f'<url><loc>{B}{url(l)}</loc><lastmod>{d}</lastmod>{alt}<priority>0.7</priority></url>\n' for l in LANGS)
    sm.write_text(s.replace('</urlset>', add + '</urlset>')); return 8

if __name__ == '__main__':
    print('about pages:', build(), 'footer:', footer(), 'sitemap:', sitemap())
