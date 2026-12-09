# Sipariş sayfası: sepetten "Siparişi ver" ile açılan ayrı ödeme/teslimat sayfası.
# /siparis/ (TR) ve /{lang}/order/ (7 dil). Her dilin ana sayfasından türetilir; ana sayfadaki sepet kodu
# body.ckpage sınıfını görünce yalnızca sepeti ve ödeme formunu sayfa olarak gösterir.
# build.sh'ta make_home_extras.py'den sonra, optimize_html.py'den önce çalışır.
import re, pathlib
ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
TITLE = {'tr': 'Sipariş', 'en': 'Checkout', 'de': 'Kasse', 'ru': 'Оформление заказа', 'fr': 'Commande', 'es': 'Pedido', 'it': 'Ordine', 'el': 'Παραγγελία'}
def src(l): return ROOT / ('index.html' if l == 'tr' else f'{l}/index.html')
def url(l): return '/siparis/' if l == 'tr' else f'/{l}/order/'
def home(l): return '/' if l == 'tr' else f'/{l}/'

n = 0
for l in LANGS:
    s = src(l).read_text()
    s = re.sub(r'<title>.*?</title>', f'<title>{TITLE[l]} — NO Tiyatro</title>', s, count=1)
    # Ana sayfadaki göreli bağlantılar aynı yere çıksın
    import posixpath
    def absu(m):
        u = m.group(2)
        if re.match(r'^(/|#|https?:|mailto:|tel:|data:|javascript:|whatsapp:|sms:|\$\{|\')', u) or '+' in u: return m.group(0)
        path = posixpath.normpath(posixpath.join(home(l), u)) + ('/' if u.endswith('/') else '')
        return m.group(1) + path.replace('//', '/') + m.group(3)
    s = re.sub(r'((?:href|src)=")([^"]*)(")', absu, s)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(l)}">', s)
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\s*', '', s)
    s = re.sub(r'<meta name="robots" content="[^"]*">', '', s)
    s = s.replace('</title>', '</title><meta name="robots" content="noindex, nofollow">', 1)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<body([^>]*)>', lambda m: (f'<body{m.group(1)}>' if 'class=' not in m.group(1) else m.group(0)), s, count=1)
    if re.search(r'<body[^>]*class="', s):
        s = re.sub(r'(<body[^>]*class=")', r'\1ckpage ', s, count=1)
    else:
        s = re.sub(r'<body', '<body class="ckpage"', s, count=1)
    # Dil seçici: diğer dillerin sipariş sayfasına gitsin
    s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
    out = ROOT / url(l).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
print('checkout pages:', n)
