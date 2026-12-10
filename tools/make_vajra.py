# Vajra Theatre sayfası: /vajra/ (TR) ve /{lang}/vajra/ (7 dil).
# Her dilin ana sayfasındaki #partner bölümünden türetilir (metinler zaten 8 dilde orada).
# Sitedeki tüm "#partner" bağlantıları bu sayfaya yönlenir.
# build.sh'ta make_checkout.py'den sonra, optimize_html.py'den önce çalışır.
import re, pathlib, posixpath, datetime
ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
DESC = {
    'tr': 'Vajra Theatre: Karen Yazel Yivli tarafından kurulan bağımsız sahne sanatları girişimi ve NO Tiyatro’nun program ortağı.',
    'en': 'Vajra Theatre: an independent performing arts initiative founded by Karen Yazel Yivli and programme partner of NO Theatre.',
    'de': 'Vajra Theatre: eine unabhängige Initiative für darstellende Künste, gegründet von Karen Yazel Yivli, Programmpartner von NO Theatre.',
    'ru': 'Vajra Theatre — независимая инициатива в сфере исполнительских искусств, основанная Карен Язель Йивли, программный партнёр NO Theatre.',
    'fr': 'Vajra Theatre : une initiative indépendante des arts de la scène fondée par Karen Yazel Yivli, partenaire de programme de NO Theatre.',
    'es': 'Vajra Theatre: una iniciativa independiente de artes escénicas fundada por Karen Yazel Yivli, socia de programas de NO Theatre.',
    'it': 'Vajra Theatre: un’iniziativa indipendente di arti performative fondata da Karen Yazel Yivli, partner di programma di NO Theatre.',
    'el': 'Vajra Theatre: ανεξάρτητη πρωτοβουλία παραστατικών τεχνών που ίδρυσε η Karen Yazel Yivli, συνεργάτης προγραμμάτων του NO Theatre.',
}
FOLLOW = {'tr': 'Instagram’da takip edin', 'en': 'Follow on Instagram', 'de': 'Auf Instagram folgen', 'ru': 'Подписаться в Instagram',
          'fr': 'Suivre sur Instagram', 'es': 'Seguir en Instagram', 'it': 'Segui su Instagram', 'el': 'Ακολουθήστε στο Instagram'}
CSS = ('<style id="vj-css">body.vjpage main>*:not(#partner){display:none!important}'
       'body.vjpage #partner{min-height:calc(100vh - 80px)}'
       '.vjig{margin-top:28px}.vjig a{display:inline-flex;gap:10px;align-items:center;font:700 15px/1 Gilroy,sans-serif;color:#000;'
       'border:2px solid #000;border-radius:999px;padding:12px 20px;text-decoration:none;background:#fff}.vjig a:hover{background:#000;color:#fff}</style>')
def src(l): return ROOT / ('index.html' if l == 'tr' else f'{l}/index.html')
def url(l): return '/vajra/' if l == 'tr' else f'/{l}/vajra/'
def home(l): return '/' if l == 'tr' else f'/{l}/'

def build():
    n = 0
    for l in LANGS:
        s = src(l).read_text()
        s = re.sub(r'<title>.*?</title>', '<title>Vajra Theatre — NO Tiyatro</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC[l]}">', s, count=1)
        def absu(m):
            u = m.group(2)
            if re.match(r'^(/|#|https?:|mailto:|tel:|data:|javascript:|whatsapp:|sms:|\$\{|\')', u) or '+' in u: return m.group(0)
            path = posixpath.normpath(posixpath.join(home(l), u)) + ('/' if u.endswith('/') else '')
            return m.group(1) + path.replace('//', '/') + m.group(3)
        s = re.sub(r'((?:href|src)=")([^"]*)(")', absu, s)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(l)}">', s)
        s = re.sub(r'(<link rel="alternate" hreflang="([a-z]{2})" href=")[^"]*(">)', lambda m: m.group(1) + B + url(m.group(2)) + m.group(3), s)
        s = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(">)', lambda m: m.group(1) + B + url('en') + m.group(2), s)
        s = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + B + url(l) + m.group(2), s)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', r'\1Vajra Theatre — NO Tiyatro\2', s)
        s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
        if re.search(r'<body[^>]*class="', s): s = re.sub(r'(<body[^>]*class=")', r'\1vjpage ', s, count=1)
        else: s = s.replace('<body', '<body class="vjpage"', 1)
        s = s.replace('</head>', CSS + '</head>', 1)
        i = s.find('id="partner"'); j = s.find('</section>', i)
        s = s[:i] + re.sub(r'<details(?![^>]*\bopen\b)', '<details open', s[i:j], count=1) + s[j:]; j = s.find('</section>', i)
        s = s[:j] + f'<div class="wrap vjig"><a href="https://www.instagram.com/vajra.theatre/" target="_blank" rel="noopener">{FOLLOW[l]} · @vajra.theatre ↗</a></div>' + s[j:]
        s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
        out = ROOT / url(l).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
    return n

def relink():
    # Sitedeki tüm #partner bağlantılarını Vajra sayfasına çevir (ana sayfa dahil).
    n = 0
    for f in ROOT.rglob('index.html'):
        rel = f.relative_to(ROOT).parts
        if rel[0] in ('tools', 'node_modules', 'netlify'): continue
        l = rel[0] if rel[0] in LANGS[1:] else 'tr'
        s = f.read_text(); t = re.sub(r'href="[^"]*#partner"', f'href="{url(l)}"', s)
        if t != s: f.write_text(t); n += 1
    return n

def sitemap():
    sm = ROOT / 'sitemap.xml'; s = sm.read_text()
    if '/vajra/' in s: return 0
    d = datetime.date.today().isoformat()
    alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{B}{url(l)}"/>' for l in LANGS)
    add = ''.join(f'<url><loc>{B}{url(l)}</loc><lastmod>{d}</lastmod>{alt}<priority>0.6</priority></url>\n' for l in LANGS)
    sm.write_text(s.replace('</urlset>', add + '</urlset>')); return 8

if __name__ == '__main__':
    print('vajra pages:', build(), 'relinked:', relink(), 'sitemap:', sitemap())
