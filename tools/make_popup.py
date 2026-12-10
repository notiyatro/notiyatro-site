# "Birlikte Gel · Kış kampı" pop-up'ı (ISC Winter Edition 2027): ana sayfa, atölye/kamp listeleri ve program sayfaları (8 dil).
# Idempotent: önceki pop-up bloğunu (bgpop-css / bgpop / bgpop-js) silip yenisini ekler.
import os, re
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or (Path(__file__).resolve().parents[1]))
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
PID = 'isc-winter-2027'

MON = {'tr': '28–31 Ocak 2027', 'en': '28–31 January 2027', 'de': '28.–31. Januar 2027', 'ru': '28–31 января 2027',
       'fr': '28–31 janvier 2027', 'es': '28–31 de enero de 2027', 'it': '28–31 gennaio 2027', 'el': '28–31 Ιανουαρίου 2027'}
C = {
 'tr': dict(name='Birlikte Gel', h='Kış kampına <em>birlikte</em> gel', cv='Tek başına da güzel, birlikte daha güzel.',
   lead='Narköy’de dört gün, iki usta, bir sürü kar tanesi. Arkadaşını da al gel; ikinize birden daha iyi bir fiyat yapalım.',
   two='2 kişi', price='60.000 TL', vat='+ KDV', save='Kişi başı 30.000 TL · Tek kişilik kayda göre ikinize 10.000 TL avantaj',
   inc='Konaklama ve 3 öğün dahil', a='Birlikte başvur', b='Programa bak',
   how='İkiniz de başvurursunuz; başvurular onaylanınca tek ödemeyle ikinizin kaydını birden tamamlarsınız. Fiyat kontenjan doldukça artar, en avantajlısı ilk kayıtların.',
   no='Bugün bir daha gösterme', close='Kapat'),
 'en': dict(name='Come Together', h='Come to the winter camp <em>together</em>', cv='Good on your own, better together.',
   lead='Four days in Narköy, two masters and plenty of snowflakes. Bring a friend and we’ll give you both a better price.',
   two='2 people', price='60,000 TL', vat='+ VAT', save='30,000 TL per person · 10,000 TL less for the two of you than two single registrations',
   inc='Accommodation and 3 meals included', a='Apply together', b='See the programme',
   how='You both apply; once your applications are approved, a single payment completes both registrations. The price rises as places fill, so early registrations get the best price.',
   no='Don’t show again today', close='Close'),
 'de': dict(name='Gemeinsam kommen', h='Komm <em>gemeinsam</em> ins Wintercamp', cv='Allein schön, zu zweit schöner.',
   lead='Vier Tage in Narköy, zwei Meister und jede Menge Schneeflocken. Bring jemanden mit – dann bekommt ihr beide einen besseren Preis.',
   two='2 Personen', price='60.000 TL', vat='+ MwSt.', save='30.000 TL pro Person · zusammen 10.000 TL weniger als zwei Einzelanmeldungen',
   inc='Unterkunft und 3 Mahlzeiten inklusive', a='Gemeinsam bewerben', b='Zum Programm',
   how='Ihr bewerbt euch beide; sobald die Bewerbungen bestätigt sind, schließt eine einzige Zahlung beide Anmeldungen ab. Der Preis steigt, je mehr Plätze vergeben sind – den besten Preis bekommen die ersten Anmeldungen.',
   no='Heute nicht mehr anzeigen', close='Schließen'),
 'ru': dict(name='Вместе', h='Приезжайте в зимний лагерь <em>вместе</em>', cv='Одному хорошо, вдвоём — лучше.',
   lead='Четыре дня в Наркёе, два мастера и много снежинок. Приходите с другом — и мы сделаем цену выгоднее для обоих.',
   two='2 человека', price='60 000 TL', vat='+ НДС', save='30 000 TL с человека · на двоих на 10 000 TL меньше, чем две отдельные записи',
   inc='Проживание и трёхразовое питание включены', a='Подать заявку вдвоём', b='Смотреть программу',
   how='Вы оба подаёте заявки; после их одобрения одна оплата оформляет обе записи. Цена растёт по мере заполнения мест — самая выгодная у первых.',
   no='Не показывать сегодня', close='Закрыть'),
 'fr': dict(name='Venez à deux', h='Venez <em>à deux</em> au stage d’hiver', cv='Seul, c’est bien ; à deux, c’est mieux.',
   lead='Quatre jours à Narköy, deux maîtres et beaucoup de flocons. Venez avec un ami : on vous fait un meilleur prix à tous les deux.',
   two='2 personnes', price='60 000 TL', vat='+ TVA', save='30 000 TL par personne · 10 000 TL de moins à deux que deux inscriptions individuelles',
   inc='Hébergement et 3 repas inclus', a='Postuler à deux', b='Voir le programme',
   how='Vous postulez tous les deux ; une fois vos candidatures acceptées, un seul paiement valide vos deux inscriptions. Le prix augmente à mesure que les places partent : le meilleur tarif revient aux premiers inscrits.',
   no='Ne plus afficher aujourd’hui', close='Fermer'),
 'es': dict(name='Ven acompañado', h='Ven al campamento de invierno <em>acompañado</em>', cv='Solo está bien; acompañado, mejor.',
   lead='Cuatro días en Narköy, dos maestros y muchos copos de nieve. Ven con un amigo y os hacemos un precio mejor a los dos.',
   two='2 personas', price='60.000 TL', vat='+ IVA', save='30.000 TL por persona · 10.000 TL menos para los dos que dos inscripciones individuales',
   inc='Alojamiento y 3 comidas incluidos', a='Inscribirse juntos', b='Ver el programa',
   how='Los dos enviáis la solicitud; cuando se aprueben, un solo pago completa ambas inscripciones. El precio sube a medida que se llenan las plazas: el mejor es para las primeras inscripciones.',
   no='No mostrar más hoy', close='Cerrar'),
 'it': dict(name='Vieni in due', h='Vieni <em>in due</em> al campus invernale', cv='Da soli è bello, in due è meglio.',
   lead='Quattro giorni a Narköy, due maestri e tanti fiocchi di neve. Porta un amico e facciamo a entrambi un prezzo migliore.',
   two='2 persone', price='60.000 TL', vat='+ IVA', save='30.000 TL a persona · in due 10.000 TL in meno rispetto a due iscrizioni singole',
   inc='Alloggio e 3 pasti inclusi', a='Candidatevi in due', b='Vedi il programma',
   how='Vi candidate entrambi; una volta approvate le candidature, un solo pagamento completa entrambe le iscrizioni. Il prezzo sale man mano che i posti si riempiono: il migliore è per le prime iscrizioni.',
   no='Non mostrare più oggi', close='Chiudi'),
 'el': dict(name='Ελάτε μαζί', h='Ελάτε <em>μαζί</em> στη χειμερινή κατασκήνωση', cv='Μόνος είναι ωραία, μαζί είναι καλύτερα.',
   lead='Τέσσερις μέρες στο Narköy, δύο δάσκαλοι και πολλές νιφάδες χιονιού. Φέρτε έναν φίλο και σας κάνουμε καλύτερη τιμή και στους δύο.',
   two='2 άτομα', price='60.000 TL', vat='+ ΦΠΑ', save='30.000 TL ανά άτομο · 10.000 TL λιγότερα για τους δύο σε σχέση με δύο ατομικές εγγραφές',
   inc='Διαμονή και 3 γεύματα περιλαμβάνονται', a='Κάντε αίτηση μαζί', b='Δείτε το πρόγραμμα',
   how='Κάνετε αίτηση και οι δύο· μόλις εγκριθούν, μία πληρωμή ολοκληρώνει και τις δύο εγγραφές. Η τιμή ανεβαίνει όσο γεμίζουν οι θέσεις — η καλύτερη είναι για τις πρώτες εγγραφές.',
   no='Να μην εμφανιστεί ξανά σήμερα', close='Κλείσιμο'),
}
def prog(l): return f'/program/{PID}/' if l == 'tr' else f'/{l}/program/{PID}/'
def apply(l): return f'/basvuru/?ref=bgpop&p={PID}' if l == 'tr' else f'/{l}/apply/?ref=bgpop&p={PID}'

