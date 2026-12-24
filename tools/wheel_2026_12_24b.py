# 24.12.2026 (2. karar): adetler %30:5, %25:10, %20:30, %15:40, %10:50, %5:50 (toplam 185), hepsi dolunca çark kapanır.
# Çark penceresindeki kısa not ve koşullar madde 2 (8 dil) güncellenir. Tekrar çalıştırılabilir.
import os, re
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro-site')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
CAPN = {'tr': ('Kişi başı 1 hak · %30 yalnızca 10 kişiye', 'Kişi başı 1 hak · %30 yalnızca 5 kişiye'),
 'en': ('One spin per person · 30% for only 10 people', 'One spin per person · 30% for only 5 people'),
 'de': ('Einmal pro Person · 30 % nur für 10 Personen', 'Einmal pro Person · 30 % nur für 5 Personen'),
 'ru': ('Одна попытка на человека · 30% — только для 10 человек', 'Одна попытка на человека · 30% — только для 5 человек'),
 'fr': ('Un tour par personne · 30 % pour 10 personnes seulement', 'Un tour par personne · 30 % pour 5 personnes seulement'),
 'es': ('Un giro por persona · 30 % solo para 10 personas', 'Un giro por persona · 30 % solo para 5 personas'),
 'it': ('Un giro a persona · 30% solo per 10 persone', 'Un giro a persona · 30% solo per 5 persone'),
 'el': ('Μία φορά ανά άτομο · 30% μόνο για 10 άτομα', 'Μία φορά ανά άτομο · 30% μόνο για 5 άτομα')}
LIM = {
'tr': ('24 Aralık 2026’dan itibaren %30 indirim en fazla 10 kişiye, %25 indirim en fazla 15 kişiye, %20 indirim en fazla 20 kişiye, %15 indirim en fazla 25 kişiye verilir; bir ödülün adedi dolunca kalan oranlardan biri kazanılır.',
       '24 Aralık 2026’dan itibaren her ödülün adedi sınırlıdır: %30 indirim 5, %25 indirim 10, %20 indirim 30, %15 indirim 40, %10 indirim 50 ve %5 indirim 50 kişiye verilir (toplam 185). Bir ödülün adedi dolunca kalan ödüllerden biri kazanılır; tüm ödüller dağıtılınca kampanya sona erer.'),
'en': ('From 24 December 2026, the 30% discount is given to at most 10 people, 25% to at most 15, 20% to at most 20 and 15% to at most 25; once a prize runs out, one of the remaining rates is won.',
       'From 24 December 2026, every prize is limited: 30% off goes to 5 people, 25% to 10, 20% to 30, 15% to 40, 10% to 50 and 5% to 50 (185 in total). Once a prize runs out, one of the remaining prizes is won; the campaign ends when all prizes have been given out.'),
'de': ('Ab dem 24. Dezember 2026 gehen 30 % an höchstens 10 Personen, 25 % an höchstens 15, 20 % an höchstens 20 und 15 % an höchstens 25; ist ein Gewinn vergeben, wird einer der übrigen Sätze gewonnen.',
       'Ab dem 24. Dezember 2026 ist jeder Gewinn begrenzt: 30 % gehen an 5 Personen, 25 % an 10, 20 % an 30, 15 % an 40, 10 % an 50 und 5 % an 50 (insgesamt 185). Ist ein Gewinn vergeben, wird einer der übrigen gewonnen; sind alle vergeben, endet die Aktion.'),
'ru': ('С 24 декабря 2026 года скидку 30% получат не более 10 человек, 25% — не более 15, 20% — не более 20, 15% — не более 25; когда приз заканчивается, выпадает одна из оставшихся скидок.',
       'С 24 декабря 2026 года количество каждого приза ограничено: скидку 30% получат 5 человек, 25% — 10, 20% — 30, 15% — 40, 10% — 50 и 5% — 50 (всего 185). Когда приз заканчивается, выпадает один из оставшихся; когда разыграны все призы, акция завершается.'),
'fr': ('À partir du 24 décembre 2026, la remise de 30 % est attribuée à 10 personnes au plus, 25 % à 15 au plus, 20 % à 20 au plus et 15 % à 25 au plus ; une fois un lot épuisé, l’un des taux restants est gagné.',
       'À partir du 24 décembre 2026, chaque lot est limité : 30 % pour 5 personnes, 25 % pour 10, 20 % pour 30, 15 % pour 40, 10 % pour 50 et 5 % pour 50 (185 au total). Une fois un lot épuisé, l’un des lots restants est gagné ; l’offre prend fin lorsque tous les lots ont été attribués.'),
'es': ('Desde el 24 de diciembre de 2026, el 30 % se concede como máximo a 10 personas, el 25 % a 15, el 20 % a 20 y el 15 % a 25; cuando un premio se agota, se gana uno de los porcentajes restantes.',
       'Desde el 24 de diciembre de 2026 cada premio es limitado: el 30 % para 5 personas, el 25 % para 10, el 20 % para 30, el 15 % para 40, el 10 % para 50 y el 5 % para 50 (185 en total). Cuando un premio se agota, se gana uno de los restantes; la promoción termina cuando se han entregado todos.'),
'it': ('Dal 24 dicembre 2026 lo sconto del 30% va al massimo a 10 persone, il 25% a 15, il 20% a 20 e il 15% a 25; esaurito un premio, si vince una delle percentuali rimanenti.',
       'Dal 24 dicembre 2026 ogni premio è limitato: il 30% va a 5 persone, il 25% a 10, il 20% a 30, il 15% a 40, il 10% a 50 e il 5% a 50 (185 in totale). Esaurito un premio, si vince uno dei premi rimanenti; la promozione termina quando tutti i premi sono stati assegnati.'),
'el': ('Από τις 24 Δεκεμβρίου 2026 η έκπτωση 30% δίνεται σε έως 10 άτομα, η 25% σε έως 15, η 20% σε έως 20 και η 15% σε έως 25· όταν ένα δώρο εξαντληθεί, κερδίζεται ένα από τα υπόλοιπα ποσοστά.',
       'Από τις 24 Δεκεμβρίου 2026 κάθε δώρο είναι περιορισμένο: η έκπτωση 30% δίνεται σε 5 άτομα, η 25% σε 10, η 20% σε 30, η 15% σε 40, η 10% σε 50 και η 5% σε 50 (185 συνολικά). Όταν ένα δώρο εξαντληθεί, κερδίζεται ένα από τα υπόλοιπα· η ενέργεια λήγει όταν μοιραστούν όλα τα δώρα.')}
n = m = 0
SKIP = {'yonetim', 'node_modules', 'netlify', 'tools', 'data', '.git', 'img'}
for f in ROOT.rglob('index.html'):
    if any(p in SKIP for p in f.relative_to(ROOT).parts[:-1]): continue
    s = f.read_text(); o = s
    for l, (a, b) in CAPN.items(): s = s.replace('<p class="wc">' + a + '</p>', '<p class="wc">' + b + '</p>')
    for l, (a, b) in LIM.items(): s = s.replace(a, b)
    if s != o:
        f.write_text(s)
        if '/hediye-carki/' in str(f): m += 1
        else: n += 1
mw = ROOT / 'tools/make_wheel.py'; t = mw.read_text()
for l, (a, b) in CAPN.items(): t = t.replace(repr(a)[1:-1], repr(b)[1:-1])
mw.write_text(t)
print('pages', n, 'legal', m)
