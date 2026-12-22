# Oyuncunun Yapay Zekâ Rehberi sayfası: /yapay-zeka-rehberi/ (TR) ve /{lang}/ai-guide/ (7 dil).
# İletişim sayfasının çerçevesinden (menü, altbilgi, çerez şeridi) üretilir; içerikte rehber formu (POST /api/guide).
# Form: ad (isteğe bağlı), e-posta (zorunlu), ayrı ve İŞARETSİZ bülten kutusu, KVKK aydınlatma metni bağlantısı.
# Bülten izni rehberin şartı değildir. Hediye çarkı bu sayfada açılmaz.
# Rehber Türkçedir ve Türkiye mevzuatına göre yazılmıştır; diğer dillerde bu açıkça belirtilir.
import re, pathlib, json
ROOT = pathlib.Path(__file__).resolve().parent.parent; B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
def url(l): return '/yapay-zeka-rehberi/' if l == 'tr' else f'/{l}/ai-guide/'
def kvkk(l): return '/yasal/kvkk/' if l == 'tr' else f'/{l}/legal/kvkk/'

T = {
 'tr': dict(title='Oyuncunun Yapay Zekâ Rehberi', kick='Ücretsiz rehber', h='Oyuncunun Yapay Zekâ Rehberi',
  lead='Sesiniz, yüzünüz ve hareketleriniz artık kopyalanabiliyor. Bu rehber, bir yapay zekâ projesine “evet” demeden önce neye bakacağınızı ve bu araçlardan nasıl yararlanabileceğinizi anlatıyor.',
  inside='Rehberde neler var?', items=['Beş temel kavram: klonlama, dijital ikiz, model eğitimi, sentetik performans, hareket yakalama', 'İmzadan önce soracağınız 10 soru', 'Sözleşmede durup düşünmeniz gereken ifadeler ve yerine ne isteyeceğiniz', 'Haklarınızın dayandığı yasalar: kişilik hakkı, KVKK, FSEK', 'Yapay zekâdan çalışırken nasıl yararlanırsınız, seçmelere nasıl hazırlanırsınız', 'Yüzünüz ya da sesiniz izinsiz kullanılırsa atacağınız adımlar'],
  note='Rehber genel bilgi verir, hukuki danışmanlık yerine geçmez.',
  f_name='Adınız (isteğe bağlı)', f_email='E-posta', nl='NO Tiyatro bültenine de kaydolmak istiyorum: atölye, kamp ve prodüksiyon duyuruları. (İsteğe bağlı. Rehberi almak için gerekmez. Onay e-postasıyla tamamlanır, istediğiniz zaman çıkabilirsiniz.)',
  priv='E-posta adresiniz rehberi göndermek için işlenir. Ayrıntılar: <a href="{k}" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a>.',
  send='Rehberi e-postama gönder', ok='Rehber e-posta adresinize gönderildi. Birkaç dakika içinde gelmezse gereksiz (spam) klasörüne bakın.', ok_nl=' Bülten için ayrıca bir onay e-postası gelecek.', err='Gönderilemedi, lütfen tekrar deneyin ya da hello@notiyatro.com adresine yazın.', bad_email='Lütfen geçerli bir e-posta adresi yazın.',
  desc='Ücretsiz Oyuncunun Yapay Zekâ Rehberi: ses ve yüz klonlama, sözleşmede dikkat edilecek ifadeler, imzadan önce sorulacak 10 soru.'),
 'en': dict(title='The Actor’s AI Guide', kick='Free guide', h='The Actor’s AI Guide',
  lead='Your voice, face and movements can now be copied. This guide explains what to check before you say “yes” to an AI project, and how you can make these tools work for you.',
  inside='What’s inside?', items=['Five key terms: cloning, digital twin, model training, synthetic performance, motion capture', '10 questions to ask before you sign', 'Contract phrases to stop at, and what to ask for instead', 'The laws your rights rest on in Türkiye: personality rights, data protection (KVKK), performers’ rights (FSEK)', 'How AI can help your practice and audition preparation', 'What to do if your face or voice is used without permission'],
  note='The guide is in Turkish and is based on Turkish law. It is general information, not legal advice.',
  f_name='Your name (optional)', f_email='Email', nl='I’d also like to join the NO Tiyatro newsletter: workshop, camp and production news. (Optional. Not needed to get the guide. Completed by a confirmation email; you can leave any time.)',
  priv='Your email address is processed to send you the guide. Details: <a href="{k}" target="_blank" rel="noopener">Privacy Notice</a>.',
  send='Email me the guide', ok='The guide has been sent to your email. If it doesn’t arrive within a few minutes, check your spam folder.', ok_nl=' A separate confirmation email for the newsletter is on its way.', err='Could not send. Please try again or write to hello@notiyatro.com.', bad_email='Please enter a valid email address.',
  desc='Free Actor’s AI Guide (in Turkish): voice and face cloning, contract phrases to watch, 10 questions to ask before you sign.'),
 'de': dict(title='Der KI-Leitfaden für Schauspieler', kick='Kostenloser Leitfaden', h='Der KI-Leitfaden für Schauspieler',
  lead='Stimme, Gesicht und Bewegungen lassen sich heute kopieren. Dieser Leitfaden zeigt, worauf Sie achten sollten, bevor Sie einem KI-Projekt zusagen – und wie Sie diese Werkzeuge für sich nutzen können.',
  inside='Was steht drin?', items=['Fünf Grundbegriffe: Klonen, digitaler Zwilling, Modelltraining, synthetische Performance, Motion Capture', '10 Fragen, die Sie vor der Unterschrift stellen sollten', 'Vertragsformulierungen, bei denen Sie innehalten sollten – und was Sie stattdessen verlangen', 'Die Gesetze, auf denen Ihre Rechte in der Türkei beruhen: Persönlichkeitsrecht, Datenschutz (KVKK), Rechte ausübender Künstler (FSEK)', 'Wie KI beim Proben und bei der Vorsprechvorbereitung helfen kann', 'Was tun, wenn Ihr Gesicht oder Ihre Stimme ohne Erlaubnis verwendet wird'],
  note='Der Leitfaden ist auf Türkisch und beruht auf türkischem Recht. Er ist eine allgemeine Information und keine Rechtsberatung.',
  f_name='Ihr Name (optional)', f_email='E-Mail', nl='Ich möchte auch den NO Tiyatro-Newsletter erhalten: Workshops, Camps und Produktionen. (Optional. Für den Leitfaden nicht nötig. Wird per Bestätigungs-E-Mail abgeschlossen; Abmeldung jederzeit möglich.)',
  priv='Ihre E-Mail-Adresse wird verarbeitet, um Ihnen den Leitfaden zu senden. Details: <a href="{k}" target="_blank" rel="noopener">Datenschutzerklärung</a>.',
  send='Leitfaden per E-Mail senden', ok='Der Leitfaden wurde an Ihre E-Mail-Adresse gesendet. Falls er nicht innerhalb weniger Minuten ankommt, sehen Sie im Spam-Ordner nach.', ok_nl=' Für den Newsletter kommt eine separate Bestätigungs-E-Mail.', err='Senden fehlgeschlagen. Bitte erneut versuchen oder an hello@notiyatro.com schreiben.', bad_email='Bitte eine gültige E-Mail-Adresse eingeben.',
  desc='Kostenloser KI-Leitfaden für Schauspieler (auf Türkisch): Stimm- und Gesichtsklonen, kritische Vertragsformulierungen, 10 Fragen vor der Unterschrift.'),
 'ru': dict(title='Гид актёра по искусственному интеллекту', kick='Бесплатный гид', h='Гид актёра по искусственному интеллекту',
  lead='Ваш голос, лицо и движения сегодня можно скопировать. Этот гид объясняет, на что смотреть, прежде чем сказать «да» проекту с ИИ, и как использовать эти инструменты себе на пользу.',
  inside='Что внутри?', items=['Пять ключевых понятий: клонирование, цифровой двойник, обучение модели, синтетическое исполнение, захват движения', '10 вопросов, которые стоит задать до подписания', 'Формулировки договора, на которых стоит остановиться, и что просить взамен', 'Законы, на которых основаны ваши права в Турции: права личности, защита данных (KVKK), права исполнителей (FSEK)', 'Как ИИ помогает в работе над ролью и подготовке к прослушиваниям', 'Что делать, если ваше лицо или голос использованы без разрешения'],
  note='Гид написан на турецком языке и основан на законодательстве Турции. Это общая информация, а не юридическая консультация.',
  f_name='Ваше имя (необязательно)', f_email='E-mail', nl='Хочу также получать рассылку NO Tiyatro: мастерские, лагеря и постановки. (Необязательно. Для получения гида не требуется. Подтверждается письмом; отписаться можно в любой момент.)',
  priv='Ваш e-mail обрабатывается, чтобы отправить вам гид. Подробнее: <a href="{k}" target="_blank" rel="noopener">Уведомление о конфиденциальности</a>.',
  send='Отправить гид на e-mail', ok='Гид отправлен на ваш e-mail. Если письмо не пришло в течение нескольких минут, проверьте папку «Спам».', ok_nl=' Отдельно придёт письмо для подтверждения рассылки.', err='Не удалось отправить. Попробуйте ещё раз или напишите на hello@notiyatro.com.', bad_email='Введите корректный e-mail.',
  desc='Бесплатный гид актёра по ИИ (на турецком): клонирование голоса и лица, опасные формулировки в договоре, 10 вопросов до подписания.'),
 'fr': dict(title='Le guide de l’IA pour comédiens', kick='Guide gratuit', h='Le guide de l’IA pour comédiens',
  lead='Votre voix, votre visage et vos mouvements peuvent désormais être copiés. Ce guide explique ce qu’il faut vérifier avant de dire « oui » à un projet d’IA, et comment tirer parti de ces outils.',
  inside='Au sommaire', items=['Cinq notions clés : clonage, jumeau numérique, entraînement de modèle, performance synthétique, capture de mouvement', '10 questions à poser avant de signer', 'Les formules de contrat qui doivent vous arrêter, et ce qu’il faut demander à la place', 'Les lois sur lesquelles reposent vos droits en Turquie : droits de la personnalité, protection des données (KVKK), droits des artistes-interprètes (FSEK)', 'Comment l’IA peut aider votre travail et la préparation des auditions', 'Que faire si votre visage ou votre voix est utilisé sans autorisation'],
  note='Le guide est en turc et se fonde sur le droit turc. Il s’agit d’une information générale, pas d’un conseil juridique.',
  f_name='Votre prénom (facultatif)', f_email='E-mail', nl='Je souhaite aussi recevoir la newsletter de NO Tiyatro : ateliers, camps et productions. (Facultatif. Non requis pour recevoir le guide. Finalisé par un e-mail de confirmation ; désinscription à tout moment.)',
  priv='Votre adresse e-mail est traitée pour vous envoyer le guide. Détails : <a href="{k}" target="_blank" rel="noopener">politique de confidentialité</a>.',
  send='Recevoir le guide par e-mail', ok='Le guide a été envoyé à votre adresse e-mail. S’il n’arrive pas d’ici quelques minutes, vérifiez vos spams.', ok_nl=' Un e-mail de confirmation distinct arrive pour la newsletter.', err='Échec de l’envoi. Réessayez ou écrivez à hello@notiyatro.com.', bad_email='Merci d’indiquer une adresse e-mail valide.',
  desc='Guide gratuit de l’IA pour comédiens (en turc) : clonage de la voix et du visage, formules de contrat à surveiller, 10 questions avant de signer.'),
 'es': dict(title='La guía de IA para actores', kick='Guía gratuita', h='La guía de IA para actores',
  lead='Tu voz, tu cara y tus movimientos ya pueden copiarse. Esta guía explica qué revisar antes de decir «sí» a un proyecto de IA y cómo aprovechar estas herramientas.',
  inside='¿Qué incluye?', items=['Cinco conceptos clave: clonación, gemelo digital, entrenamiento de modelos, interpretación sintética, captura de movimiento', '10 preguntas que hacer antes de firmar', 'Frases del contrato ante las que conviene detenerse, y qué pedir a cambio', 'Las leyes en las que se basan tus derechos en Turquía: derechos de la personalidad, protección de datos (KVKK), derechos de los artistas intérpretes (FSEK)', 'Cómo puede ayudarte la IA a ensayar y preparar audiciones', 'Qué hacer si se usa tu cara o tu voz sin permiso'],
  note='La guía está en turco y se basa en la legislación turca. Es información general, no asesoramiento jurídico.',
  f_name='Tu nombre (opcional)', f_email='Correo electrónico', nl='También quiero suscribirme al boletín de NO Tiyatro: talleres, campamentos y producciones. (Opcional. No es necesario para recibir la guía. Se completa con un correo de confirmación; puedes darte de baja cuando quieras.)',
  priv='Tu correo se trata para enviarte la guía. Detalles: <a href="{k}" target="_blank" rel="noopener">política de privacidad</a>.',
  send='Enviarme la guía', ok='La guía se ha enviado a tu correo. Si no llega en unos minutos, revisa la carpeta de spam.', ok_nl=' Te llegará otro correo para confirmar el boletín.', err='No se pudo enviar. Inténtalo de nuevo o escribe a hello@notiyatro.com.', bad_email='Introduce un correo electrónico válido.',
  desc='Guía gratuita de IA para actores (en turco): clonación de voz y cara, frases del contrato a vigilar, 10 preguntas antes de firmar.'),
 'it': dict(title='La guida all’IA per attori', kick='Guida gratuita', h='La guida all’IA per attori',
  lead='La tua voce, il tuo volto e i tuoi movimenti oggi possono essere copiati. Questa guida spiega cosa verificare prima di dire «sì» a un progetto di IA e come sfruttare questi strumenti.',
  inside='Cosa contiene?', items=['Cinque concetti chiave: clonazione, gemello digitale, addestramento dei modelli, performance sintetica, motion capture', '10 domande da fare prima di firmare', 'Le formule contrattuali su cui fermarsi, e cosa chiedere invece', 'Le leggi su cui si basano i tuoi diritti in Turchia: diritti della personalità, protezione dei dati (KVKK), diritti degli artisti interpreti (FSEK)', 'Come l’IA può aiutarti nello studio e nella preparazione dei provini', 'Cosa fare se il tuo volto o la tua voce vengono usati senza permesso'],
  note='La guida è in turco e si basa sulla legge turca. È un’informazione generale, non una consulenza legale.',
  f_name='Il tuo nome (facoltativo)', f_email='E-mail', nl='Voglio iscrivermi anche alla newsletter di NO Tiyatro: workshop, campi e produzioni. (Facoltativo. Non serve per ricevere la guida. Si completa con un’e-mail di conferma; puoi disiscriverti in qualsiasi momento.)',
  priv='Il tuo indirizzo e-mail viene trattato per inviarti la guida. Dettagli: <a href="{k}" target="_blank" rel="noopener">informativa sulla privacy</a>.',
  send='Inviami la guida', ok='La guida è stata inviata alla tua e-mail. Se non arriva entro pochi minuti, controlla lo spam.', ok_nl=' Riceverai un’altra e-mail per confermare la newsletter.', err='Invio non riuscito. Riprova o scrivi a hello@notiyatro.com.', bad_email='Inserisci un indirizzo e-mail valido.',
  desc='Guida gratuita all’IA per attori (in turco): clonazione di voce e volto, clausole da controllare, 10 domande prima di firmare.'),
 'el': dict(title='Ο οδηγός ΤΝ για ηθοποιούς', kick='Δωρεάν οδηγός', h='Ο οδηγός ΤΝ για ηθοποιούς',
  lead='Η φωνή, το πρόσωπο και οι κινήσεις σας μπορούν πλέον να αντιγραφούν. Αυτός ο οδηγός εξηγεί τι να ελέγξετε πριν πείτε «ναι» σε ένα έργο τεχνητής νοημοσύνης και πώς να αξιοποιήσετε αυτά τα εργαλεία.',
  inside='Τι περιέχει;', items=['Πέντε βασικές έννοιες: κλωνοποίηση, ψηφιακός δίδυμος, εκπαίδευση μοντέλου, συνθετική ερμηνεία, καταγραφή κίνησης', '10 ερωτήσεις πριν υπογράψετε', 'Διατυπώσεις συμβολαίου που πρέπει να σας σταματήσουν, και τι να ζητήσετε αντί γι’ αυτές', 'Οι νόμοι στους οποίους βασίζονται τα δικαιώματά σας στην Τουρκία: δικαιώματα προσωπικότητας, προστασία δεδομένων (KVKK), δικαιώματα ερμηνευτών (FSEK)', 'Πώς η ΤΝ βοηθά στη δουλειά σας και στην προετοιμασία για οντισιόν', 'Τι να κάνετε αν το πρόσωπο ή η φωνή σας χρησιμοποιηθεί χωρίς άδεια'],
  note='Ο οδηγός είναι στα τουρκικά και βασίζεται στο τουρκικό δίκαιο. Είναι γενική ενημέρωση, όχι νομική συμβουλή.',
  f_name='Το όνομά σας (προαιρετικό)', f_email='Email', nl='Θέλω επίσης το ενημερωτικό δελτίο του NO Tiyatro: εργαστήρια, κατασκηνώσεις και παραγωγές. (Προαιρετικό. Δεν χρειάζεται για τον οδηγό. Ολοκληρώνεται με email επιβεβαίωσης· μπορείτε να διαγραφείτε όποτε θέλετε.)',
  priv='Το email σας επεξεργάζεται για να σας σταλεί ο οδηγός. Λεπτομέρειες: <a href="{k}" target="_blank" rel="noopener">Ενημέρωση απορρήτου</a>.',
  send='Στείλτε μου τον οδηγό', ok='Ο οδηγός στάλθηκε στο email σας. Αν δεν φτάσει σε λίγα λεπτά, ελέγξτε τα ανεπιθύμητα.', ok_nl=' Θα λάβετε ξεχωριστό email για την επιβεβαίωση του δελτίου.', err='Η αποστολή απέτυχε. Δοκιμάστε ξανά ή γράψτε στο hello@notiyatro.com.', bad_email='Εισαγάγετε έγκυρο email.',
  desc='Δωρεάν οδηγός ΤΝ για ηθοποιούς (στα τουρκικά): κλωνοποίηση φωνής και προσώπου, διατυπώσεις συμβολαίου, 10 ερωτήσεις πριν υπογράψετε.'),
}

