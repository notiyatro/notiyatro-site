# Yasal metinlerin 7 dildeki çevirileri: /{lang}/legal/{slug}/ ve /{lang}/legal/.
# Ayrıca TR dışı sayfalardaki /yasal/ bağlantılarını ilgili dilin legal sayfasına çevirir ve "(TR)" etiketlerini kaldırır.
# build.sh'ın en sonunda (make_programs.mjs'ten sonra) çalışır; idempotent.
import os, re, pathlib
from legal_i18n import core
_mp = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_payment.py')).read()
LEGAL_CSS = re.search(r"LEGAL_CSS = '''(.*?)'''", _mp, re.S).group(1)

ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
ALL = ('tr',) + core.LANGS
NAMES = {'tr': 'Türkçe', 'en': 'English', 'de': 'Deutsch', 'ru': 'Русский', 'fr': 'Français', 'es': 'Español', 'it': 'Italiano', 'el': 'Ελληνικά'}
LIST_CSS = '.lg .lg-list{list-style:none;padding:0;display:grid;gap:10px;margin:26px 0}.lg-list a{display:block;border:1.5px solid #000;border-radius:16px;padding:18px 20px;font-size:18px;text-decoration:none}.lg-list a:hover{background:#F6F4EA}.lg-note{background:#fff4d6;border-radius:12px;padding:12px 16px;font-size:14px;margin:0 0 24px}'

def url(lg, slug=''):
    if lg == 'tr': return '/yasal/' + (slug + '/' if slug else '')
    return f'/{lg}/legal/' + (slug + '/' if slug else '')

def template(lg):
    src = (ROOT / lg / 'apply' / 'index.html').read_text()
    # sayfaya özel form betiğini çıkar (menü betiği kalsın)
    a = src.index('</main>')
    tail = src[a:]
    tail = re.sub(r'<script>\s*\{\s*const X = \{.*?</script>\n?', '', tail, flags=re.S)
    tail = re.sub(r'<script>(?!\{const h=document)(?:(?!</script>).)*?apform.*?</script>\n?', '', tail, flags=re.S)
    head_body = src[:src.index('<main>')]
    head_body = re.sub(r'<!--seo-->.*?<!--/seo-->', '', head_body, flags=re.S)
    head_body = re.sub(r'<link rel="(?:alternate|canonical)"[^>]*>\n?', '', head_body)
    head_body = re.sub(r'<meta name="description"[^>]*>\n?', '', head_body)
    head_body = re.sub(r'<meta name="robots"[^>]*>', '', head_body)
    head_body = head_body.replace('</style>', LEGAL_CSS + LIST_CSS + '</style>', 1)
    return head_body, tail

def absolutize(s, base):
    def rel(m):
        attr, u = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|tel:|/|data:|javascript:|#)', u) or u == '': return m.group(0)
        v = os.path.normpath(base + u)
        if u.endswith('/') and v != '/': v += '/'
        return f'{attr}="{v}"'
    return re.sub(r'(?<![\w-])(href|src)="([^"]*)"', rel, s)

def page(lg, slug, title, desc, main):
    head_body, tail = template(lg)
    head_body = absolutize(head_body, f'/{lg}/apply/'); tail = absolutize(tail, f'/{lg}/apply/')
    # dil menüsü: /X/apply/ -> legal karşılığı
    def sw(m):
        x = m.group(2)
        return f'{m.group(1)}href="{url(x, slug)}" hreflang="{x}"'
    head_body = re.sub(r'(<a )href="[^"]*" hreflang="([a-z]{2})"', sw, head_body)
    tail = re.sub(r'(<a )href="[^"]*" hreflang="([a-z]{2})"', sw, tail)
    u = B + url(lg, slug)
    seo = [f'<meta name="description" content="{desc}">', f'<link rel="canonical" href="{u}">']
    seo += [f'<link rel="alternate" hreflang="{x}" href="{B + url(x, slug)}">' for x in ALL]
    seo.append(f'<link rel="alternate" hreflang="x-default" href="{B + url("en", slug)}">')
    head_body = re.sub(r'<title>.*?</title>', f'<title>{title} — NO Tiyatro</title>', head_body, count=1)
    head_body = head_body.replace('</head>', '<!--seo-->' + ''.join(seo) + '<!--/seo--></head>', 1)
    return head_body + '<main>\n' + main + '\n' + tail

def build():
    n = 0
    for lg in core.LANGS:
        m = core.mod(lg); U = m.UI
        nav = lambda cur: ''.join(f'<a href="{url(lg, k)}"' + (' aria-current="page"' if k == cur else '') + f'>{m.TITLES[k]}</a>' for k in core.SLUGS)
        note = f'<p class="lg-note">{U["note"]}</p>'
        for slug in core.SLUGS:
            body = core.body(lg, slug).replace('href="../', f'href="{url(lg)}')
            main = (f'<section class="band"><div class="wrap lg"><p class="kick2">{U["kick"]}</p><h1>{m.TITLES[slug]}</h1>{note}{body}'
                    f'<p class="lg-date">{U["updated"]}</p><nav class="lg-nav" aria-label="{U["nav"]}">{nav(slug)}</nav></div></section>')
            p = ROOT / lg / 'legal' / slug / 'index.html'; p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(page(lg, slug, m.TITLES[slug], U['index_intro'][:150].rsplit(' ', 1)[0] + '…', main)); n += 1
        items = ''.join(f'<li><a href="{url(lg, k)}">{m.TITLES[k]}</a></li>' for k in core.SLUGS)
        main = (f'<section class="band"><div class="wrap lg"><p class="kick2">{U["kick"]}</p><h1>{U["index_title"]}</h1><p>{U["index_intro"]}</p>'
                f'{note}<ul class="lg-list">{items}</ul>{core.seller(lg)}</div></section>')
        p = ROOT / lg / 'legal' / 'index.html'; p.write_text(page(lg, '', U['index_title'], U['index_intro'][:150].rsplit(' ', 1)[0] + '…', main)); n += 1
    return n

YAS = re.compile(r'(href=\\?")(?:(?:\.\./)+|/)yasal/')
def rewire():
    n = 0
    for lg in core.LANGS:
        for p in (ROOT / lg).rglob('*.html'):
            if '/legal/' in str(p): continue
            s0 = s = p.read_text()
            s = YAS.sub(lambda mm: mm.group(1) + f'/{lg}/legal/', s)
            s = s.replace('href="/odeme/?p=', 'href="/en/payment/?p=')
            s = s.replace(' (TR)</a>', '</a>').replace(', TR)</a>', ')</a>')
            s = s.replace(' (TR)<', '<').replace(', TR)<', ')<')
            if s != s0: p.write_text(s); n += 1
    return n

if __name__ == '__main__':
    r = rewire(); print('legal pages:', build(), '· rewired files:', r)
