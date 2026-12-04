# Ana sayfa eki (8 dil): Socialbrands 2025 soğuk damga rozeti (hero'nun üstü). Idempotent; eski haber şeridini de temizler.
import re
from pathlib import Path
ROOT = Path('/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']

BADGE = {
 'tr': 'Socialbrands 2025 verilerine göre Türkiye’nin 1 numaralı kültür-sanat Instagram sayfası',
 'en': 'Türkiye’s No. 1 arts and culture Instagram page, according to Socialbrands 2025 data',
 'de': 'Laut Socialbrands-Daten 2025 die Nr. 1 unter den Kunst- und Kultur-Instagram-Seiten der Türkei',
 'ru': '№ 1 среди Instagram-страниц о культуре и искусстве в Турции по данным Socialbrands 2025',
 'fr': 'Page Instagram arts et culture n° 1 en Turquie, selon les données Socialbrands 2025',
 'es': 'La página de Instagram de arte y cultura n.º 1 de Turquía, según datos de Socialbrands 2025',
 'it': 'La pagina Instagram di arte e cultura n. 1 in Turchia, secondo i dati Socialbrands 2025',
 'el': 'Η Νο 1 σελίδα τέχνης και πολιτισμού στο Instagram στην Τουρκία, σύμφωνα με τα στοιχεία της Socialbrands 2025',
}
SEAL = {
 'tr': ('SOCIALBRANDS 2025 · KÜLTÜR-SANAT · INSTAGRAM · ', 'TÜRKİYE'),
 'en': ('SOCIALBRANDS 2025 · ARTS & CULTURE · INSTAGRAM · ', 'TÜRKİYE'),
 'de': ('SOCIALBRANDS 2025 · KUNST & KULTUR · INSTAGRAM · ', 'TÜRKEI'),
 'ru': ('SOCIALBRANDS 2025 · КУЛЬТУРА И ИСКУССТВО · INSTAGRAM · ', 'ТУРЦИЯ'),
 'fr': ('SOCIALBRANDS 2025 · ARTS ET CULTURE · INSTAGRAM · ', 'TURQUIE'),
 'es': ('SOCIALBRANDS 2025 · ARTE Y CULTURA · INSTAGRAM · ', 'TURQUÍA'),
 'it': ('SOCIALBRANDS 2025 · ARTE E CULTURA · INSTAGRAM · ', 'TURCHIA'),
 'el': ('SOCIALBRANDS 2025 · ΤΕΧΝΗ & ΠΟΛΙΤΙΣΜΟΣ · INSTAGRAM · ', 'ΤΟΥΡΚΙΑ'),
}
SCALLOP = 'M156.00,80.00 150.78,85.57 155.06,91.89 149.04,96.57 152.28,103.49 145.60,107.17 147.72,114.50 140.54,117.10 141.49,124.67 133.99,126.11 133.74,133.74 126.11,133.99 124.67,141.49 117.10,140.54 114.50,147.72 107.17,145.60 103.49,152.28 96.57,149.04 91.89,155.06 85.57,150.78 80.00,156.00 74.43,150.78 68.11,155.06 63.43,149.04 56.51,152.28 52.83,145.60 45.50,147.72 42.90,140.54 35.33,141.49 33.89,133.99 26.26,133.74 26.01,126.11 18.51,124.67 19.46,117.10 12.28,114.50 14.40,107.17 7.72,103.49 10.96,96.57 4.94,91.89 9.22,85.57 4.00,80.00 9.22,74.43 4.94,68.11 10.96,63.43 7.72,56.51 14.40,52.83 12.28,45.50 19.46,42.90 18.51,35.33 26.01,33.89 26.26,26.26 33.89,26.01 35.33,18.51 42.90,19.46 45.50,12.28 52.83,14.40 56.51,7.72 63.43,10.96 68.11,4.94 74.43,9.22 80.00,4.00 85.57,9.22 91.89,4.94 96.57,10.96 103.49,7.72 107.17,14.40 114.50,12.28 117.10,19.46 124.67,18.51 126.11,26.01 133.74,26.26 133.99,33.89 141.49,35.33 140.54,42.90 147.72,45.50 145.60,52.83 152.28,56.51 149.04,63.43 155.06,68.11 150.78,74.43Z'
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.2" fill="currentColor"/></svg>'

