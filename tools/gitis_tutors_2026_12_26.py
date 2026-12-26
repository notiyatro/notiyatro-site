# GITIS eğitmenleri: Anna Trifonova (12–17 yaş) ve Mikhail Chumachenko (18+). Kısa özgeçmişler CV'lerden. 8 dil, idempotent.
import re, pathlib
R = pathlib.Path('/home/claude/notiyatro-site')
T = {
 '': ('Eğitmenler', 'GITIS International eğitmenleri', 'Anna Trifonova (12–17 yaş) · Mikhail Chumachenko (18+)', '12–17 yaş grubu', '18+ grubu',
      "GITIS’te kıdemli öğretim görevlisi; oyunculuk ve yönetmenlik dersleri veriyor. GITIS Yönetmenlik Bölümü’nden (L. E. Heifetz Atölyesi, 1997) mezun oldu ve o günden bu yana GITIS’te ders veriyor. Nijniy Novgorod, Novosibirsk, Omsk, Tallinn ve Moskova’daki tiyatrolarda oyunlar sahneledi.",
      "GITIS mezunu (M. O. Knebel sınıfı, 1989). GITIS Yönetmenlik Fakültesi’nde dekanlık (1993–1995) ve Tallinn Rus Drama Tiyatrosu’nda sanat yönetmenliği (2006–2008) yaptı; 2014’ten bu yana Drozdov “Koleso” Tiyatrosu’nun sanat yönetmeni. Yönetmenlik ve oyunculuk dersleri, seminerler ve ustalık sınıfları veriyor."),
 'en/': ('Tutors', 'GITIS International tutors', 'Anna Trifonova (ages 12–17) · Mikhail Chumachenko (18+)', 'Ages 12–17 group', '18+ group',
      "Senior lecturer at GITIS, teaching acting and directing. She graduated from the GITIS Directing Department (L. E. Heifetz’s workshop, 1997) and has taught at GITIS ever since. She has staged productions at theatres in Nizhny Novgorod, Novosibirsk, Omsk, Tallinn and Moscow.",
      "GITIS graduate (M. O. Knebel’s class, 1989). Dean of the GITIS Faculty of Directing (1993–1995) and Artistic Director of the Russian Drama Theatre in Tallinn (2006–2008); Artistic Director of the Drozdov “Koleso” Theatre since 2014. He teaches directing and acting and leads seminars and masterclasses."),
 'de/': ('Dozenten', 'Dozenten von GITIS International', 'Anna Trifonova (12–17 Jahre) · Mikhail Chumachenko (18+)', 'Gruppe 12–17 Jahre', 'Gruppe 18+',
      "Oberdozentin an der GITIS für Schauspiel und Regie. Sie absolvierte die Regieabteilung der GITIS (Klasse L. E. Heifetz, 1997) und unterrichtet seitdem dort. Inszenierungen an Theatern in Nischni Nowgorod, Nowosibirsk, Omsk, Tallinn und Moskau.",
      "GITIS-Absolvent (Klasse M. O. Knebel, 1989). Dekan der Regiefakultät der GITIS (1993–1995) und künstlerischer Leiter des Russischen Dramatheaters Tallinn (2006–2008); seit 2014 künstlerischer Leiter des Drosdow-Theaters „Koleso“. Er unterrichtet Regie und Schauspiel und leitet Seminare und Meisterklassen."),
 'ru/': ('Педагоги', 'Педагоги GITIS International', 'Анна Трифонова (12–17 лет) · Михаил Чумаченко (18+)', 'Группа 12–17 лет', 'Группа 18+',
      "Старший преподаватель ГИТИСа, преподаёт актёрское мастерство и режиссуру. Окончила режиссёрский факультет ГИТИСа (мастерская Л. Е. Хейфеца, 1997) и с тех пор преподаёт в ГИТИСе. Ставила спектакли в театрах Нижнего Новгорода, Новосибирска, Омска, Таллина и Москвы.",
      "Выпускник ГИТИСа (курс М. О. Кнебель, 1989). Декан режиссёрского факультета ГИТИСа (1993–1995), художественный руководитель Русского театра Эстонии в Таллине (2006–2008); с 2014 года — художественный руководитель театра «Колесо» им. Г. Б. Дроздова. Преподаёт режиссуру и актёрское мастерство, ведёт семинары и мастер-классы."),
 'fr/': ('Intervenants', 'Formateurs de GITIS International', 'Anna Trifonova (12–17 ans) · Mikhail Chumachenko (18+)', 'Groupe 12–17 ans', 'Groupe 18+',
      "Maître de conférences au GITIS, où elle enseigne le jeu et la mise en scène. Diplômée du département de mise en scène du GITIS (atelier de L. E. Heifetz, 1997), elle y enseigne depuis. Elle a monté des spectacles dans des théâtres de Nijni Novgorod, Novossibirsk, Omsk, Tallinn et Moscou.",
      "Diplômé du GITIS (classe de M. O. Knebel, 1989). Doyen de la faculté de mise en scène du GITIS (1993–1995) et directeur artistique du Théâtre dramatique russe de Tallinn (2006–2008) ; directeur artistique du théâtre « Koleso » Drozdov depuis 2014. Il enseigne la mise en scène et le jeu, et anime séminaires et masterclasses."),
 'es/': ('Docentes', 'Docentes de GITIS International', 'Anna Trifonova (12–17 años) · Mikhail Chumachenko (18+)', 'Grupo de 12–17 años', 'Grupo 18+',
      "Profesora titular del GITIS, donde enseña interpretación y dirección. Se graduó en el Departamento de Dirección del GITIS (taller de L. E. Heifetz, 1997) y enseña allí desde entonces. Ha dirigido montajes en teatros de Nizhni Nóvgorod, Novosibirsk, Omsk, Tallin y Moscú.",
      "Graduado del GITIS (clase de M. O. Knebel, 1989). Decano de la Facultad de Dirección del GITIS (1993–1995) y director artístico del Teatro Dramático Ruso de Tallin (2006–2008); director artístico del Teatro «Koleso» Drozdov desde 2014. Enseña dirección e interpretación e imparte seminarios y clases magistrales."),
 'it/': ('Docenti', 'Docenti di GITIS International', 'Anna Trifonova (12–17 anni) · Mikhail Chumachenko (18+)', 'Gruppo 12–17 anni', 'Gruppo 18+',
      "Docente senior al GITIS, dove insegna recitazione e regia. Si è diplomata al Dipartimento di Regia del GITIS (laboratorio di L. E. Heifetz, 1997) e da allora insegna al GITIS. Ha firmato regie in teatri di Nižnij Novgorod, Novosibirsk, Omsk, Tallinn e Mosca.",
      "Diplomato al GITIS (classe di M. O. Knebel, 1989). Preside della Facoltà di Regia del GITIS (1993–1995) e direttore artistico del Teatro drammatico russo di Tallinn (2006–2008); dal 2014 direttore artistico del Teatro «Koleso» Drozdov. Insegna regia e recitazione e tiene seminari e masterclass."),
 'el/': ('Διδάσκοντες', 'Εκπαιδευτές του GITIS International', 'Anna Trifonova (12–17 ετών) · Mikhail Chumachenko (18+)', 'Ομάδα 12–17 ετών', 'Ομάδα 18+',
      "Ανώτερη λέκτορας στο GITIS, όπου διδάσκει υποκριτική και σκηνοθεσία. Αποφοίτησε από το Τμήμα Σκηνοθεσίας του GITIS (εργαστήριο του L. E. Heifetz, 1997) και διδάσκει εκεί από τότε. Έχει σκηνοθετήσει παραστάσεις σε θέατρα του Νίζνι Νόβγκοροντ, του Νοβοσιμπίρσκ, του Ομσκ, του Ταλίν και της Μόσχας.",
      "Απόφοιτος του GITIS (τάξη της M. O. Knebel, 1989). Κοσμήτορας της Σχολής Σκηνοθεσίας του GITIS (1993–1995) και καλλιτεχνικός διευθυντής του Ρωσικού Δραματικού Θεάτρου του Ταλίν (2006–2008)· από το 2014 καλλιτεχνικός διευθυντής του θεάτρου «Koleso» Drozdov. Διδάσκει σκηνοθεσία και υποκριτική και οργανώνει σεμινάρια και masterclasses."),
}
CSS = '<style id="gtut-css">.gtut{margin:28px 0 8px;display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}.gtut h2{grid-column:1/-1;margin:0 0 2px}.gtut article{border:2px solid #000;border-radius:18px;padding:18px 20px;background:#fff}.gtut b{display:block;font:700 22px/1.1 "Trim Web",Gilroy,Arial,sans-serif}.gtut i{display:inline-block;margin:6px 0 10px;font:800 12px Gilroy,Arial,sans-serif;font-style:normal;letter-spacing:.06em;text-transform:uppercase;color:#E4452F}.gtut p{margin:0;font-size:15px;line-height:1.55}</style>'
for l, (dt, olddd, newdd, g1, g2, b1, b2) in T.items():
    p = R / f'{l}program/gitis-2027-02/index.html'; s = p.read_text()
    if 'class="gtut"' in s: print('skip', l); continue
    a = f'<dt>{dt}</dt><dd>{olddd}</dd>'; assert s.count(a) == 1, (l, s.count(a))
    s = s.replace(a, f'<dt>{dt}</dt><dd>{newdd}</dd>')
    i = s.find('</dl>', s.find(f'<dt>{dt}</dt>')) + 5
    an = 'Анна Трифонова' if l == 'ru/' else 'Anna Trifonova'; mn = 'Михаил Чумаченко' if l == 'ru/' else 'Mikhail Chumachenko'
    blk = f'<section class="gtut" aria-label="{dt}"><h2>{dt}</h2><article><b>{an}</b><i>{g1}</i><p>{b1}</p></article><article><b>{mn}</b><i>{g2}</i><p>{b2}</p></article></section>'
    s = s[:i] + blk + s[i:]
    s = s.replace('</head>', CSS + '</head>', 1)
    p.write_text(s); print('ok', l or 'tr')
