# "Bizi destekleyin" sayfası: /destek/ (TR) ve /{lang}/support/ (7 dil).
# Şablon: ilgili dilin program sayfası. build.sh'ta make_membership.py'den sonra, make_legal.py'den önce çalışır.
import re, pathlib
ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
def pre(l): return '/' if l == 'tr' else f'/{l}/'
def url(l): return '/destek/' if l == 'tr' else f'/{l}/support/'
def gift(l): return '/hediye/' if l == 'tr' else '/en/gift/'
MAIL = 'mailto:hello@notiyatro.com?subject='
WA = 'https://wa.me/905304808292'

# Rakamlar ana sayfadaki "facts" ile aynı tutulur.
FACTS = {'tr': [('3B+', 'atölye katılımcısı'), ('32', 'uluslararası atölye'), ('4', 'uluslararası kamp'), ('177B+', 'Instagram takipçisi'), ('8M', 'aylık sosyal medya görüntülenmesi')]}

C = {
'tr': dict(title='Bizi destekleyin', back='← Ana sayfa', tag='Destek ve sponsorluk', h1='Bizi destekleyin',
  lead='NO Tiyatro, 2017’den bu yana dünyanın önde gelen tiyatro sanatçılarını ve eğitmenlerini Türkiye’deki oyuncularla buluşturuyor. Desteğinizle daha fazla atölye, daha fazla kamp ve daha fazla genç için kapı açabiliriz.',
  cta1='Sponsorluk dosyası iste', cta2='Bir atölye hediye et', subj='Sponsorluk',
  facts=['atölye katılımcısı', 'uluslararası atölye', 'uluslararası kamp', 'Instagram takipçisi', 'aylık sosyal medya görüntülenmesi'], fv=['3B+', '32', '4', '177B+', '8M'],
  ways_h='Nasıl destek olabilirsiniz?',
  ways=[('Sponsorluk', 'Markanızı International Stage Camp’ta, atölyelerimizde ve sosyal medya kanallarımızda tiyatroseverlerle buluşturun. Her program için ayrı paketler hazırlıyoruz.', 'Sponsorluk dosyası iste', 'mail'),
        ('Ayni destek', 'Mekân, konaklama, ulaşım, ekipman ya da ürün desteğiyle programlarımızın bir parçası olun. Katkınız destekçilerimiz arasında yer alır.', 'Bize yazın', 'mail2'),
        ('Burs desteği', 'Maddi imkânı olmayan yetenekli bir gencin atölye ya da kamp katılımını üstlenin. Burslu kontenjanları sizin adınızla duyuralım.', 'Burs için yazın', 'mail3'),
        ('Bir atölye hediye et', 'Sevdiğiniz birine bir atölye ya da kamp hediye edin. Hediye çeki e-postayla anında ulaşır, tüm programlarımızda kullanılabilir.', 'Hediye çeki al', 'gift')],
  subj2='Ayni destek', subj3='Burs desteği',
  sup_h='Destekçilerimiz', sup_p='Programlarımızı birlikte hayata geçirdiğimiz kurumlar. Destekçilerimiz bu sayfada, ilgili program sayfalarında ve duyurularımızda yer alır.',
  tiers=['Ana destekçi', 'Program destekçisi', 'Mekân ve ayni destek', 'Program ortağı'], yours='Logonuz burada olabilir',
  give_h='Destekçilerimize sunduklarımız',
  give=['Bu sayfada, program sayfalarında ve ilgili duyurularda logo ve bağlantı', '177 binden fazla takipçiye ve ayda yaklaşık 8 milyon görüntülenmeye ulaşan sosyal medya içerikleri', 'Kamp ve atölyelerde marka görünürlüğü, ürün deneyimi ve özel içerik çekimi', 'WhatsApp topluluğumuzda ve e-bültenimizde duyuru', 'Gösterim ve kapanış etkinliklerine davet'],
  contact_h='Birlikte neler yapabileceğimizi konuşalım', contact_p='Sponsorluk dosyamızı ve size özel bir teklifi paylaşmaktan memnuniyet duyarız.',
  desc='NO Tiyatro’yu destekleyin: sponsorluk, ayni destek, burs desteği ve atölye hediye çeki. Uluslararası tiyatro eğitimini daha çok kişiye ulaştırmamıza katkıda bulunun.'),
'en': dict(title='Support us', back='← Home', tag='Support & sponsorship', h1='Support us',
  lead='Since 2017, NO Tiyatro has brought leading international theatre artists and tutors together with performers in Türkiye. With your support we can open the door to more workshops, more camps and more young people.',
  cta1='Request our sponsorship pack', cta2='Gift a workshop', subj='Sponsorship',
  facts=['workshop participants', 'international workshops', 'international camps', 'Instagram followers', 'monthly social media views'], fv=['3K+', '32', '4', '177K+', '8M'],
  ways_h='Ways to support',
  ways=[('Sponsorship', 'Bring your brand to theatre lovers at International Stage Camp, our workshops and our social media channels. We prepare a tailored package for each programme.', 'Request our sponsorship pack', 'mail'),
        ('In-kind support', 'Become part of our programmes by providing venues, accommodation, travel, equipment or products. Your contribution is credited among our supporters.', 'Write to us', 'mail2'),
        ('Scholarships', 'Fund a talented young person who could not otherwise afford a workshop or camp. We announce scholarship places in your name.', 'Ask about scholarships', 'mail3'),
        ('Gift a workshop', 'Give someone a workshop or camp. The gift voucher arrives instantly by email and can be used for any of our programmes.', 'Buy a gift voucher', 'gift')],
  subj2='In-kind support', subj3='Scholarships',
  sup_h='Our supporters', sup_p='The organisations we bring our programmes to life with. Supporters appear on this page, on the relevant programme pages and in our announcements.',
  tiers=['Main supporter', 'Programme supporter', 'Venue & in-kind support', 'Programme partner'], yours='Your logo could be here',
  give_h='What our supporters receive',
  give=['Logo and link on this page, on programme pages and in related announcements', 'Social media content reaching 177,000+ followers and around 8 million views a month', 'Brand visibility, product experience and dedicated content at camps and workshops', 'Announcements in our WhatsApp community and newsletter', 'Invitations to showings and closing events'],
  contact_h='Let’s talk about what we can do together', contact_p='We would be happy to share our sponsorship pack and a proposal tailored to you.',
  desc='Support NO Tiyatro: sponsorship, in-kind support, scholarships and workshop gift vouchers. Help us bring international theatre training to more people.'),
'de': dict(title='Unterstützen Sie uns', back='← Startseite', tag='Förderung & Sponsoring', h1='Unterstützen Sie uns',
  lead='Seit 2017 bringt NO Tiyatro führende internationale Theaterkünstler und Dozierende mit Darstellenden in der Türkei zusammen. Mit Ihrer Unterstützung öffnen wir die Tür für mehr Workshops, mehr Camps und mehr junge Menschen.',
  cta1='Sponsoring-Mappe anfordern', cta2='Einen Workshop verschenken', subj='Sponsoring',
  facts=['Workshop-Teilnehmende', 'internationale Workshops', 'internationale Camps', 'Instagram-Follower', 'monatliche Social-Media-Aufrufe'], fv=['3 Tsd.+', '32', '4', '177 Tsd.+', '8 Mio.'],
  ways_h='So können Sie helfen',
  ways=[('Sponsoring', 'Bringen Sie Ihre Marke beim International Stage Camp, in unseren Workshops und auf unseren Social-Media-Kanälen zu Theaterbegeisterten. Für jedes Programm schnüren wir ein eigenes Paket.', 'Sponsoring-Mappe anfordern', 'mail'),
        ('Sachleistungen', 'Werden Sie Teil unserer Programme mit Räumen, Unterkunft, Transport, Technik oder Produkten. Ihr Beitrag wird bei unseren Unterstützern genannt.', 'Schreiben Sie uns', 'mail2'),
        ('Stipendien', 'Ermöglichen Sie einem talentierten jungen Menschen die Teilnahme an einem Workshop oder Camp. Wir vergeben die Stipendienplätze in Ihrem Namen.', 'Zu Stipendien anfragen', 'mail3'),
        ('Einen Workshop verschenken', 'Verschenken Sie einen Workshop oder ein Camp. Der Gutschein kommt sofort per E-Mail und gilt für alle unsere Programme.', 'Gutschein kaufen', 'gift')],
  subj2='Sachleistungen', subj3='Stipendien',
  sup_h='Unsere Unterstützer', sup_p='Die Organisationen, mit denen wir unsere Programme verwirklichen. Unterstützer erscheinen auf dieser Seite, auf den Programmseiten und in unseren Ankündigungen.',
  tiers=['Hauptförderer', 'Programmförderer', 'Räume & Sachleistungen', 'Programmpartner'], yours='Hier könnte Ihr Logo stehen',
  give_h='Was unsere Unterstützer erhalten',
  give=['Logo und Link auf dieser Seite, auf Programmseiten und in Ankündigungen', 'Social-Media-Inhalte mit über 177.000 Followern und rund 8 Millionen Aufrufen im Monat', 'Markenpräsenz, Produkterlebnis und eigene Inhalte bei Camps und Workshops', 'Ankündigungen in unserer WhatsApp-Community und im Newsletter', 'Einladungen zu Präsentationen und Abschlussveranstaltungen'],
  contact_h='Lassen Sie uns über eine Zusammenarbeit sprechen', contact_p='Gern senden wir Ihnen unsere Sponsoring-Mappe und ein individuelles Angebot.',
  desc='Unterstützen Sie NO Tiyatro: Sponsoring, Sachleistungen, Stipendien und Workshop-Gutscheine.'),
'ru': dict(title='Поддержите нас', back='← Главная', tag='Поддержка и спонсорство', h1='Поддержите нас',
  lead='С 2017 года NO Tiyatro объединяет ведущих международных театральных художников и педагогов с актёрами в Турции. С вашей поддержкой мы откроем двери для новых мастер-классов, лагерей и молодых людей.',
  cta1='Запросить спонсорский пакет', cta2='Подарить мастер-класс', subj='Спонсорство',
  facts=['участников мастер-классов', 'международных мастер-классов', 'международных лагеря', 'подписчиков в Instagram', 'просмотров в соцсетях в месяц'], fv=['3 тыс.+', '32', '4', '177 тыс.+', '8 млн'],
  ways_h='Как можно помочь',
  ways=[('Спонсорство', 'Представьте свой бренд любителям театра на International Stage Camp, наших мастер-классах и в соцсетях. Для каждой программы мы готовим отдельный пакет.', 'Запросить спонсорский пакет', 'mail'),
        ('Поддержка ресурсами', 'Станьте частью наших программ, предоставив площадку, проживание, транспорт, оборудование или продукцию. Ваш вклад будет отмечен среди наших партнёров.', 'Написать нам', 'mail2'),
        ('Стипендии', 'Оплатите участие в мастер-классе или лагере талантливому молодому человеку без финансовой возможности. Мы объявим стипендии от вашего имени.', 'Узнать о стипендиях', 'mail3'),
        ('Подарить мастер-класс', 'Подарите мастер-класс или лагерь. Подарочный сертификат сразу приходит по эл. почте и действует для всех наших программ.', 'Купить сертификат', 'gift')],
  subj2='Поддержка ресурсами', subj3='Стипендии',
  sup_h='Наши партнёры', sup_p='Организации, с которыми мы воплощаем наши программы. Партнёры представлены на этой странице, на страницах программ и в наших анонсах.',
  tiers=['Главный партнёр', 'Партнёр программы', 'Площадка и ресурсы', 'Партнёр по программе'], yours='Здесь может быть ваш логотип',
  give_h='Что получают наши партнёры',
  give=['Логотип и ссылка на этой странице, на страницах программ и в анонсах', 'Контент в соцсетях: более 177 000 подписчиков и около 8 млн просмотров в месяц', 'Присутствие бренда, знакомство с продуктом и отдельный контент в лагерях и на мастер-классах', 'Анонсы в нашем сообществе WhatsApp и рассылке', 'Приглашения на показы и закрытия программ'],
  contact_h='Давайте обсудим сотрудничество', contact_p='Мы с радостью пришлём спонсорский пакет и индивидуальное предложение.',
  desc='Поддержите NO Tiyatro: спонсорство, поддержка ресурсами, стипендии и подарочные сертификаты на мастер-классы.'),
'fr': dict(title='Nous soutenir', back='← Accueil', tag='Soutien et mécénat', h1='Nous soutenir',
  lead='Depuis 2017, NO Tiyatro réunit de grands artistes et intervenants internationaux du théâtre avec des comédiens en Turquie. Votre soutien nous permet d’ouvrir la porte à plus d’ateliers, plus de stages et plus de jeunes.',
  cta1='Demander notre dossier de sponsoring', cta2='Offrir un atelier', subj='Sponsoring',
  facts=['participants aux ateliers', 'ateliers internationaux', 'stages internationaux', 'abonnés Instagram', 'vues mensuelles sur les réseaux'], fv=['3 k+', '32', '4', '177 k+', '8 M'],
  ways_h='Comment nous soutenir',
  ways=[('Sponsoring', 'Faites rencontrer votre marque aux amoureux du théâtre à l’International Stage Camp, dans nos ateliers et sur nos réseaux sociaux. Nous préparons une offre sur mesure pour chaque programme.', 'Demander notre dossier', 'mail'),
        ('Soutien en nature', 'Participez à nos programmes en fournissant un lieu, un hébergement, du transport, du matériel ou des produits. Votre contribution figure parmi nos soutiens.', 'Nous écrire', 'mail2'),
        ('Bourses', 'Financez la participation d’un jeune talent qui n’en aurait pas les moyens à un atelier ou un stage. Nous annonçons les places boursières à votre nom.', 'Se renseigner sur les bourses', 'mail3'),
        ('Offrir un atelier', 'Offrez un atelier ou un stage. Le bon cadeau arrive aussitôt par e-mail et vaut pour tous nos programmes.', 'Acheter un bon cadeau', 'gift')],
  subj2='Soutien en nature', subj3='Bourses',
  sup_h='Nos soutiens', sup_p='Les organisations avec lesquelles nous réalisons nos programmes. Elles figurent sur cette page, sur les pages des programmes et dans nos annonces.',
  tiers=['Partenaire principal', 'Partenaire de programme', 'Lieu et soutien en nature', 'Partenaire de programmation'], yours='Votre logo pourrait être ici',
  give_h='Ce que reçoivent nos soutiens',
  give=['Logo et lien sur cette page, sur les pages des programmes et dans les annonces', 'Contenus sur les réseaux sociaux : plus de 177 000 abonnés et environ 8 millions de vues par mois', 'Visibilité de marque, expérience produit et contenus dédiés lors des stages et ateliers', 'Annonces dans notre communauté WhatsApp et notre newsletter', 'Invitations aux présentations et événements de clôture'],
  contact_h='Parlons de ce que nous pouvons faire ensemble', contact_p='Nous serons ravis de vous envoyer notre dossier de sponsoring et une proposition sur mesure.',
  desc='Soutenez NO Tiyatro : sponsoring, soutien en nature, bourses et bons cadeaux pour nos ateliers.'),
'es': dict(title='Apóyanos', back='← Inicio', tag='Apoyo y patrocinio', h1='Apóyanos',
  lead='Desde 2017, NO Tiyatro reúne a destacados artistas y profesores internacionales de teatro con intérpretes en Turquía. Con tu apoyo podemos abrir la puerta a más talleres, más campamentos y más jóvenes.',
  cta1='Solicitar dossier de patrocinio', cta2='Regalar un taller', subj='Patrocinio',
  facts=['participantes en talleres', 'talleres internacionales', 'campamentos internacionales', 'seguidores en Instagram', 'visualizaciones mensuales en redes'], fv=['3 mil+', '32', '4', '177 mil+', '8 M'],
  ways_h='Cómo apoyarnos',
  ways=[('Patrocinio', 'Acerca tu marca a los amantes del teatro en International Stage Camp, en nuestros talleres y en nuestras redes sociales. Preparamos un paquete a medida para cada programa.', 'Solicitar dossier', 'mail'),
        ('Apoyo en especie', 'Forma parte de nuestros programas aportando espacio, alojamiento, transporte, equipo o productos. Tu contribución figura entre nuestros colaboradores.', 'Escríbenos', 'mail2'),
        ('Becas', 'Financia la participación en un taller o campamento de un joven con talento que no podría permitírselo. Anunciamos las plazas becadas en tu nombre.', 'Preguntar por becas', 'mail3'),
        ('Regalar un taller', 'Regala un taller o un campamento. El vale regalo llega al instante por correo y sirve para todos nuestros programas.', 'Comprar un vale regalo', 'gift')],
  subj2='Apoyo en especie', subj3='Becas',
  sup_h='Nuestros colaboradores', sup_p='Las organizaciones con las que hacemos realidad nuestros programas. Aparecen en esta página, en las páginas de los programas y en nuestros anuncios.',
  tiers=['Patrocinador principal', 'Patrocinador de programa', 'Espacio y apoyo en especie', 'Socio de programa'], yours='Tu logo podría estar aquí',
  give_h='Qué reciben nuestros colaboradores',
  give=['Logo y enlace en esta página, en las páginas de programas y en los anuncios', 'Contenido en redes con más de 177.000 seguidores y unos 8 millones de visualizaciones al mes', 'Visibilidad de marca, experiencia de producto y contenido propio en campamentos y talleres', 'Anuncios en nuestra comunidad de WhatsApp y en el boletín', 'Invitaciones a muestras y eventos de cierre'],
  contact_h='Hablemos de lo que podemos hacer juntos', contact_p='Estaremos encantados de enviarte nuestro dossier de patrocinio y una propuesta a medida.',
  desc='Apoya a NO Tiyatro: patrocinio, apoyo en especie, becas y vales regalo para talleres.'),
'it': dict(title='Sostienici', back='← Home', tag='Sostegno e sponsorizzazione', h1='Sostienici',
  lead='Dal 2017 NO Tiyatro fa incontrare grandi artisti e docenti internazionali di teatro con gli interpreti in Turchia. Con il tuo sostegno possiamo aprire la porta a più workshop, più campi e più giovani.',
  cta1='Richiedi il dossier sponsor', cta2='Regala un workshop', subj='Sponsorizzazione',
  facts=['partecipanti ai workshop', 'workshop internazionali', 'campi internazionali', 'follower su Instagram', 'visualizzazioni mensili sui social'], fv=['3 mila+', '32', '4', '177 mila+', '8 mln'],
  ways_h='Come sostenerci',
  ways=[('Sponsorizzazione', 'Porta il tuo marchio agli amanti del teatro all’International Stage Camp, nei nostri workshop e sui nostri social. Prepariamo un pacchetto su misura per ogni programma.', 'Richiedi il dossier', 'mail'),
        ('Sostegno in natura', 'Partecipa ai nostri programmi offrendo spazi, alloggio, trasporti, attrezzature o prodotti. Il tuo contributo compare tra i nostri sostenitori.', 'Scrivici', 'mail2'),
        ('Borse di studio', 'Sostieni la partecipazione a un workshop o a un campo di un giovane di talento che non potrebbe permetterselo. Annunciamo i posti a tuo nome.', 'Chiedi delle borse', 'mail3'),
        ('Regala un workshop', 'Regala un workshop o un campo. Il buono regalo arriva subito via e-mail e vale per tutti i nostri programmi.', 'Acquista un buono regalo', 'gift')],
  subj2='Sostegno in natura', subj3='Borse di studio',
  sup_h='I nostri sostenitori', sup_p='Le organizzazioni con cui realizziamo i nostri programmi. Compaiono in questa pagina, nelle pagine dei programmi e nei nostri annunci.',
  tiers=['Sostenitore principale', 'Sostenitore di programma', 'Spazi e sostegno in natura', 'Partner di programma'], yours='Qui potrebbe esserci il tuo logo',
  give_h='Cosa ricevono i nostri sostenitori',
  give=['Logo e link in questa pagina, nelle pagine dei programmi e negli annunci', 'Contenuti social con oltre 177.000 follower e circa 8 milioni di visualizzazioni al mese', 'Visibilità del marchio, esperienza di prodotto e contenuti dedicati nei campi e nei workshop', 'Annunci nella nostra community WhatsApp e nella newsletter', 'Inviti a presentazioni ed eventi di chiusura'],
  contact_h='Parliamo di cosa possiamo fare insieme', contact_p='Saremo felici di inviarti il nostro dossier sponsor e una proposta su misura.',
  desc='Sostieni NO Tiyatro: sponsorizzazione, sostegno in natura, borse di studio e buoni regalo per i workshop.'),
'el': dict(title='Στηρίξτε μας', back='← Αρχική', tag='Στήριξη και χορηγία', h1='Στηρίξτε μας',
  lead='Από το 2017 το NO Tiyatro φέρνει κορυφαίους διεθνείς καλλιτέχνες και διδάσκοντες του θεάτρου κοντά σε ηθοποιούς στην Τουρκία. Με τη στήριξή σας ανοίγουμε την πόρτα σε περισσότερα εργαστήρια, κατασκηνώσεις και νέους.',
  cta1='Ζητήστε τον φάκελο χορηγίας', cta2='Χάρισε ένα εργαστήριο', subj='Χορηγία',
  facts=['συμμετέχοντες σε εργαστήρια', 'διεθνή εργαστήρια', 'διεθνείς κατασκηνώσεις', 'ακόλουθοι στο Instagram', 'μηνιαίες προβολές στα social'], fv=['3 χιλ.+', '32', '4', '177 χιλ.+', '8 εκ.'],
  ways_h='Πώς μπορείτε να βοηθήσετε',
  ways=[('Χορηγία', 'Φέρτε τη μάρκα σας κοντά στους λάτρεις του θεάτρου στο International Stage Camp, στα εργαστήριά μας και στα social μας. Ετοιμάζουμε ξεχωριστό πακέτο για κάθε πρόγραμμα.', 'Ζητήστε τον φάκελο', 'mail'),
        ('Χορηγία σε είδος', 'Γίνετε μέρος των προγραμμάτων μας με χώρο, διαμονή, μετακίνηση, εξοπλισμό ή προϊόντα. Η συμβολή σας αναφέρεται στους υποστηρικτές μας.', 'Γράψτε μας', 'mail2'),
        ('Υποτροφίες', 'Καλύψτε τη συμμετοχή ενός ταλαντούχου νέου που δεν θα είχε την οικονομική δυνατότητα σε εργαστήριο ή κατασκήνωση. Ανακοινώνουμε τις θέσεις με το όνομά σας.', 'Ρωτήστε για υποτροφίες', 'mail3'),
        ('Χάρισε ένα εργαστήριο', 'Χαρίστε ένα εργαστήριο ή μια κατασκήνωση. Η δωροκάρτα φτάνει αμέσως με e-mail και ισχύει για όλα τα προγράμματά μας.', 'Αγορά δωροκάρτας', 'gift')],
  subj2='Χορηγία σε είδος', subj3='Υποτροφίες',
  sup_h='Οι υποστηρικτές μας', sup_p='Οι οργανισμοί με τους οποίους υλοποιούμε τα προγράμματά μας. Εμφανίζονται σε αυτή τη σελίδα, στις σελίδες των προγραμμάτων και στις ανακοινώσεις μας.',
  tiers=['Μέγας χορηγός', 'Χορηγός προγράμματος', 'Χώρος και χορηγία σε είδος', 'Συνεργάτης προγράμματος'], yours='Εδώ θα μπορούσε να είναι το λογότυπό σας',
  give_h='Τι προσφέρουμε στους υποστηρικτές μας',
  give=['Λογότυπο και σύνδεσμος σε αυτή τη σελίδα, στις σελίδες προγραμμάτων και στις ανακοινώσεις', 'Περιεχόμενο στα social με πάνω από 177.000 ακόλουθους και περίπου 8 εκατ. προβολές τον μήνα', 'Προβολή της μάρκας, εμπειρία προϊόντος και αποκλειστικό περιεχόμενο σε κατασκηνώσεις και εργαστήρια', 'Ανακοινώσεις στην κοινότητά μας στο WhatsApp και στο newsletter', 'Προσκλήσεις σε παρουσιάσεις και εκδηλώσεις λήξης'],
  contact_h='Ας μιλήσουμε για το τι μπορούμε να κάνουμε μαζί', contact_p='Θα χαρούμε να σας στείλουμε τον φάκελο χορηγίας και μια πρόταση στα μέτρα σας.',
  desc='Στηρίξτε το NO Tiyatro: χορηγία, χορηγία σε είδος, υποτροφίες και δωροκάρτες εργαστηρίων.'),
}

