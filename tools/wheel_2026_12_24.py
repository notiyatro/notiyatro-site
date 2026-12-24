# 24.12.2026: çark ödülleri %5–%30 (çanta ve bilet kalktı). Sayfalardaki çark bloğu yerinde yamalanır
# (make_wheel.inject() stil sırasını değiştirdiği için kullanılmıyor). Tekrar çalıştırılabilir.
import os, re, sys, importlib.util
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro-site')
spec = importlib.util.spec_from_file_location('mw', ROOT / 'tools/make_wheel.py'); mw = importlib.util.module_from_spec(spec)
os.environ['NO_ROOT'] = str(ROOT); spec.loader.exec_module(mw)
OLDSEG = "SEG=['p5','ticket','p10','bag','p5','p20','p25','p15'];"
NEWSEG = "SEG=['p5','p30','p10','p20','p5','p25','p10','p15'];"
n = 0
for f in ROOT.rglob('index.html'):
    rel = f.relative_to(ROOT).parts
    if any(p in mw.SKIP for p in rel[:-1]): continue
    s = f.read_text()
    if 'id="whl"' not in s: continue
    l = mw.lang_of(f); w = mw.W[l]; o = s
    s = s.replace(OLDSEG, NEWSEG)
    s = re.sub(r'<svg class="wd" viewBox="-112 -112 224 224".*?</svg>', lambda m: mw.wheel_svg(l), s, count=1, flags=re.S)
    s = re.sub(r'(<div id="whl".*?<p class="wl">).*?(</p><p class="wc">).*?(</p>)', lambda m: m.group(1) + w['lead'] + m.group(2) + w['capn'] + m.group(3), s, count=1, flags=re.S)
    if s != o: f.write_text(s); n += 1
print('pages', n)

