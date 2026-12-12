# Ana sayfa sezon listesi: amiral program (ISC Winter) listenin başında, öne çıkan siyah kart olarak (8 dil).
# Idempotent: feat-css / feat-js bloklarını yeniler.
import os, re
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
PID = 'isc-winter-2027'
# Geri sayım: [önce, sonra] — sayı ortada büyük yazılır
CD = {'tr': ('Son', 'gün'), 'en': ('Only', 'days left'), 'de': ('Noch', 'Tage'), 'ru': ('Осталось', 'дн.'),
      'fr': ('Plus que', 'jours'), 'es': ('Faltan', 'días'), 'it': ('Mancano', 'giorni'), 'el': ('Απομένουν', 'μέρες')}
DATE = {'tr': '28–31 Ocak 2027', 'en': '28–31 January 2027', 'de': '28.–31. Januar 2027', 'ru': '28–31 января 2027',
        'fr': '28–31 janvier 2027', 'es': '28–31 de enero de 2027', 'it': '28–31 gennaio 2027', 'el': '28–31 Ιανουαρίου 2027'}
K = {  # kicker, satır
 'tr': ('Kış kampı', ['Konaklamalı 4 gün', '3 öğün dahil', '3 atölye: Oyunculuk · Yönetmenlik · Yazarlık']),
 'en': ('Winter camp', ['4 residential days', '3 meals included', '3 workshops: Acting · Directing · Playwriting']),
 'de': ('Wintercamp', ['4 Tage mit Unterkunft', '3 Mahlzeiten inklusive', '3 Workshops: Schauspiel · Regie · Szenisches Schreiben']),
 'ru': ('Зимний лагерь', ['4 дня с проживанием', 'Трёхразовое питание', '3 мастерские: актёрское мастерство · режиссура · драматургия']),
 'fr': ('Stage d’hiver', ['4 jours en résidence', '3 repas inclus', '3 ateliers : jeu · mise en scène · écriture']),
 'es': ('Campamento de invierno', ['4 días con alojamiento', '3 comidas incluidas', '3 talleres: interpretación · dirección · dramaturgia']),
 'it': ('Campus invernale', ['4 giorni residenziali', '3 pasti inclusi', '3 laboratori: recitazione · regia · drammaturgia']),
 'el': ('Χειμερινή κατασκήνωση', ['4 μέρες με διαμονή', '3 γεύματα την ημέρα', '3 εργαστήρια: υποκριτική · σκηνοθεσία · γραφή']),
}
CSS = '''<style id="feat-css">
#h-sezon{text-transform:uppercase;display:inline-flex;align-items:center;gap:14px}
#h-sezon::after{content:"";flex:none;width:clamp(30px,3vw,40px);height:clamp(30px,3vw,40px);border-radius:50%;background:#E4452F url(\"data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27white%27 stroke-width=%272.6%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27%3E%3Cpath d=%27M12 5v14M6 13l6 6 6-6%27/%3E%3C/svg%3E\") center/60% no-repeat;animation:sezbob 1.6s ease-in-out infinite}
@keyframes sezbob{0%,100%{transform:translateY(0)}50%{transform:translateY(7px)}}
@media(prefers-reduced-motion:reduce){#h-sezon::after{animation:none}}
.season>li.feat{background:radial-gradient(circle at 18% 22%,rgba(255,255,255,.35) 0 1.2px,transparent 2px) 0 0/97px 89px,radial-gradient(circle at 64% 71%,rgba(255,255,255,.22) 0 1px,transparent 1.8px) 13px 29px/131px 113px,linear-gradient(160deg,#0f2a44 0%,#17466b 55%,#1d6f8a 100%);color:#EAF6FB;border:1px solid rgba(85,216,202,.35);border-radius:22px;padding:26px 26px 24px;margin:0 0 18px;position:relative;box-shadow:0 18px 40px rgba(15,42,68,.25)}
.season>li.feat .when,.season>li.feat h3{color:#fff}.season>li.feat .when small{color:#9fd9e6}
.season>li.feat p,.season>li.feat .what p{color:#d5eaf2}.season>li.feat .what p b,.season>li.feat .what p strong{color:#fff}
.season>li.feat .spl{color:#9fd9e6}.season>li.feat .spl svg{color:#55D8CA}.season>li.feat .smore{color:#55D8CA}.season>li.feat .stb{box-shadow:none}
.season>li.feat .tag{border-color:rgba(234,246,251,.5);color:#EAF6FB;background:transparent}.season>li.feat .tag.camp{background:#55D8CA;border-color:#55D8CA;color:#0f2a44}
.season>li.feat h3{font-size:clamp(24px,3vw,32px)}
.season>li.feat .btn.ghost{border-color:rgba(234,246,251,.6);color:#EAF6FB;background:transparent}
.season>li.feat .btn.solid{background:#55D8CA;border-color:#55D8CA;color:#0f2a44}
.season>li.feat .fk{display:block;margin:0 0 10px;font:600 26px/1 "BG Caveat","Caveat","Segoe Print",cursive;color:#55D8CA;transform:rotate(-2deg);transform-origin:left}
.season>li.feat .fl{display:flex;flex-wrap:wrap;gap:6px 8px;margin:12px 0 0}
.season>li.feat .fl span{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:999px;background:rgba(85,216,202,.16);font:700 13px Gilroy,system-ui,sans-serif;color:#fff}
.season>li.feat .fl span::before{content:"✓";color:#55D8CA;font-weight:900}
.season>li.feat a:not(.btn){color:#9fd9e6}
.season>li.feat .info{color:#000}
@media(max-width:700px){.season>li.feat{padding:20px 18px}}
.season>li.feat .sthumb{align-self:stretch;height:auto;min-height:100%;width:100%;aspect-ratio:auto;position:relative;overflow:hidden;border-radius:16px}
.season>li.feat .sthumb>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1.2s ease}
.season>li.feat .sthumb>img.on{opacity:1}
.season>li.feat .sthumb .sdate{z-index:2}
@media(max-width:700px){.season>li.feat .sthumb{aspect-ratio:4/3;min-height:0}}
.season>li.feat a.spl{text-decoration:none;color:#9fd9e6}.season>li.feat a.spl span{text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(159,217,230,.5)}.season>li.feat a.spl:hover{color:#fff}
.season>li.feat a.spl::after{content:" ↗";font-weight:800}
.season>li.feat .fhead{display:flex;align-items:center;justify-content:space-between;gap:14px;margin:0 0 12px}
.season>li.feat .fk{margin:0}
.season>li.feat .fdate{display:block;margin:2px 0 10px;font:800 clamp(26px,3.4vw,38px)/1 "BG Bricolage","Bricolage Grotesque",Urbanist,system-ui,sans-serif;letter-spacing:-.01em;color:#fff;text-transform:uppercase}
.season>li.feat .fcd{flex:none;display:inline-flex;align-items:center;gap:8px;background:#E6F6F8;color:#0f2a44;border-radius:14px;padding:8px 14px 8px 12px;transform:rotate(2deg);box-shadow:0 8px 20px rgba(0,0,0,.18);-webkit-mask:radial-gradient(circle 7px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 7px at 100% 50%,#0000 98%,#000) right/51% 100% no-repeat;mask:radial-gradient(circle 7px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 7px at 100% 50%,#0000 98%,#000) right/51% 100% no-repeat}
.season>li.feat .fcd i{font:600 24px/1 "BG Caveat","Caveat","Segoe Print",cursive;font-style:normal;color:#1d9e94}
.season>li.feat .fcd b{font:800 40px/1 "BG Bricolage","Bricolage Grotesque",Urbanist,system-ui,sans-serif;color:#0f2a44}
.season>li.feat .fcd em{font:700 13px/1.05 Gilroy,system-ui,sans-serif;font-style:normal;color:#3d6a80;text-transform:uppercase;letter-spacing:.04em;max-width:70px}
@media(max-width:700px){.season>li.feat .fcd b{font-size:32px}.season>li.feat .fcd i{font-size:20px}}
</style>'''

