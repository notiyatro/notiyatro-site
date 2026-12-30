# 30.12.2026: çarkta yalnızca %5 — koşullara madde ve çark penceresine o güne özel not (8 dil).
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
CL = {'tr':' <b>30 Aralık 2026 günü</b> yapılan çevirmelerde tüm katılımcılar %5 indirim kazanır; bu gün diğer ödüller çıkmaz.',
'en':' On <b>30 December 2026</b>, every spin wins a 5% discount; the other prizes are not available that day.',
'de':' Am <b>30. Dezember 2026</b> gewinnt jede Drehung 5 % Rabatt; die übrigen Preise sind an diesem Tag nicht verfügbar.',
'ru':' <b>30 декабря 2026 года</b> каждое вращение приносит скидку 5 %; другие призы в этот день не разыгрываются.',
'fr':' Le <b>30 décembre 2026</b>, chaque tirage gagne une remise de 5 % ; les autres lots ne sont pas disponibles ce jour-là.',
'es':' El <b>30 de diciembre de 2026</b>, cada giro gana un descuento del 5 %; ese día no hay otros premios.',
'it':' Il <b>30 dicembre 2026</b> ogni giro vince uno sconto del 5%; gli altri premi non sono disponibili quel giorno.',
'el':' Στις <b>30 Δεκεμβρίου 2026</b> κάθε γύρισμα κερδίζει έκπτωση 5%· τα υπόλοιπα δώρα δεν διατίθενται εκείνη την ημέρα.'}
for l, t in CL.items():
    p = ROOT / ('yasal/hediye-carki/index.html' if l == 'tr' else f'{l}/legal/hediye-carki/index.html')
    s = p.read_text(encoding='utf-8')
    if '30 Aralık 2026 günü' in s or '2026</b>, every' in s or t[:30] in s: continue
    s2 = re.sub(r'(<p>[^<]*?)(</p><h2>3\.)', lambda m: m.group(1) + t + m.group(2), s, count=1)
    assert s2 != s, l; p.write_text(s2, encoding='utf-8')
NOTE = {'tr':'Bugüne özel: 30 Aralık’ta çarkı çeviren herkes %5 indirim kazanır.','en':'Today only: everyone who spins on 30 December wins a 5% discount.','de':'Nur heute: Wer am 30. Dezember dreht, gewinnt 5 % Rabatt.','ru':'Только сегодня: каждый, кто крутит колесо 30 декабря, получает скидку 5 %.','fr':'Aujourd’hui seulement : chaque tirage du 30 décembre gagne 5 % de remise.','es':'Solo hoy: todos los que giren el 30 de diciembre ganan un 5 % de descuento.','it':'Solo oggi: chi gira il 30 dicembre vince uno sconto del 5%.','el':'Μόνο σήμερα: όποιος γυρίσει τον τροχό στις 30 Δεκεμβρίου κερδίζει έκπτωση 5%.'}
import json
JS = '<script id="whl-today">(function(){var N=' + json.dumps(NOTE, ensure_ascii=False) + ';var d=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"});if(d!=="2026-12-30")return;var el=document.getElementById("whl");if(!el)return;var f=el.querySelector("form");if(!f)return;var p=document.createElement("p");p.className="whl-today";p.style.cssText="margin:0 0 10px;font-weight:700;color:#d7303f";p.textContent=N[el.getAttribute("data-l")]||N.tr;f.insertBefore(p,f.firstChild)})()</script>'
n = 0
for p in ROOT.rglob('index.html'):
    if any(x in p.parts for x in ('node_modules', 'dist', '.git')): continue
    s = p.read_text(encoding='utf-8')
    if 'id="whl-js"' not in s or 'id="whl-today"' in s: continue
    s = s.replace('<script id="whl-js">', JS + '<script id="whl-js">', 1); p.write_text(s, encoding='utf-8'); n += 1
print('pages', n)
