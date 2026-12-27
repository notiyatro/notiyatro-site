# BOLERO X — Joseph Kudra, İstanbul 27–28 Şubat 2027 (Serkan, 27.12.2026).
# Kayıtlar 28 Aralık 2026 12:00 TSİ'de açılır; o zamana kadar sayfada geri sayım + "açılınca haber ver" listesi (GITIS'teki gibi).
# Ücret 8.000 TL + KDV, Birlikte Gel 15.000 TL + KDV. İade son günü 13 Ocak 2027 (45 gün). 8 dil. İdempotent değil: bir kez çalıştırılır.
import json, pathlib, re
R = pathlib.Path('/home/claude/notiyatro-site')
PID, SRC = 'bolero-2027-02', 'gitis-2027-02'
OPEN = '2026-12-28T09:00:00Z'
TITLE = 'BOLERO X — Joseph Kudra'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
pre = lambda l: '' if l == 'tr' else l + '/'

T = {
'tr': dict(
 tags=['Çağdaş dans', 'Repertuvar', 'İlk kez Türkiye’de'],
 lead='Ravel’in <b>Bolero</b>’su üzerine kurulan ve dünyanın önde gelen sahnelerinde dans edilen <b>Shahar Binyamini</b> eseri <b>BOLERO X</b>’in hareket dünyası İstanbul’da. Eserin asistan koreografı <b>Joseph Kudra</b> ile iki gün boyunca tekrarın, birikimin ve yükselen gerilimin bedende nasıl bir ritüele dönüştüğünü keşfediyoruz.',
 card='Ravel’in Bolero’su üzerine kurulan, dünyanın önde gelen sahnelerinde dans edilen Shahar Binyamini eseri BOLERO X’in hareket dünyası, eserin asistan koreografı Joseph Kudra ile İstanbul’da.',
 about=['<b>BOLERO X</b>, İsrailli koreograf <b>Shahar Binyamini</b>’nin Maurice Ravel’in <i>Bolero</i>’su üzerine yarattığı büyük ölçekli çağdaş dans eseri. Ballet BC, Opera Ballet Vlaanderen ve Astana Ballet gibi topluluklar tarafından sahnelenen eser, Ravel’in hipnotik ritmini ve giderek yükselen crescendo’sunu güçlü bir bedensel ritüele dönüştürüyor.',
        'Bu atölyede eserin asistan koreografı <b>Joseph Kudra</b>, BOLERO X’in hareket dilini ve repertuvarından bölümleri katılımcılarla paylaşıyor. Tekrar, birikim ve kademeli yoğunlaşma ilkesi üzerine kurulu koreografi; bireyle topluluk arasındaki gerilimi ve ritmin bedende yarattığı dinamizmi çalışmanın merkezine koyuyor.'],
 h5a='ATÖLYEDE NELER VAR:',
 li=['BOLERO X’in hareket dili ve repertuvarından bölümler', 'Müzikalite: tekrar, birikim ve kademeli yoğunlaşma', 'Bireyden topluluğa: grup içinde dinleme, eşzamanlılık ve ortak ritim', 'Bedensel farkındalık, enerji ve dayanıklılık'],
 h5b='KİMLER KATILABİLİR?',
 who='Dansçılar, dans öğrencileri, hareketle çalışan oyuncular ve fiziksel tiyatro yapanlar. Düzenli bir hareket pratiği olan herkese açık; atölye fiziksel olarak yoğundur.',
 dt='Eğitmen', role='BOLERO X asistan koreografı', hours='Cumartesi, Pazar · 10:30–17:30',
 bio='Chicago doğumlu dansçı, asistan koreograf ve eğitmen. Dokuz yaşında Chicago’daki American Dance Center’da eğitime başladı. Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián ve Crystal Pite gibi koreografların eserlerinde dans etti; 2017’de Eastman’a, 2018’de Ballet Vlaanderen’e katıldı. Bugün Natalia Osipova ile <i>Force of Nature</i> programında dünya sahnelerinde dans ediyor. Shahar Binyamini’nin BOLERO X’inde asistan koreograf olarak çalıştı; Kuzey Amerika, Karayipler, Avrupa, Orta Doğu ve Asya’da atölyeler veriyor.',
 gx=('Kayıtlar 28 Aralık’ta açılıyor!', '28 Aralık, 12:00 (TSİ)'), hx=('Kayıtlar 28 Aralık 12:00’de açılıyor!', 'Kayıtlar bugün 12:00’de açılıyor!', 'Haber ver'),
 ref=('17 Şubat', '13 Ocak')),
'en': dict(
 tags=['Contemporary dance', 'Repertoire', 'First time in Türkiye'],
 lead='The movement world of <b>BOLERO X</b>, <b>Shahar Binyamini</b>’s piece set to Ravel’s <b>Bolero</b> and danced on leading stages around the world, comes to Istanbul. Over two days with the work’s assistant choreographer <b>Joseph Kudra</b>, we explore how repetition, accumulation and rising tension become a ritual in the body.',
 card='The movement world of BOLERO X, Shahar Binyamini’s piece set to Ravel’s Bolero and danced on leading stages worldwide, comes to Istanbul with the work’s assistant choreographer Joseph Kudra.',
 about=['<b>BOLERO X</b> is a large-scale contemporary dance work created by Israeli choreographer <b>Shahar Binyamini</b> to Maurice Ravel’s <i>Bolero</i>. Staged by companies such as Ballet BC, Opera Ballet Vlaanderen and Astana Ballet, it turns Ravel’s hypnotic rhythm and gradual crescendo into a powerful bodily ritual.',
        'In this workshop the piece’s assistant choreographer <b>Joseph Kudra</b> shares the movement language of BOLERO X and sections of its repertoire. Built on repetition, accumulation and gradual intensification, the choreography puts the tension between the individual and the group, and the dynamism rhythm creates in the body, at the centre of the work.'],
 h5a='WHAT THE WORKSHOP COVERS:',
 li=['The movement language of BOLERO X and sections of its repertoire', 'Musicality: repetition, accumulation and gradual intensification', 'From individual to group: listening, unison and shared rhythm', 'Physical awareness, energy and stamina'],
 h5b='WHO IS IT FOR?',
 who='Dancers, dance students, actors who work with movement and physical theatre makers. Open to anyone with a regular movement practice; the workshop is physically demanding.',
 dt='Tutor', role='BOLERO X assistant choreographer', hours='Saturday, Sunday · 10:30–17:30',
 bio='Chicago-born dancer, assistant choreographer and teacher. He began training at nine at the American Dance Center in Chicago. He has danced works by choreographers such as Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián and Crystal Pite, joining Eastman in 2017 and Ballet Vlaanderen in 2018. He currently performs worldwide with Natalia Osipova in <i>Force of Nature</i>. He worked as assistant choreographer on Shahar Binyamini’s BOLERO X and teaches workshops across North America, the Caribbean, Europe, the Middle East and Asia.',
 gx=('Registration opens on 28 December!', '28 December, 12:00 (Istanbul time)'), hx=('Registration opens on 28 December at 12:00!', 'Registration opens today at 12:00!', 'Notify me'),
 ref=('17 February', '13 January')),
'de': dict(
 tags=['Zeitgenössischer Tanz', 'Repertoire', 'Erstmals in der Türkei'],
 lead='Die Bewegungswelt von <b>BOLERO X</b>, dem Stück von <b>Shahar Binyamini</b> zu Ravels <b>Boléro</b>, das auf großen Bühnen weltweit getanzt wird, kommt nach Istanbul. Zwei Tage lang erkunden wir mit dem Assistenzchoreografen des Werks, <b>Joseph Kudra</b>, wie Wiederholung, Verdichtung und steigende Spannung im Körper zum Ritual werden.',
 card='Die Bewegungswelt von BOLERO X, Shahar Binyaminis weltweit getanztem Stück zu Ravels Boléro, kommt mit Assistenzchoreograf Joseph Kudra nach Istanbul.',
 about=['<b>BOLERO X</b> ist ein großes zeitgenössisches Tanzstück des israelischen Choreografen <b>Shahar Binyamini</b> zu Maurice Ravels <i>Boléro</i>. Von Kompanien wie Ballet BC, Opera Ballet Vlaanderen und Astana Ballet aufgeführt, verwandelt es Ravels hypnotischen Rhythmus und sein allmähliches Crescendo in ein kraftvolles körperliches Ritual.',
        'In diesem Workshop teilt der Assistenzchoreograf des Stücks, <b>Joseph Kudra</b>, die Bewegungssprache von BOLERO X und Teile des Repertoires. Die auf Wiederholung, Verdichtung und allmählicher Steigerung aufgebaute Choreografie stellt die Spannung zwischen Einzelnem und Gruppe und die Dynamik, die der Rhythmus im Körper erzeugt, in den Mittelpunkt.'],
 h5a='INHALTE DES WORKSHOPS:',
 li=['Die Bewegungssprache von BOLERO X und Teile des Repertoires', 'Musikalität: Wiederholung, Verdichtung und allmähliche Steigerung', 'Vom Einzelnen zur Gruppe: Zuhören, Unisono und gemeinsamer Rhythmus', 'Körperbewusstsein, Energie und Ausdauer'],
 h5b='FÜR WEN?',
 who='Tänzer:innen, Tanzstudierende, Schauspieler:innen, die mit Bewegung arbeiten, und Macher:innen physischen Theaters. Offen für alle mit regelmäßiger Bewegungspraxis; der Workshop ist körperlich anspruchsvoll.',
 dt='Dozent', role='Assistenzchoreograf von BOLERO X', hours='Samstag, Sonntag · 10:30–17:30',
 bio='In Chicago geborener Tänzer, Assistenzchoreograf und Lehrer. Mit neun Jahren begann er seine Ausbildung am American Dance Center in Chicago. Er tanzte Werke von Choreograf:innen wie Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián und Crystal Pite; 2017 kam er zu Eastman, 2018 zum Ballet Vlaanderen. Derzeit tritt er weltweit mit Natalia Osipova in <i>Force of Nature</i> auf. Er arbeitete als Assistenzchoreograf an Shahar Binyaminis BOLERO X und unterrichtet Workshops in Nordamerika, der Karibik, Europa, dem Nahen Osten und Asien.',
 gx=('Die Anmeldung öffnet am 28. Dezember!', '28. Dezember, 12:00 (Istanbuler Zeit)'), hx=('Die Anmeldung öffnet am 28. Dezember um 12:00!', 'Die Anmeldung öffnet heute um 12:00!', 'Benachrichtigen'),
 ref=('17. Februar', '13. Januar')),
'ru': dict(
 tags=['Современный танец', 'Репертуар', 'Впервые в Турции'],
 lead='Пластический мир <b>BOLERO X</b> — постановки <b>Шахара Биньямини</b> на музыку «<b>Болеро</b>» Равеля, которую танцуют на ведущих сценах мира, — приезжает в Стамбул. Два дня с ассистентом хореографа этой постановки <b>Джозефом Кудрой</b> мы исследуем, как повторение, накопление и нарастающее напряжение превращаются в телесный ритуал.',
 card='Пластический мир BOLERO X — постановки Шахара Биньямини на «Болеро» Равеля, которую танцуют на ведущих сценах мира, — в Стамбуле вместе с ассистентом хореографа Джозефом Кудрой.',
 about=['<b>BOLERO X</b> — масштабная постановка современного танца израильского хореографа <b>Шахара Биньямини</b> на музыку «<i>Болеро</i>» Мориса Равеля. Её исполняют такие труппы, как Ballet BC, Opera Ballet Vlaanderen и Astana Ballet; гипнотический ритм и постепенное крещендо Равеля превращаются в ней в мощный телесный ритуал.',
        'На этом мастер-классе ассистент хореографа постановки <b>Джозеф Кудра</b> знакомит участников с пластическим языком BOLERO X и фрагментами репертуара. Хореография, построенная на повторении, накоплении и постепенном нарастании, ставит в центр работы напряжение между личностью и группой и динамику, которую ритм создаёт в теле.'],
 h5a='НА МАСТЕР-КЛАССЕ:',
 li=['Пластический язык BOLERO X и фрагменты репертуара', 'Музыкальность: повторение, накопление и постепенное нарастание', 'От одного к группе: умение слушать, синхронность и общий ритм', 'Телесная осознанность, энергия и выносливость'],
 h5b='ДЛЯ КОГО?',
 who='Для танцовщиков, студентов-танцовщиков, актёров, работающих с движением, и создателей физического театра. Открыто для всех с регулярной практикой движения; мастер-класс физически интенсивный.',
 dt='Педагог', role='Ассистент хореографа BOLERO X', hours='Суббота, воскресенье · 10:30–17:30',
 bio='Танцовщик, ассистент хореографа и педагог родом из Чикаго. Начал заниматься в девять лет в American Dance Center в Чикаго. Танцевал в постановках таких хореографов, как Сиди Ларби Шеркауи, Александр Экман, Йохан Ингер, Иржи Килиан и Кристал Пайт; в 2017 году присоединился к Eastman, в 2018-м — к Ballet Vlaanderen. Сейчас выступает по всему миру с Натальей Осиповой в программе <i>Force of Nature</i>. Работал ассистентом хореографа в BOLERO X Шахара Биньямини и проводит мастер-классы в Северной Америке, на Карибах, в Европе, на Ближнем Востоке и в Азии.',
 gx=('Запись открывается 28 декабря!', '28 декабря, 12:00 (по Стамбулу)'), hx=('Запись открывается 28 декабря в 12:00!', 'Запись открывается сегодня в 12:00!', 'Сообщить мне'),
 ref=('17 февраля', '13 января')),
'fr': dict(
 tags=['Danse contemporaine', 'Répertoire', 'Première fois en Turquie'],
 lead='L’univers gestuel de <b>BOLERO X</b>, la pièce de <b>Shahar Binyamini</b> sur le <b>Boléro</b> de Ravel, dansée sur les grandes scènes du monde, arrive à Istanbul. Pendant deux jours avec l’assistant chorégraphe de l’œuvre, <b>Joseph Kudra</b>, nous explorons comment la répétition, l’accumulation et la tension montante deviennent un rituel dans le corps.',
 card='L’univers gestuel de BOLERO X, la pièce de Shahar Binyamini sur le Boléro de Ravel, dansée sur les grandes scènes du monde, arrive à Istanbul avec son assistant chorégraphe Joseph Kudra.',
 about=['<b>BOLERO X</b> est une grande pièce de danse contemporaine créée par le chorégraphe israélien <b>Shahar Binyamini</b> sur le <i>Boléro</i> de Maurice Ravel. Montée par des compagnies comme le Ballet BC, l’Opera Ballet Vlaanderen et l’Astana Ballet, elle transforme le rythme hypnotique et le crescendo progressif de Ravel en un puissant rituel corporel.',
        'Dans cet atelier, l’assistant chorégraphe de la pièce, <b>Joseph Kudra</b>, transmet le langage gestuel de BOLERO X et des extraits de son répertoire. Fondée sur la répétition, l’accumulation et l’intensification progressive, la chorégraphie place au cœur du travail la tension entre l’individu et le groupe, et le dynamisme que le rythme crée dans le corps.'],
 h5a='AU PROGRAMME DE L’ATELIER :',
 li=['Le langage gestuel de BOLERO X et des extraits de son répertoire', 'Musicalité : répétition, accumulation et intensification progressive', 'De l’individu au groupe : écoute, unisson et rythme partagé', 'Conscience corporelle, énergie et endurance'],
 h5b='POUR QUI ?',
 who='Danseurs, étudiants en danse, comédiens qui travaillent le mouvement et créateurs de théâtre physique. Ouvert à toute personne ayant une pratique régulière du mouvement ; l’atelier est physiquement exigeant.',
 dt='Intervenant', role='Assistant chorégraphe de BOLERO X', hours='Samedi, dimanche · 10h30–17h30',
 bio='Danseur, assistant chorégraphe et pédagogue né à Chicago. Il commence sa formation à neuf ans à l’American Dance Center de Chicago. Il a dansé des œuvres de chorégraphes tels que Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián et Crystal Pite ; il rejoint Eastman en 2017, puis le Ballet Vlaanderen en 2018. Il danse aujourd’hui dans le monde entier aux côtés de Natalia Osipova dans <i>Force of Nature</i>. Assistant chorégraphe sur BOLERO X de Shahar Binyamini, il donne des ateliers en Amérique du Nord, dans les Caraïbes, en Europe, au Moyen-Orient et en Asie.',
 gx=('Les inscriptions ouvrent le 28 décembre !', '28 décembre, 12h00 (heure d’Istanbul)'), hx=('Les inscriptions ouvrent le 28 décembre à 12h00 !', 'Les inscriptions ouvrent aujourd’hui à 12h00 !', 'Me prévenir'),
 ref=('17 février', '13 janvier')),
'es': dict(
 tags=['Danza contemporánea', 'Repertorio', 'Por primera vez en Turquía'],
 lead='El universo de movimiento de <b>BOLERO X</b>, la pieza de <b>Shahar Binyamini</b> sobre el <b>Bolero</b> de Ravel que se baila en grandes escenarios de todo el mundo, llega a Estambul. Durante dos días con el asistente de coreografía de la obra, <b>Joseph Kudra</b>, exploramos cómo la repetición, la acumulación y la tensión creciente se convierten en un ritual en el cuerpo.',
 card='El universo de movimiento de BOLERO X, la pieza de Shahar Binyamini sobre el Bolero de Ravel que se baila en grandes escenarios del mundo, llega a Estambul con su asistente de coreografía Joseph Kudra.',
 about=['<b>BOLERO X</b> es una obra de danza contemporánea de gran formato creada por el coreógrafo israelí <b>Shahar Binyamini</b> sobre el <i>Bolero</i> de Maurice Ravel. Representada por compañías como Ballet BC, Opera Ballet Vlaanderen y Astana Ballet, transforma el ritmo hipnótico y el crescendo progresivo de Ravel en un poderoso ritual corporal.',
        'En este taller, el asistente de coreografía de la pieza, <b>Joseph Kudra</b>, comparte el lenguaje de movimiento de BOLERO X y fragmentos de su repertorio. Basada en la repetición, la acumulación y la intensificación gradual, la coreografía sitúa en el centro del trabajo la tensión entre el individuo y el grupo y el dinamismo que el ritmo genera en el cuerpo.'],
 h5a='QUÉ INCLUYE EL TALLER:',
 li=['El lenguaje de movimiento de BOLERO X y fragmentos de su repertorio', 'Musicalidad: repetición, acumulación e intensificación gradual', 'Del individuo al grupo: escucha, unísono y ritmo compartido', 'Conciencia corporal, energía y resistencia'],
 h5b='¿PARA QUIÉN ES?',
 who='Bailarines, estudiantes de danza, actores que trabajan con el movimiento y creadores de teatro físico. Abierto a cualquier persona con una práctica de movimiento regular; el taller es físicamente exigente.',
 dt='Docente', role='Asistente de coreografía de BOLERO X', hours='Sábado, domingo · 10:30–17:30',
 bio='Bailarín, asistente de coreografía y docente nacido en Chicago. Empezó a formarse a los nueve años en el American Dance Center de Chicago. Ha bailado obras de coreógrafos como Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián y Crystal Pite; se unió a Eastman en 2017 y al Ballet Vlaanderen en 2018. Actualmente actúa por todo el mundo junto a Natalia Osipova en <i>Force of Nature</i>. Trabajó como asistente de coreografía en BOLERO X de Shahar Binyamini e imparte talleres en Norteamérica, el Caribe, Europa, Oriente Medio y Asia.',
 gx=('¡Las inscripciones abren el 28 de diciembre!', '28 de diciembre, 12:00 (hora de Estambul)'), hx=('¡Las inscripciones abren el 28 de diciembre a las 12:00!', '¡Las inscripciones abren hoy a las 12:00!', 'Avísame'),
 ref=('17 de febrero', '13 de enero')),
'it': dict(
 tags=['Danza contemporanea', 'Repertorio', 'Per la prima volta in Turchia'],
 lead='Il mondo di movimento di <b>BOLERO X</b>, la creazione di <b>Shahar Binyamini</b> sul <b>Boléro</b> di Ravel danzata sui grandi palcoscenici del mondo, arriva a Istanbul. Per due giorni, con l’assistente coreografo dell’opera <b>Joseph Kudra</b>, esploriamo come ripetizione, accumulo e tensione crescente diventano un rituale nel corpo.',
 card='Il mondo di movimento di BOLERO X, la creazione di Shahar Binyamini sul Boléro di Ravel danzata sui grandi palcoscenici del mondo, arriva a Istanbul con l’assistente coreografo Joseph Kudra.',
 about=['<b>BOLERO X</b> è una grande creazione di danza contemporanea del coreografo israeliano <b>Shahar Binyamini</b> sul <i>Boléro</i> di Maurice Ravel. Messa in scena da compagnie come Ballet BC, Opera Ballet Vlaanderen e Astana Ballet, trasforma il ritmo ipnotico e il crescendo graduale di Ravel in un potente rituale corporeo.',
        'In questo workshop l’assistente coreografo della pièce, <b>Joseph Kudra</b>, trasmette il linguaggio di movimento di BOLERO X e sezioni del suo repertorio. Costruita su ripetizione, accumulo e intensificazione graduale, la coreografia mette al centro del lavoro la tensione tra individuo e gruppo e il dinamismo che il ritmo genera nel corpo.'],
 h5a='COSA PREVEDE IL WORKSHOP:',
 li=['Il linguaggio di movimento di BOLERO X e sezioni del repertorio', 'Musicalità: ripetizione, accumulo e intensificazione graduale', 'Dall’individuo al gruppo: ascolto, unisono e ritmo condiviso', 'Consapevolezza corporea, energia e resistenza'],
 h5b='A CHI È RIVOLTO?',
 who='Danzatori, studenti di danza, attori che lavorano con il movimento e creatori di teatro fisico. Aperto a chi ha una pratica di movimento regolare; il workshop è fisicamente impegnativo.',
 dt='Docente', role='Assistente coreografo di BOLERO X', hours='Sabato, domenica · 10:30–17:30',
 bio='Danzatore, assistente coreografo e insegnante nato a Chicago. Ha iniziato a studiare a nove anni all’American Dance Center di Chicago. Ha danzato opere di coreografi come Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián e Crystal Pite; è entrato in Eastman nel 2017 e nel Ballet Vlaanderen nel 2018. Oggi si esibisce in tutto il mondo con Natalia Osipova in <i>Force of Nature</i>. Ha lavorato come assistente coreografo a BOLERO X di Shahar Binyamini e tiene workshop in Nord America, Caraibi, Europa, Medio Oriente e Asia.',
 gx=('Le iscrizioni aprono il 28 dicembre!', '28 dicembre, 12:00 (ora di Istanbul)'), hx=('Le iscrizioni aprono il 28 dicembre alle 12:00!', 'Le iscrizioni aprono oggi alle 12:00!', 'Avvisami'),
 ref=('17 febbraio', '13 gennaio')),
'el': dict(
 tags=['Σύγχρονος χορός', 'Ρεπερτόριο', 'Πρώτη φορά στην Τουρκία'],
 lead='Ο κινησιολογικός κόσμος του <b>BOLERO X</b>, του έργου του <b>Shahar Binyamini</b> πάνω στο <b>Μπολερό</b> του Ραβέλ που χορεύεται σε μεγάλες σκηνές σε όλο τον κόσμο, έρχεται στην Κωνσταντινούπολη. Για δύο ημέρες με τον βοηθό χορογράφου του έργου, <b>Joseph Kudra</b>, εξερευνούμε πώς η επανάληψη, η συσσώρευση και η κλιμακούμενη ένταση γίνονται τελετουργία στο σώμα.',
 card='Ο κινησιολογικός κόσμος του BOLERO X, του έργου του Shahar Binyamini πάνω στο Μπολερό του Ραβέλ, έρχεται στην Κωνσταντινούπολη με τον βοηθό χορογράφου Joseph Kudra.',
 about=['Το <b>BOLERO X</b> είναι ένα μεγάλο έργο σύγχρονου χορού του Ισραηλινού χορογράφου <b>Shahar Binyamini</b> πάνω στο <i>Μπολερό</i> του Μορίς Ραβέλ. Έχει ανέβει από ομάδες όπως το Ballet BC, το Opera Ballet Vlaanderen και το Astana Ballet και μετατρέπει τον υπνωτικό ρυθμό και το σταδιακό κρεσέντο του Ραβέλ σε μια δυνατή σωματική τελετουργία.',
        'Σε αυτό το εργαστήριο ο βοηθός χορογράφου του έργου, <b>Joseph Kudra</b>, μοιράζεται τη γλώσσα κίνησης του BOLERO X και αποσπάσματα από το ρεπερτόριό του. Χτισμένη πάνω στην επανάληψη, τη συσσώρευση και τη σταδιακή κλιμάκωση, η χορογραφία βάζει στο κέντρο της δουλειάς την ένταση ανάμεσα στο άτομο και την ομάδα και τη δυναμική που δημιουργεί ο ρυθμός στο σώμα.'],
 h5a='ΤΙ ΠΕΡΙΛΑΜΒΑΝΕΙ ΤΟ ΕΡΓΑΣΤΗΡΙΟ:',
 li=['Τη γλώσσα κίνησης του BOLERO X και αποσπάσματα από το ρεπερτόριο', 'Μουσικότητα: επανάληψη, συσσώρευση και σταδιακή κλιμάκωση', 'Από το άτομο στην ομάδα: ακρόαση, ταυτοχρονισμός και κοινός ρυθμός', 'Σωματική επίγνωση, ενέργεια και αντοχή'],
 h5b='ΣΕ ΠΟΙΟΥΣ ΑΠΕΥΘΥΝΕΤΑΙ;',
 who='Σε χορευτές, σπουδαστές χορού, ηθοποιούς που δουλεύουν με την κίνηση και δημιουργούς σωματικού θεάτρου. Ανοιχτό σε όποιον έχει τακτική πρακτική κίνησης· το εργαστήριο είναι σωματικά απαιτητικό.',
 dt='Εκπαιδευτής', role='Βοηθός χορογράφου του BOLERO X', hours='Σάββατο, Κυριακή · 10:30–17:30',
 bio='Χορευτής, βοηθός χορογράφου και δάσκαλος από το Σικάγο. Ξεκίνησε τις σπουδές του στα εννιά στο American Dance Center του Σικάγου. Έχει χορέψει έργα χορογράφων όπως οι Sidi Larbi Cherkaoui, Alexander Ekman, Johan Inger, Jiří Kylián και Crystal Pite· εντάχθηκε στους Eastman το 2017 και στο Ballet Vlaanderen το 2018. Σήμερα εμφανίζεται σε όλο τον κόσμο με τη Natalia Osipova στο <i>Force of Nature</i>. Εργάστηκε ως βοηθός χορογράφου στο BOLERO X του Shahar Binyamini και διδάσκει εργαστήρια σε Βόρεια Αμερική, Καραϊβική, Ευρώπη, Μέση Ανατολή και Ασία.',
 gx=('Οι εγγραφές ανοίγουν στις 28 Δεκεμβρίου!', '28 Δεκεμβρίου, 12:00 (ώρα Κωνσταντινούπολης)'), hx=('Οι εγγραφές ανοίγουν στις 28 Δεκεμβρίου στις 12:00!', 'Οι εγγραφές ανοίγουν σήμερα στις 12:00!', 'Ειδοποίησέ με'),
 ref=('17 Φεβρουαρίου', '13 Ιανουαρίου')),
}
exec(open('/home/claude/notiyatro-site/tools/bolero_text_2026_12_27.py').read())
for _l, _o in O.items():
    T[_l]['about'] = [f'<i>{_o["q"]}</i>', _o['intro']]; T[_l]['h5a'] = _o['h5a']; T[_l]['li'] = _o['li']; T[_l]['work'] = _o['work']; T[_l]['bio'] = _o['bio']; T[_l]['role'] = _o['role']
