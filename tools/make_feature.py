# Ana sayfa sezon listesi: amiral program (ISC Winter) listenin başında, öne çıkan siyah kart olarak (8 dil).
# Idempotent: feat-css / feat-js bloklarını yeniler.
import os, re
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
PID = 'isc-winter-2027'
K = {  # kicker, satır
 'tr': ('Sezonun kampı', ['Konaklamalı 4 gün', '3 öğün dahil', '3 atölye: Oyunculuk · Yönetmenlik · Yazarlık']),
 'en': ('Camp of the season', ['4 residential days', '3 meals included', '3 workshops: Acting · Directing · Playwriting']),
 'de': ('Das Camp der Saison', ['4 Tage mit Unterkunft', '3 Mahlzeiten inklusive', '3 Workshops: Schauspiel · Regie · Szenisches Schreiben']),
 'ru': ('Лагерь сезона', ['4 дня с проживанием', 'Трёхразовое питание', '3 мастерские: актёрское мастерство · режиссура · драматургия']),
 'fr': ('Le stage de la saison', ['4 jours en résidence', '3 repas inclus', '3 ateliers : jeu · mise en scène · écriture']),
 'es': ('El campamento de la temporada', ['4 días con alojamiento', '3 comidas incluidas', '3 talleres: interpretación · dirección · dramaturgia']),
 'it': ('Il campus della stagione', ['4 giorni residenziali', '3 pasti inclusi', '3 laboratori: recitazione · regia · drammaturgia']),
 'el': ('Η κατασκήνωση της σεζόν', ['4 μέρες με διαμονή', '3 γεύματα την ημέρα', '3 εργαστήρια: υποκριτική · σκηνοθεσία · γραφή']),
}
CSS = '''<style id="feat-css">
.season>li.feat{background:#000;color:#F3EFD8;border:0;border-radius:22px;padding:26px 26px 24px;margin:0 0 18px;position:relative;box-shadow:8px 8px 0 #E4452F}
.season>li.feat .when,.season>li.feat .when small,.season>li.feat h3,.season>li.feat p,.season>li.feat .what p{color:#F3EFD8}
.season>li.feat .when{color:#fff}.season>li.feat .when small{opacity:.7}
.season>li.feat .tag{border-color:rgba(243,239,216,.55);color:#F3EFD8;background:transparent}.season>li.feat .tag.camp{background:#55D8CA;border-color:#55D8CA;color:#000}
.season>li.feat h3{font-size:clamp(24px,3vw,32px)}
.season>li.feat .btn.ghost{border-color:#F3EFD8;color:#F3EFD8;background:transparent}.season>li.feat .btn.ghost .chev{border-color:#F3EFD8}
.season>li.feat .btn.solid{background:#E4452F;border-color:#E4452F;color:#fff}
.season>li.feat .fk{display:block;margin:0 0 10px;font:800 13px/1 "Trim Web",Gilroy,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#E4452F}
.season>li.feat .fl{display:flex;flex-wrap:wrap;gap:6px 8px;margin:12px 0 0}
.season>li.feat .fl span{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:999px;background:rgba(243,239,216,.12);font:700 13px Gilroy,system-ui,sans-serif;color:#F3EFD8}
.season>li.feat .fl span::before{content:"✓";color:#55D8CA;font-weight:900}
.season>li.feat .info{color:#000}
@media(max-width:700px){.season>li.feat{padding:20px 18px;box-shadow:5px 5px 0 #E4452F}}
</style>'''

def js(l):
    k, items = K[l]
    fl = ''.join(f'<span>{x}</span>' for x in items)
    return ('<script id="feat-js">(()=>{const L=document.getElementById("list");if(!L)return;'
            f'const run=()=>{{const li=document.getElementById("p-{PID}");if(!li||li.classList.contains("feat"))return;'
            'li.classList.add("feat");L.insertBefore(li,L.firstElementChild);const w=li.querySelector(".what");'
            f'if(w&&!w.querySelector(".fk")){{w.insertAdjacentHTML("afterbegin",\'<span class="fk">{k}</span>\');'
            f'const p=w.querySelector("p");p&&p.insertAdjacentHTML("afterend",\'<div class="fl">{fl}</div>\')}}}};'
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
        s = re.sub(r'<style id="feat-css">.*?</style>|<script id="feat-js">.*?</script>', '', s, flags=re.S)
        s = s.replace('</head>', CSS + '</head>', 1)
        j = s.rindex('</body>'); s = s[:j] + js(l) + s[j:]
        f.write_text(s); n += 1
    print('feature', n)

if __name__ == '__main__':
    main()