CSS = '''<style id="ct-css">body.ctpage main>*:not(#ct){display:none!important}body.ctpage #bgpop{display:none!important}
#ct{padding:clamp(48px,7vw,96px) 0 clamp(56px,8vw,110px);background:#F3EFD8}
#ct .ctk{font:700 13px/1 Gilroy,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#E4452F;margin:0 0 14px}
#ct h1{font-family:"Trim Web",Gilroy,sans-serif;font-weight:700;font-size:clamp(38px,6vw,76px);line-height:.98;letter-spacing:-.02em;margin:0 0 18px;max-width:14ch}
#ct .ctl{font:400 18px/1.55 Gilroy,sans-serif;max-width:62ch;margin:0 0 clamp(32px,4vw,52px)}
.ctg{display:grid;grid-template-columns:1fr 1fr;gap:clamp(18px,3vw,36px);align-items:start}
.ctc{background:#000;color:#F3EFD8;border-radius:24px;padding:clamp(22px,3vw,36px)}
.ctc h2{font-family:"Trim Web",Gilroy,sans-serif;font-size:26px;margin:0 0 14px;color:#55D8CA}
.ctc ul{margin:0 0 18px;padding-left:20px;font:400 16px/1.55 Gilroy,sans-serif}.ctc li{margin:0 0 8px}
.ctc .nt{font:400 14px/1.5 Gilroy,sans-serif;opacity:.85;margin:0}
.ctf{background:#fff;border:2px solid #000;border-radius:24px;padding:clamp(22px,3vw,36px)}
.ctf label{display:block;font:700 13px/1.3 Gilroy,sans-serif;margin:0 0 14px}
.ctf input[type=text],.ctf input[type=email]{display:block;width:100%;margin-top:6px;padding:13px 14px;border:2px solid #000;border-radius:14px;font:400 16px/1.4 Gilroy,sans-serif;background:#fff;color:#000;box-sizing:border-box}
.ctf input:focus{outline:3px solid #E4452F;outline-offset:1px}
.ctf .ck{display:flex;gap:10px;align-items:flex-start;font-weight:400;font-size:14px;line-height:1.45}.ctf .ck input{width:18px;height:18px;margin:2px 0 0;flex:none}
.ctf .pv{font:400 13px/1.45 Gilroy,sans-serif;color:#444;margin:0 0 18px}.ctf .pv a{color:#000}
.ctf button{background:#E4452F;color:#fff;border:0;border-radius:999px;padding:16px 30px;font:800 16px Gilroy,sans-serif;cursor:pointer}.ctf button:disabled{opacity:.5}
.ctf .msg{margin:14px 0 0;font:700 15px Gilroy,sans-serif}.ctf .msg.ok{color:#1d7f4e}.ctf .msg.err{color:#E4452F}
.ctf .hp{position:absolute;left:-9999px}
@media(max-width:860px){#ct .wrap{padding-left:20px;padding-right:20px}.ctg{grid-template-columns:1fr}.ctf{order:-1}}</style>'''

