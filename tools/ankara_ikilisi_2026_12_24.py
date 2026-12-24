# 24.12.2026 (Serkan): "Ankara ikilisi". David Glass ve Konstantinos Moraitis atölyeleri birbirine bağlı:
# birine katılan, Ankara'daki diğer atölyede %50 indirim alır (kod ödeme sayfasında otomatik uygulanır).
# Program sayfalarına kutu, kartlara etiket eklenir (8 dil). Tekrar çalıştırılabilir.
import os, re
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro-site')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
TAG = {'tr': 'Ankara ikilisi · %50', 'en': 'Ankara duo · 50% off', 'de': 'Ankara-Duo · 50 %', 'ru': 'Анкарский дуэт · −50%', 'fr': 'Duo Ankara · −50 %', 'es': 'Dúo Ankara · −50 %', 'it': 'Duo Ankara · −50%', 'el': 'Δίδυμο Άγκυρας · −50%'}
OTHER = {'glass-2027-03': 'moraitis-2027-05', 'moraitis-2027-05': 'glass-2027-03'}
NAME = {'glass-2027-03': 'David Glass', 'moraitis-2027-05': 'Konstantinos Moraitis'}
DATE = {
 'glass-2027-03': {'tr': '3–4 Nisan 2027', 'en': '3–4 April 2027', 'de': '3.–4. April 2027', 'ru': '3–4 апреля 2027', 'fr': '3–4 avril 2027', 'es': '3–4 de abril de 2027', 'it': '3–4 aprile 2027', 'el': '3–4 Απριλίου 2027'},
 'moraitis-2027-05': {'tr': '8–9 Mayıs 2027', 'en': '8–9 May 2027', 'de': '8.–9. Mai 2027', 'ru': '8–9 мая 2027', 'fr': '8–9 mai 2027', 'es': '8–9 de mayo de 2027', 'it': '8–9 maggio 2027', 'el': '8–9 Μαΐου 2027'}}
BOX = {
 'tr': ('Ankara ikilisi', 'David Glass ve Konstantinos Moraitis atölyeleri birbirine bağlı. Birine katılırsan Ankara’daki diğer atölyede <b>%50 indirim</b> kazanırsın: <b>{o}</b> ({d}). İndirim, ikinci atölyenin ödeme sayfasında adına otomatik uygulanır.', 'Diğer atölyeyi gör →'),
 'en': ('Ankara duo', 'The David Glass and Konstantinos Moraitis workshops are linked. Join one and get <b>50% off</b> the other workshop in Ankara: <b>{o}</b> ({d}). The discount is applied automatically in your name on the payment page of the second workshop.', 'See the other workshop →'),
 'de': ('Ankara-Duo', 'Die Workshops von David Glass und Konstantinos Moraitis gehören zusammen. Wer an einem teilnimmt, erhält <b>50 % Rabatt</b> auf den anderen Workshop in Ankara: <b>{o}</b> ({d}). Der Rabatt wird auf der Zahlungsseite des zweiten Workshops automatisch auf Ihren Namen angewendet.', 'Zum anderen Workshop →'),
 'ru': ('Анкарский дуэт', 'Мастерские Дэвида Гласса и Константиноса Мораитиса связаны между собой. Участники одной получают <b>скидку 50%</b> на другую мастерскую в Анкаре: <b>{o}</b> ({d}). Скидка применяется на ваше имя автоматически на странице оплаты второй мастерской.', 'Посмотреть другую мастерскую →'),
 'fr': ('Duo Ankara', 'Les ateliers de David Glass et de Konstantinos Moraitis sont liés. Participez à l’un et bénéficiez de <b>50 % de remise</b> sur l’autre atelier à Ankara : <b>{o}</b> ({d}). La remise est appliquée automatiquement à votre nom sur la page de paiement du second atelier.', 'Voir l’autre atelier →'),
 'es': ('Dúo Ankara', 'Los talleres de David Glass y Konstantinos Moraitis están vinculados. Si participas en uno, obtienes un <b>50 % de descuento</b> en el otro taller de Ankara: <b>{o}</b> ({d}). El descuento se aplica automáticamente a tu nombre en la página de pago del segundo taller.', 'Ver el otro taller →'),
 'it': ('Duo Ankara', 'I workshop di David Glass e Konstantinos Moraitis sono collegati. Partecipa a uno e ottieni il <b>50% di sconto</b> sull’altro workshop ad Ankara: <b>{o}</b> ({d}). Lo sconto viene applicato automaticamente a tuo nome nella pagina di pagamento del secondo workshop.', 'Vedi l’altro workshop →'),
 'el': ('Δίδυμο Άγκυρας', 'Τα εργαστήρια του David Glass και του Konstantinos Moraitis συνδέονται. Συμμετέχοντας στο ένα, κερδίζεις <b>έκπτωση 50%</b> στο άλλο εργαστήριο στην Άγκυρα: <b>{o}</b> ({d}). Η έκπτωση εφαρμόζεται αυτόματα στο όνομά σου στη σελίδα πληρωμής του δεύτερου εργαστηρίου.', 'Δες το άλλο εργαστήριο →')}