# Kampanya koşulları (8 dil): madde 2 yeni ödüller ve adet sınırları; madde 6'ya not.
S2 = {
'tr': 'notiyatro.com’daki hediye çarkına katılım ücretsizdir; katılmak için alışveriş yapmak ya da başvuru göndermek gerekmez. Çarkı çeviren herkes atölye ve kamplarda geçerli bir indirim kazanır (boş yoktur): %5, %10, %15, %20, %25 ya da %30. 24 Aralık 2026’dan itibaren %30 indirim en fazla 10 kişiye, %25 indirim en fazla 15 kişiye, %20 indirim en fazla 20 kişiye, %15 indirim en fazla 25 kişiye verilir; bir ödülün adedi dolunca kalan oranlardan biri kazanılır. Sonuç, çark çevrildiği anda sunucularımızda rastgele belirlenir ve sonradan değiştirilmez.',
'en': 'Entry to the gift wheel on notiyatro.com is free; no purchase or application is required. Everyone who spins wins a discount on workshops and camps (there are no blanks): 5%, 10%, 15%, 20%, 25% or 30%. From 24 December 2026, the 30% discount is given to at most 10 people, 25% to at most 15, 20% to at most 20 and 15% to at most 25; once a prize runs out, one of the remaining rates is won. The result is decided at random on our servers at the moment of the spin and is not changed afterwards.',
'de': 'Die Teilnahme am Glücksrad auf notiyatro.com ist kostenlos; ein Kauf oder eine Bewerbung ist nicht erforderlich. Alle, die drehen, gewinnen einen Rabatt auf Workshops und Camps (keine Nieten): 5 %, 10 %, 15 %, 20 %, 25 % oder 30 %. Ab dem 24. Dezember 2026 gehen 30 % an höchstens 10 Personen, 25 % an höchstens 15, 20 % an höchstens 20 und 15 % an höchstens 25; ist ein Gewinn vergeben, wird einer der übrigen Sätze gewonnen. Das Ergebnis wird im Moment des Drehens zufällig auf unseren Servern bestimmt und nachträglich nicht geändert.',
'ru': 'Участие в колесе подарков на notiyatro.com бесплатное; покупка или подача заявки не требуется. Каждый, кто крутит колесо, получает скидку на мастерские и лагеря (пустых секторов нет): 5%, 10%, 15%, 20%, 25% или 30%. С 24 декабря 2026 года скидку 30% получат не более 10 человек, 25% — не более 15, 20% — не более 20, 15% — не более 25; когда приз заканчивается, выпадает одна из оставшихся скидок. Результат определяется случайным образом на наших серверах в момент вращения и впоследствии не меняется.',
'fr': 'La participation à la roue cadeau de notiyatro.com est gratuite ; aucun achat ni candidature n’est nécessaire. Toute personne qui fait tourner la roue gagne une remise sur les ateliers et stages (pas de case vide) : 5 %, 10 %, 15 %, 20 %, 25 % ou 30 %. À partir du 24 décembre 2026, la remise de 30 % est attribuée à 10 personnes au plus, 25 % à 15 au plus, 20 % à 20 au plus et 15 % à 25 au plus ; une fois un lot épuisé, l’un des taux restants est gagné. Le résultat est déterminé au hasard sur nos serveurs au moment du tirage et n’est pas modifié ensuite.',
'es': 'Participar en la ruleta de regalos de notiyatro.com es gratis; no es necesario comprar ni presentar una solicitud. Todas las personas que giran ganan un descuento en talleres y campamentos (no hay casillas vacías): 5 %, 10 %, 15 %, 20 %, 25 % o 30 %. Desde el 24 de diciembre de 2026, el 30 % se concede como máximo a 10 personas, el 25 % a 15, el 20 % a 20 y el 15 % a 25; cuando un premio se agota, se gana uno de los porcentajes restantes. El resultado se decide al azar en nuestros servidores en el momento del giro y no se modifica después.',
'it': 'La partecipazione alla ruota dei regali di notiyatro.com è gratuita; non è necessario acquistare né inviare una candidatura. Chiunque giri la ruota vince uno sconto su workshop e campi (nessuno spazio vuoto): 5%, 10%, 15%, 20%, 25% o 30%. Dal 24 dicembre 2026 lo sconto del 30% va al massimo a 10 persone, il 25% a 15, il 20% a 20 e il 15% a 25; esaurito un premio, si vince una delle percentuali rimanenti. Il risultato è stabilito in modo casuale sui nostri server al momento del giro e non viene modificato in seguito.',
'el': 'Η συμμετοχή στον τροχό δώρων του notiyatro.com είναι δωρεάν· δεν απαιτείται αγορά ή αίτηση. Όποιος γυρίζει τον τροχό κερδίζει έκπτωση σε εργαστήρια και κατασκηνώσεις (δεν υπάρχουν κενά): 5%, 10%, 15%, 20%, 25% ή 30%. Από τις 24 Δεκεμβρίου 2026 η έκπτωση 30% δίνεται σε έως 10 άτομα, η 25% σε έως 15, η 20% σε έως 20 και η 15% σε έως 25· όταν ένα δώρο εξαντληθεί, κερδίζεται ένα από τα υπόλοιπα ποσοστά. Το αποτέλεσμα ορίζεται τυχαία στους διακομιστές μας τη στιγμή του γυρίσματος και δεν αλλάζει αργότερα.'}
N6 = {
'tr': '24 Aralık 2026’dan itibaren çarkta hediye çantası ve tiyatro bileti ödülü yoktur; bu bölüm o tarihten önce kazanılmış eşya ödülleri için geçerlidir.',
'en': 'From 24 December 2026 the wheel no longer offers the tote bag or theatre tickets; this section applies to item prizes won before that date.',
'de': 'Seit dem 24. Dezember 2026 gibt es am Rad keine Tasche und keine Theatertickets mehr; dieser Abschnitt gilt für Sachgewinne, die vor diesem Datum gewonnen wurden.',
'ru': 'С 24 декабря 2026 года сумка и театральные билеты больше не разыгрываются; этот раздел относится к вещевым призам, выигранным до этой даты.',
'fr': 'Depuis le 24 décembre 2026, la roue ne propose plus le tote bag ni les places de théâtre ; cette section s’applique aux lots gagnés avant cette date.',
'es': 'Desde el 24 de diciembre de 2026 la ruleta ya no ofrece la bolsa ni las entradas de teatro; esta sección se aplica a los premios ganados antes de esa fecha.',
'it': 'Dal 24 dicembre 2026 la ruota non offre più la borsa né i biglietti per il teatro; questa sezione si applica ai premi vinti prima di tale data.',
'el': 'Από τις 24 Δεκεμβρίου 2026 ο τροχός δεν προσφέρει πλέον την τσάντα ούτε εισιτήρια θεάτρου· η ενότητα αυτή ισχύει για δώρα που κερδήθηκαν πριν από αυτή την ημερομηνία.'}
m = 0
for l in mw.LANGS:
    f = ROOT / mw.legal(l, 'hediye-carki').strip('/') / 'index.html'
    s = f.read_text(); o = s
    s = re.sub(r'(<h2>2\. [^<]*</h2><p>).*?(</p>)', lambda x: x.group(1) + S2[l] + x.group(2), s, count=1, flags=re.S)
    if N6[l] not in s:
        s = re.sub(r'(<h2>6\. [^<]*</h2>)', lambda x: x.group(1) + '<p>' + N6[l] + '</p>', s, count=1)
    if s != o: f.write_text(s); m += 1
print('legal', m)