plain = lambda x: re.sub(r'<[^>]+>', '', x)
dshift = lambda s: s.replace('19.–21.', '27.–28.').replace('19–21', '27–28')
GT = 'GITIS — Stanislavski Technique'

# 1) Program sayfaları
for l in LANGS:
    t = T[l]; src = (R / pre(l) / f'program/{SRC}/index.html').read_text(); gl = (R / pre(l) / 'program/glass-2027-03/index.html').read_text()
    s = src.replace(SRC, PID).replace('w/gitis-bina', 'w/bolero-2027').replace(GT, TITLE)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace(old_desc, plain(t['lead']).replace('"', ''))
    s = re.sub(r'(<div class="pgtags"><span class="stb" data-st="%s" hidden></span>).*?(</div>)' % PID, lambda m: m.group(1) + ''.join(f'<span class="tag">{x}</span>' for x in t['tags']) + m.group(2), s, count=1)
    s = re.sub(r'<p class="pgwhen">(.*?)</p>', lambda m: '<p class="pgwhen">' + dshift(m.group(1)) + '</p>', s, count=1)
    s = re.sub(r'<p class="pglead">.*?</p>', f'<p class="pglead">{t["lead"]}</p>', s, count=1, flags=re.S)
    s = re.sub(r'(<div class="gx" id="gx") data-open="[^"]*"><h3>[^<]*</h3><p class="gx-when">[^<]*</p>', f'\\1 data-open="{OPEN}"><h3>{t["gx"][0]}</h3><p class="gx-when">{t["gx"][1]}</p>', s, count=1)
    h4 = re.search(r'<div class="iabout"><h4>([^<]*)</h4>', s).group(1)
    about = f'<div class="iabout"><h4>{h4}</h4>' + ''.join(f'<p>{x}</p>' for x in t['about']) + f'<h5>{t["h5a"]}</h5><ul>' + ''.join(f'<li>{x}</li>' for x in t['li']) + f'</ul><p>{t["work"]}</p><h5>{t["h5b"]}</h5><p>{t["who"]}</p></div>'
    s = re.sub(r'<div class="iabout">.*?</div>(?=\s*<div class="iside">)', about, s, count=1, flags=re.S)
    s = re.sub(r'<div class="iteam">.*?</div>(?=<dl class="ifacts">)', '', s, count=1, flags=re.S)
    dts = re.findall(r'<div><dt>([^<]*)</dt><dd>(.*?)</dd></div>', re.search(r'<dl class="ifacts">.*?</dl>', s, re.S).group(0))
    gdd = dict(re.findall(r'<div><dt>([^<]*)</dt><dd>(.*?)</dd></div>', gl))
    gkeys = list(gdd.keys())
    lab = [d for d, _ in dts]  # Eğitmenler, Tarih, Saatler, Yer, Dil, Ücret, Kontenjan, İptal
    rows = [(t['dt'], 'Joseph Kudra'), (lab[1], dshift(dts[1][1])), (lab[2], t['hours']), (lab[3], dts[3][1]), (lab[4], gdd[gkeys[3]]), (lab[5], gdd[gkeys[4]]), (lab[7], gdd[gkeys[-1]].replace(t['ref'][0], t['ref'][1]))]
    assert t['ref'][1] in rows[-1][1], (l, 'refund')
    s = re.sub(r'<dl class="ifacts">.*?</dl>', '<dl class="ifacts">' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + '</dl>', s, count=1, flags=re.S)
    card = f'<section class="gtut" aria-label="{t["dt"]}"><h2>{t["dt"]}</h2><article><b>Joseph Kudra</b><i>{t["role"]}</i>' + ''.join(f'<p>{x}</p>' for x in t['bio']) + '</article></section>'
    s = re.sub(r'<section class="gtut".*?</section>', card, s, count=1, flags=re.S)
    if 'id="gq-css"' not in s:
        s = s.replace('</head>', '<style id="gq-css">.gtut p i{display:inline;margin:0;font:inherit;font-style:italic;letter-spacing:0;text-transform:none;color:inherit}</style></head>', 1)
    # JSON-LD
    def ld(m):
        j = json.loads(m.group(1))
        j.update({'name': TITLE, 'startDate': '2027-02-27', 'endDate': '2027-02-28', 'description': plain(t['lead']), 'performer': [{'@type': 'Person', 'name': 'Joseph Kudra'}]})
        j['offers'].update({'price': 9600, 'validFrom': OPEN[:10]})
        return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False, separators=(',', ':')) + '</script>'
    s = re.sub(r'<script type="application/ld\+json">(\{"@context":"https://schema.org","@type":"Event".*?)</script>', ld, s, count=1, flags=re.S)
    assert 'GITIS' not in s.split('<script id="gx-js">')[0].split('<section class="band pg">')[1].split('<div class="pgcta">')[0], (l, 'GITIS kaldı')
    out = R / pre(l) / f'program/{PID}/index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); print('sayfa', l)