# Mevcut destekçiler (yalnızca gerçekten birlikte çalışılan kurumlar). Yeni sponsor geldikçe buraya eklenir:
# (seviye indeksi, ad, logo yolu ya da None, web adresi ya da None)
SUPPORTERS = [(3, 'Vajra Theatre', '/img/vajra-logo.png', 'https://www.instagram.com/vajra.theatre/')]

CSS = ('<style id="sp-css">.sphero .pgimg{background:#000;border-radius:24px;display:flex;align-items:center;justify-content:center;aspect-ratio:4/3}.sphero .pgimg svg{width:58%;color:#E0DBBA}'
  '.spfacts{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin:0}.spfacts div{border-top:2px solid #000;padding-top:12px}.spfacts b{display:block;font:800 40px Urbanist,system-ui,sans-serif}.spfacts span{font-size:14px;color:#444}'
  '.spways{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.spway{border:1.5px solid #000;border-radius:20px;padding:22px;display:flex;flex-direction:column;gap:10px;background:#fff}.spway h3{margin:0;font-size:22px}.spway p{margin:0;line-height:1.55;flex:1}.spway.g{background:#FFE42B}'
  '.sptier{margin:26px 0 8px;font:800 13px Urbanist,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#666}.splogos{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}'
  '.splogo{aspect-ratio:3/2;border:1.5px solid #ddd;border-radius:16px;display:flex;align-items:center;justify-content:center;padding:18px;background:#fff;text-decoration:none;color:#000;font-weight:800;text-align:center}.splogo img{max-width:80%;max-height:70%;object-fit:contain}'
  '.splogo.empty{border-style:dashed;border-color:#bbb;color:#999;font-weight:700;font-size:14px}.spgive{columns:2;gap:40px;padding-left:20px;line-height:1.65}.spgive li{margin:6px 0;break-inside:avoid}'
  '.spcta{background:#000;color:#E0DBBA;border-radius:24px;padding:40px}.spcta h2{color:#E0DBBA;margin:0 0 10px}.spcta p{color:#fff;margin:0 0 22px}.spcta .btn.solid{background:#E0DBBA;color:#000;border-color:#E0DBBA}.spcta .btn.ghost{color:#E0DBBA;border-color:#E0DBBA}'
  '@media(max-width:900px){.spfacts{grid-template-columns:repeat(2,1fr)}.spways{grid-template-columns:1fr 1fr}.splogos{grid-template-columns:repeat(2,1fr)}.spgive{columns:1}}@media(max-width:560px){.spways{grid-template-columns:1fr}}</style>')

