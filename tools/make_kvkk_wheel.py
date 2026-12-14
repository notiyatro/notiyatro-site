# KVKK Aydınlatma Metni'ne (8 dil) hediye çarkı kampanyası için işleme amacı ve ayrı bir bölüm ekler. Tekrar çalıştırılabilir.
# build.sh'ta make_legal_versions.py'den önce çalışır (metin değişince yeni sürüm parmak izi ve arşiv kopyası oluşur).
import os, re
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']

LI = {
 'tr': 'Hediye çarkı kampanyasının yürütülmesi, ödülün belirlenmesi, bildirilmesi ve teslim edilmesi, kötüye kullanımın önlenmesi',
 'en': 'Running the gift wheel campaign: determining, notifying and delivering prizes and preventing abuse',
 'de': 'Durchführung der Glücksrad-Aktion: Ermittlung, Benachrichtigung und Übergabe der Gewinne sowie Missbrauchsverhinderung',
 'ru': 'Проведение акции «Колесо подарков»: определение, уведомление и вручение призов, предотвращение злоупотреблений',
 'fr': 'Gestion de la roue cadeau : détermination, notification et remise des lots, prévention des abus',
 'es': 'Gestión de la ruleta de regalos: determinación, aviso y entrega de premios y prevención de abusos',
 'it': 'Gestione della ruota dei regali: assegnazione, comunicazione e consegna dei premi, prevenzione degli abusi',
 'el': 'Διεξαγωγή του τροχού δώρων: καθορισμός, ενημέρωση και παράδοση των δώρων, αποτροπή κατάχρησης',
}
SEC = {
 'tr': ('Hediye çarkı kampanyası', 'notiyatro.com’daki hediye çarkına katıldığınızda adınız-soyadınız ve e-posta adresiniz; ödülünüzü belirlemek, size e-postayla bildirmek, indirim kodunu tanımlamak ya da eşya ödülünü teslim etmek ve kampanyanın kötüye kullanılmasını önlemek amacıyla işlenir. Eşya ödülünün kargoyla gönderilmesini isterseniz teslimat için adres ve telefon bilginiz ayrıca alınır. Katılım kaydı (tarih, saat, IP adresi, kabul edilen koşulların sürümü) delil amacıyla saklanır. Hukuki sebep, kampanya koşullarını kabul ederek kurduğunuz ilişkinin ifası (KVKK m. 5/2-c) ve meşru menfaattir (m. 5/2-f). Formdaki isteğe bağlı e-bülten kutusunu işaretlerseniz, e-postanıza gelen onay bağlantısıyla verdiğiniz açık rıza (m. 5/1) üzerine size duyuru gönderilir; bu rızayı istediğiniz zaman geri alabilirsiniz. Kampanya verileri, kampanyanın bitiminden ve ödüllerin tesliminden sonra 2 yıl saklanır.'),
 'en': ('Gift wheel campaign', 'When you take part in the gift wheel on notiyatro.com, your full name and email address are processed to determine your prize, notify you by email, issue the discount code or deliver an item prize, and prevent abuse of the campaign. If you ask for an item prize to be shipped, your address and phone number are also collected for delivery. The entry record (date, time, IP address, version of the accepted terms) is kept as evidence. The legal bases are the performance of the relationship you enter into by accepting the campaign terms (KVKK art. 5/2-c) and legitimate interest (art. 5/2-f). If you tick the optional newsletter box on the form, we send you news on the basis of the explicit consent you give via the confirmation link emailed to you (art. 5/1); you can withdraw it at any time. Campaign data is kept for 2 years after the campaign ends and prizes are delivered.'),
 'de': ('Glücksrad-Aktion', 'Wenn Sie am Glücksrad auf notiyatro.com teilnehmen, werden Ihr Vor- und Nachname und Ihre E-Mail-Adresse verarbeitet, um Ihren Gewinn zu ermitteln, Sie per E-Mail zu benachrichtigen, den Rabattcode anzulegen oder einen Sachpreis zu übergeben und Missbrauch der Aktion zu verhindern. Wünschen Sie den Versand eines Sachpreises, werden zusätzlich Adresse und Telefonnummer für die Zustellung erhoben. Der Teilnahmeeintrag (Datum, Uhrzeit, IP-Adresse, Version der akzeptierten Bedingungen) wird zu Beweiszwecken gespeichert. Rechtsgrundlagen sind die Erfüllung des durch Annahme der Teilnahmebedingungen begründeten Verhältnisses (KVKK Art. 5/2-c) und berechtigtes Interesse (Art. 5/2-f). Kreuzen Sie das freiwillige Newsletter-Kästchen an, senden wir Ihnen Neuigkeiten auf Grundlage Ihrer über den Bestätigungslink erteilten ausdrücklichen Einwilligung (Art. 5/1); Sie können sie jederzeit widerrufen. Aktionsdaten werden 2 Jahre nach Aktionsende und Übergabe der Gewinne aufbewahrt.'),
 'ru': ('Акция «Колесо подарков»', 'При участии в колесе подарков на notiyatro.com ваши имя и фамилия и адрес электронной почты обрабатываются для определения приза, уведомления по почте, создания кода скидки или вручения вещевого приза и предотвращения злоупотреблений. Если вы просите отправить вещевой приз, для доставки дополнительно собираются адрес и телефон. Запись об участии (дата, время, IP-адрес, версия принятых условий) хранится как доказательство. Правовые основания — исполнение отношений, возникших при принятии условий акции (KVKK ст. 5/2-c), и законный интерес (ст. 5/2-f). Если вы отметите необязательное поле рассылки, мы отправляем новости на основании явного согласия, подтверждённого по ссылке из письма (ст. 5/1); его можно отозвать в любой момент. Данные акции хранятся 2 года после её окончания и вручения призов.'),
 'fr': ('Roue cadeau', 'Lorsque vous participez à la roue cadeau de notiyatro.com, vos nom et prénom et votre adresse e-mail sont traités pour déterminer votre lot, vous en informer par e-mail, créer le code de remise ou remettre un lot matériel, et prévenir les abus. Si vous demandez l’envoi d’un lot matériel, votre adresse et votre téléphone sont également collectés pour la livraison. L’enregistrement de participation (date, heure, adresse IP, version des conditions acceptées) est conservé à titre de preuve. Les bases légales sont l’exécution de la relation née de l’acceptation des conditions (KVKK art. 5/2-c) et l’intérêt légitime (art. 5/2-f). Si vous cochez la case facultative de la newsletter, nous vous envoyons des actualités sur la base du consentement explicite donné via le lien de confirmation (art. 5/1) ; vous pouvez le retirer à tout moment. Les données sont conservées 2 ans après la fin de l’offre et la remise des lots.'),
 'es': ('Ruleta de regalos', 'Cuando participas en la ruleta de regalos de notiyatro.com, tu nombre completo y tu correo se tratan para determinar tu premio, avisarte por correo, crear el código de descuento o entregar un premio físico y evitar abusos. Si pides que te enviemos un premio físico, también recogemos tu dirección y teléfono para la entrega. El registro de participación (fecha, hora, dirección IP, versión de las condiciones aceptadas) se conserva como prueba. Las bases legales son la ejecución de la relación que nace al aceptar las condiciones (KVKK art. 5/2-c) y el interés legítimo (art. 5/2-f). Si marcas la casilla opcional del boletín, te enviamos novedades con base en el consentimiento explícito dado mediante el enlace de confirmación (art. 5/1); puedes retirarlo cuando quieras. Los datos se conservan 2 años tras el fin de la promoción y la entrega de los premios.'),
 'it': ('Ruota dei regali', 'Quando partecipi alla ruota dei regali di notiyatro.com, nome e cognome e indirizzo e-mail sono trattati per stabilire il premio, avvisarti via e-mail, creare il codice sconto o consegnare un premio materiale e prevenire abusi. Se chiedi la spedizione di un premio materiale, raccogliamo anche indirizzo e telefono per la consegna. La registrazione della partecipazione (data, ora, indirizzo IP, versione delle condizioni accettate) è conservata come prova. Le basi giuridiche sono l’esecuzione del rapporto nato con l’accettazione delle condizioni (KVKK art. 5/2-c) e il legittimo interesse (art. 5/2-f). Se spunti la casella facoltativa della newsletter, ti inviamo novità sulla base del consenso esplicito dato tramite il link di conferma (art. 5/1); puoi revocarlo in qualsiasi momento. I dati sono conservati 2 anni dopo la fine della promozione e la consegna dei premi.'),
 'el': ('Τροχός δώρων', 'Όταν συμμετέχετε στον τροχό δώρων του notiyatro.com, το ονοματεπώνυμο και το email σας επεξεργάζονται για τον καθορισμό του δώρου, την ενημέρωσή σας με email, τη δημιουργία του κωδικού έκπτωσης ή την παράδοση υλικού δώρου και την αποτροπή κατάχρησης. Αν ζητήσετε αποστολή υλικού δώρου, συλλέγονται επιπλέον διεύθυνση και τηλέφωνο για την παράδοση. Η καταγραφή συμμετοχής (ημερομηνία, ώρα, διεύθυνση IP, έκδοση των όρων που αποδεχτήκατε) φυλάσσεται ως αποδεικτικό. Νομική βάση είναι η εκτέλεση της σχέσης που δημιουργείται με την αποδοχή των όρων (KVKK άρθ. 5/2-c) και το έννομο συμφέρον (άρθ. 5/2-f). Αν τσεκάρετε το προαιρετικό πεδίο του newsletter, σας στέλνουμε νέα βάσει της ρητής συγκατάθεσης που δίνετε μέσω του συνδέσμου επιβεβαίωσης (άρθ. 5/1)· μπορείτε να την ανακαλέσετε οποτεδήποτε. Τα δεδομένα φυλάσσονται 2 χρόνια μετά τη λήξη της ενέργειας και την παράδοση των δώρων.'),
}

def page(l):
    return ROOT / ('yasal' if l == 'tr' else f'{l}/legal') / 'kvkk' / 'index.html'

def main():
    n = 0
    for l in LANGS:
        f = page(l); s = f.read_text(); o = s
        s = re.sub(r'<li data-k="carki">.*?</li>', '', s)
        s = re.sub(r'<h2 id="hediye-carki">.*?</h2>\s*<p data-k="carki">.*?</p>\s*', '', s, flags=re.S)
        a = s.index('<main'); hs = [m.start() for m in re.finditer(r'<h2', s[a:])]
        p3 = a + hs[2]; u = s.index('</ul>', p3)
        s = s[:u] + f'<li data-k="carki">{LI[l]}</li>' + s[u:]
        i = s.index('<h2 id="instagram">')
        h, t = SEC[l]
        s = s[:i] + f'<h2 id="hediye-carki">{h}</h2>\n<p data-k="carki">{t}</p>\n' + s[i:]
        if s != o: f.write_text(s); n += 1
    print('kvkk', n)

if __name__ == '__main__':
    main()