CSS = '''<style id="hx-css">
#sezon{padding-top:clamp(28px,3.5vw,52px)}
.igseal{display:flex;align-items:center;gap:18px;margin:0 0 22px;color:#5c5640;text-decoration:none;max-width:560px}
.igseal svg{flex:none;width:118px;height:118px;transform:rotate(-9deg);filter:drop-shadow(1px 2px 2px rgba(0,0,0,.18));transition:transform .3s}
.igseal:hover svg{transform:rotate(0)}
.igseal span{font-size:14.5px;line-height:1.45;color:#3a3628}
.igseal span b{display:block;font-size:13px;letter-spacing:.02em;color:#E4452F;margin-bottom:2px}
@media (max-width:600px){.igseal svg{width:96px;height:96px}.igseal span{font-size:13px}}
/* sinematik koyu hero */
section[aria-labelledby="h-hero"]{position:relative;isolation:isolate;background:#0b0b0b;color:#E0DBBA;padding-top:clamp(40px,6vw,96px);padding-bottom:clamp(40px,6vw,96px);overflow:hidden}
section[aria-labelledby="h-hero"]::before{content:"";position:absolute;inset:0;z-index:-2;background:url(/img/s-isc-winter-2026.jpg) center 35%/cover no-repeat;filter:grayscale(.35) contrast(1.05);transform:scale(1.04)}
section[aria-labelledby="h-hero"]::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(8,8,8,.96) 0%,rgba(8,8,8,.86) 42%,rgba(8,8,8,.55) 100%),linear-gradient(0deg,rgba(8,8,8,.9),rgba(8,8,8,0) 45%)}
section[aria-labelledby="h-hero"] .hero{padding-top:0}
section[aria-labelledby="h-hero"] h1{color:#E0DBBA;font-size:clamp(46px,7vw,104px);line-height:1;letter-spacing:-.01em}
section[aria-labelledby="h-hero"] .kick{color:#DC7781}
section[aria-labelledby="h-hero"] .lede{color:rgba(224,219,186,.82)}
section[aria-labelledby="h-hero"] .btn.solid{background:#E4452F;border-color:#E4452F;color:#fff}
section[aria-labelledby="h-hero"] .btn.solid:hover{background:transparent;color:#E0DBBA;border-color:#E0DBBA}
section[aria-labelledby="h-hero"] .btn.ghost{color:#E0DBBA;border-color:rgba(224,219,186,.6)}
section[aria-labelledby="h-hero"] .btn.ghost:hover{background:#E0DBBA;color:#000;border-color:#E0DBBA}
section[aria-labelledby="h-hero"] .track{box-shadow:0 40px 80px -30px rgba(0,0,0,.9);outline:1px solid rgba(224,219,186,.14)}
section[aria-labelledby="h-hero"] .igseal span{color:rgba(224,219,186,.85)}
section[aria-labelledby="h-hero"] .igseal span b{color:#DC7781}
section[aria-labelledby="h-hero"] .igseal svg{filter:drop-shadow(2px 6px 10px rgba(0,0,0,.55))}
section[aria-labelledby="h-hero"] :is(.dots,.sbtn,.snav) *{border-color:rgba(224,219,186,.5)}
</style>'''

def badge(l):
    ring, mid = SEAL[l]
    uid = f'sr{l}'
    svg = (f'<svg viewBox="0 0 160 160" role="img" aria-label="#1 · {ring.strip(" ·")}">'
           f'<defs><radialGradient id="{uid}g" cx="35%" cy="30%" r="80%"><stop offset="0" stop-color="#F6F2DE"/><stop offset="1" stop-color="#D9D1AC"/></radialGradient>'
           f'<filter id="{uid}e"><feDropShadow dx="-.6" dy="-.6" stdDeviation=".3" flood-color="#fff" flood-opacity=".9"/><feDropShadow dx=".7" dy=".9" stdDeviation=".4" flood-color="#6d6646" flood-opacity=".55"/></filter>'
           f'<path id="{uid}p" d="M80,80 m-52,0 a52,52 0 1,1 104,0 a52,52 0 1,1 -104,0"/></defs>'
           f'<path d="{SCALLOP}" fill="url(#{uid}g)"/>'
           f'<g filter="url(#{uid}e)" fill="none" stroke="#B3AA82"><circle cx="80" cy="80" r="64" stroke-width="1.6"/><circle cx="80" cy="80" r="41" stroke-width="1.2"/></g>'
           f'<g filter="url(#{uid}e)" fill="#8C845F" font-family="Urbanist,system-ui,sans-serif">'
           f'<text font-size="9.6" font-weight="800" letter-spacing=".4"><textPath href="#{uid}p" textLength="{2*3.14159*52:.1f}" lengthAdjust="spacing">{ring}</textPath></text>'
           f'<text x="80" y="88" text-anchor="middle" font-size="34" font-weight="900" fill="#E4452F">#1</text>'
           f'<text x="80" y="104" text-anchor="middle" font-size="8.6" font-weight="800" letter-spacing="1.2">{mid}</text></g></svg>')
    return (f'<a class="igseal" href="https://www.instagram.com/notiyatro/" target="_blank" rel="noopener">{svg}'
            f'<span><b>@notiyatro</b>{BADGE[l]}</span></a>')

TRIM = """<style id="trim-css">@font-face{font-family:"Trim Web";font-weight:100 900;font-display:swap;src:url(/img/fonts/trim-web-bold.woff2) format("woff2")}
h1,h2,h3{font-family:"Trim Web",Urbanist,"Gilroy",system-ui,sans-serif;font-weight:700}
:lang(ru) :is(h1,h2,h3),:lang(el) :is(h1,h2,h3){font-family:inherit;font-weight:900}</style>"""
H1 = {'tr': 'Sahnede, Perdede ve Hayatın İçinde.', 'en': 'On Stage, On Screen and In Life.'}
TRX = re.compile(r'<style id="trim-css">.*?</style>', re.S)

RX = re.compile(r'<style id="hx-css">.*?</style>|<div class="nticker".*?<script id="hx-js">.*?</script>|<a class="ig(?:badge|seal)".*?</svg>.*?</a>', re.S)

def main():
    n = 0
    for l in LANGS:
        f = ROOT / 'index.html' if l == 'tr' else ROOT / l / 'index.html'
        s = RX.sub('', f.read_text())
        s = s.replace('</head>', CSS + '</head>', 1)
        s = s.replace('<p class="kick">', badge(l) + '<p class="kick">', 1)
        if l in H1: s = re.sub(r'(<h1 id="h-hero">)[^<]*', lambda m: m.group(1) + H1[l], s, count=1)
        f.write_text(s); n += 1
    m = 0
    for f in ROOT.rglob('index.html'):
        if any(p in f.parts for p in ('node_modules', 'tools', '.git')): continue
        t = f.read_text()
        if '</head>' not in t: continue
        u = TRX.sub('', t).replace('</head>', TRIM + '</head>', 1)
        if u != t: f.write_text(u)
        m += 1
    print('home extras', n, '· trim', m)

if __name__ == '__main__':
    main()