def nstar():
    s = (ROOT / 'index.html').read_text()
    m = re.search(r'<symbol id="nstar" viewBox="([^"]+)"[^>]*>(.*?)</symbol>', s, re.S)
    return f'<svg viewBox="{m.group(1)}" aria-hidden="true">{m.group(2)}</svg>'

def build():
    star = nstar(); n = 0
    for lg in LANGS:
        c = C[lg]
        T = ROOT / ('program/isc-winter-2027/index.html' if lg == 'tr' else f'{lg}/program/isc-winter-2027/index.html')
        s = T.read_text(); a = s.index('<main'); b = s.index('</main>') + 7
        href = {'mail': MAIL + c['subj'], 'mail2': MAIL + c['subj2'], 'mail3': MAIL + c['subj3'], 'gift': gift(lg)}
        ways = ''.join(f'<div class="spway{" g" if k == "gift" else ""}"><h3>{t}</h3><p>{p}</p><a class="btn {"solid" if k == "gift" else "ghost"}" href="{href[k]}">{l}</a></div>' for t, p, l, k in c['ways'])
        facts = ''.join(f'<div><b>{v}</b><span>{f}</span></div>' for v, f in zip(c['fv'], c['facts']))
        tiers = ''
        for i, tn in enumerate(c['tiers']):
            items = [x for x in SUPPORTERS if x[0] == i]
            tiles = ''.join((f'<a class="splogo" href="{w}" target="_blank" rel="noopener">' if w else '<div class="splogo">') + (f'<img src="{img}" alt="{nm}" loading="lazy">' if img else nm) + ('</a>' if w else '</div>') for _, nm, img, w in items)
            if i < 3: tiles += ''.join(f'<div class="splogo empty">{c["yours"]}</div>' for _ in range(max(1, 2 - len(items))))
            tiers += f'<p class="sptier">{tn}</p><div class="splogos">{tiles}</div>'
        main = f'''<main id="support">
<section class="band pg"><div class="wrap">
  <a class="pgback" href="{pre(lg)}">{c["back"]}</a>
  <div class="pghead sphero">
    <div class="pgimg">{star}</div>
    <div class="pgtxt">
      <div class="pgtags"><span class="tag">{c["tag"]}</span></div>
      <h1>{c["h1"]}</h1>
      <p class="pglead">{c["lead"]}</p>
      <div class="pgacts"><a class="btn solid" href="{MAIL + c["subj"]}">{c["cta1"]}</a><a class="btn ghost" href="{gift(lg)}">{c["cta2"]}</a></div>
    </div>
  </div>
  <div class="spfacts" style="margin-top:40px">{facts}</div>
</div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 22px">{c["ways_h"]}</h2><div class="spways">{ways}</div></div></section>
<section class="band" id="destekciler"><div class="wrap"><h2 style="margin:0 0 10px">{c["sup_h"]}</h2><p style="max-width:760px;margin:0">{c["sup_p"]}</p>{tiers}</div></section>
<section class="band"><div class="wrap"><h2 style="margin:0 0 16px">{c["give_h"]}</h2><ul class="spgive">{"".join(f"<li>{x}</li>" for x in c["give"])}</ul></div></section>
<section class="band"><div class="wrap"><div class="spcta"><h2>{c["contact_h"]}</h2><p>{c["contact_p"]}</p><div class="pgacts"><a class="btn solid" href="{MAIL + c["subj"]}">hello@notiyatro.com</a><a class="btn ghost" href="{WA}" target="_blank" rel="noopener">WhatsApp +90 530 480 82 92</a></div></div></div></section>
</main>'''
        s = s[:a] + main + s[b:]
        s = re.sub(r'<title>.*?</title>', f'<title>{c["title"]} — NO Tiyatro</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{c["desc"]}">', s, count=1)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(lg)}">', s)
        s = re.sub(r'<link rel="alternate" hreflang="([a-z-]+)" href="[^"]*">', lambda m: f'<link rel="alternate" hreflang="{m.group(1)}" href="{B}{url("en" if m.group(1) == "x-default" else m.group(1))}">', s)
        s = re.sub(r'(<meta property="og:(?:title|url|description)" content=")[^"]*(">)', lambda m: m.group(1) + {'title': c['title'], 'url': B + url(lg), 'description': c['desc']}[re.search(r'og:(\w+)', m.group(0)).group(1)] + m.group(2), s)
        s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
        s = s.replace('</style>', '</style>' + CSS, 1)
        out = ROOT / url(lg).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
    return n