CSS = '''<style id="bgpop-css">
@font-face{font-family:"BG Bricolage";font-weight:600 800;font-display:swap;src:url(/img/fonts/bricolage-grotesque-latin-600-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212,U+FEFF,U+FFFD}
@font-face{font-family:"BG Bricolage";font-weight:600 800;font-display:swap;src:url(/img/fonts/bricolage-grotesque-latin-ext-600-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AB,U+20AD-20C0,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"BG Caveat";font-display:swap;src:url(/img/fonts/caveat-latin-600-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+2000-206F}
@font-face{font-family:"BG Caveat";font-display:swap;src:url(/img/fonts/caveat-latin-ext-600-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+1E00-1EFF}
@font-face{font-family:"BG Caveat";font-display:swap;src:url(/img/fonts/caveat-cyrillic-600-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
#bgpop{--r:#E4452F;--c:#E0DBBA;position:fixed;inset:0;z-index:9999;display:grid;place-items:center;padding:20px;background:rgba(0,0,0,.62);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);opacity:0;visibility:hidden;transition:opacity .35s,visibility 0s .35s}
#bgpop.on{opacity:1;visibility:visible;transition:opacity .35s}
#bgpop *{box-sizing:border-box}
#bgpop .bgbox{position:relative;width:min(560px,100%);max-height:calc(100vh - 40px);max-height:calc(100dvh - 40px);overflow:auto;background:#0d0d0d;color:var(--c);border-radius:22px;padding:34px 34px 22px;box-shadow:0 30px 80px rgba(0,0,0,.55);font-family:Gilroy,Urbanist,system-ui,sans-serif;text-align:left;transform:translateY(24px) scale(.97);transition:transform .45s cubic-bezier(.2,.9,.25,1.2)}
#bgpop.on .bgbox{transform:none}
#bgpop .bgx{position:absolute;top:12px;right:12px;width:44px;height:44px;border:0;border-radius:50%;background:transparent;color:var(--c);font-size:26px;line-height:1;cursor:pointer}
#bgpop .bgx:hover,#bgpop .bgx:focus-visible{background:#222;outline:none}
#bgpop .bgmk{position:absolute;top:22px;right:60px;width:78px;height:auto;transform:rotate(-8deg)}
#bgpop .bgk{padding-right:130px;margin:0;font:600 13px/1.35 "BG Bricolage",Urbanist,system-ui,sans-serif;color:#aaa8a0}
#bgpop h3{margin:12px 0 0;font:800 clamp(34px,8vw,56px)/.95 "BG Bricolage",Urbanist,system-ui,sans-serif;text-transform:uppercase;letter-spacing:-.02em;color:var(--c)}
#bgpop h3 em{font-style:normal;color:var(--r)}
#bgpop .bgcv{margin:12px 0 0;font:600 28px/1.1 "BG Caveat","Segoe Print",cursive;color:var(--c);transform:rotate(-1.5deg);transform-origin:left}
#bgpop .bgld{margin:16px 0 0;font-size:16.5px;line-height:1.5;color:#d6d2b4}
#bgpop .bgtk{display:grid;grid-template-columns:1fr auto;gap:6px 16px;align-items:center;margin:22px 0 0;padding:18px 22px;background:var(--c);color:#0d0d0d;border-radius:14px;-webkit-mask:radial-gradient(circle 11px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 11px at 100% 50%,#0000 98%,#000) right/51% 100% no-repeat;mask:radial-gradient(circle 11px at 0 50%,#0000 98%,#000) left/51% 100% no-repeat,radial-gradient(circle 11px at 100% 50%,#0000 98%,#000) right/51% 100% no-repeat}
#bgpop .bgtk .l{font:600 13px "BG Bricolage",Urbanist,system-ui,sans-serif;color:#55524a}
#bgpop .bgtk .p{font:800 32px/1 "BG Bricolage",Urbanist,system-ui,sans-serif;white-space:nowrap}
#bgpop .bgtk .p small{font-size:14px;font-weight:600;color:#55524a}
#bgpop .bgtk .x2{grid-row:1/3;grid-column:2;font:600 54px/1 "BG Caveat","Segoe Print",cursive;color:var(--r);transform:rotate(-10deg)}
#bgpop .bgtk .s{grid-column:1/3;font:600 14px/1.35 "BG Bricolage",Urbanist,system-ui,sans-serif;color:var(--r);border-top:2px dashed rgba(0,0,0,.18);padding-top:10px;margin-top:4px}
#bgpop .bgm{display:flex;flex-wrap:wrap;gap:6px 14px;margin:18px 0 0;font:600 14px "BG Bricolage",Urbanist,system-ui,sans-serif;color:#d6d2b4}
#bgpop .bgm span{white-space:nowrap}
#bgpop .bga{display:flex;flex-wrap:wrap;gap:10px;margin:22px 0 0}
#bgpop .bga a{flex:1 1 200px;display:inline-flex;justify-content:center;align-items:center;min-height:52px;padding:12px 20px;border-radius:999px;font:800 17px "BG Bricolage",Urbanist,system-ui,sans-serif;text-decoration:none;text-align:center;border:2px solid var(--r)}
#bgpop .bga .s{background:var(--r);color:#fff}
#bgpop .bga .g{color:var(--c);border-color:#444}
#bgpop .bga a:focus-visible{outline:3px solid var(--c);outline-offset:2px}
#bgpop .bgh{margin:14px 0 0;font-size:13.5px;line-height:1.45;color:#9a978a}
#bgpop .bgno{display:block;margin:10px auto 0;min-height:36px;background:none;border:0;color:#8a877c;font:13px Gilroy,Urbanist,system-ui,sans-serif;text-decoration:underline;cursor:pointer}
@media(max-width:600px){#bgpop{place-items:end center;padding:0}#bgpop .bgbox{border-radius:22px 22px 0 0;padding:28px 22px 18px;max-height:92vh;max-height:92dvh;transform:translateY(100%)}#bgpop .bgmk{width:58px;right:56px;top:18px}#bgpop .bgk{padding-right:110px}}
#bgpop .bgk,#bgpop h3,#bgpop h3 *,#bgpop .bgtk .l,#bgpop .bgtk .p,#bgpop .bgtk .p small,#bgpop .bgtk .s,#bgpop .bgm,#bgpop .bgm span,#bgpop .bga a{font-family:"BG Bricolage",Urbanist,system-ui,sans-serif!important}
#bgpop .bgcv,#bgpop .bgtk .x2{font-family:"BG Caveat","Segoe Print",cursive!important}
@media(prefers-reduced-motion:reduce){#bgpop,#bgpop .bgbox{transition:none!important}}
</style>'''

