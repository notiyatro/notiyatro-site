# David Glass, Ankara 3–4 Nisan 2027: atölye metni (Serkan'ın gönderdiği TR/EN metin), eğitmen kartı ve fotoğraf. 8 dil, idempotent.
# Eğitmen bilgisi: Serkan'ın metni + davidglassensemble.co.uk (Lecoq eğitimi, 1990'da David Glass Ensemble, Gormenghast).
import pathlib, re
R = pathlib.Path('/home/claude/notiyatro-site')
H4 = {'tr': 'Program hakkında', 'en': 'About the programme', 'de': 'Über das Programm', 'ru': 'О программе', 'fr': 'À propos du programme', 'es': 'Sobre el programa', 'it': 'Il programma', 'el': 'Σχετικά με το πρόγραμμα'}
L = {
'tr': dict(
 lead='Yaklaşık 75 ülkede çalışmış, fiziksel ve ensemble tiyatronun uluslararası öncülerinden <b>David Glass</b>, İstanbul’daki atölyelerinin ardından bu kez Ankara’da. <b>Olağanüstünün Simyası</b>, ustanın yaklaşık 50 yıllık öğrenme, yaratım ve öğretme deneyiminin damıtılmış hâli: iki gün boyunca bedeni, hayal gücünü ve birlikte yaratmayı keşfeden yoğun, deneyime dayalı bir atölye.',
 sub='Olağanüstünün Simyası · Fiziksel Tiyatro ve Ensemble Tiyatrosu',
 p=['<b>Olağanüstünün Simyası</b> (Alchemy of the Extraordinary), David Glass’ın dünyanın dört bir yanında yaklaşık 50 yıla yayılan öğrenme, yaratım ve öğretme deneyiminin damıtılmış hâlidir.',
    'Fiziksel tiyatronun kalbinde, insan bedeninin ifade etme, hayal etme ve hikâye anlatma konusundaki olağanüstü kapasitesi yatar. Ensemble’ın kalbinde ise anda olma, dinleme, oynama ve birlikte yaratma becerimiz vardır.',
    'Disiplinli, uygulama ağırlıklı ve oyunbaz bu atölye, fiziksel tiyatronun temel gramerini ve hem yorumlayan hem de üreten ensemble’ın gelişimini araştırır. Bireysel ve kolektif keşif arasında gidip gelen katılımcılar, oyuncunun fiziksel, duygusal ve imgesel dünyalarının birbirine ne kadar yakından bağlı olduğunu keşfeder.'],
 h5a='ATÖLYEDE ARAŞTIRILACAK KONULAR:',
 li=['Sahnede var olma, farkındalık, odak ve niyet.', 'Élan (atılım): iyi temas, iyi askıda kalış, iyi enerji ve haz.', 'İtki, yolculuk ve sabit noktanın fiziksel grameri.', 'Nefes, ritim, dinamikler ve gerilimin yedi seviyesi.', 'Karakterin, duygunun, komedinin ve melodramın fiziksel ifadesi.', 'Elementler, dokular ve atmosferler aracılığıyla taklit, aktarım ve dönüşüm.', 'Merkezî ve çevresel görüş, verme ve alma, ensemble farkındalığının gelişimi.', 'Koro çalışması, kolektif doğaçlama ve bedenle hikâye anlatıcılığı.'],
 p2=['Atölyenin merkezinde oyun oynamayı yeniden öğrenmek ve yargıyı azaltmak yer alır. Öğrenme çemberi pratiği sayesinde katılımcılar kendi deneyimlerini, bilgilerini ve hayal güçlerini yaratıcı topluluğa taşır. Fiziksel keşif, giderek tiyatro anlarına ve birlikte yaratılan işlere dönüşür.',
     'Katılımcılar atölyeden performans, tiyatro yapımı, eğitmenlik ve yaratıcı iş birliği için kendi pratiklerini beslemeyi sürdürecek uygulamalı bir kelime dağarcığıyla ayrılır.'],
 h5b='KİMLER KATILABİLİR?',
 who='Oyuncular, dansçılar, yönetmenler, tiyatro yaratıcıları, hareket alanında çalışanlar, eğitmenler ve bedensel yaratıcılık ile ensemble çalışmasına dair anlayışını derinleştirmek isteyen herkes.',
 dt='Eğitmen', role='Fiziksel ve ensemble tiyatro',
 bio=['Fiziksel, görsel, kolektif yaratıma dayalı (devised), ensemble ve uygulamalı tiyatronun uluslararası öncülerinden David Glass, yaklaşık 75 ülkede çalıştı. Paris’te Jacques Lecoq Okulu’nda eğitim aldı; pratiği Jacques Lecoq, Étienne Decroux, Jerzy Grotowski ve başka ustalarla öğrendiklerinden ve dünyanın farklı yerlerinde sanatçılar ve topluluklarla onlarca yıldır yaptığı tiyatrodan beslenir.',
      '1979’dan itibaren solo oyuncu olarak dünyayı dolaştı; 1990’da fiziksel, devised ve uygulamalı tiyatro alanında öncü bir topluluk olan David Glass Ensemble’ı kurdu. Mervyn Peake uyarlaması <i>Gormenghast</i> topluluğun en bilinen yapımları arasındadır. Oyuncu, yönetmen, yazar ve eğitmen olarak drama okullarında, üniversitelerde ve sanat merkezlerinde ders veriyor.'],
 q=[('“David Glass, dünyanın büyük tiyatro öğretmenlerinden biri.”', 'Mike Alfreds, tiyatro yönetmeni'), ('“Büyük sanatçı öğretmenlerimizden biri.”', 'Mark Rylance, oyuncu')]),
'en': dict(
 lead='<b>David Glass</b>, an international pioneer of physical and ensemble theatre who has worked in around 75 countries, comes to Ankara after his workshops in Istanbul. <b>Alchemy of the Extraordinary</b> distils nearly 50 years of his learning, creative practice and teaching: an intensive, experiential two-day workshop exploring the body, the imagination and creating together.',
 sub='Alchemy of the Extraordinary · Physical and Ensemble Theatre',
 p=['<b>Alchemy of the Extraordinary</b> is the distillation of nearly 50 years of David Glass’s learning, creative practice and teaching around the world.',
    'At the heart of physical theatre is the extraordinary capacity of the human body to express, imagine and tell stories. At the heart of ensemble is our ability to be present, to listen, to play and to create together.',
    'This rigorous, highly practical and playful workshop explores the fundamental grammar of physical theatre and the development of both the interpretative and generative ensemble. Moving between individual and collective exploration, participants discover how the physical, emotional and imaginative worlds of the performer are intimately connected.'],
 h5a='THE WORKSHOP EXPLORES:',
 li=['Presence, awareness, focus and intention.', 'Élan: good contact, good suspension, good energy and pleasure.', 'The physical grammar of impulse, journey and fixed point.', 'Breath, rhythm, dynamics and the seven levels of tension.', 'The physical expression of character, emotion, comedy and melodrama.', 'Imitation, translation and transformation through elements, textures and atmospheres.', 'Central and peripheral vision, giving and receiving, and the development of ensemble awareness.', 'Chorus work, collective improvisation and embodied storytelling.'],
 p2=['Central to the workshop is the relearning of play and the lowering of judgement. Through the practice of the learning circle, participants bring their own experience, knowledge and imagination into the creative community. Physical exploration gradually develops into moments of theatre and collectively devised work.',
     'Participants leave with a practical vocabulary for performance, theatre-making, teaching and creative collaboration that can continue to inform their own practice.'],
 h5b='WHO IS IT FOR?',
 who='Actors, dancers, directors, theatre-makers, movement practitioners, educators and anyone wishing to deepen their understanding of embodied creativity and ensemble work.',
 dt='Tutor', role='Physical and ensemble theatre',
 bio=['An international pioneer of physical, visual, devised, ensemble and applied theatre, David Glass has worked in around 75 countries. He trained at the Jacques Lecoq School in Paris, and his practice draws on his learning with Jacques Lecoq, Étienne Decroux, Jerzy Grotowski and others, and on decades of making theatre with artists and communities around the world.',
      'From 1979 he toured the world as a solo performer, and in 1990 he founded the David Glass Ensemble, a pioneering physical, devised and applied theatre company; its adaptation of Mervyn Peake’s <i>Gormenghast</i> is among its best-known productions. A performer, director, writer and teacher, he teaches at drama schools, universities and arts centres.'],
 q=[('“David Glass is one of the world’s great theatre teachers.”', 'Mike Alfreds, theatre director'), ('“One of our great artist teachers.”', 'Mark Rylance, actor')]),
'de': dict(
 lead='<b>David Glass</b>, internationaler Pionier des physischen und Ensembletheaters, der in rund 75 Ländern gearbeitet hat, kommt nach seinen Workshops in Istanbul nun nach Ankara. <b>Alchemy of the Extraordinary</b> verdichtet fast 50 Jahre seines Lernens, Schaffens und Lehrens: ein intensiver, erfahrungsbasierter zweitägiger Workshop über den Körper, die Vorstellungskraft und das gemeinsame Erschaffen.',
 sub='Alchemy of the Extraordinary · Physisches Theater und Ensembletheater',
 p=['<b>Alchemy of the Extraordinary</b> ist die Essenz aus fast 50 Jahren, in denen David Glass weltweit gelernt, künstlerisch gearbeitet und unterrichtet hat.',
    'Im Herzen des physischen Theaters steht die außergewöhnliche Fähigkeit des menschlichen Körpers, auszudrücken, sich etwas vorzustellen und Geschichten zu erzählen. Im Herzen des Ensembles steht unsere Fähigkeit, präsent zu sein, zuzuhören, zu spielen und gemeinsam zu erschaffen.',
    'Dieser anspruchsvolle, sehr praktische und spielerische Workshop erforscht die grundlegende Grammatik des physischen Theaters und die Entwicklung des interpretierenden wie des schöpferischen Ensembles. Im Wechsel zwischen individueller und kollektiver Erkundung entdecken die Teilnehmenden, wie eng die körperliche, emotionale und imaginative Welt der Darstellenden miteinander verbunden ist.'],
 h5a='DER WORKSHOP ERFORSCHT:',
 li=['Präsenz, Wahrnehmung, Fokus und Absicht.', 'Élan: guter Kontakt, gute Schwebe, gute Energie und Freude.', 'Die physische Grammatik von Impuls, Weg und Fixpunkt.', 'Atem, Rhythmus, Dynamik und die sieben Spannungsstufen.', 'Den körperlichen Ausdruck von Figur, Emotion, Komik und Melodram.', 'Nachahmung, Übertragung und Verwandlung durch Elemente, Texturen und Atmosphären.', 'Zentrales und peripheres Sehen, Geben und Nehmen und die Entwicklung von Ensemblebewusstsein.', 'Chorarbeit, kollektive Improvisation und verkörpertes Erzählen.'],
 p2=['Im Mittelpunkt steht das Wiedererlernen des Spiels und das Zurücknehmen von Urteilen. In der Praxis des Lernkreises bringen die Teilnehmenden ihre eigenen Erfahrungen, ihr Wissen und ihre Vorstellungskraft in die kreative Gemeinschaft ein. Die körperliche Erkundung entwickelt sich nach und nach zu Theatermomenten und gemeinsam entwickelten Arbeiten.',
     'Die Teilnehmenden gehen mit einem praktischen Vokabular für Spiel, Theatermachen, Unterrichten und kreative Zusammenarbeit, das ihre eigene Praxis weiter prägen kann.'],
 h5b='FÜR WEN?',
 who='Schauspieler:innen, Tänzer:innen, Regisseur:innen, Theatermacher:innen, Bewegungspraktiker:innen, Pädagog:innen und alle, die ihr Verständnis von verkörperter Kreativität und Ensemblearbeit vertiefen möchten.',
 dt='Dozent', role='Physisches Theater und Ensembletheater',
 bio=['David Glass, internationaler Pionier des physischen, visuellen, devised, Ensemble- und angewandten Theaters, hat in rund 75 Ländern gearbeitet. Er wurde an der Jacques-Lecoq-Schule in Paris ausgebildet; seine Praxis speist sich aus dem, was er bei Jacques Lecoq, Étienne Decroux, Jerzy Grotowski und anderen gelernt hat, sowie aus Jahrzehnten Theaterarbeit mit Künstler:innen und Gemeinschaften weltweit.',
      'Ab 1979 tourte er als Solokünstler um die Welt; 1990 gründete er das David Glass Ensemble, eine wegweisende Kompanie für physisches, devised und angewandtes Theater. Die Adaption von Mervyn Peakes <i>Gormenghast</i> zählt zu ihren bekanntesten Produktionen. Als Darsteller, Regisseur, Autor und Lehrer unterrichtet er an Schauspielschulen, Universitäten und Kunstzentren.'],
 q=[('„David Glass ist einer der großen Theaterlehrer der Welt.“', 'Mike Alfreds, Theaterregisseur'), ('„Einer unserer großen Künstlerlehrer.“', 'Mark Rylance, Schauspieler')]),
'ru': dict(
 lead='<b>Дэвид Гласс</b>, один из международных первопроходцев физического и ансамблевого театра, работавший примерно в 75 странах, после мастер-классов в Стамбуле приезжает в Анкару. <b>Alchemy of the Extraordinary</b> — квинтэссенция почти 50 лет его учёбы, творчества и преподавания: интенсивный двухдневный мастер-класс, основанный на опыте, о теле, воображении и совместном творчестве.',
 sub='Alchemy of the Extraordinary · Физический и ансамблевый театр',
 p=['<b>Alchemy of the Extraordinary</b> — это квинтэссенция почти 50 лет, в течение которых Дэвид Гласс учился, создавал спектакли и преподавал по всему миру.',
    'В основе физического театра лежит необыкновенная способность человеческого тела выражать, воображать и рассказывать истории. В основе ансамбля — наша способность быть в моменте, слушать, играть и творить вместе.',
    'Этот требовательный, очень практичный и игровой мастер-класс исследует базовую грамматику физического театра и развитие как интерпретирующего, так и созидающего ансамбля. Переходя от индивидуального исследования к коллективному, участники открывают, насколько тесно связаны физический, эмоциональный и образный миры исполнителя.'],
 h5a='НА МАСТЕР-КЛАССЕ:',
 li=['Присутствие, осознанность, фокус и намерение.', 'Élan (порыв): хороший контакт, хорошее «зависание», хорошая энергия и удовольствие.', 'Физическая грамматика импульса, пути и фиксированной точки.', 'Дыхание, ритм, динамика и семь уровней напряжения.', 'Физическое выражение персонажа, эмоции, комедии и мелодрамы.', 'Подражание, перенос и трансформация через стихии, фактуры и атмосферы.', 'Центральное и периферийное зрение, умение отдавать и принимать, развитие ансамблевого чувства.', 'Работа хора, коллективная импровизация и телесное повествование.'],
 p2=['В центре мастер-класса — заново научиться играть и меньше себя оценивать. Через практику «круга обучения» участники приносят в творческое сообщество собственный опыт, знания и воображение. Физическое исследование постепенно перерастает в театральные моменты и совместно созданные работы.',
     'Участники уходят с практическим словарём для актёрской игры, создания театра, преподавания и творческого сотрудничества, который будет и дальше питать их собственную практику.'],
 h5b='ДЛЯ КОГО?',
 who='Для актёров, танцовщиков, режиссёров, создателей театра, специалистов по движению, педагогов и всех, кто хочет глубже понять телесное творчество и ансамблевую работу.',
 dt='Педагог', role='Физический и ансамблевый театр',
 bio=['Дэвид Гласс — один из международных первопроходцев физического, визуального, devised-, ансамблевого и прикладного театра; он работал примерно в 75 странах. Учился в Школе Жака Лекока в Париже; его практика опирается на то, чему он научился у Жака Лекока, Этьена Декру, Ежи Гротовского и других мастеров, и на десятилетия работы с артистами и сообществами по всему миру.',
      'С 1979 года он гастролировал по миру как солист, а в 1990 году основал David Glass Ensemble — новаторскую труппу физического, devised- и прикладного театра; одна из самых известных её постановок — <i>Горменгаст</i> по роману Мервина Пика. Актёр, режиссёр, автор и педагог, он преподаёт в театральных школах, университетах и арт-центрах.'],
 q=[('«Дэвид Гласс — один из великих театральных педагогов мира».', 'Майк Алфредс, театральный режиссёр'), ('«Один из наших великих художников-педагогов».', 'Марк Райлэнс, актёр')]),
'fr': dict(
 lead='<b>David Glass</b>, pionnier international du théâtre physique et du théâtre d’ensemble, qui a travaillé dans environ 75 pays, vient à Ankara après ses ateliers à Istanbul. <b>Alchemy of the Extraordinary</b> condense près de 50 ans d’apprentissage, de création et d’enseignement : un atelier intensif et expérientiel de deux jours autour du corps, de l’imagination et de la création collective.',
 sub='Alchemy of the Extraordinary · Théâtre physique et théâtre d’ensemble',
 p=['<b>Alchemy of the Extraordinary</b> est la quintessence de près de 50 ans d’apprentissage, de pratique créative et d’enseignement de David Glass à travers le monde.',
    'Au cœur du théâtre physique se trouve l’extraordinaire capacité du corps humain à exprimer, imaginer et raconter des histoires. Au cœur de l’ensemble se trouve notre capacité à être présents, à écouter, à jouer et à créer ensemble.',
    'Cet atelier exigeant, très pratique et ludique explore la grammaire fondamentale du théâtre physique et le développement de l’ensemble, à la fois interprète et créateur. En alternant exploration individuelle et collective, les participants découvrent à quel point les mondes physique, émotionnel et imaginaire de l’interprète sont intimement liés.'],
 h5a='L’ATELIER EXPLORE :',
 li=['La présence, la conscience, la concentration et l’intention.', 'L’élan : bon contact, bonne suspension, bonne énergie et plaisir.', 'La grammaire physique de l’impulsion, du trajet et du point fixe.', 'Le souffle, le rythme, les dynamiques et les sept niveaux de tension.', 'L’expression physique du personnage, de l’émotion, de la comédie et du mélodrame.', 'L’imitation, la transposition et la transformation à travers les éléments, les matières et les atmosphères.', 'La vision centrale et périphérique, donner et recevoir, et le développement de la conscience d’ensemble.', 'Le travail de chœur, l’improvisation collective et le récit incarné.'],
 p2=['Au cœur de l’atelier : réapprendre à jouer et suspendre le jugement. Grâce à la pratique du cercle d’apprentissage, chacun apporte son expérience, ses connaissances et son imagination à la communauté créative. L’exploration physique se transforme peu à peu en moments de théâtre et en créations collectives.',
     'Les participants repartent avec un vocabulaire pratique pour le jeu, la création théâtrale, l’enseignement et la collaboration artistique, qui continuera de nourrir leur propre pratique.'],
 h5b='POUR QUI ?',
 who='Comédiens, danseurs, metteurs en scène, créateurs de théâtre, praticiens du mouvement, pédagogues et toute personne souhaitant approfondir sa compréhension de la créativité incarnée et du travail d’ensemble.',
 dt='Intervenant', role='Théâtre physique et théâtre d’ensemble',
 bio=['Pionnier international du théâtre physique, visuel, de création collective (devised), d’ensemble et appliqué, David Glass a travaillé dans environ 75 pays. Formé à l’École Jacques Lecoq à Paris, il nourrit sa pratique de ce qu’il a appris auprès de Jacques Lecoq, Étienne Decroux, Jerzy Grotowski et d’autres, et de décennies de théâtre avec des artistes et des communautés du monde entier.',
      'À partir de 1979, il a tourné dans le monde comme interprète solo, puis il a fondé en 1990 le David Glass Ensemble, compagnie pionnière du théâtre physique, de création collective et appliqué ; son adaptation de <i>Gormenghast</i> de Mervyn Peake compte parmi ses spectacles les plus connus. Interprète, metteur en scène, auteur et pédagogue, il enseigne dans des écoles d’art dramatique, des universités et des centres d’art.'],
 q=[('« David Glass est l’un des grands pédagogues de théâtre au monde. »', 'Mike Alfreds, metteur en scène'), ('« L’un de nos grands artistes-pédagogues. »', 'Mark Rylance, comédien')]),
'es': dict(
 lead='<b>David Glass</b>, pionero internacional del teatro físico y de ensamble que ha trabajado en unos 75 países, llega a Ankara tras sus talleres en Estambul. <b>Alchemy of the Extraordinary</b> destila casi 50 años de aprendizaje, creación y docencia: un taller intensivo y vivencial de dos días sobre el cuerpo, la imaginación y la creación colectiva.',
 sub='Alchemy of the Extraordinary · Teatro físico y teatro de ensamble',
 p=['<b>Alchemy of the Extraordinary</b> es la destilación de casi 50 años de aprendizaje, práctica creativa y docencia de David Glass en todo el mundo.',
    'En el corazón del teatro físico está la extraordinaria capacidad del cuerpo humano para expresar, imaginar y contar historias. En el corazón del ensamble está nuestra capacidad de estar presentes, escuchar, jugar y crear juntos.',
    'Este taller riguroso, muy práctico y lúdico explora la gramática fundamental del teatro físico y el desarrollo del ensamble, tanto intérprete como creador. Alternando la exploración individual y la colectiva, los participantes descubren lo íntimamente conectados que están los mundos físico, emocional e imaginativo del intérprete.'],
 h5a='EL TALLER EXPLORA:',
 li=['Presencia, conciencia, foco e intención.', 'Élan: buen contacto, buena suspensión, buena energía y placer.', 'La gramática física del impulso, el recorrido y el punto fijo.', 'Respiración, ritmo, dinámicas y los siete niveles de tensión.', 'La expresión física del personaje, la emoción, la comedia y el melodrama.', 'Imitación, traslación y transformación a través de elementos, texturas y atmósferas.', 'Visión central y periférica, dar y recibir, y el desarrollo de la conciencia de ensamble.', 'Trabajo de coro, improvisación colectiva y narración encarnada.'],
 p2=['En el centro del taller está volver a aprender a jugar y reducir el juicio. A través de la práctica del círculo de aprendizaje, cada participante aporta su experiencia, su conocimiento y su imaginación a la comunidad creativa. La exploración física se convierte poco a poco en momentos de teatro y en trabajo creado colectivamente.',
     'Los participantes se llevan un vocabulario práctico para la interpretación, la creación teatral, la docencia y la colaboración creativa que seguirá alimentando su propia práctica.'],
 h5b='¿PARA QUIÉN ES?',
 who='Actores, bailarines, directores, creadores teatrales, profesionales del movimiento, docentes y cualquier persona que quiera profundizar en la creatividad corporal y el trabajo de ensamble.',
 dt='Docente', role='Teatro físico y de ensamble',
 bio=['Pionero internacional del teatro físico, visual, de creación colectiva (devised), de ensamble y aplicado, David Glass ha trabajado en unos 75 países. Se formó en la Escuela Jacques Lecoq de París, y su práctica se nutre de lo que aprendió con Jacques Lecoq, Étienne Decroux, Jerzy Grotowski y otros, y de décadas haciendo teatro con artistas y comunidades de todo el mundo.',
      'Desde 1979 recorrió el mundo como intérprete solista, y en 1990 fundó el David Glass Ensemble, compañía pionera de teatro físico, de creación colectiva y aplicado; su adaptación de <i>Gormenghast</i> de Mervyn Peake está entre sus montajes más conocidos. Intérprete, director, autor y docente, enseña en escuelas de arte dramático, universidades y centros de arte.'],
 q=[('«David Glass es uno de los grandes maestros de teatro del mundo».', 'Mike Alfreds, director teatral'), ('«Uno de nuestros grandes artistas maestros».', 'Mark Rylance, actor')]),
'it': dict(
 lead='<b>David Glass</b>, pioniere internazionale del teatro fisico e d’ensemble che ha lavorato in circa 75 paesi, arriva ad Ankara dopo i suoi workshop a Istanbul. <b>Alchemy of the Extraordinary</b> distilla quasi 50 anni di studio, creazione e insegnamento: un workshop intensivo ed esperienziale di due giorni sul corpo, l’immaginazione e il creare insieme.',
 sub='Alchemy of the Extraordinary · Teatro fisico e teatro d’ensemble',
 p=['<b>Alchemy of the Extraordinary</b> è il distillato di quasi 50 anni di studio, pratica creativa e insegnamento di David Glass in tutto il mondo.',
    'Al cuore del teatro fisico c’è la straordinaria capacità del corpo umano di esprimere, immaginare e raccontare storie. Al cuore dell’ensemble c’è la nostra capacità di essere presenti, ascoltare, giocare e creare insieme.',
    'Questo workshop rigoroso, molto pratico e giocoso esplora la grammatica fondamentale del teatro fisico e lo sviluppo dell’ensemble, sia interpretativo sia generativo. Alternando esplorazione individuale e collettiva, i partecipanti scoprono quanto siano intimamente connessi i mondi fisico, emotivo e immaginativo dell’interprete.'],
 h5a='IL WORKSHOP ESPLORA:',
 li=['Presenza, consapevolezza, focus e intenzione.', 'Élan: buon contatto, buona sospensione, buona energia e piacere.', 'La grammatica fisica di impulso, percorso e punto fisso.', 'Respiro, ritmo, dinamiche e i sette livelli di tensione.', 'L’espressione fisica del personaggio, dell’emozione, della commedia e del melodramma.', 'Imitazione, trasposizione e trasformazione attraverso elementi, materie e atmosfere.', 'Visione centrale e periferica, dare e ricevere, e lo sviluppo della consapevolezza d’ensemble.', 'Lavoro corale, improvvisazione collettiva e narrazione incarnata.'],
 p2=['Al centro del workshop c’è il riapprendere a giocare e il sospendere il giudizio. Attraverso la pratica del cerchio di apprendimento, i partecipanti portano nella comunità creativa la propria esperienza, conoscenza e immaginazione. L’esplorazione fisica si trasforma gradualmente in momenti di teatro e in lavori creati collettivamente.',
     'I partecipanti escono con un vocabolario pratico per la recitazione, la creazione teatrale, l’insegnamento e la collaborazione creativa che continuerà ad alimentare la loro pratica.'],
 h5b='A CHI È RIVOLTO?',
 who='Attori, danzatori, registi, creatori teatrali, professionisti del movimento, educatori e chiunque desideri approfondire la creatività incarnata e il lavoro d’ensemble.',
 dt='Docente', role='Teatro fisico e d’ensemble',
 bio=['Pioniere internazionale del teatro fisico, visivo, di creazione collettiva (devised), d’ensemble e applicato, David Glass ha lavorato in circa 75 paesi. Si è formato alla Scuola Jacques Lecoq di Parigi, e la sua pratica si nutre di quanto appreso con Jacques Lecoq, Étienne Decroux, Jerzy Grotowski e altri, e di decenni di teatro con artisti e comunità in tutto il mondo.',
      'Dal 1979 ha girato il mondo come interprete solista e nel 1990 ha fondato il David Glass Ensemble, compagnia pionieristica di teatro fisico, devised e applicato; il suo adattamento di <i>Gormenghast</i> di Mervyn Peake è tra le produzioni più note. Interprete, regista, autore e insegnante, insegna in scuole di teatro, università e centri d’arte.'],
 q=[('«David Glass è uno dei grandi insegnanti di teatro al mondo.»', 'Mike Alfreds, regista teatrale'), ('«Uno dei nostri grandi artisti-insegnanti.»', 'Mark Rylance, attore')]),
'el': dict(
 lead='Ο <b>David Glass</b>, διεθνής πρωτοπόρος του σωματικού θεάτρου και του θεάτρου ensemble, που έχει εργαστεί σε περίπου 75 χώρες, έρχεται στην Άγκυρα μετά τα εργαστήριά του στην Κωνσταντινούπολη. Το <b>Alchemy of the Extraordinary</b> αποστάζει σχεδόν 50 χρόνια μάθησης, δημιουργίας και διδασκαλίας: ένα εντατικό, βιωματικό διήμερο εργαστήριο για το σώμα, τη φαντασία και τη συλλογική δημιουργία.',
 sub='Alchemy of the Extraordinary · Σωματικό θέατρο και θέατρο ensemble',
 p=['Το <b>Alchemy of the Extraordinary</b> είναι το απόσταγμα σχεδόν 50 χρόνων μάθησης, δημιουργικής πρακτικής και διδασκαλίας του David Glass σε όλο τον κόσμο.',
    'Στην καρδιά του σωματικού θεάτρου βρίσκεται η εξαιρετική ικανότητα του ανθρώπινου σώματος να εκφράζει, να φαντάζεται και να αφηγείται ιστορίες. Στην καρδιά του ensemble βρίσκεται η ικανότητά μας να είμαστε παρόντες, να ακούμε, να παίζουμε και να δημιουργούμε μαζί.',
    'Αυτό το απαιτητικό, έντονα πρακτικό και παιγνιώδες εργαστήριο εξερευνά τη βασική γραμματική του σωματικού θεάτρου και την ανάπτυξη του ensemble, τόσο ερμηνευτικού όσο και δημιουργικού. Περνώντας από την ατομική στη συλλογική εξερεύνηση, οι συμμετέχοντες ανακαλύπτουν πόσο στενά συνδέονται ο σωματικός, ο συναισθηματικός και ο φαντασιακός κόσμος του ερμηνευτή.'],
 h5a='ΤΟ ΕΡΓΑΣΤΗΡΙΟ ΕΞΕΡΕΥΝΑ:',
 li=['Παρουσία, επίγνωση, εστίαση και πρόθεση.', 'Élan (ορμή): καλή επαφή, καλή αιώρηση, καλή ενέργεια και απόλαυση.', 'Τη σωματική γραμματική της ώθησης, της διαδρομής και του σταθερού σημείου.', 'Αναπνοή, ρυθμό, δυναμικές και τα επτά επίπεδα έντασης.', 'Τη σωματική έκφραση του χαρακτήρα, του συναισθήματος, της κωμωδίας και του μελοδράματος.', 'Μίμηση, μεταφορά και μεταμόρφωση μέσα από στοιχεία, υφές και ατμόσφαιρες.', 'Κεντρική και περιφερειακή όραση, δούναι και λαβείν, και την ανάπτυξη της αίσθησης του ensemble.', 'Δουλειά χορού, συλλογικό αυτοσχεδιασμό και ενσώματη αφήγηση.'],
 p2=['Στο κέντρο του εργαστηρίου βρίσκεται το να ξαναμάθουμε να παίζουμε και να μειώσουμε την κριτική. Μέσα από την πρακτική του κύκλου μάθησης, οι συμμετέχοντες φέρνουν στη δημιουργική κοινότητα τη δική τους εμπειρία, γνώση και φαντασία. Η σωματική εξερεύνηση εξελίσσεται σταδιακά σε θεατρικές στιγμές και σε έργα που δημιουργούνται συλλογικά.',
     'Οι συμμετέχοντες φεύγουν με ένα πρακτικό λεξιλόγιο για την ερμηνεία, τη θεατρική δημιουργία, τη διδασκαλία και τη δημιουργική συνεργασία, που θα συνεχίσει να τροφοδοτεί τη δική τους πρακτική.'],
 h5b='ΣΕ ΠΟΙΟΥΣ ΑΠΕΥΘΥΝΕΤΑΙ;',
 who='Σε ηθοποιούς, χορευτές, σκηνοθέτες, δημιουργούς θεάτρου, επαγγελματίες της κίνησης, εκπαιδευτικούς και σε όποιον θέλει να εμβαθύνει στην ενσώματη δημιουργικότητα και στη δουλειά ensemble.',
 dt='Εκπαιδευτής', role='Σωματικό θέατρο και θέατρο ensemble',
 bio=['Διεθνής πρωτοπόρος του σωματικού, εικαστικού, συλλογικά δημιουργημένου (devised), ensemble και εφαρμοσμένου θεάτρου, ο David Glass έχει εργαστεί σε περίπου 75 χώρες. Εκπαιδεύτηκε στη Σχολή Jacques Lecoq στο Παρίσι, και η πρακτική του τρέφεται από όσα έμαθε κοντά στους Jacques Lecoq, Étienne Decroux, Jerzy Grotowski και άλλους, καθώς και από δεκαετίες θεατρικής δουλειάς με καλλιτέχνες και κοινότητες σε όλο τον κόσμο.',
      'Από το 1979 περιόδευσε στον κόσμο ως σολίστ ερμηνευτής και το 1990 ίδρυσε το David Glass Ensemble, πρωτοποριακή ομάδα σωματικού, devised και εφαρμοσμένου θεάτρου· η διασκευή του <i>Gormenghast</i> του Mervyn Peake είναι από τις πιο γνωστές παραγωγές της. Ερμηνευτής, σκηνοθέτης, συγγραφέας και δάσκαλος, διδάσκει σε δραματικές σχολές, πανεπιστήμια και κέντρα τεχνών.'],
 q=[('«Ο David Glass είναι ένας από τους μεγάλους δασκάλους θεάτρου στον κόσμο.»', 'Mike Alfreds, σκηνοθέτης θεάτρου'), ('«Ένας από τους μεγάλους καλλιτέχνες-δασκάλους μας.»', 'Mark Rylance, ηθοποιός')]),
}
CSS = '<style id="gtut-css">.gtut{margin:28px 0 8px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}.gtut h2{grid-column:1/-1;margin:0 0 2px}.gtut article{border:2px solid #000;border-radius:18px;padding:18px 20px;background:#fff}.gtut b{display:block;font:700 22px/1.1 "Trim Web",Gilroy,Arial,sans-serif}.gtut article p b{display:inline;font:inherit;font-weight:700}.gtut i{display:inline-block;margin:6px 0 10px;font:800 12px Gilroy,Arial,sans-serif;font-style:normal;letter-spacing:.06em;text-transform:uppercase;color:#E4452F}.gtut p{margin:0;font-size:15px;line-height:1.55}.gtut p+p{margin-top:10px}.gtut b+p{margin-top:10px}</style>'
QCSS = '<style id="gq-css">.gtut p i{display:inline;margin:0;font:inherit;font-style:italic;letter-spacing:0;text-transform:none;color:inherit}.gtut blockquote{margin:12px 0 0;padding:0 0 0 12px;border-left:3px solid #E4452F;font-size:15px;line-height:1.5}.gtut blockquote small{display:block;margin-top:2px;font-size:13px;color:#555}</style>'
for l, t in L.items():
    p = R / ('' if l == 'tr' else l + '/') / 'program/glass-2027-03/index.html'; s = p.read_text()
    if 'class="iabout"' in s: print('skip', l); continue
    about = f'<div class="iabout"><h4>{H4[l]}</h4>' + ''.join(f'<p>{x}</p>' for x in t['p']) + f'<h5>{t["h5a"]}</h5><ul>' + ''.join(f'<li>{x}</li>' for x in t['li']) + '</ul>' + ''.join(f'<p>{x}</p>' for x in t['p2']) + f'<h5>{t["h5b"]}</h5><p>{t["who"]}</p></div>\n        '
    a = '<div class="season"><div class="info">\n        \n        <div class="iside">'
    assert s.count(a) == 1, l
    s = s.replace(a, '<div class="season"><div class="info">\n        ' + about + '<div class="iside">')
    s = re.sub(r'\s*<p class="isoon">.*?</p>', '', s, count=1, flags=re.S)
    team = '<div class="iteam"><button type="button" class="igimg itut" data-full="img/p/david-glass.jpg" aria-label="David Glass"><img decoding="async" src="img/p/david-glass.jpg" alt="David Glass" loading="lazy" width="600" height="800"><span><b>David Glass</b></span></button></div>'
    s = s.replace('<div class="iside"><dl class="ifacts">', '<div class="iside">' + team + '<dl class="ifacts">', 1)
    card = f'<section class="gtut" aria-label="{t["dt"]}"><h2>{t["dt"]}</h2><article><b>David Glass</b><i>{t["role"]}</i>' + ''.join(f'<p>{x}</p>' for x in t['bio']) + ''.join(f'<blockquote>{q}<small>{w}</small></blockquote>' for q, w in t['q']) + '</article></section>'
    j = s.find('</dl>', s.find('<dl class="ifacts">')) + 5; s = s[:j] + card + s[j:]
    s = re.sub(r'<p class="pglead">.*?</p>', f'<p class="pglead">{t["lead"]}</p>', s, count=1, flags=re.S)
    if 'id="gtut-css"' not in s: s = s.replace('</head>', CSS + '</head>', 1)
    s = s.replace('</head>', QCSS + '</head>', 1)
    p.write_text(s); print('ok', l)

# Açıklama (meta / og / JSON-LD): eski "program detayları çok yakında" metni yeni girişle değiştirilir.
import html as _h
for l, t in L.items():
    p = R / ('' if l == 'tr' else l + '/') / 'program/glass-2027-03/index.html'; s = p.read_text()
    m = re.search(r'<meta name="description" content="([^"]*)"', s)
    old = m.group(1); new = re.sub(r'<[^>]+>', '', t['lead']).replace('"', '')
    if old == new: continue
    n = s.count(old); s = s.replace(old, new)
    oldu = _h.unescape(old)
    if oldu != old: n += s.count(oldu); s = s.replace(oldu, new)
    p.write_text(s); print('desc', l, n)