def section(l):
    t = T[l]
    items = ''.join(f'<li>{x}</li>' for x in t['items'])
    js = 'const M=%s;' % json.dumps({k: t[k] for k in ('ok', 'ok_nl', 'err', 'bad_email')}, ensure_ascii=False) + '''(()=>{const f=document.getElementById('gdform'),m=document.getElementById('gdmsg'),b=f.querySelector('button');
f.addEventListener('submit',async e=>{e.preventDefault();const v=n=>f.elements[n].value.trim();m.className='msg err';m.textContent='';
if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v('email'))){m.textContent=M.bad_email;return}
const nl=f.elements.newsletter.checked;b.disabled=true;
try{const r=await fetch('/api/guide',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:v('name'),email:v('email'),newsletter:nl,website:v('website'),lang:document.documentElement.lang})});
if(r.ok){m.className='msg ok';m.textContent=M.ok+(nl?M.ok_nl:'');f.reset()}else{const d=await r.json().catch(()=>({}));m.textContent=d.error==='email'?M.bad_email:M.err}}catch(_){m.textContent=M.err}b.disabled=false})})();'''
    return f'''<section id="ct"><div class="wrap">
<p class="ctk">{t["kick"]}</p><h1>{t["h"]}</h1><p class="ctl">{t["lead"]}</p>
<div class="ctg">
<div class="ctc"><h2>{t["inside"]}</h2><ul>{items}</ul><p class="nt">{t["note"]}</p></div>
<form class="ctf" id="gdform" novalidate>
<label>{t["f_name"]}<input type="text" name="name" autocomplete="given-name" maxlength="100"></label>
<label>{t["f_email"]} *<input type="email" name="email" autocomplete="email" required maxlength="120"></label>
<label class="hp" aria-hidden="true">Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label>
<label class="ck"><input type="checkbox" name="newsletter"><span>{t["nl"]}</span></label>
<p class="pv">{t["priv"].format(k=kvkk(l))}</p>
<button type="submit">{t["send"]}</button><p class="msg" id="gdmsg" role="status" aria-live="polite"></p>
</form></div></div></section><script>{js}</script>'''