# 2) Site geneli haritalar (start/type, net fiyat, görsel) + geri sayım rozeti (gxh-js) BOLERO X için
HXL = {f: l for l in LANGS for f in []}
def lang_of(p):
    parts = p.relative_to(R).parts
    return parts[0] if parts[0] in LANGS[1:] else 'tr'
GXH = lambda l: '(()=>{const O=Date.parse("%s");if(Date.now()>=O)return;const C=%s;const day=new Date().toLocaleDateString("sv-SE",{timeZone:"Europe/Istanbul"})==="2026-12-28";const run=()=>{[...document.querySelectorAll(\'.stb[data-st="%s"]:not(.gxh)\'),...[...document.querySelectorAll(\'a[href*="program/%s"]\')].map(a=>{const c=a.closest(".wcard,li,article");return c?c.querySelector(".stb:not(.gxh)"):null}).filter(Boolean)].forEach(e=>{e.className="stb gxh";e.innerHTML="<i></i>"+(day?C.d:C.t)});document.querySelectorAll(\'a[data-ap="%s"]:not(.gxhb),a[href*="p=%s"]:not(.gxhb)\').forEach(a=>{if(a.closest("#gx")||a.closest(".pgacts")||a.closest(".pgcta"))return;a.classList.add("gxhb");a.textContent=C.c;a.setAttribute("href",C.u);a.removeAttribute("data-ap")})};run();new MutationObserver(run).observe(document.documentElement,{childList:true,subtree:true});})()' % (OPEN, json.dumps({'t': T[l]['hx'][0], 'd': T[l]['hx'][1], 'c': T[l]['hx'][2], 'u': f'/{pre(l)}program/{PID}/#gx'}, ensure_ascii=False), PID, PID, PID, PID)
n = {'map': 0, 'net': 0, 'img': 0, 'gxh': 0}
for p in R.rglob('*.html'):
    if '.git' in p.parts or 'arsiv' in p.parts: continue
    s = p.read_text(); o = s
    s = s.replace('"glass-2027-03": {"start": "2027-04-03", "type": "atolye"}', f'"{PID}": {{"start": "2027-02-27", "type": "atolye"}}, "glass-2027-03": {{"start": "2027-04-03", "type": "atolye"}}')
    s = s.replace('"glass-2027-03": 8000,', f'"{PID}": 8000, "glass-2027-03": 8000,')
    s = s.replace('"glass-2027-03": "w/glass-2027"', f'"{PID}": "w/bolero-2027", "glass-2027-03": "w/glass-2027"')
    s = re.sub(r'<script id="gxh-js">.*?</script>', lambda m: f'<script id="gxh-js">{GXH(lang_of(p))}</script>', s, count=1, flags=re.S)
    if s != o:
        n['map'] += o.count('"glass-2027-03": {"start"'); n['net'] += o.count('"glass-2027-03": 8000,'); n['img'] += o.count('"glass-2027-03": "w/glass-2027"'); n['gxh'] += ('id="gxh-js"' in o)
        p.write_text(s)
