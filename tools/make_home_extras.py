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
.pcard[id]{scroll-margin-top:110px}
.igseal{display:flex;align-items:center;gap:18px;margin:0 0 22px;color:#5c5640;text-decoration:none;max-width:560px}
.igseal svg{flex:none;width:118px;height:118px;transform:rotate(-9deg);filter:drop-shadow(1px 2px 2px rgba(0,0,0,.18));transition:transform .3s}
.igseal:hover svg{transform:rotate(0)}
@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-latin-600-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212,U+FEFF,U+FFFD}
@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-latin-ext-600-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-cyrillic-600-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
.igseal span{display:block;font-family:"Caveat",cursive!important;font-weight:600;font-size:clamp(21px,1.9vw,25px);line-height:1.15;color:#2b2a24;transform:rotate(-2.5deg);transform-origin:left center;animation:hxnote 4.5s ease-in-out infinite}
.igseal span b{display:block;font-family:Gilroy,Urbanist,sans-serif;font-weight:800;font-size:13px;letter-spacing:.02em;color:#E4452F;margin-bottom:4px}
.igseal span::after{content:"";display:block;width:70%;height:8px;margin-top:4px;background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 300 12%27%3E%3Cpath d=%27M2 8 C 60 2, 120 11, 180 6 S 270 3, 298 7%27 fill=%27none%27 stroke=%27%23E4452F%27 stroke-width=%273%27 stroke-linecap=%27round%27/%3E%3C/svg%3E") no-repeat left/100% 100%}
@keyframes hxnote{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(-.5deg) translateY(-2px)}}
@media (prefers-reduced-motion:reduce){.igseal span{animation:none}}
/* "One season. One community." el yazısıyla */
.mdeck .mslogan,.mdeck .mslogan span{font-family:"Caveat",cursive!important;font-weight:600;text-transform:none;font-size:clamp(36px,4.2vw,60px);line-height:.92;color:#000}
@media (max-width:700px){.mdeck .mslogan{font-size:34px}}
/* WhatsApp kanalına katıl: dikkat çekici yeşil düğme, nabız halkası ve el yazısı not */
#sezon .head a[href*="whatsapp.com/channel"]{position:relative;margin-top:44px;background:#fff;border:2px solid #000;color:#000;font-weight:800;padding:16px 26px;font-size:16px;box-shadow:4px 4px 0 #000;transition:transform .2s,background .2s}
#sezon .head a[href*="whatsapp.com/channel"]:hover{background:#F3EFD8;border-color:#000;color:#000;transform:translateY(-2px)}
#sezon .head a[href*="whatsapp.com/channel"] svg{stroke:#25D366}
#sezon .head a[href*="whatsapp.com/channel"]::after{content:"";position:absolute;inset:-5px;border-radius:999px;border:2px solid #000;animation:hxring 2.2s ease-out infinite;pointer-events:none}
#sezon .head a[href*="whatsapp.com/channel"]::before{position:absolute;right:6px;bottom:calc(100% + 13px);font-family:"Caveat",cursive;font-weight:600;font-size:23px;line-height:1;color:#E4452F;white-space:nowrap;transform:rotate(-4deg);transform-origin:right bottom;animation:hxnote 4.5s ease-in-out infinite;pointer-events:none}
@keyframes hxring{0%{opacity:.9;transform:scale(1)}100%{opacity:0;transform:scale(1.18)}}
:lang(tr) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"yeni atölyeler ilk burada! ↓"}
:lang(en) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"new workshops land here first! ↓"}
:lang(de) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"neue Workshops gibt’s hier zuerst! ↓"}
:lang(ru) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"новые мастер-классы — сначала здесь! ↓"}
:lang(fr) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"les nouveaux ateliers, ici d’abord ! ↓"}
:lang(es) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"¡los talleres nuevos, aquí primero! ↓"}
:lang(it) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"i nuovi workshop arrivano prima qui! ↓"}
:lang(el) #sezon .head a[href*="whatsapp.com/channel"]::before{content:"τα νέα εργαστήρια πρώτα εδώ! ↓"}
@media (prefers-reduced-motion:reduce){#sezon .head a[href*="whatsapp.com/channel"]::after,#sezon .head a[href*="whatsapp.com/channel"]::before{animation:none}}
@media (max-width:600px){.igseal svg{width:96px;height:96px}.igseal span{font-size:19px}}
/* sıcak krem hero: marka renkleri, büyük kırmızı yıldız */
section[aria-labelledby="h-hero"]{position:relative;isolation:isolate;background:#F3EFD8;color:#111;padding-top:clamp(36px,5vw,84px);padding-bottom:clamp(40px,6vw,96px);overflow:hidden}
section[aria-labelledby="h-hero"]::before{content:"";position:absolute;z-index:-1;width:clamp(420px,62vw,980px);aspect-ratio:1;right:clamp(-300px,-14vw,-90px);top:clamp(-260px,-12vw,-60px);background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%22539.5%20413.5%20170%20170%22%3E%3Cpath%20d%3D%22M%20672.25%20511.09375%20L%20700.488281%20501.824219%20L%20708.644531%20499.175781%20L%20708.636719%20499.148438%20L%20692.335938%20448.964844%20L%20655.816406%20460.828125%20L%20651.8125%20466.585938%20L%20646.800781%20463.101562%20L%20650.957031%20457.128906%20L%20650.957031%20418.90625%20L%20598.164062%20418.90625%20L%20598.164062%20457.058594%20L%20602.441406%20463.203125%20L%20597.429688%20466.6875%20L%20593.363281%20460.847656%20L%20556.789062%20448.964844%20L%20540.480469%20499.175781%20L%20577.179688%20511.097656%20L%20583.515625%20508.722656%20L%20585.65625%20514.441406%20L%20579.148438%20516.878906%20L%20556.988281%20548.53125%20L%20600.238281%20578.808594%20L%20621.652344%20548.214844%20L%20621.652344%20540.652344%20L%20627.757812%20540.652344%20L%20627.757812%20547.96875%20L%20628.398438%20548.886719%20L%20649.347656%20578.808594%20L%20692.59375%20548.53125%20L%20670.457031%20516.910156%20L%20663.585938%20514.335938%20L%20665.722656%20508.628906%20Z%20M%20672.25%20511.09375%22%20fill%3D%22%23E4452F%22/%3E%3C/svg%3E") center/contain no-repeat;transform:rotate(-12deg);animation:hxspin 90s linear infinite}
section[aria-labelledby="h-hero"]::after{content:"";position:absolute;z-index:-1;width:clamp(150px,18vw,280px);aspect-ratio:1;left:clamp(-70px,-3vw,-30px);bottom:clamp(-90px,-5vw,-40px);background:url("data:image/svg+xml,%3Csvg%20xmlns%3D%22http%3A//www.w3.org/2000/svg%22%20viewBox%3D%22539.5%20413.5%20170%20170%22%3E%3Cpath%20d%3D%22M%20672.25%20511.09375%20L%20700.488281%20501.824219%20L%20708.644531%20499.175781%20L%20708.636719%20499.148438%20L%20692.335938%20448.964844%20L%20655.816406%20460.828125%20L%20651.8125%20466.585938%20L%20646.800781%20463.101562%20L%20650.957031%20457.128906%20L%20650.957031%20418.90625%20L%20598.164062%20418.90625%20L%20598.164062%20457.058594%20L%20602.441406%20463.203125%20L%20597.429688%20466.6875%20L%20593.363281%20460.847656%20L%20556.789062%20448.964844%20L%20540.480469%20499.175781%20L%20577.179688%20511.097656%20L%20583.515625%20508.722656%20L%20585.65625%20514.441406%20L%20579.148438%20516.878906%20L%20556.988281%20548.53125%20L%20600.238281%20578.808594%20L%20621.652344%20548.214844%20L%20621.652344%20540.652344%20L%20627.757812%20540.652344%20L%20627.757812%20547.96875%20L%20628.398438%20548.886719%20L%20649.347656%20578.808594%20L%20692.59375%20548.53125%20L%20670.457031%20516.910156%20L%20663.585938%20514.335938%20L%20665.722656%20508.628906%20Z%20M%20672.25%20511.09375%22%20fill%3D%22%23E0D49A%22/%3E%3C/svg%3E") center/contain no-repeat;transform:rotate(20deg);animation:hxspin 120s linear infinite reverse}
@keyframes hxspin{to{transform:rotate(348deg)}}
@media (prefers-reduced-motion:reduce){section[aria-labelledby="h-hero"]::before,section[aria-labelledby="h-hero"]::after{animation:none}}
@media (max-width:900px){section[aria-labelledby="h-hero"]::before{width:520px;right:-260px;top:-200px}}
section[aria-labelledby="h-hero"] .hero{padding-top:0}
section[aria-labelledby="h-hero"] h1{color:#000;font-size:clamp(46px,7vw,104px);line-height:1;letter-spacing:-.01em}
section[aria-labelledby="h-hero"] .kick{color:#E4452F}
section[aria-labelledby="h-hero"] .lede{color:#2b2a24}
section[aria-labelledby="h-hero"] .btn.solid{background:#E4452F;border-color:#E4452F;color:#fff}
section[aria-labelledby="h-hero"] .btn.solid:hover{background:#000;border-color:#000;color:#fff}
section[aria-labelledby="h-hero"] .btn.ghost{color:#000;border-color:#000;background:rgba(255,255,255,.55)}
section[aria-labelledby="h-hero"] .btn.ghost:hover{background:#000;color:#fff}
section[aria-labelledby="h-hero"] .track{box-shadow:0 30px 60px -28px rgba(60,40,10,.45);border:6px solid #fff;border-radius:22px}
/* rakamlar: kartlar, büyük sayılar */
section[aria-labelledby="h-hero"] .facts{grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;border-top:0;margin-top:clamp(36px,5vw,64px)}
section[aria-labelledby="h-hero"] .facts div{position:relative;padding:22px 20px 20px;border:1.5px solid #000;border-radius:18px;background:#fff;box-shadow:4px 4px 0 #000;overflow:hidden}
section[aria-labelledby="h-hero"] .facts div::before{content:"";display:block;width:28px;height:4px;border-radius:2px;background:#E4452F;margin-bottom:16px}
section[aria-labelledby="h-hero"] .facts b{font-family:"Trim Web",Urbanist,system-ui,sans-serif;font-weight:700;font-size:clamp(42px,5vw,68px);line-height:.95;color:#000;letter-spacing:-.01em;font-variant-numeric:tabular-nums;white-space:nowrap}
section[aria-labelledby="h-hero"] .facts span{display:block;margin-top:10px;font-size:13px;line-height:1.35;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#5c5640}
section[aria-labelledby="h-hero"] .facts div:first-child{background:#E4452F}
section[aria-labelledby="h-hero"] .facts div:first-child::before{background:#fff}
section[aria-labelledby="h-hero"] .facts div:first-child b{color:#fff}
section[aria-labelledby="h-hero"] .facts div:first-child span{color:rgba(255,255,255,.92)}
:lang(ru) section[aria-labelledby="h-hero"] .facts b,:lang(el) section[aria-labelledby="h-hero"] .facts b{font-family:inherit;font-weight:900}
@media(max-width:900px){section[aria-labelledby="h-hero"] .facts{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:560px){section[aria-labelledby="h-hero"] .facts{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}section[aria-labelledby="h-hero"] .facts div{padding:18px 16px 16px;box-shadow:3px 3px 0 #000}section[aria-labelledby="h-hero"] .facts div:first-child{grid-column:1/-1}section[aria-labelledby="h-hero"] .facts div:first-child b{font-size:64px}section[aria-labelledby="h-hero"] .facts span{font-size:12px}}
/* Vajra Theatre: koyu ortaklık bandı */
#partner{position:relative;isolation:isolate;overflow:hidden;background:#E0DBBA;color:#000;border-top:0;padding-top:clamp(56px,7vw,110px);padding-bottom:clamp(56px,7vw,110px)}
#partner::before{content:"";position:absolute;z-index:-1;width:clamp(320px,45vw,640px);aspect-ratio:1;border-radius:50%;left:-12%;bottom:-38%;background:radial-gradient(circle,rgba(228,69,47,.22),rgba(228,69,47,0) 65%)}
#partner .ptn{align-items:center}
#partner .pmark{position:relative;background:#fff;border:2px solid #000;border-radius:28px;box-shadow:10px 10px 0 #E4452F;transform:rotate(-2.5deg);transition:transform .35s}
#partner .pmark:hover{transform:rotate(0)}
#partner .pnx{position:absolute;left:22px;top:18px;font:700 28px/1 "Trim Web",Urbanist,sans-serif;color:#000;letter-spacing:.01em}
#partner .pnx i{font-style:normal;color:#E4452F;margin-left:4px}
#partner .kick2{color:#E4452F}
#partner h2{color:#000;font-size:clamp(40px,5.5vw,76px);line-height:1}
#partner .lede{color:rgba(0,0,0,.78)}
#partner .plist li{border-color:#000;background:#fff;color:#000;padding:9px 16px;font-size:14px;font-weight:800;display:inline-flex;align-items:center;gap:8px}
#partner .plist li::before{content:"";width:8px;height:8px;border-radius:50%;background:#E4452F;flex:none}
#partner details.about{border-top:1px solid rgba(0,0,0,.18);margin-top:28px;padding-top:18px}
#partner details.about summary{display:inline-flex;background:#000;color:#F3EFD8;border-radius:999px;padding:10px 12px 10px 20px;min-height:0}
#partner details.about summary::after{border-color:#F3EFD8;width:26px;height:26px}
#partner details.about summary:hover{background:#E4452F}
#partner details.about p{color:rgba(0,0,0,.78)}
@media(max-width:820px){#partner .pmark{max-width:360px;transform:rotate(-2deg)}}
</style>
<script id="hx-facts">
addEventListener('DOMContentLoaded',()=>{const els=[...document.querySelectorAll('section[aria-labelledby="h-hero"] .facts b')];if(!els.length||matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver' in window))return;
const run=b=>{const t=b.textContent,m=/^(\\D*)(\\d+)(.*)$/.exec(t);if(!m)return;const n=+m[2],t0=performance.now(),d=1300;b.style.minWidth=b.offsetWidth+'px';const step=now=>{const k=Math.min(1,(now-t0)/d),e=1-Math.pow(1-k,3);b.textContent=m[1]+Math.round(n*e)+m[3];if(k<1)requestAnimationFrame(step);else b.textContent=t;};requestAnimationFrame(step);};
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){io.unobserve(x.target);run(x.target);}}),{threshold:.6});els.forEach(b=>io.observe(b));});
</script>'''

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

TRIM = """<style id="trim-css">@font-face{font-family:"Trim Web";font-weight:100 900;font-display:swap;src:url(/img/fonts/trim-web-bold.woff2) format("woff2")}@font-face{font-family:"Gilroy";font-weight:100 500;font-style:normal;font-display:swap;src:url(/img/fonts/gilroy-light.woff2) format("woff2")}@font-face{font-family:"Gilroy";font-weight:600 900;font-style:normal;font-display:swap;src:url(/img/fonts/gilroy-extrabold.woff2) format("woff2")}body,body *{font-family:"Gilroy",Urbanist,system-ui,sans-serif!important}:is(h1,h2,h3,h4,h5,h6),:is(h1,h2,h3,h4,h5,h6) *,.iteam span b,#partner .pnx,section[aria-labelledby="h-hero"] .facts b{font-family:"Trim Web","Gilroy",Urbanist,system-ui,sans-serif!important;font-weight:700}:lang(ru) :is(h1,h2,h3,h4,h5,h6),:lang(ru) :is(h1,h2,h3,h4,h5,h6) *,:lang(el) :is(h1,h2,h3,h4,h5,h6),:lang(el) :is(h1,h2,h3,h4,h5,h6) *{font-family:"Gilroy",system-ui,sans-serif!important;font-weight:800}#top .logo::after{content:"SINCE\\A 2017";white-space:pre;display:block;padding-left:10px;border-left:1.5px solid currentColor;font-family:"Gilroy",system-ui,sans-serif!important;font-weight:800;font-size:9.5px;line-height:1.15;letter-spacing:.16em;opacity:.85}@media(max-width:600px){#top .logo::after{display:none}}footer#iletisim{display:flex;flex-direction:column}footer#iletisim>.wrap{width:100%}#iletisim .ftop{display:flex;justify-content:space-between;align-items:flex-start;gap:32px 48px;flex-wrap:wrap;padding-bottom:40px;margin-bottom:40px;border-bottom:1px solid rgba(224,219,186,.18)}#iletisim .fbrand .logo{display:inline-flex;margin:0 0 18px}#iletisim .ftag{margin:0 0 10px;font-size:14px;font-weight:800;letter-spacing:.03em;color:#E4452F}#iletisim .fabout{margin:0;max-width:360px;font-size:15px;line-height:1.5;opacity:.8}#iletisim .fsoc h4,#iletisim .flegal h4{margin:0 0 14px;font-size:15px;font-weight:800;color:var(--c2)}#iletisim .fsocl{display:flex;flex-wrap:wrap;gap:8px;max-width:600px}#iletisim .fsocl a{display:inline-flex;align-items:center;gap:8px;margin:0;padding:8px 14px;border:1px solid rgba(224,219,186,.32);border-radius:999px;font-size:14px;line-height:1.2;color:inherit;text-decoration:none;transition:background .15s,color .15s,border-color .15s}#iletisim .fsocl a:hover{background:#E0DBBA;border-color:#E0DBBA;color:#000}#iletisim .fsocl .fi{width:16px;height:16px;flex:0 0 16px}#iletisim .foot{grid-template-columns:repeat(4,minmax(0,1fr));gap:32px}#iletisim .foot p{opacity:.8;max-width:280px}#iletisim .foot .fh2{margin-top:28px}#iletisim .farr{font-weight:800}#iletisim .farr::after{content:" →"}#iletisim .fnw{white-space:nowrap;overflow-wrap:normal}#iletisim .flegal{margin-top:40px;padding-top:28px;border-top:1px solid rgba(224,219,186,.18)}#iletisim .flegl{display:flex;flex-wrap:wrap;gap:8px 24px}#iletisim .flegl a{font-size:13px;opacity:.75;text-decoration:none;color:inherit}#iletisim .flegl a:hover{opacity:1;text-decoration:underline}#iletisim .paylogos{order:2;width:100%;max-width:1240px;margin:28px auto 0;padding:0}#iletisim .fbottom{order:3}#iletisim .fbottom .legal{margin-top:20px}@media(max-width:900px){#iletisim .foot{grid-template-columns:repeat(2,minmax(0,1fr));gap:28px 24px}}@media(max-width:520px){#iletisim .ftop{padding-bottom:32px;margin-bottom:32px}#iletisim .foot{gap:28px 16px}#iletisim .foot a,#iletisim .foot p{font-size:14px}#iletisim .flegl{display:grid;grid-template-columns:1fr;gap:10px}#iletisim .foot>div:nth-child(-n+2){grid-column:1/-1}#iletisim .fmer{display:block;margin-top:4px}}</style>"""
H1 = {'tr': 'Sahnede, perdede ve hayatın İçinde.'}
TRX = re.compile(r'<style id="trim-css">.*?</style>', re.S)

RX = re.compile(r'<span class="pnx" aria-hidden="true">NO<i>×</i></span>|<style id="hx-css">.*?</style>|<script id="hx-facts">.*?</script>|<div class="nticker".*?<script id="hx-js">.*?</script>|<a class="ig(?:badge|seal)".*?</svg>.*?</a>', re.S)


# ---- reklam/analitik ölçümü (ads_config.json doluysa): Consent Mode v2 + çerez bandı + dönüşüm olayları
import json as _json
ADS = _json.load(open('/home/claude/build/ads_config.json'))
CB = {'tr':('Sitemizin ve reklamlarımızın nasıl çalıştığını ölçmek için çerez kullanmak istiyoruz.','Kabul et','Reddet','KVKK Aydınlatma Metni','/yasal/kvkk/','Çerezler'),
 'en':('We would like to use cookies to measure how our website and ads perform.','Accept','Decline','Privacy notice','/en/legal/kvkk/','Cookies'),
 'de':('Wir möchten Cookies verwenden, um die Leistung unserer Website und Anzeigen zu messen.','Akzeptieren','Ablehnen','Datenschutzhinweis','/de/legal/kvkk/','Cookies'),
 'ru':('Мы хотели бы использовать файлы cookie, чтобы оценивать работу сайта и рекламы.','Принять','Отклонить','Политика конфиденциальности','/ru/legal/kvkk/','Файлы cookie'),
 'fr':('Nous souhaitons utiliser des cookies pour mesurer les performances de notre site et de nos annonces.','Accepter','Refuser','Avis de confidentialité','/fr/legal/kvkk/','Cookies'),
 'es':('Queremos usar cookies para medir el rendimiento de nuestra web y nuestros anuncios.','Aceptar','Rechazar','Aviso de privacidad','/es/legal/kvkk/','Cookies'),
 'it':('Vorremmo usare i cookie per misurare il rendimento del nostro sito e dei nostri annunci.','Accetta','Rifiuta','Informativa privacy','/it/legal/kvkk/','Cookie'),
 'el':('Θα θέλαμε να χρησιμοποιούμε cookies για να μετράμε την απόδοση του ιστότοπου και των διαφημίσεών μας.','Αποδοχή','Απόρριψη','Πολιτική απορρήτου','/el/legal/kvkk/','Cookies')}
def ads_js(lang):
    ids = [x for x in (ADS.get('ga4'), ADS.get('ads')) if x]
    if not ids:
        return '<script id="ads-js">window.noTrack=function(){};</script>'
    t = CB.get(lang, CB['en'])
    cfg = _json.dumps({'ids': ids, 'ads': ADS.get('ads', ''), 'conv': ADS.get('conv', {}), 't': t})
    return ('<script id="ads-js">(()=>{const C=' + cfg + ';window.dataLayer=window.dataLayer||[];function g(){dataLayer.push(arguments)}window.gtag=g;'
      'g("consent","default",{ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",analytics_storage:"denied",wait_for_update:500});'
      'let K=null;try{K=localStorage.getItem("no-consent")}catch(_){}'
      'const grant=()=>g("consent","update",{ad_storage:"granted",ad_user_data:"granted",ad_personalization:"granted",analytics_storage:"granted"});'
      'let LD=0;const load=()=>{if(LD)return;LD=1;grant();g("js",new Date());C.ids.forEach(i=>g("config",i));const s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+C.ids[0];document.head.appendChild(s)};if(K==="y")load();'
      'window.noTrack=(n,p)=>{p=p||{};if(n==="apply"&&p.dup)return;g("event",n==="apply"?"generate_lead":n,p);const c=C.conv[n];if(C.ads&&c)g("event","conversion",Object.assign({send_to:C.ads+"/"+c},p.transaction_id?{transaction_id:p.transaction_id}:{}))};'
      'if(K)return;addEventListener("DOMContentLoaded",()=>{const b=document.createElement("div");b.id="nocb";b.setAttribute("role","dialog");b.setAttribute("aria-label",C.t[5]||"Cookies");'
      'b.innerHTML=`<p>${C.t[0]} <a href="${C.t[4]}">${C.t[3]}</a></p><div><button type="button" data-v="n">${C.t[2]}</button><button type="button" data-v="y" class="y">${C.t[1]}</button></div>`;'
      'b.addEventListener("click",e=>{const v=e.target.closest("button");if(!v)return;try{localStorage.setItem("no-consent",v.dataset.v)}catch(_){}if(v.dataset.v==="y")load();b.remove()});document.body.appendChild(b)})})()</script>'
      '<style id="ads-css">#nocb{position:fixed;left:16px;right:16px;bottom:16px;z-index:9998;max-width:560px;margin:0 auto;background:#000;color:#F3EFD8;border-radius:18px;padding:16px 18px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;box-shadow:0 18px 50px rgba(0,0,0,.3);font-size:14px;line-height:1.45}#nocb p{margin:0;flex:1 1 260px}#nocb a{color:inherit}#nocb div{display:flex;gap:8px}#nocb button{appearance:none;border:1.5px solid #F3EFD8;background:none;color:inherit;border-radius:999px;padding:8px 16px;font-weight:800;cursor:pointer}#nocb button.y{background:#E4452F;border-color:#E4452F;color:#fff}</style><style id="ads-css2">#nocb button,#nocb button.y{background:#F3EFD8;border-color:#F3EFD8;color:#000}@media(max-width:640px){#nocb{left:0;right:0;bottom:0;max-width:none;border-radius:0;padding:8px 10px calc(8px + env(safe-area-inset-bottom));gap:8px;flex-wrap:nowrap;font-size:11.5px;line-height:1.3;box-shadow:0 -6px 20px rgba(0,0,0,.18)}#nocb p{flex:1 1 auto;min-width:0}#nocb div{flex:none;gap:6px}#nocb button{padding:7px 11px;font-size:12px;white-space:nowrap}body:has(#nocb) #whl-b{bottom:72px}body:has(#nocb) #wa-fab{transform:translateY(-62px)}}</style>')
ADSX = re.compile(r'<script id="ads-js">.*?</script>(?:<style id="ads-css">.*?</style>)?', re.S)


# ---- Ana sayfa sezon listesi: küçük görsel, konum satırı, kısaltılmış açıklama
import json as _json
def _season_imgs():
    src = open('/home/claude/build/make_workshops.py').read(); out = {}
    for line in src.split('\n'):
        m1 = re.search(r"pid='([a-z0-9-]+)'", line); m2 = re.search(r"img='([^']+)'", line)
        if m1 and m2 and "s='up'" in line: out[m1.group(1)] = m2.group(1)
    return out
SMORE = {'tr': ('Devamını oku', 'Daha az göster'), 'en': ('Read more', 'Show less'), 'de': ('Weiterlesen', 'Weniger anzeigen'), 'ru': ('Читать далее', 'Свернуть'),
         'fr': ('Lire la suite', 'Réduire'), 'es': ('Leer más', 'Mostrar menos'), 'it': ('Leggi di più', 'Mostra meno'), 'el': ('Διάβασε περισσότερα', 'Λιγότερα')}
SCSS = ('<style id="sx-css">.season li.sxrow{grid-template-columns:260px minmax(0,1fr) auto;padding:24px 0;gap:28px}.season li.sxrow>.when{display:none}.season .sthumb{position:relative}.season .sdate{position:absolute;left:10px;top:10px;background:#000;color:#F3EFD8;font:700 16px/1.15 "Trim Web","Gilroy",sans-serif;padding:7px 11px;border-radius:10px;white-space:nowrap}'
  '.season .sthumb{border-radius:14px;overflow:hidden;aspect-ratio:4/3;background:#111;align-self:start}.season .sthumb img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}.season li.sxrow:hover .sthumb img{transform:scale(1.04)}'
  '.season li.sxrow .when{font-family:"Trim Web","Gilroy",sans-serif!important;font-size:21px;align-self:start;padding-top:4px}.season li.sxrow .when small{font-family:"Gilroy",sans-serif!important;font-size:13px}'
  '.season .spl{display:flex;align-items:center;gap:5px;font-size:14px;font-weight:700;color:#555;margin:6px 0 2px}.season .spl svg{width:15px;height:15px;color:#E4452F;flex:none}'
  '.season .sdesc p{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;margin:0}.season .sdesc.open p{display:block}'
  '.season .smore{appearance:none;background:none;border:0;padding:0;margin-top:4px;font:800 13px Gilroy,system-ui,sans-serif;color:#E4452F;cursor:pointer;text-decoration:underline;text-underline-offset:3px}'
  '@media(max-width:1000px) and (min-width:701px){.season li.sxrow{grid-template-columns:200px minmax(0,1fr) auto;gap:20px}}'
  '@media(max-width:700px){.season li.sxrow{grid-template-columns:1fr}.season .sthumb{aspect-ratio:16/9}}</style>')
def season_js(l):
    a, b = SMORE.get(l, SMORE['en'])
    return ('<script id="sx-js">(()=>{const IM=' + _json.dumps(_season_imgs()) + ',MORE=' + _json.dumps(a, ensure_ascii=False) + ',LESS=' + _json.dumps(b, ensure_ascii=False) + ';'
      'const PIN=\'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7Zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5Z"/></svg>\';'
      'const go=()=>{document.querySelectorAll(".season li[id^=\\"p-\\"]").forEach(li=>{if(li.classList.contains("sxrow"))return;li.classList.add("sxrow");const id=li.id.slice(2),w=li.querySelector(".when"),wh=li.querySelector(".what");'
      'const th=document.createElement("div");th.className="sthumb";th.innerHTML=IM[id]?`<img src="/img/${IM[id]}.jpg" alt="" loading="lazy">`:`<img src="/img/isl-logo.png" alt="" loading="lazy" style="object-fit:contain;padding:18%">`;li.prepend(th);'
      'const sm=w&&w.querySelector("small");if(w){const dd=document.createElement("span");dd.className="sdate";dd.textContent=(w.firstChild&&w.firstChild.nodeType===3?w.firstChild.textContent.trim():"")+(sm?" "+sm.textContent.split(" · ")[0]:"");th.append(dd)}if(sm&&wh){const parts=sm.textContent.split(" · ");if(parts.length>1){sm.textContent=parts[0];const pl=document.createElement("div");pl.className="spl";pl.innerHTML=PIN;pl.append(parts.slice(1).join(" · "));const h=wh.querySelector("h3");h&&h.before(pl)}}'
      'const p=wh&&wh.querySelector(":scope > p");if(p){const d=document.createElement("div");d.className="sdesc";p.before(d);d.append(p);const bt=document.createElement("button");bt.type="button";bt.className="smore";bt.textContent=MORE;bt.hidden=true;d.append(bt);'
      'requestAnimationFrame(()=>{if(p.scrollHeight>p.clientHeight+2)bt.hidden=false});bt.addEventListener("click",()=>{const o=d.classList.toggle("open");bt.textContent=o?LESS:MORE})}})};'
      'go();const L=document.getElementById("list");L&&new MutationObserver(go).observe(L,{childList:true})})()</script>')
SXR = re.compile(r'<style id="sx-css">.*?</style>|<script id="sx-js">.*?</script>', re.S)

def main():
    n = 0
    for l in LANGS:
        f = ROOT / 'index.html' if l == 'tr' else ROOT / l / 'index.html'
        s = RX.sub('', f.read_text())
        s = SXR.sub('', s)
        s = s.replace('</head>', CSS + '</head>', 1)
        s = s.replace('</head>', SCSS + '</head>', 1)
        s = s.replace('</body>', season_js(l) + '</body>', 1)
        s = s.replace('<p class="kick">', badge(l) + '<p class="kick">', 1)
        s = s.replace('<div class="pmark">', '<div class="pmark"><span class="pnx" aria-hidden="true">NO<i>×</i></span>', 1)
        s = re.sub(r'<article class="pcard" data-id="([a-z0-9-]+)"', r'<article class="pcard" id="\1" data-id="\1"', s)  # ürünlere doğrudan link (#canta-godot)
        if l == 'tr' and 'class="lplink"' not in s:  # "oyunculuk eğitimi" anahtar kelimesiyle açılış sayfasına iç link
            s = s.replace("eğitmenleriyle atölyeler, kamplar ve yaz okulları", 'eğitmenleriyle <a class="lplink" href="oyunculuk-egitimi/" style="color:inherit;text-decoration:underline;text-decoration-color:#E4452F;text-underline-offset:3px;font-weight:700">oyunculuk eğitimi</a> atölyeleri, kamplar ve yaz okulları', 1)
        if l in H1: s = re.sub(r'(<h1 id="h-hero">)[^<]*', lambda m: m.group(1) + H1[l], s, count=1)
        f.write_text(s); n += 1
    m = 0
    for f in ROOT.rglob('index.html'):
        if any(p in f.parts for p in ('node_modules', 'tools', '.git')): continue
        t = f.read_text()
        if '</head>' not in t: continue
        u = TRX.sub('', t).replace('</head>', TRIM + '</head>', 1)
        lm = re.search(r'<html lang="([a-z]{2})"', u)
        u = ADSX.sub('', u)
        if 'yonetim' not in f.parts:  # yönetim panelinde reklam etiketi ve çerez bandı olmaz
            u = u.replace('</head>', ads_js(lm.group(1) if lm else 'tr') + '</head>', 1)
        u = re.sub(r'\n(?:[ \t]*\n){2,}', '\n\n', u)  # derlemeler arasında biriken boş satırları temizle
        if u != t: f.write_text(u)
        m += 1
    print('home extras', n, '· trim', m)

if __name__ == '__main__':
    main()