CSS = '<style id="ank-css">.ankp{display:block;margin:20px 0 4px;padding:16px 18px;border:2px solid #000;border-radius:14px;background:#F3EFD8;color:#000;text-decoration:none;max-width:640px}.ankp b{font-weight:800}.ankp .ak{display:inline-block;background:#E4452F;color:#fff;font:800 12px/1 Gilroy,sans-serif;letter-spacing:.08em;text-transform:uppercase;padding:6px 9px;border-radius:999px;margin-bottom:8px}.ankp p{margin:0;font-size:15px;line-height:1.5}.ankp .ag{display:inline-block;margin-top:8px;font-weight:800;text-decoration:underline}</style>'
def pdir(l, pid): return ROOT / (pid if l == 'tr' else f'{l}/{pid}').replace(pid, ('program/' + pid)) if False else (ROOT / ('program' if l == 'tr' else f'{l}/program') / pid)
def plink(l, pid): return ('/program/' if l == 'tr' else f'/{l}/program/') + pid + '/'
n = 0
for l in LANGS:
    for pid in OTHER:
        f = pdir(l, pid) / 'index.html'; s = f.read_text(); o = s
        oth = OTHER[pid]; h, body, go = BOX[l]
        box = f'<a class="ankp" id="ankp" href="{plink(l, oth)}"><span class="ak">{h}</span><p>{body.format(o=NAME[oth], d=DATE[oth][l])}</p><span class="ag">{go}</span></a>'
        s = re.sub(r'<a class="ankp" id="ankp".*?</a>', '', s, flags=re.S)
        s = re.sub(r'(<p class="pglead">.*?</p>)', lambda m: m.group(1) + box, s, count=1, flags=re.S)
        if 'id="ank-css"' not in s: s = s.replace('</head>', CSS + '</head>', 1)
        # sayfa etiketleri
        s = re.sub(r'(<div class="pgtags">.*?)(</div>)', lambda m: m.group(1) + ('' if TAG[l] in m.group(1) else f'<span class="tag">{TAG[l]}</span>') + m.group(2), s, count=1, flags=re.S)
        if s != o: f.write_text(s); n += 1
# Kartlar: ana sayfa (JS dizileri) ve atölyeler sayfaları
m = 0
for f in ROOT.rglob('index.html'):
    if any(p in ('yonetim', 'node_modules', '.git', 'netlify', 'tools') for p in f.relative_to(ROOT).parts): continue
    s = f.read_text(); o = s
    if 'glass-2027-03' not in s and 'moraitis-2027-05' not in s: continue
    parts = f.relative_to(ROOT).parts; l = parts[0] if parts[0] in LANGS else 'tr'
    t = TAG[l]
    for pid in OTHER:
        # JS: {..., id:'pid', t:'...', tags:[...]}
        s = re.sub(r"(id:'" + pid + r"'[^\n]*?tags:\[)([^\]]*)(\])", lambda x: x.group(1) + x.group(2) + ('' if t in x.group(2) else f",'{t}'") + x.group(3), s, count=1)
        # JSON benzeri: "id": "pid" ... "tags": [...]
        s = re.sub(r'("p?id":\s*"' + pid + r'"[^{}]*?"tags":\s*\[)([^\]]*)(\])', lambda x: x.group(1) + x.group(2) + ('' if t in x.group(2) else f', "{t}"') + x.group(3), s, count=1)
    if s != o: f.write_text(s); m += 1
print('program pages', n, 'card pages', m)