print('site geneli', n)

# 3) Sezon kartları (atölyeler/kamplar listeleri), başvuru seçenekleri, ödeme kataloğu
def item_json(s):
    return re.search(r'\{"pid": "%s".*?\}(?=, \{"pid"|\])' % SRC, s)
for p in R.rglob('*.html'):
    if '.git' in p.parts or 'arsiv' in p.parts: continue
    s = p.read_text(); o = s; l = lang_of(p); t = T[l]
    m = item_json(s)
    if m and f'"pid": "{PID}"' not in s:
        it = json.loads(m.group(0))
        it.update({'pid': PID, 'd': dshift(it['d']), 't': TITLE, 'tags': t['tags'], 'p': t['card'], 'tut': 'Joseph Kudra', 'img': 'w/bolero-2027', 'sd': '2027-02-27', 'ed': '2027-02-28'})
        s = s[:m.end()] + ', ' + json.dumps(it, ensure_ascii=False) + s[m.end():]
    m2 = re.search(r'<label class="pchk"><input type="checkbox" name="prog" value="%s" data-start="2027-02-19"><span><b>[^<]*</b><small>([^<]*)</small></span></label>' % SRC, s)
    if m2 and f'value="{PID}"' not in s:
        lab = f'<label class="pchk" data-open="{OPEN}"><input type="checkbox" name="prog" value="{PID}" data-start="2027-02-27"><span><b>{TITLE}</b><small>{dshift(m2.group(1))}</small></span></label>'
        s = s[:m2.end()] + lab + s[m2.end():]
        s = s.replace('</body>', '<script id="popen-js">(()=>{document.querySelectorAll("label.pchk[data-open]").forEach(e=>{if(Date.now()<Date.parse(e.dataset.open))e.remove()})})()</script></body>', 1)
    m3 = re.search(r'\{"id": "%s", "t": "[^"]*", "d": "([^"]*)".*?\}' % SRC, s)
    if m3 and f'{{"id": "{PID}"' not in s:
        e = json.loads(m3.group(0)); e.update({'id': PID, 't': TITLE, 'd': dshift(e['d']), 'price': 9600, 'pair': 18000, 'pairNet': 15000, 'net': 8000, 'max': 1, 'start': '2027-02-27'})
        s = s[:m3.end()] + ', ' + json.dumps(e, ensure_ascii=False) + s[m3.end():]
    if s != o: p.write_text(s); print('liste', p.relative_to(R))