def build():
    n = 0
    for l in LANGS:
        t = T[l]
        s = (ROOT / ('iletisim' if l == 'tr' else f'{l}/iletisim') / 'index.html').read_text()
        title = f'{t["title"]} — NO Tiyatro'
        s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">', s, count=1)
        s = re.sub(r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + t['desc'] + m.group(2), s)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(l)}">', s)
        s = re.sub(r'(<link rel="alternate" hreflang="([a-z]{2})" href=")[^"]*(">)', lambda m: m.group(1) + B + url(m.group(2)) + m.group(3), s)
        s = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(">)', lambda m: m.group(1) + B + url('tr') + m.group(2), s)
        s = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + B + url(l) + m.group(2), s)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + title + m.group(2), s)
        s = re.sub(r'<style id="ct-css">.*?</style>', lambda m: CSS, s, count=1, flags=re.S)
        s, k = re.subn(r'<section id="ct">.*?</section><script>.*?</script>', lambda m: section(l), s, count=1, flags=re.S)
        assert k == 1, l
        s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
        # Hediye çarkı bu sayfada açılmaz
        s = s.replace('(oyunculuk-egitimi|acting-training|', '(yapay-zeka-rehberi|ai-guide|oyunculuk-egitimi|acting-training|')
        out = ROOT / url(l).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
    return n

if __name__ == '__main__':
    print('ai guide pages:', build())
