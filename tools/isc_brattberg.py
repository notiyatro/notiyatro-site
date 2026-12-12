# Tek seferlik güncelleme (13 Aralık 2026): ISC Winter Edition'a Fredrik Brattberg (yazarlık atölyesi) ve yeni kontenjan (40).
# Kaynak dosyaları günceller: i18n/isc_about.py, season_tr.txt, season_en.txt, make_workshops.py, i18n/tx_x.py (çeviri girdileri).
import importlib.util, json, re
from pathlib import Path
B = Path('/home/claude/build')
L6 = ['de', 'ru', 'fr', 'es', 'it', 'el']

INTRO = {
'tr': 'Dünya tiyatrosundan üç usta, ilk kez aynı programda. **International Stage Camp**, beşinci edisyonunda **Max Webster**, **Giles Terera** ve **Fredrik Brattberg**’i Narköy’ün ormanlarla çevrili sessiz vadisinde, sahneye tutkuyla bağlı katılımcılarla buluşturuyor. NO ve Vajra Theatre organizasyonuyla 28–31 Ocak 2027’de gerçekleşecek bu dört gün, şehrin temposundan uzakta yalnızca sahneye, üretime ve ustalarla birebir çalışmaya ayrıldı.',
'en': 'Three masters of world theatre, together in one programme for the first time. In its fifth edition, **International Stage Camp** brings **Max Webster**, **Giles Terera** and **Fredrik Brattberg** to the quiet, forested valley of Narköy to work with participants who share a passion for the stage. Organised by NO and Vajra Theatre on 28–31 January 2027, these four days are set apart from the pace of the city and devoted entirely to the stage, to making work and to working closely with masters of their craft.',
'de': 'Drei Meister des Welttheaters, erstmals gemeinsam in einem Programm. In seiner fünften Ausgabe bringt das **International Stage Camp** **Max Webster**, **Giles Terera** und **Fredrik Brattberg** in das stille, bewaldete Tal von Narköy, wo sie mit Teilnehmenden arbeiten, die die Leidenschaft für die Bühne teilen. Organisiert von NO und Vajra Theatre, sind diese vier Tage vom 28. bis 31. Januar 2027 fern vom Tempo der Stadt ganz der Bühne, dem künstlerischen Schaffen und der direkten Arbeit mit Meistern ihres Fachs gewidmet.',
'ru': 'Три мастера мирового театра — впервые в одной программе. В своём пятом выпуске **International Stage Camp** приглашает **Макса Вебстера**, **Джайлса Терреру** и **Фредрика Браттберга** в тихую лесную долину Narköy, чтобы работать с участниками, которых объединяет страсть к сцене. Эти четыре дня, 28–31 января 2027 года, организованные NO и Vajra Theatre, проходят вдали от городского ритма и целиком посвящены сцене, творчеству и работе бок о бок с мастерами своего дела.',
'fr': 'Trois maîtres du théâtre mondial, réunis pour la première fois dans un même programme. Pour sa cinquième édition, **International Stage Camp** accueille **Max Webster**, **Giles Terera** et **Fredrik Brattberg** dans la vallée boisée et paisible de Narköy, aux côtés de participants qui partagent la même passion pour la scène. Organisés par NO et Vajra Theatre du 28 au 31 janvier 2027, ces quatre jours, loin du rythme de la ville, sont entièrement consacrés à la scène, à la création et au travail au plus près de maîtres de leur art.',
'es': 'Tres maestros del teatro mundial, juntos por primera vez en un mismo programa. En su quinta edición, **International Stage Camp** lleva a **Max Webster**, **Giles Terera** y **Fredrik Brattberg** al tranquilo valle boscoso de Narköy para trabajar con participantes que comparten la pasión por el escenario. Organizados por NO y Vajra Theatre del 28 al 31 de enero de 2027, estos cuatro días, lejos del ritmo de la ciudad, están dedicados por completo al escenario, a la creación y al trabajo de cerca con maestros de su oficio.',
'it': 'Tre maestri del teatro mondiale, insieme per la prima volta in un unico programma. Nella sua quinta edizione, **International Stage Camp** porta **Max Webster**, **Giles Terera** e **Fredrik Brattberg** nella tranquilla valle boscosa di Narköy, a lavorare con partecipanti che condividono la passione per il palcoscenico. Organizzati da NO e Vajra Theatre dal 28 al 31 gennaio 2027, questi quattro giorni, lontani dai ritmi della città, sono dedicati interamente alla scena, alla creazione e al lavoro a stretto contatto con maestri del loro mestiere.',
'el': 'Τρεις μάστορες του παγκόσμιου θεάτρου, για πρώτη φορά μαζί στο ίδιο πρόγραμμα. Στην πέμπτη του έκδοση, το **International Stage Camp** φέρνει τον **Max Webster**, τον **Giles Terera** και τον **Fredrik Brattberg** στην ήσυχη, δασωμένη κοιλάδα του Narköy, για να δουλέψουν με συμμετέχοντες που μοιράζονται το πάθος για τη σκηνή. Με τη διοργάνωση του NO και του Vajra Theatre, στις 28–31 Ιανουαρίου 2027, αυτές οι τέσσερις μέρες, μακριά από τους ρυθμούς της πόλης, είναι αφιερωμένες αποκλειστικά στη σκηνή, στη δημιουργία και στη δουλειά από κοντά με μάστορες της τέχνης τους.',
}
SECTION = {
'tr': '## FREDRIK BRATTBERG · YAZARLIK ATÖLYESİ\n\n**Fredrik Brattberg**, 1978 doğumlu Norveçli oyun yazarı ve besteci. 2012’de The Returning (Tilbakekomstene) ile Norveç İbsen Ödülü’nü, ardından Ferdinand Vaněk Ödülü’nü kazandı. Oyunları yaklaşık yirmi dile çevrildi; Schauspiel Frankfurt ve Théâtre du Rond-Point gibi sahneler başta olmak üzere dünyanın dört bir yanında sahneleniyor. Kampta oyun yazarları ve yazar adaylarından oluşan küçük bir grupla çalışacak.\n\n- Yazım sürecine dair belirli bir teknik ve yaklaşım\n- Üzerinde çalıştığın bir oyunu geliştirmek ya da atölyede yeni bir oyuna başlamak',
'en': '## FREDRIK BRATTBERG · PLAYWRITING WORKSHOP\n\n**Fredrik Brattberg**, born in 1978, is a Norwegian playwright and composer. He won the Norwegian Ibsen Award in 2012 for The Returning (Tilbakekomstene), and later the Ferdinand Vaněk Prize. His plays have been translated into around twenty languages and staged around the world, at theatres including Schauspiel Frankfurt and the Théâtre du Rond-Point. At the camp he will work with a small group of playwrights and aspiring playwrights.\n\n- A specific technique and approach to the writing process\n- Developing a play you are already working on, or starting a new one during the workshop',
'de': '## FREDRIK BRATTBERG · WORKSHOP SZENISCHES SCHREIBEN\n\n**Fredrik Brattberg**, geboren 1978, ist ein norwegischer Dramatiker und Komponist. 2012 erhielt er für Die Rückkehr (Tilbakekomstene) den norwegischen Ibsen-Preis, später den Ferdinand-Vaněk-Preis. Seine Stücke wurden in rund zwanzig Sprachen übersetzt und weltweit gespielt, unter anderem am Schauspiel Frankfurt und am Théâtre du Rond-Point. Im Camp arbeitet er mit einer kleinen Gruppe von Autorinnen und Autoren sowie angehenden Dramatikerinnen und Dramatikern.\n\n- Eine bestimmte Technik und Herangehensweise an den Schreibprozess\n- Ein Stück weiterentwickeln, an dem du bereits arbeitest, oder im Workshop ein neues beginnen',
'ru': '## ФРЕДРИК БРАТТБЕРГ · МАСТЕР-КЛАСС ПО ДРАМАТУРГИИ\n\n**Фредрик Браттберг** (род. 1978) — норвежский драматург и композитор. В 2012 году получил норвежскую Ибсеновскую премию за пьесу «Возвращения» (Tilbakekomstene), позднее — премию Фердинанда Ванека. Его пьесы переведены примерно на двадцать языков и идут по всему миру, в том числе в Schauspiel Frankfurt и Théâtre du Rond-Point. В лагере он будет работать с небольшой группой драматургов и начинающих авторов.\n\n- Определённая техника и подход к процессу письма\n- Развитие пьесы, над которой вы уже работаете, или начало новой во время мастер-класса',
'fr': '## FREDRIK BRATTBERG · ATELIER D’ÉCRITURE DRAMATIQUE\n\n**Fredrik Brattberg**, né en 1978, est un dramaturge et compositeur norvégien. Il a reçu le prix Ibsen norvégien en 2012 pour Les Retours (Tilbakekomstene), puis le prix Ferdinand Vaněk. Ses pièces ont été traduites dans une vingtaine de langues et jouées dans le monde entier, notamment au Schauspiel Frankfurt et au Théâtre du Rond-Point. Au stage, il travaillera avec un petit groupe d’auteurs et d’autrices de théâtre, confirmés ou en devenir.\n\n- Une technique et une approche précises du processus d’écriture\n- Développer une pièce déjà en cours, ou en commencer une nouvelle pendant l’atelier',
'es': '## FREDRIK BRATTBERG · TALLER DE DRAMATURGIA\n\n**Fredrik Brattberg**, nacido en 1978, es un dramaturgo y compositor noruego. En 2012 recibió el Premio Ibsen noruego por Los regresos (Tilbakekomstene) y, más tarde, el Premio Ferdinand Vaněk. Sus obras se han traducido a unos veinte idiomas y se representan en todo el mundo, en teatros como el Schauspiel Frankfurt y el Théâtre du Rond-Point. En el campamento trabajará con un grupo reducido de dramaturgos y aspirantes a dramaturgos.\n\n- Una técnica y un enfoque concretos del proceso de escritura\n- Desarrollar una obra en la que ya estés trabajando o empezar una nueva durante el taller',
'it': '## FREDRIK BRATTBERG · WORKSHOP DI DRAMMATURGIA\n\n**Fredrik Brattberg**, nato nel 1978, è un drammaturgo e compositore norvegese. Nel 2012 ha vinto il Premio Ibsen norvegese con I ritorni (Tilbakekomstene) e, in seguito, il Premio Ferdinand Vaněk. Le sue opere sono state tradotte in una ventina di lingue e messe in scena in tutto il mondo, in teatri come lo Schauspiel Frankfurt e il Théâtre du Rond-Point. Al campus lavorerà con un piccolo gruppo di drammaturghi e aspiranti drammaturghi.\n\n- Una tecnica e un approccio precisi al processo di scrittura\n- Sviluppare un testo su cui stai già lavorando o iniziarne uno nuovo durante il workshop',
'el': '## FREDRIK BRATTBERG · ΕΡΓΑΣΤΗΡΙΟ ΘΕΑΤΡΙΚΗΣ ΓΡΑΦΗΣ\n\nΟ **Fredrik Brattberg**, γεννημένος το 1978, είναι Νορβηγός θεατρικός συγγραφέας και συνθέτης. Το 2012 τιμήθηκε με το νορβηγικό Βραβείο Ίψεν για το έργο Οι επιστροφές (Tilbakekomstene) και αργότερα με το Βραβείο Ferdinand Vaněk. Τα έργα του έχουν μεταφραστεί σε περίπου είκοσι γλώσσες και ανεβαίνουν σε όλο τον κόσμο, σε θέατρα όπως το Schauspiel Frankfurt και το Théâtre du Rond-Point. Στην κατασκήνωση θα δουλέψει με μια μικρή ομάδα θεατρικών συγγραφέων και υποψήφιων συγγραφέων.\n\n- Μια συγκεκριμένη τεχνική και προσέγγιση στη διαδικασία της γραφής\n- Ανάπτυξη ενός έργου που ήδη γράφεις ή αρχή ενός νέου μέσα στο εργαστήριο',
}
B1 = {  # "Neden bu kamp" 1. madde
'tr': '- **Üç usta, tek programda:** Max Webster, Giles Terera ve Fredrik Brattberg ile aynı kampta çalışma fırsatı.',
'en': '- **Three masters, one programme:** the chance to work at the same camp as Max Webster, Giles Terera and Fredrik Brattberg.',
'de': '- **Drei Meister, ein Programm:** die Gelegenheit, im selben Camp wie Max Webster, Giles Terera und Fredrik Brattberg zu arbeiten.',
'ru': '- **Три мастера, одна программа:** возможность работать в одном лагере с Максом Вебстером, Джайлсом Террерой и Фредриком Браттбергом.',
'fr': '- **Trois maîtres, un seul programme :** l’occasion de travailler dans le même stage que Max Webster, Giles Terera et Fredrik Brattberg.',
'es': '- **Tres maestros, un solo programa:** la oportunidad de trabajar en el mismo campamento con Max Webster, Giles Terera y Fredrik Brattberg.',
'it': '- **Tre maestri, un solo programma:** l’occasione di lavorare nello stesso campus con Max Webster, Giles Terera e Fredrik Brattberg.',
'el': '- **Τρεις μάστορες, ένα πρόγραμμα:** η ευκαιρία να δουλέψεις στην ίδια κατασκήνωση με τον Max Webster, τον Giles Terera και τον Fredrik Brattberg.',
}
B2 = {
'tr': '- **Kendi alanına odaklan:** Her katılımcı oyunculuk, yönetmenlik ya da yazarlık atölyesinden birine katılır ve dört gün boyunca o ustayla çalışır.',
'en': '- **Focus on your own field:** each participant joins the acting, directing or playwriting workshop and works with that master for all four days.',
'de': '- **Konzentration auf das eigene Fach:** Jede Person nimmt am Schauspiel-, Regie- oder Schreib-Workshop teil und arbeitet alle vier Tage mit diesem Meister.',
'ru': '- **Сосредоточьтесь на своём:** каждый участник выбирает мастер-класс по актёрскому мастерству, режиссуре или драматургии и все четыре дня работает с этим мастером.',
'fr': '- **Concentrez-vous sur votre domaine :** chaque participant rejoint l’atelier de jeu, de mise en scène ou d’écriture et travaille avec ce maître pendant les quatre jours.',
'es': '- **Céntrate en tu campo:** cada participante se une al taller de interpretación, dirección o dramaturgia y trabaja con ese maestro durante los cuatro días.',
'it': '- **Concentrati sul tuo ambito:** ogni partecipante segue il workshop di recitazione, regia o drammaturgia e lavora con quel maestro per tutti e quattro i giorni.',
'el': '- **Εστίασε στο πεδίο σου:** κάθε συμμετέχων παρακολουθεί το εργαστήριο υποκριτικής, σκηνοθεσίας ή γραφής και δουλεύει και τις τέσσερις μέρες με αυτόν τον μάστορα.',
}
P = {
'tr': 'Dünya tiyatrosundan üç usta aynı kampta: West End’de 5 Olivier, Broadway’de 3 Tony Ödülü kazanan Life of Pi’ın yönetmeni **Max Webster** ile yönetmenlik; Hamilton’daki Aaron Burr rolüyle Olivier Ödülü sahibi **Giles Terera** ile oyunculuk; İbsen Ödüllü Norveçli oyun yazarı **Fredrik Brattberg** ile yazarlık atölyeleri International Stage Camp’ta!',
'en': 'Three masters of world theatre at one camp: directing with **Max Webster**, director of Life of Pi (5 Olivier Awards in the West End, 3 Tony Awards on Broadway); acting with Olivier Award winner **Giles Terera**, Aaron Burr in Hamilton; and playwriting with Ibsen Award-winning Norwegian playwright **Fredrik Brattberg**, all at International Stage Camp!',
'de': 'Drei Meister des Welttheaters in einem Camp: Regie mit **Max Webster**, Regisseur von Life of Pi (5 Olivier Awards im West End, 3 Tony Awards am Broadway); Schauspiel mit Olivier-Preisträger **Giles Terera**, Aaron Burr in Hamilton; und szenisches Schreiben mit dem Ibsen-Preisträger und norwegischen Dramatiker **Fredrik Brattberg**, alles beim International Stage Camp!',
'ru': 'Три мастера мирового театра в одном лагере: режиссура с **Максом Вебстером**, постановщиком «Жизни Пи» (5 премий Olivier в Вест-Энде, 3 премии «Тони» на Бродвее); актёрское мастерство с лауреатом премии Olivier **Джайлсом Террерой**, Аароном Бёрром в «Гамильтоне»; и драматургия с лауреатом Ибсеновской премии, норвежским драматургом **Фредриком Браттбергом** — всё это на International Stage Camp!',
'fr': 'Trois maîtres du théâtre mondial dans un même stage : la mise en scène avec **Max Webster**, metteur en scène de Life of Pi (5 Olivier Awards dans le West End, 3 Tony Awards à Broadway) ; le jeu avec **Giles Terera**, lauréat d’un Olivier Award, Aaron Burr dans Hamilton ; et l’écriture avec **Fredrik Brattberg**, dramaturge norvégien lauréat du prix Ibsen, à International Stage Camp !',
'es': 'Tres maestros del teatro mundial en un mismo campamento: dirección con **Max Webster**, director de Life of Pi (5 premios Olivier en el West End, 3 premios Tony en Broadway); interpretación con **Giles Terera**, ganador del premio Olivier, Aaron Burr en Hamilton; y dramaturgia con **Fredrik Brattberg**, dramaturgo noruego ganador del Premio Ibsen, ¡todo en International Stage Camp!',
'it': 'Tre maestri del teatro mondiale in un unico campus: regia con **Max Webster**, regista di Life of Pi (5 Olivier Awards nel West End, 3 Tony Awards a Broadway); recitazione con **Giles Terera**, vincitore dell’Olivier Award, Aaron Burr in Hamilton; e drammaturgia con **Fredrik Brattberg**, drammaturgo norvegese vincitore del Premio Ibsen, tutto all’International Stage Camp!',
'el': 'Τρεις μάστορες του παγκόσμιου θεάτρου στην ίδια κατασκήνωση: σκηνοθεσία με τον **Max Webster**, σκηνοθέτη του Life of Pi (5 βραβεία Olivier στο West End, 3 βραβεία Tony στο Broadway)· υποκριτική με τον βραβευμένο με Olivier **Giles Terera**, τον Aaron Burr του Hamilton· και θεατρική γραφή με τον βραβευμένο με το Βραβείο Ίψεν Νορβηγό συγγραφέα **Fredrik Brattberg**, όλα στο International Stage Camp!',
}
TUT = {'tr': 'Max Webster (yönetmenlik), Giles Terera (oyunculuk), Fredrik Brattberg (yazarlık)', 'en': 'Max Webster (directing), Giles Terera (acting), Fredrik Brattberg (playwriting)',
       'de': 'Max Webster (Regie), Giles Terera (Schauspiel), Fredrik Brattberg (Szenisches Schreiben)', 'ru': 'Макс Вебстер (режиссура), Джайлс Террера (актёрское мастерство), Фредрик Браттберг (драматургия)',
       'fr': 'Max Webster (mise en scène), Giles Terera (jeu), Fredrik Brattberg (écriture)', 'es': 'Max Webster (dirección), Giles Terera (interpretación), Fredrik Brattberg (dramaturgia)',
       'it': 'Max Webster (regia), Giles Terera (recitazione), Fredrik Brattberg (drammaturgia)', 'el': 'Max Webster (σκηνοθεσία), Giles Terera (υποκριτική), Fredrik Brattberg (θεατρική γραφή)'}