# 4) programs.json, sitemap, WhatsApp bilgi kaynağı
P = json.loads((R / 'data/programs.json').read_text())
if not any(x['id'] == PID for x in P['programs']):
    i = [k for k, x in enumerate(P['programs']) if x['id'] == SRC][0] + 1
    P['programs'].insert(i, {'id': PID, 'title': {'tr': TITLE, 'en': TITLE}, 'date': {'tr': '27–28 Şubat 2027 · İstanbul', 'en': '27–28 February 2027 · Istanbul'}, 'price': 9600, 'currency': 'TRY', 'maxInstallment': 1, 'type': 'atolye', 'start': '2027-02-27',
        'priceText': {'tr': '8.000 TL + KDV', 'en': '8,000 TL + VAT'}, 'open': True, 'net': 8000, 'pair': 18000, 'pairNet': 15000, 'vat': 20, 'opensAt': OPEN})
    (R / 'data/programs.json').write_text(json.dumps(P, ensure_ascii=False, indent=1) + '\n'); print('programs.json')
sm = (R / 'sitemap.xml').read_text()
if PID not in sm:
    m = re.search(r'<url>(?:(?!</url>).)*?/program/glass-2027-03/</loc>.*?</url>', sm, re.S)
    sm = sm[:m.end()] + m.group(0).replace('glass-2027-03', PID) + sm[m.end():]
    # her dil için ayrı <url> varsa hepsini kopyala
    for mm in list(re.finditer(r'<url><loc>https://notiyatro.com/[a-z]{2}/program/glass-2027-03/</loc>.*?</url>', sm, re.S))[::-1]:
        sm = sm[:mm.end()] + mm.group(0).replace('glass-2027-03', PID) + sm[mm.end():]
    (R / 'sitemap.xml').write_text(sm); print('sitemap', sm.count(f'/program/{PID}/</loc>'))
