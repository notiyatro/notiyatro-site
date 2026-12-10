# Prodüksiyonlar sayfası: /produksiyonlar/ (TR) ve /{lang}/produksiyonlar/ (7 dil).
# Her dilin ana sayfasındaki #oyunlar bölümünden türetilir (ana sayfada da kalır). Menüdeki ve sayfalardaki
# "#oyunlar" bağlantıları bu sayfaya yönlenir. build.sh'ta make_contact.py'den sonra çalışır.
import re, pathlib, posixpath, datetime
ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
TITLE = {'tr': 'Prodüksiyonlar', 'en': 'Productions', 'de': 'Produktionen', 'ru': 'Постановки', 'fr': 'Productions', 'es': 'Producciones', 'it': 'Produzioni', 'el': 'Παραγωγές'}
DESC = {
 'tr': 'NO Tiyatro prodüksiyonları: NO Yapım’ın sahnelediği ve yapımcılığını üstlendiği oyunlar.',
 'en': 'NO Theatre productions: the plays staged and produced by NO Yapım.',
 'de': 'Produktionen von NO Theatre: die von NO Yapım inszenierten und produzierten Stücke.',
 'ru': 'Постановки NO Theatre: спектакли, поставленные и спродюсированные NO Yapım.',
 'fr': 'Productions de NO Theatre : les pièces mises en scène et produites par NO Yapım.',
 'es': 'Producciones de NO Theatre: las obras puestas en escena y producidas por NO Yapım.',
 'it': 'Produzioni di NO Theatre: gli spettacoli messi in scena e prodotti da NO Yapım.',
 'el': 'Παραγωγές του NO Theatre: οι παραστάσεις που ανέβασε και παρήγαγε η NO Yapım.',
}
CSS = """<style id="pr-css">body.prpage main>*:not(#oyunlar){display:none!important}body.prpage #bgpop{display:none!important}
body.prpage main{background:#000}
body.prpage #oyunlar{background:#000;color:#E0DBBA;padding:clamp(56px,8vw,120px) 0 clamp(64px,9vw,130px);min-height:calc(100vh - 80px);position:relative;overflow:hidden}
body.prpage #oyunlar::before{content:"";position:absolute;right:-120px;top:-140px;width:520px;height:520px;border-radius:50%;background:radial-gradient(circle,rgba(228,69,47,.22),rgba(228,69,47,0) 65%);pointer-events:none}
body.prpage #oyunlar .head{margin-bottom:clamp(36px,5vw,64px)}
body.prpage #oyunlar .kick2{font-family:Caveat,cursive!important;font-weight:600;font-size:clamp(28px,3vw,38px);letter-spacing:0;text-transform:none;color:#E4452F;margin:0 0 6px;transform:rotate(-2deg);display:inline-block}
body.prpage #oyunlar h2{font-family:"Trim Web",Gilroy,sans-serif!important;font-weight:700;font-size:clamp(52px,8.5vw,118px);line-height:.9;letter-spacing:-.025em;color:#E0DBBA;margin:0}
body.prpage #oyunlar .lede{font-family:Gilroy,sans-serif;font-weight:400;font-size:clamp(17px,1.6vw,20px);line-height:1.55;color:rgba(224,219,186,.78);max-width:58ch;margin-top:20px!important}
body.prpage .plays{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(18px,2.4vw,30px)}
body.prpage .play{margin:0;display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1fr);gap:clamp(18px,2vw,28px);align-items:start;background:#0d0d0d;border:1px solid rgba(224,219,186,.14);border-radius:26px;padding:clamp(16px,1.8vw,24px);transition:border-color .25s,transform .25s}
body.prpage .play:hover{border-color:#E4452F;transform:translateY(-3px)}
body.prpage .play img{border-radius:16px;box-shadow:0 24px 50px -24px rgba(0,0,0,.9)}
body.prpage .play:hover img{transform:none}
body.prpage .play figcaption{margin:4px 0 0;display:flex;flex-direction:column;gap:0}
body.prpage .play b{font-family:"Trim Web",Gilroy,sans-serif!important;font-weight:700;font-size:clamp(28px,2.6vw,38px);line-height:1;letter-spacing:-.015em;color:#E0DBBA}
body.prpage .play .yr{font-family:Gilroy,sans-serif;font-weight:800;font-size:12px;letter-spacing:.16em;color:#E4452F;margin-top:10px}
body.prpage .play .plot{font-family:Gilroy,sans-serif;font-weight:400;font-size:15px;line-height:1.62;color:rgba(224,219,186,.82);margin:16px 0 0}
body.prpage .play .credits{display:grid;grid-template-columns:auto 1fr;gap:7px 14px;margin:18px 0 0;padding-top:16px;border-top:1px solid rgba(224,219,186,.16);font-family:Gilroy,sans-serif}
body.prpage .play .credits dt{font-weight:700;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:rgba(224,219,186,.5);padding-top:3px}
body.prpage .play .credits dd{margin:0;font-size:14px;line-height:1.45;color:#E0DBBA}
body.prpage .play .credits dt:first-of-type{color:#E4452F}
body.prpage .play .credits dd:first-of-type{font-weight:800;color:#E4452F}
@media(max-width:1100px){body.prpage .play{grid-template-columns:1fr}body.prpage .play img{max-width:360px}}
@media(max-width:760px){body.prpage #oyunlar .wrap{padding-left:20px;padding-right:20px}body.prpage #oyunlar h2{font-size:clamp(30px,8.6vw,56px)}body.prpage .plays{grid-template-columns:1fr}body.prpage .play img{max-width:none}}
</style>"""
def src(l): return ROOT / ('index.html' if l == 'tr' else f'{l}/index.html')
def url(l): return '/produksiyonlar/' if l == 'tr' else f'/{l}/produksiyonlar/'
def home(l): return '/' if l == 'tr' else f'/{l}/'