# Telefonda ilk ekran: başlık, kısa açıklama ve butonlar önce; fotoğraf slaytı ve Socialbrands rozeti sonra.
MCSS = ('<style id="mhero-css">@media(max-width:700px){.hero{display:flex!important;flex-direction:column;gap:22px}'
  '.hero>div:first-child{display:flex;flex-direction:column;order:0}.hero>.slider{order:1;margin-top:4px}'
  '.hero>div:first-child>.igseal{order:10;margin:22px 0 0}.hero>div:first-child>.kick{order:1}.hero>div:first-child>h1{order:2;margin-top:6px}'
  '.hero>div:first-child>.lede{order:3;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}'
  '.hero>div:first-child>.ctas{order:4}'
  'section.band[aria-labelledby=h-hero]::before,section.band[aria-labelledby=h-hero]::after{top:auto!important;bottom:-30px!important}}</style>')

# Yılbaşı süsü: hero'nun üstünden sarkan tek bir kırmızı top + el yazısı not. 10 Ocak 2027'ye kadar görünür.
NY = {'tr': 'Mutlu yıllar!', 'en': 'Happy New Year!', 'de': 'Frohes neues Jahr!', 'ru': 'С Новым годом!', 'fr': 'Bonne année !',
      'es': '¡Feliz Año Nuevo!', 'it': 'Buon anno!', 'el': 'Καλή χρονιά!'}