K = json.loads((R / 'data/wa_kb.json').read_text())
if not any(x['id'] == PID for x in K['programs']):
    g = dict([x for x in K['programs'] if x['id'] == 'glass-2027-03'][0]); t = T['tr']
    g.update({'id': PID, 'baslik': TITLE, 'tarih': '27–28 Şubat 2027', 'yer': 'İstanbul, Türkiye', 'egitmenler': 'Joseph Kudra', 'aciklama': plain(t['lead']), 'durum': 'Kayıtlar 28 Aralık 2026 saat 12:00’de açılıyor; o zamana kadar program sayfasındaki “Açılınca haber ver” listesine yazılabilir',
              'sayfa': f'https://notiyatro.com/program/{PID}/', 'basvuru': f'https://notiyatro.com/basvuru/?p={PID}',
              'detay': '\n'.join([TITLE, '27–28 Şubat 2027 · İstanbul, Türkiye', 'Cumartesi, Pazar · 10:30–17:30 (iki gün, toplam 14 saat)'] + [plain(x) for x in t['about']] + [t['h5a']] + ['• ' + plain(x) for x in t['li']] + [plain(t['work'])] + [t['h5b'], t['who'], 'Eğitmen: Joseph Kudra — ' + ' '.join(plain(x) for x in t['bio']), 'Dil: İngilizce, ardıl Türkçe çeviriyle', 'Ücret: 8.000 TL + KDV · Birlikte Gel (2 kişi): 15.000 TL + KDV', 'İptal ve iade: 13 Ocak 2027’ye kadar tam iade'])})
    i = [k for k, x in enumerate(K['programs']) if x['id'] == SRC][0] + 1
    K['programs'].insert(i, g); (R / 'data/wa_kb.json').write_text(json.dumps(K, ensure_ascii=False, indent=1)); print('wa_kb')