JS = '''<script id="bgpop-js">(function(){var el=document.getElementById('bgpop');if(!el)return;var S='bgpop-isc27',D='bgpop-isc27-day',last=null;
function today(){return new Date().toDateString()}
function seen(){try{return sessionStorage.getItem(S)==='1'||localStorage.getItem(D)===today()}catch(e){return false}}
function mark(){try{sessionStorage.setItem(S,'1')}catch(e){}}
function close(){el.classList.remove('on');mark();document.removeEventListener('keydown',esc);if(last&&last.focus)try{last.focus()}catch(e){}}
function esc(e){if(e.key==='Escape')close()}
function open(){if(seen()||el.classList.contains('on'))return;last=document.activeElement;el.classList.add('on');document.addEventListener('keydown',esc);var x=el.querySelector('.bgx');setTimeout(function(){x&&x.focus()},60)}
el.addEventListener('click',function(e){if(e.target===el||e.target.closest('.bgx'))close();else if(e.target.closest('.bgno')){try{localStorage.setItem(D,today())}catch(_){}close()}else if(e.target.closest('a'))mark()});
if(!seen())setTimeout(open,1500)})();</script>'''

def block(l):
    c = C[l]
    return (f'<div id="bgpop" role="dialog" aria-modal="true" aria-labelledby="bgpopT"><div class="bgbox">'
            f'<button class="bgx" type="button" aria-label="{c["close"]}">×</button>'
            f'<img class="bgmk" src="/img/birlikte-gel-mark.svg" alt="" width="78" height="68">'
            f'<p class="bgk">International Stage Camp (ISC) · Winter Edition</p>'
            f'<h3 id="bgpopT">{c["h"]}</h3><p class="bgcv">{c["cv"]}</p><p class="bgld">{c["lead"]}</p>'
            f'<div class="bgtk"><span class="l">{c["name"]} · {c["two"]}</span><span class="x2" aria-hidden="true">×2</span>'
            f'<span class="p">{c["price"]} <small>{c["vat"]}</small></span><span class="s">{c["save"]}</span></div>'
            f'<div class="bgm"><span>{MON[l]}</span><span>Narköy, Kandıra</span><span>Max Webster · Giles Terera</span><span>{c["inc"]}</span></div>'
            f'<div class="bga"><a class="s" href="{apply(l)}">{c["a"]}</a><a class="g" href="{prog(l)}">{c["b"]}</a></div>'
            f'<p class="bgh">{c["how"]}</p><button class="bgno" type="button">{c["no"]}</button>'
            f'</div></div>{JS}')

RX = re.compile(r'<style id="bgpop-css">.*?</style>|<div id="bgpop".*?<script id="bgpop-js">.*?</script>', re.S)

def files():
    for f in ROOT.rglob('index.html'):
        if any(p in f.parts for p in ('node_modules', 'dist', '.git', 'tools', 'netlify', 'data')): continue
        yield f

def lang_of(f):
    rel = f.relative_to(ROOT).parts
    return rel[0] if rel and rel[0] in LANGS[1:] else 'tr'

def main():
    n = 0
    for f in files():
        s = f.read_text()
        if 'id="bgpop"' not in s: continue
        s = RX.sub('', s)
        s = s.replace('</head>', CSS + '</head>', 1).replace('</body>', block(lang_of(f)) + '</body>', 1)
        f.write_text(s); n += 1
    print('popup', n)

if __name__ == '__main__':
    main()