NYCSS = ('<style id="ny-css">section.band[aria-labelledby=h-hero]{position:relative}'
  '.hero>.slider{position:relative}.nyb{position:absolute;top:-58px;left:34px;z-index:6;display:flex;flex-direction:column;align-items:center;pointer-events:none;transform-origin:50% 0;animation:nysw 4s ease-in-out infinite}'
  '.nyb i{display:block;width:1.5px;height:58px;background:linear-gradient(#b9a46a,#d8c48a)}'
  '.nyb b{display:block;width:12px;height:8px;margin-top:-1px;border-radius:3px 3px 1px 1px;background:linear-gradient(90deg,#b9a46a,#efe0a8,#b9a46a)}'
  '.nyb s{display:block;width:44px;height:44px;border-radius:50%;margin-top:-1px;background:radial-gradient(circle at 35% 30%,#ff8a73 0,#E4452F 38%,#a8261a 100%);box-shadow:0 8px 18px -6px rgba(168,38,26,.55);position:relative}'
  '.nyb s::after{content:"";position:absolute;inset:0;background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27%3E%3Cpath fill=%27%23F3EFD8%27 d=%27M12 3l1.9 5.8H20l-4.9 3.6 1.9 5.8-5-3.6-5 3.6 1.9-5.8L4 8.8h6.1z%27/%3E%3C/svg%3E") center/46% no-repeat}'
  '.nyb em{position:absolute;left:52px;top:62px;white-space:nowrap;font:600 24px/1 "Caveat","BG Caveat","Segoe Print",cursive;font-style:normal;color:#E4452F;background:#F3EFD8;padding:6px 14px 7px;border-radius:999px;box-shadow:0 6px 16px -6px rgba(0,0,0,.35);transform:rotate(-4deg);transform-origin:left center;animation:nysw 4s ease-in-out infinite reverse}'
  '@keyframes nysw{0%,100%{transform:rotate(3deg)}50%{transform:rotate(-3deg)}}'
  '@media(max-width:700px){.nyb{left:22px;top:-22px}.nyb i{height:22px}.nyb s{width:34px;height:34px}.nyb em{left:42px;top:24px;font-size:20px}}'
  '@media(prefers-reduced-motion:reduce){.nyb,.nyb em{animation:none}}</style>')