def build():
    n = 0
    for l in LANGS:
        s = src(l).read_text()
        title = f'{TITLE[l]} — NO Tiyatro'
        s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC[l]}">', s, count=1)
        def absu(m):
            u = m.group(2)
            if re.match(r'^(/|#|https?:|mailto:|tel:|data:|javascript:|whatsapp:|sms:|\$\{|\')', u) or '+' in u: return m.group(0)
            path = posixpath.normpath(posixpath.join(home(l), u)) + ('/' if u.endswith('/') else '')
            return m.group(1) + path.replace('//', '/') + m.group(3)
        s = re.sub(r'((?:href|src)=")([^"]*)(")', absu, s)
        # Ana sayfaya ait iç bağlantılar (#hediyeler, #pass …) ana sayfaya dönsün
        s = re.sub(r'(<a\b[^>]*?\shref=")#(?!oyunlar")([A-Za-z][\w-]*)"', lambda m: f'{m.group(1)}{home(l)}#{m.group(2)}"', s)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(l)}">', s)
        s = re.sub(r'(<link rel="alternate" hreflang="([a-z]{2})" href=")[^"]*(">)', lambda m: m.group(1) + B + url(m.group(2)) + m.group(3), s)
        s = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(">)', lambda m: m.group(1) + B + url('en') + m.group(2), s)
        s = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + B + url(l) + m.group(2), s)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + title + m.group(2), s)
        s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
        if re.search(r'<body[^>]*class="', s): s = re.sub(r'(<body[^>]*class=")', r'\1prpage ', s, count=1)
        else: s = s.replace('<body', '<body class="prpage"', 1)
        s = s.replace('</head>', CSS + '</head>', 1)
        s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
        out = ROOT / url(l).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
    return n

def relink():
    n = 0
    for f in ROOT.rglob('index.html'):
        rel = f.relative_to(ROOT).parts
        if rel[0] in ('tools', 'node_modules', 'netlify', 'yonetim'): continue
        if 'produksiyonlar' in rel: continue
        l = rel[0] if rel[0] in LANGS[1:] else 'tr'
        s = f.read_text(); t = re.sub(r'href="(?:[^"#]*)#oyunlar"', f'href="{url(l)}"', s)
        if t != s: f.write_text(t); n += 1
    return n

def sitemap():
    sm = ROOT / 'sitemap.xml'; s = sm.read_text()
    if '/produksiyonlar/' in s: return 0
    d = datetime.date.today().isoformat()
    alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{B}{url(l)}"/>' for l in LANGS)
    add = ''.join(f'<url><loc>{B}{url(l)}</loc><lastmod>{d}</lastmod>{alt}<priority>0.7</priority></url>\n' for l in LANGS)
    sm.write_text(s.replace('</urlset>', add + '</urlset>')); return 8

if __name__ == '__main__':
    print('production pages:', build(), 'relinked:', relink(), 'sitemap:', sitemap())