WHO1 = {'tr': '18 yaş ve üzeri katılımcılar için üç ayrı atölye. Her katılımcı başvururken bu üç atölyeden birini seçer.',
        'en': 'Three separate workshops for participants aged 18 and over. When applying, each participant chooses one of the three.',
        'de': 'Drei getrennte Workshops für Teilnehmende ab 18 Jahren. Bei der Bewerbung wählt jede Person einen der drei.',
        'ru': 'Три отдельных мастер-класса для участников от 18 лет. При подаче заявки каждый участник выбирает один из них.',
        'fr': 'Trois ateliers distincts pour les participants de 18 ans et plus. Lors de la candidature, chacun choisit l’un des trois.',
        'es': 'Tres talleres separados para participantes de 18 años o más. Al inscribirse, cada participante elige uno de los tres.',
        'it': 'Tre workshop separati per partecipanti dai 18 anni in su. Al momento della candidatura ognuno sceglie uno dei tre.',
        'el': 'Τρία ξεχωριστά εργαστήρια για συμμετέχοντες 18 ετών και άνω. Κατά την αίτηση, κάθε συμμετέχων επιλέγει ένα από τα τρία.'}
WHO3 = {'tr': '- **Yazarlık Atölyesi · Fredrik Brattberg:** Yazım sürecine yeni bir teknikle bakmak, üzerinde çalıştığı bir oyunu geliştirmek ya da yeni bir oyuna başlamak isteyen oyun yazarları ve yazar adayları için.',
        'en': '- **Playwriting Workshop · Fredrik Brattberg:** For playwrights and aspiring playwrights who want to approach the writing process with a new technique, develop a play they are working on, or start a new one.',
        'de': '- **Workshop Szenisches Schreiben · Fredrik Brattberg:** Für Dramatiker und angehende Dramatiker, die den Schreibprozess mit einer neuen Technik angehen, ein Stück weiterentwickeln oder ein neues beginnen möchten.',
        'ru': '- **Мастер-класс по драматургии · Фредрик Браттберг:** для драматургов и начинающих авторов, которые хотят взглянуть на процесс письма через новую технику, развить пьесу, над которой работают, или начать новую.',
        'fr': '- **Atelier d’écriture dramatique · Fredrik Brattberg :** pour les auteurs et futurs auteurs de théâtre qui veulent aborder l’écriture avec une nouvelle technique, développer une pièce en cours ou en commencer une nouvelle.',
        'es': '- **Taller de dramaturgia · Fredrik Brattberg:** para dramaturgos y aspirantes que quieren abordar la escritura con una técnica nueva, desarrollar una obra en curso o empezar una nueva.',
        'it': '- **Workshop di drammaturgia · Fredrik Brattberg:** per drammaturghi e aspiranti drammaturghi che vogliono affrontare la scrittura con una nuova tecnica, sviluppare un testo in corso o iniziarne uno nuovo.',
        'el': '- **Εργαστήριο θεατρικής γραφής · Fredrik Brattberg:** για θεατρικούς συγγραφείς και υποψήφιους συγγραφείς που θέλουν να προσεγγίσουν τη γραφή με μια νέα τεχνική, να αναπτύξουν ένα έργο που γράφουν ή να ξεκινήσουν ένα νέο.'}
