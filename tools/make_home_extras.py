# Ana sayfa ekleri (8 dil): Socialbrands rozeti (hero'nun üstü) ve kayan sahne haberleri şeridi (menünün altı).
# Haberler /api/news'ten gelir (The Stage başlıkları, DeepL çevirisi). Idempotent.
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
TICK = {
 'tr': ('Sahne Haberleri', 'Kaynak'), 'en': ('Stage News', 'Source'), 'de': ('Bühnennews', 'Quelle'),
 'ru': ('Новости сцены', 'Источник'), 'fr': ('Actualités de la scène', 'Source'), 'es': ('Noticias de escena', 'Fuente'),
 'it': ('Notizie dal palcoscenico', 'Fonte'), 'el': ('Νέα της σκηνής', 'Πηγή'),
}
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.2" fill="currentColor"/></svg>'

CSS = '''<style id="hx-css">
.igbadge{display:inline-flex;align-items:center;gap:12px;margin:0 0 22px;padding:8px 16px 8px 8px;border-radius:999px;background:#000;color:#E0DBBA;text-decoration:none;font-size:14px;line-height:1.35;max-width:100%}
.igbadge b{flex:none;display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:#E4452F;color:#fff;font-size:15px;font-weight:900}
.igbadge svg{flex:none;width:18px;height:18px}
.igbadge:hover{background:#1a1a1a}
.nticker{display:flex;align-items:stretch;background:#000;color:#E0DBBA;font-size:14px;border-bottom:1px solid #222;overflow:hidden}
.nticker[hidden]{display:none}
.nticker .ntl{flex:none;display:flex;align-items:center;gap:8px;padding:0 14px;background:#E4452F;color:#fff;font-weight:800;font-size:12.5px;letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.nticker .ntv{position:relative;flex:1;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent,#000 3%,#000 97%,transparent);mask-image:linear-gradient(90deg,transparent,#000 3%,#000 97%,transparent)}
.nticker .ntr{display:flex;width:max-content;animation:ntscroll var(--d,60s) linear infinite}
.nticker:hover .ntr,.nticker:focus-within .ntr{animation-play-state:paused}
.nticker a{display:flex;align-items:center;gap:10px;padding:10px 22px;color:#E0DBBA;text-decoration:none;white-space:nowrap}
.nticker a:hover{color:#fff}
.nticker a::before{content:"";width:6px;height:6px;border-radius:50%;background:#E4452F;flex:none}
.nticker .nts{flex:none;display:flex;align-items:center;padding:0 14px;color:#8d8875;font-size:12px;white-space:nowrap}
@keyframes ntscroll{to{transform:translateX(-50%)}}
@media (prefers-reduced-motion:reduce){.nticker .ntr{animation:none}.nticker .ntv{overflow-x:auto}}
@media (max-width:600px){.nticker .nts{display:none}.igbadge{font-size:13px}}
</style>'''

def ticker(l):
    lab, src = TICK[l]
    js = '''<script id="hx-js">(function(){var el=document.getElementById('nticker');if(!el)return;var L='%s';
fetch('/api/news').then(function(r){return r.ok?r.json():null}).then(function(d){if(!d||!d.items||!d.items.length)return;
var row=el.querySelector('.ntr'),h='';d.items.forEach(function(i){var t=(i[L]||i.en||'').replace(/[<>&"]/g,function(c){return{'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;'}[c]});
if(t)h+='<a href="'+encodeURI(i.url)+'" target="_blank" rel="noopener">'+t+'</a>'});if(!h)return;
row.innerHTML=h+h.replace(/<a /g,'<a tabindex="-1" aria-hidden="true" ');el.hidden=false;
requestAnimationFrame(function(){row.style.setProperty('--d',Math.max(30,row.scrollWidth/2/60)+'s')})}).catch(function(){})})();</script>''' % l
    return (f'<div class="nticker" id="nticker" hidden aria-label="{lab}"><span class="ntl">{lab}</span>'
            f'<div class="ntv"><div class="ntr"></div></div><span class="nts">{src}: The Stage</span></div>{js}')

def badge(l):
    return f'<a class="igbadge" href="https://www.instagram.com/notiyatro/" target="_blank" rel="noopener"><b>#1</b>{IG}<span>{BADGE[l]}</span></a>'

RX = re.compile(r'<style id="hx-css">.*?</style>|<div class="nticker".*?<script id="hx-js">.*?</script>|<a class="igbadge".*?</a>', re.S)

def main():
    n = 0
    for l in LANGS:
        f = ROOT / 'index.html' if l == 'tr' else ROOT / l / 'index.html'
        s = RX.sub('', f.read_text())
        s = s.replace('</head>', CSS + '</head>', 1)
        s = s.replace('</header>', '</header>\n' + ticker(l), 1)
        s = s.replace('<p class="kick">', badge(l) + '<p class="kick">', 1)
        f.write_text(s); n += 1
    print('home extras', n)

if __name__ == '__main__':
    main()
