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
CSS = ('<style id="pr-css">body.prpage main>*:not(#oyunlar){display:none!important}body.prpage #bgpop{display:none!important}'
       'body.prpage #oyunlar{min-height:calc(100vh - 80px)}</style>')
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