def nyjs(l):
    return ('<script id="ny-js">(()=>{if(Date.now()>=Date.parse("2027-01-07T00:00:00+03:00"))return;'
            'const h=document.querySelector(".hero>.slider");if(!h||h.querySelector(".nyb"))return;'
            f'h.insertAdjacentHTML("afterbegin",\'<div class="nyb" aria-hidden="true"><i></i><b></b><s></s><em>{NY[l]}</em></div>\')}})()</script>')

def js(l):
    k, items = K[l]
    fl = ''.join(f'<span>{x}</span>' for x in items)
    return ('<script id="feat-js">(()=>{const L=document.getElementById("list");if(!L)return;'
            f'const run=()=>{{const li=document.getElementById("p-{PID}");if(!li||li.classList.contains("feat"))return;'
            'li.classList.add("feat");L.insertBefore(li,L.firstElementChild);const w=li.querySelector(".what");'
            f'if(w&&!w.querySelector(".fk")){{const d=Math.ceil((Date.parse("2027-01-28T00:00:00+03:00")-Date.now())/864e5);'
            f'const cd=d>0?\'<span class="fcd"><i>{CD[l][0]}</i><b>\'+d+\'</b><em>{CD[l][1]}</em></span>\':"";'
            f'w.insertAdjacentHTML("afterbegin",\'<div class="fhead"><span class="fk">{k}</span>\'+cd+\'</div><span class="fdate">{DATE[l]}</span>\');'
            f'const p=w.querySelector("p");p&&p.insertAdjacentHTML("afterend",\'<div class="fl">{fl}</div>\')}}'
            'const th=li.querySelector(".sthumb");if(th&&!th.dataset.sl){th.dataset.sl=1;const f=th.querySelector("img");if(f){f.loading="eager";f.classList.add("on")}'
            'const G=["/img/s-isc-winter-2026.jpg","/img/p/isc-1.jpg","/img/p/isc-3.jpg","/img/p/fredrik-brattberg.jpg","/img/p/isc-5.jpg"];'
            'G.forEach(u=>{const im=document.createElement("img");im.src=u;im.alt="";im.decoding="async";im.loading="lazy";th.insertBefore(im,th.querySelector(".sdate"))});'
            'const all=[...th.querySelectorAll("img")];let k=0;if(!matchMedia("(prefers-reduced-motion: reduce)").matches)setInterval(()=>{all[k].classList.remove("on");k=(k+1)%all.length;all[k].classList.add("on")},3800)}'
            'const sp=li.querySelector(".spl");if(sp&&sp.tagName!=="A"){const a=document.createElement("a");a.className="spl";a.href="https://www.google.com/maps/search/?api=1&query=Nark%C3%B6y+Ecologic+Hotel+Kand%C4%B1ra";a.target="_blank";a.rel="noopener";'
            'const svg=sp.querySelector("svg");const t=document.createElement("span");t.textContent=sp.textContent.trim();if(svg)a.appendChild(svg);a.appendChild(t);sp.replaceWith(a)}};'
            'run();new MutationObserver(run).observe(L,{childList:true})})()</script>')

def homes():
    yield 'tr', ROOT / 'index.html'
    for l in LANGS[1:]:
        f = ROOT / l / 'index.html'
        if f.exists(): yield l, f

def main():
    n = 0
    for l, f in homes():
        s = f.read_text()
        if 'id="list"' not in s: continue
        s = re.sub(r'<style id="(?:feat|mhero|ny)-css">.*?</style>|<script id="(?:feat|ny)-js">.*?</script>', '', s, flags=re.S)
        s = s.replace('</head>', CSS + MCSS + NYCSS + '</head>', 1)
        j = s.rindex('</body>'); s = s[:j] + js(l) + nyjs(l) + s[j:]
        f.write_text(s); n += 1
    print('feature', n)

if __name__ == '__main__':
    main()