CAP = {'tr': '40 kişi: Oyunculuk Atölyesi 16 + Yönetmenlik Atölyesi 12 + Yazarlık Atölyesi 12',
       'en': '40 participants: Acting Workshop 16 + Directing Workshop 12 + Playwriting Workshop 12',
       'de': '40 Teilnehmende: Schauspiel-Workshop 16 + Regie-Workshop 12 + Workshop Szenisches Schreiben 12',
       'ru': '40 участников: актёрский мастер-класс 16 + режиссёрский мастер-класс 12 + мастер-класс по драматургии 12',
       'fr': '40 participants : atelier de jeu 16 + atelier de mise en scène 12 + atelier d’écriture 12',
       'es': '40 participantes: taller de interpretación 16 + taller de dirección 12 + taller de dramaturgia 12',
       'it': '40 partecipanti: workshop di recitazione 16 + workshop di regia 12 + workshop di drammaturgia 12',
       'el': '40 συμμετέχοντες: εργαστήριο υποκριτικής 16 + εργαστήριο σκηνοθεσίας 12 + εργαστήριο γραφής 12'}

def load(p):
    s = importlib.util.spec_from_file_location(Path(p).stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

def new_about(old, l):
    paras = old.split('\n\n')
    paras[0] = INTRO[l]
    # Brattberg bölümünü 3. başlıktan (Narköy) önce ekle
    heads = [i for i, x in enumerate(paras) if x.startswith('## ')]
    if not any('BRATTBERG' in x or 'БРАТТБЕРГ' in x for x in paras):
        paras.insert(heads[2], SECTION[l])
    # "Neden bu kamp" maddeleri: son paragraf, ilk iki madde
    lines = paras[-1].split('\n'); lines[0] = B1[l]; lines[1] = B2[l]; paras[-1] = '\n'.join(lines)
    return '\n\n'.join(paras)

def main():
    A = load(B / 'i18n/isc_about.py').A
    X = load(B / 'i18n/tx_x.py').X
    NA = {l: new_about(A[l], l) for l in A}
    for l, v in NA.items(): assert "'''" not in v and "'" not in v.replace('’', ''), (l, [c for c in v if c == "'"][:3])
    out = '# ISC Winter Edition — Program hakkında (8 dil). Paragraf aralari \\n\\n.\nA = {\n' + ''.join(f"'{l}': '''{NA[l]}''',\n" for l in NA) + '}\n'
    (B / 'i18n/isc_about.py').write_text(out)
    # Eski İngilizce "who" metninin dillerdeki karşılığı → yeni metin
    old_who_en = next(k for k in X if k.startswith('Two separate workshops for participants aged 18 and over'))
    js = lambda s: s.replace('\\', '\\\\').replace('\n', '\\n').replace("'", "\\'")
    for lang, fn in (('tr', 'season_tr.txt'), ('en', 'season_en.txt')):
        f = B / fn; s = f.read_text(); i = s.index("id:'isc-winter-2027'"); j = s.index("id:'", i + 30); e = s[i:j]
        def setf(e, key, val):
            k = e.index(key + ":'") + len(key) + 2; m = re.compile(r"(?<!\\)'").search(e, k)
            return e[:k] + js(val) + e[m.start():]
        e = setf(e, 'p', P[lang]); e = setf(e, 'about', NA[lang]); e = setf(e, 'tut', TUT[lang]); e = setf(e, 'cap', CAP[lang])
        k = e.index("who:'") + 5; m = re.compile(r"(?<!\\)'").search(e, k); who = e[k:m.start()].replace('\\n', '\n')
        wl = who.split('\n'); wl[0] = WHO1[lang]; wl = [x for x in wl if 'Brattberg' not in x] + [WHO3[lang]]
        e = e[:k] + js('\n'.join(wl)) + e[m.start():]
        f.write_text(s[:i] + e + s[j:])
    # EN anahtarlı çeviriler (tx_x sonuna eklenir; isc_about'tan okunur)
    en_who = WHO1['en'] + '\n' + '\n'.join(old_who_en.split('\n')[1:]) + '\n' + WHO3['en']
    tx = (B / 'i18n/tx_x.py').read_text()
    tx = re.sub(r'\n# ISC Brattberg \(Dec 2026\).*\Z', '', tx, flags=re.S)
    entries = {P['en']: {l: P[l] for l in L6}, P['en'].replace('**', ''): {l: P[l].replace('**', '') for l in L6},
               TUT['en']: {l: TUT[l] for l in L6}, CAP['en']: {l: CAP[l] for l in L6}, NA['en']: {l: NA[l] for l in L6},
               en_who: {l: WHO1[l] + '\n' + '\n'.join(X[old_who_en][l].split('\n')[1:]) + '\n' + WHO3[l] for l in L6}}
    tx += '\n# ISC Brattberg (Dec 2026)\nX.update(' + json.dumps(entries, ensure_ascii=False) + ')\n'
    (B / 'i18n/tx_x.py').write_text(tx)
    # Atölye/kamp listesi (make_workshops) TR/EN
    w = (B / 'make_workshops.py').read_text(); i = w.index("pid='isc-winter-2027'"); j = w.index('\n', i)
    line = w[i:j]
    line = re.sub(r"p_tr='[^']*'", "p_tr='" + P['tr'].replace('**', '') + "'", line)
    line = re.sub(r"p_en='[^']*'", "p_en='" + P['en'].replace('**', '').replace("'", "’") + "'", line)
    line = re.sub(r"tut='[^']*'", "tut='Max Webster, Giles Terera, Fredrik Brattberg'", line)
    (B / 'make_workshops.py').write_text(w[:i] + line + w[j:])
    print('ISC Brattberg: kaynaklar güncellendi')

if __name__ == '__main__':
    main()
