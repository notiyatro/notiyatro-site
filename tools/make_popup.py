# "Birlikte Gel" kampanya pop-up'ı: ana sayfa, atölye/kamp listeleri ve kampanyalı program sayfaları (8 dil).
# Idempotent: önceki pop-up bloğunu silip yeniden ekler.
import re, shutil
from pathlib import Path
ROOT = Path('/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
PROGS = sorted(d.name for d in (ROOT / 'program').iterdir() if d.is_dir())
WA = '905304808292'

C = {
 'tr': dict(name='Birlikte Gel', h='Bir arkadaşınla gel, ikiniz de kazanın.',
   p='Arkadaşınla birlikte kayıt olduğunda ikiniz de kişi başı daha avantajlı bir fiyattan katılırsınız. Tüm atölye ve kamplarımızda geçerli.',
   lst='Kampanyadaki programlar', cta='Programları gör', wa='WhatsApp’tan yaz',
   wamsg='Merhaba, Birlikte Gel kampanyasıyla 2 kişi kayıt olmak istiyoruz.', close='Kapat',
   note='Birlikte Gel fiyatları her programın sayfasında yazar.'),
 'en': dict(name='Come Together', h='Bring a friend and you both save.',
   p='Sign up together with a friend and you each join at a better price. Valid for all our workshops and camps.',
   lst='Programmes in the offer', cta='See programmes', wa='Message us on WhatsApp',
   wamsg='Hello, we would like to register as two people with the Come Together offer.', close='Close',
   note='Come Together prices are listed on each programme page.'),
 'de': dict(name='Gemeinsam kommen', h='Bring eine Freundin oder einen Freund mit – ihr spart beide.',
   p='Wenn ihr euch zu zweit anmeldet, nehmt ihr beide zu einem günstigeren Preis pro Person teil. Gilt für alle unsere Workshops und Camps.',
   lst='Programme im Angebot', cta='Programme ansehen', wa='Per WhatsApp schreiben',
   wamsg='Hallo, wir möchten uns zu zweit mit dem Angebot „Gemeinsam kommen“ anmelden.', close='Schließen',
   note='Die Preise für „Gemeinsam kommen“ stehen auf der Seite jedes Programms.'),
 'ru': dict(name='Вместе', h='Приходите с другом — выгодно обоим.',
   p='Записываясь вдвоём, каждый из вас участвует по более выгодной цене. Действует для всех наших мастер-классов и лагерей.',
   lst='Программы акции', cta='Смотреть программы', wa='Написать в WhatsApp',
   wamsg='Здравствуйте, мы хотим записаться вдвоём по акции «Вместе».', close='Закрыть',
   note='Цены по акции «Вместе» указаны на странице каждой программы.'),
 'fr': dict(name='Venez à deux', h='Venez avec un ami, vous y gagnez tous les deux.',
   p='En vous inscrivant à deux, chacun participe à un tarif plus avantageux. Valable pour tous nos ateliers et stages.',
   lst='Programmes concernés', cta='Voir les programmes', wa='Écrire sur WhatsApp',
   wamsg='Bonjour, nous souhaitons nous inscrire à deux avec l’offre « Venez à deux ».', close='Fermer',
   note='Les tarifs « Venez à deux » figurent sur la page de chaque programme.'),
 'es': dict(name='Ven acompañado', h='Ven con un amigo y ahorráis los dos.',
   p='Si os inscribís en pareja, cada uno participa a un precio más ventajoso. Válido en todos nuestros talleres y campamentos.',
   lst='Programas de la oferta', cta='Ver programas', wa='Escríbenos por WhatsApp',
   wamsg='Hola, queremos inscribirnos dos personas con la oferta «Ven acompañado».', close='Cerrar',
   note='Los precios de «Ven acompañado» aparecen en la página de cada programa.'),
 'it': dict(name='Vieni in due', h='Porta un amico: risparmiate entrambi.',
   p='Iscrivendovi in due, ognuno partecipa a un prezzo più vantaggioso. Valido per tutti i nostri workshop e campus.',
   lst='Programmi in offerta', cta='Vedi i programmi', wa='Scrivici su WhatsApp',
   wamsg='Ciao, vorremmo iscriverci in due con l’offerta «Vieni in due».', close='Chiudi',
   note='I prezzi «Vieni in due» sono indicati nella pagina di ogni programma.'),
 'el': dict(name='Ελάτε μαζί', h='Φέρτε έναν φίλο και κερδίζετε και οι δύο.',
   p='Όταν εγγράφεστε δύο μαζί, ο καθένας συμμετέχει σε πιο συμφέρουσα τιμή. Ισχύει για όλα τα εργαστήρια και τις κατασκηνώσεις μας.',
   lst='Προγράμματα της προσφοράς', cta='Δείτε τα προγράμματα', wa='Γράψτε μας στο WhatsApp',
   wamsg='Γεια σας, θέλουμε να εγγραφούμε δύο άτομα με την προσφορά «Ελάτε μαζί».', close='Κλείσιμο',
   note='Οι τιμές «Ελάτε μαζί» αναγράφονται στη σελίδα κάθε προγράμματος.'),
}
MON = {'tr': ['Ocak', 'Şubat', 'Mart'], 'en': ['January', 'February', 'March'], 'de': ['Januar', 'Februar', 'März'],
 'ru': ['января', 'февраля', 'марта'], 'fr': ['janvier', 'février', 'mars'], 'es': ['de enero', 'de febrero', 'de marzo'],
 'it': ['gennaio', 'febbraio', 'marzo'], 'el': ['Ιανουαρίου', 'Φεβρουαρίου', 'Μαρτίου']}
TITLES = {
 'pfs-2027-01': ('Prague Film School — Acting for Film', ('22–24', 0)),
 'isc-winter-2027': ('International Stage Camp (ISC) — Winter Edition', ('28–31', 0)),
 'central-2027-02': ('Royal Central School of Speech and Drama — Audition Bootcamp', ('5–7', 1)),
 'frantic-2027-03': ('Frantic Assembly — Scott Graham', ('20–21', 2)),
}
def dstr(l, d):
    days, m = d
    if l == 'de': days = days.replace('–', '.–') + '.'
    return f'{days} {MON[l][m]} 2027'

def pre(l): return '/' if l == 'tr' else f'/{l}/'
def prog(l, pid): return f'/program/{pid}/' if l == 'tr' else f'/{l}/program/{pid}/'
def wsurl(l): return '/atolyeler/' if l == 'tr' else f'/{l}/workshops/'

CSS = '''<style id="bgpop-css">
@font-face{font-family:"Bricolage Grotesque";font-weight:600;font-display:swap;src:url(/img/fonts/bricolage-grotesque-latin-600-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Bricolage Grotesque";font-weight:600;font-display:swap;src:url(/img/fonts/bricolage-grotesque-latin-ext-600-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
#bgpop{position:fixed;inset:0;z-index:9999;display:none;align-items:center;justify-content:center;padding:18px;background:rgba(0,0,0,.62)}
#bgpop.on{display:flex}
#bgpop .bgbox{position:relative;max-width:460px;width:100%;max-height:92vh;overflow:auto;background:#000;color:#E0DBBA;border:1px solid #2a2a2a;border-radius:18px;padding:30px 26px 24px;box-shadow:0 20px 60px rgba(0,0,0,.5);font-family:Urbanist,"Gilroy",system-ui,sans-serif;animation:bgin .28s ease-out}
@keyframes bgin{from{transform:translateY(14px);opacity:0}to{transform:none;opacity:1}}
#bgpop .bgx{position:absolute;top:10px;right:12px;width:36px;height:36px;border:0;border-radius:50%;background:transparent;color:#E0DBBA;font-size:26px;line-height:1;cursor:pointer}
#bgpop .bgx:hover{background:#1c1c1c}
#bgpop .bglogo{display:block;width:230px;max-width:80%;height:auto;margin:0 0 16px}
#bgpop .bghead{display:flex;align-items:center;gap:12px;margin:0 0 16px}
#bgpop .bghead img{width:64px;height:auto}
#bgpop .bghead b{font-family:"Bricolage Grotesque",Urbanist,system-ui,sans-serif;text-transform:uppercase;font-size:28px;font-weight:600;line-height:1.05;color:#E0DBBA}
#bgpop h3{margin:0 0 8px;font-size:21px;line-height:1.25;color:#fff}
#bgpop p{margin:0 0 14px;font-size:15.5px;line-height:1.5;color:#E0DBBA}
#bgpop .bgl{margin:0 0 6px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:#E4452F;font-weight:800}
#bgpop ul{list-style:none;margin:0 0 10px;padding:0}
#bgpop li a{display:block;padding:9px 0;border-bottom:1px solid #222;color:#E0DBBA;text-decoration:none;font-size:14.5px}
#bgpop li a span{display:block;margin-top:2px;color:#9a9580;font-size:12.5px}
#bgpop li a:hover{color:#fff}
#bgpop small{display:block;margin:4px 0 16px;color:#9a9580;font-size:12.5px}
#bgpop .bga{display:flex;flex-wrap:wrap;gap:10px}
#bgpop .bga a{flex:1 1 160px;text-align:center;padding:12px 14px;border-radius:999px;font-weight:800;font-size:15px;text-decoration:none}
#bgpop .bga .s{background:#E4452F;color:#fff}
#bgpop .bga .g{border:1.5px solid #E0DBBA;color:#E0DBBA}
</style>'''

def block(l):
    c = C[l]
    items = ''.join(f'<li><a href="{prog(l, pid)}">{t}<span>{dstr(l, d)}</span></a></li>' for pid, (t, d) in TITLES.items())
    head = ('<img class="bglogo" src="/img/birlikte-gel-web.svg" alt="Birlikte Gel">' if l == 'tr'
            else f'<div class="bghead"><img src="/img/birlikte-gel-mark.svg" alt=""><b>{c["name"]}</b></div>')
    from urllib.parse import quote
    js = '''<script id="bgpop-js">(function(){var K='bgpop-seen',D=7*864e5,el=document.getElementById('bgpop');if(!el)return;
function seen(){try{var t=+localStorage.getItem(K);return t&&Date.now()-t<D}catch(e){return false}}
function mark(){try{localStorage.setItem(K,Date.now())}catch(e){}}
function close(){el.classList.remove('on');mark();document.removeEventListener('keydown',esc)}
function esc(e){if(e.key==='Escape')close()}
function open(){if(seen()||el.classList.contains('on'))return;el.classList.add('on');document.addEventListener('keydown',esc);var x=el.querySelector('.bgx');x&&x.focus()}
el.addEventListener('click',function(e){if(e.target===el||e.target.closest('.bgx'))close();else if(e.target.closest('a'))mark()});
if(!seen()){var t=setTimeout(open,7000);window.addEventListener('scroll',function s(){if(window.scrollY>window.innerHeight*.6){clearTimeout(t);open();window.removeEventListener('scroll',s)}},{passive:true})}})();</script>'''
    return (f'<div id="bgpop" role="dialog" aria-modal="true" aria-label="{c["name"]}"><div class="bgbox">'
            f'<button class="bgx" type="button" aria-label="{c["close"]}">×</button>{head}'
            f'<h3>{c["h"]}</h3><p>{c["p"]}</p><small>{c["note"]}</small>'
            f'<div class="bga"><a class="s" href="{wsurl(l)}">{c["cta"]}</a>'
            f'<a class="g" href="https://wa.me/{WA}?text={quote(c["wamsg"])}" target="_blank" rel="noopener">{c["wa"]}</a></div>'
            f'</div></div>{js}')

def pages(l):
    p = ROOT if l == 'tr' else ROOT / l
    out = [p / 'index.html']
    out += [ROOT / 'atolyeler/index.html', ROOT / 'kamplar/index.html'] if l == 'tr' else [p / 'workshops/index.html', p / 'camps/index.html']
    out += [(ROOT / 'program' / pid / 'index.html') if l == 'tr' else (p / 'program' / pid / 'index.html') for pid in PROGS]
    return out

RX = re.compile(r'<style id="bgpop-css">.*?</style>|<div id="bgpop".*?<script id="bgpop-js">.*?</script>', re.S)

def main():
    (ROOT / 'img').mkdir(exist_ok=True)
    for f in ['birlikte-gel-web.svg', 'birlikte-gel-mark.svg']:
        shutil.copy(f'/home/claude/build/assets/{f}', ROOT / 'img' / f)
    for f in ['bricolage-grotesque-latin-600-normal.woff2', 'bricolage-grotesque-latin-ext-600-normal.woff2']:
        shutil.copy(f'/home/claude/build/assets/{f}', ROOT / 'img' / 'fonts' / f)
    n = 0
    for l in LANGS:
        for f in pages(l):
            if not f.exists(): print('yok:', f); continue
            s = RX.sub('', f.read_text())
            s = s.replace('</head>', CSS + '</head>', 1).replace('</body>', block(l) + '</body>', 1)
            f.write_text(s); n += 1
    print('popup', n)

if __name__ == '__main__':
    main()