# Altbilgi: "Sertifika doğrulama" bağlantısının arkasına destek sayfası bağlantısı (tüm sayfalar, tekrar çalıştırılabilir).
CERT = {'Sertifika doğrulama': 'tr', 'Certificate check': 'en', 'Zertifikatsprüfung': 'de', 'Проверка сертификата': 'ru', 'Vérifier un certificat': 'fr', 'Verificar certificado': 'es', 'Verifica certificato': 'it', 'Έλεγχος πιστοποιητικού': 'el'}
def footer():
    n = 0
    rx = re.compile(r'(<a href="[^"]*#sertifika">(' + '|'.join(map(re.escape, CERT)) + r')</a>)(?:<a class="ftsup"[^>]*>[^<]*</a>)?(?:<a class="ftgift"[^>]*>[^<]*</a>)?')
    for f in ROOT.rglob('*.html'):
        if 'node_modules' in f.parts or 'yonetim' in f.parts: continue
        s = f.read_text(); t = rx.sub(lambda m: m.group(1) + f'<a class="ftsup" href="{url(CERT[m.group(2)])}">{C[CERT[m.group(2)]]["title"]}</a><a class="ftgift" href="{gift(CERT[m.group(2)])}">{C[CERT[m.group(2)]]["cta2"]}</a>', s)
        # Üst menüde yalnızca "Bizi destekleyin" kalır; hediye çeki "Hediyeler" açılır menüsünde.
        t = re.sub(r'<nav class="main".*?</nav>', lambda m: re.sub(r'<a class="ftgift"[^>]*>[^<]*</a>', '', m.group(0)), t, flags=re.S)
        if t != s: f.write_text(t); n += 1
    return n

def sitemap():
    sm = ROOT / 'sitemap.xml'; s = sm.read_text()
    if '/destek/' in s: return 0
    import datetime; d = datetime.date.today().isoformat()
    alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{B}{url(l)}"/>' for l in LANGS)
    add = ''.join(f'<url><loc>{B}{url(l)}</loc><lastmod>{d}</lastmod>{alt}<priority>0.6</priority></url>\n' for l in LANGS)
    sm.write_text(s.replace('</urlset>', add + '</urlset>')); return 8

if __name__ == '__main__':
    print('support pages:', build(), 'footer:', footer(), 'sitemap:', sitemap())
