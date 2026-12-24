# İletişim sayfası: /iletisim/ (TR) ve /{lang}/iletisim/ (7 dil).
# Ana sayfanın üst menü ve altbilgisiyle aynı çerçevede; içerikte iletişim formu (POST /api/contact),
# ofisler (İstanbul, Frankfurt), e-posta ve WhatsApp. Haritalar gömülü değil: üçüncü taraf çerez yüklememek ve
# sayfayı hızlı tutmak için "Haritada aç" bağlantısı verilir. Sitedeki tüm "#iletisim" bağlantıları bu sayfaya yönlenir.
# build.sh'ta make_vajra.py'den sonra çalışır.
import re, pathlib, posixpath, datetime, json
ROOT = pathlib.Path('/home/claude/notiyatro'); B = 'https://notiyatro.com'
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
IST = 'Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, 34435 Beyoğlu, İstanbul'
FRA = 'Neue Mainzer Straße 84 (Alte Oper), 60311 Frankfurt am Main'
IST_MAP = 'https://www.google.com/maps/search/?api=1&amp;query=Grand+Pera+%C4%B0stiklal+Caddesi+56+Beyo%C4%9Flu+%C4%B0stanbul'
FRA_MAP = 'https://www.google.com/maps/search/?api=1&amp;query=Neue+Mainzer+Stra%C3%9Fe+84+60311+Frankfurt+am+Main'
WA = 'https://wa.me/905304808292'
HQ = {'tr':'Merkez','en':'Headquarters','de':'Hauptsitz','ru':'штаб-квартира','fr':'Siège','es':'Sede central','it':'Sede centrale','el':'Έδρα'}
T = {
 'tr': dict(title='İletişim', kick='İletişim', h='Bize yazın, perde arkasında okuyoruz.', lead='Atölyeler, kamplar, yurt dışı eğitim, prodüksiyon ya da iş birliği… Sorunuz ne olursa olsun formu doldurun; ilgili ekibimiz size e-postayla dönsün. Bize en hızlı WhatsApp ve e-postadan ulaşabilirsiniz.',
   f_name='Ad soyad', f_email='E-posta', f_phone='Telefon (isteğe bağlı)', f_topic='Konu', f_msg='Mesajınız', pick='Seçin',
   topics=['Atölyeler ve kamplar', 'Yurt dışı eğitim (ISL)', 'Kayıt ve ödeme', 'Fatura', 'Prodüksiyon ve iş birliği', 'Basın ve marka iş birlikleri', 'Diğer'],
   kvkk='Mesajımın yanıtlanması amacıyla kişisel verilerimin işlenmesine ilişkin <a href="/yasal/kvkk/" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a>’ni okudum.',
   send='Mesajı gönder', ok='Mesajınız bize ulaştı. Teşekkürler! En kısa sürede e-postayla dönüyoruz.', err='Gönderilemedi, lütfen tekrar deneyin ya da hello@notiyatro.com adresine yazın.', need='Lütfen zorunlu alanları doldurun ve KVKK kutusunu işaretleyin.', bad_email='Lütfen geçerli bir e-posta adresi yazın.',
   offices='Ofislerimiz', ist='İstanbul ofis', fra='Frankfurt ofis', map='Haritada aç ↗', direct='Doğrudan', mail_g='Genel', mail_f='Fatura ve ödemeler', wa='WhatsApp', wa_note='Sesli arama yerine yazışmayı seviyoruz: böylece her sorunuzu eksiksiz ve kayıt altında yanıtlayabiliyoruz. Bir mesaj kadar yakınız.', follow='Takip edin', desc='NO Tiyatro iletişim: İstanbul ve Frankfurt ofislerimiz, e-posta, WhatsApp ve iletişim formu.'),
 'en': dict(title='Contact', kick='Contact', h='Write to us, we read everything backstage.', lead='Workshops, camps, study abroad, productions or partnerships… whatever your question, fill in the form and the right team will get back to you by email. The quickest way to reach us is WhatsApp or email.',
   f_name='Full name', f_email='Email', f_phone='Phone (optional)', f_topic='Topic', f_msg='Your message', pick='Choose',
   topics=['Workshops and camps', 'Study abroad (ISL)', 'Registration and payment', 'Invoices', 'Productions and collaborations', 'Press and brand partnerships', 'Other'],
   kvkk='I have read the <a href="/en/legal/kvkk/" target="_blank" rel="noopener">Privacy Notice</a> on the processing of my personal data to answer my message.',
   send='Send message', ok='Your message has reached us. Thank you! We’ll reply by email as soon as possible.', err='Could not send. Please try again or write to hello@notiyatro.com.', need='Please fill in the required fields and tick the privacy box.', bad_email='Please enter a valid email address.',
   offices='Our offices', ist='Istanbul office', fra='Frankfurt office', map='Open in Maps ↗', direct='Direct', mail_g='General', mail_f='Invoices and payments', wa='WhatsApp', wa_note='We prefer messages to calls, so every question gets a complete answer you can refer back to. We’re just a message away.', follow='Follow us', desc='Contact NO Theatre: our Istanbul and Frankfurt offices, email, WhatsApp and contact form.'),
 'de': dict(title='Kontakt', kick='Kontakt', h='Schreiben Sie uns – hinter der Bühne lesen wir alles.', lead='Workshops, Camps, Studium im Ausland, Produktionen oder Kooperationen … Füllen Sie das Formular aus, das zuständige Team antwortet Ihnen per E-Mail. Am schnellsten erreichen Sie uns per WhatsApp oder E-Mail.',
   f_name='Name', f_email='E-Mail', f_phone='Telefon (optional)', f_topic='Thema', f_msg='Ihre Nachricht', pick='Bitte wählen',
   topics=['Workshops und Camps', 'Studium im Ausland (ISL)', 'Anmeldung und Zahlung', 'Rechnungen', 'Produktionen und Kooperationen', 'Presse und Markenpartnerschaften', 'Sonstiges'],
   kvkk='Ich habe die <a href="/de/legal/kvkk/" target="_blank" rel="noopener">Datenschutzerklärung</a> zur Verarbeitung meiner Daten für die Beantwortung meiner Nachricht gelesen.',
   send='Nachricht senden', ok='Ihre Nachricht ist bei uns angekommen. Danke! Wir antworten so bald wie möglich per E-Mail.', err='Senden fehlgeschlagen. Bitte erneut versuchen oder an hello@notiyatro.com schreiben.', need='Bitte Pflichtfelder ausfüllen und das Datenschutz-Kästchen ankreuzen.', bad_email='Bitte eine gültige E-Mail-Adresse eingeben.',
   offices='Unsere Büros', ist='Büro Istanbul', fra='Büro Frankfurt', map='In Karten öffnen ↗', direct='Direkt', mail_g='Allgemein', mail_f='Rechnungen und Zahlungen', wa='WhatsApp', wa_note='Wir schreiben lieber, als zu telefonieren – so beantworten wir jede Frage vollständig und nachvollziehbar. Wir sind nur eine Nachricht entfernt.', follow='Folgen Sie uns', desc='Kontakt NO Theatre: Büros in Istanbul und Frankfurt, E-Mail, WhatsApp und Kontaktformular.'),
 'ru': dict(title='Контакты', kick='Контакты', h='Напишите нам — за кулисами мы читаем всё.', lead='Мастерские, лагеря, обучение за рубежом, постановки или сотрудничество… Заполните форму, и нужная команда ответит вам по электронной почте. Быстрее всего с нами можно связаться через WhatsApp или e-mail.',
   f_name='Имя и фамилия', f_email='E-mail', f_phone='Телефон (необязательно)', f_topic='Тема', f_msg='Сообщение', pick='Выберите',
   topics=['Мастерские и лагеря', 'Обучение за рубежом (ISL)', 'Регистрация и оплата', 'Счета', 'Постановки и сотрудничество', 'Пресса и партнёрства с брендами', 'Другое'],
   kvkk='Я ознакомился(-ась) с <a href="/ru/legal/kvkk/" target="_blank" rel="noopener">Уведомлением о конфиденциальности</a> об обработке моих данных для ответа на сообщение.',
   send='Отправить', ok='Ваше сообщение получено. Спасибо! Мы ответим по e-mail как можно скорее.', err='Не удалось отправить. Попробуйте ещё раз или напишите на hello@notiyatro.com.', need='Заполните обязательные поля и отметьте согласие.', bad_email='Введите корректный e-mail.',
   offices='Наши офисы', ist='Офис в Стамбуле', fra='Офис во Франкфурте', map='Открыть на карте ↗', direct='Напрямую', mail_g='Общие вопросы', mail_f='Счета и оплата', wa='WhatsApp', wa_note='Мы предпочитаем переписку звонкам: так каждый ответ будет полным и останется у вас под рукой. Мы всего в одном сообщении от вас.', follow='Мы в соцсетях', desc='Контакты NO Theatre: офисы в Стамбуле и Франкфурте, e-mail, WhatsApp и форма обратной связи.'),
 'fr': dict(title='Contact', kick='Contact', h='Écrivez-nous, en coulisses on lit tout.', lead='Ateliers, camps, études à l’étranger, productions ou partenariats… Remplissez le formulaire et l’équipe concernée vous répondra par e-mail. Le plus rapide pour nous joindre : WhatsApp ou e-mail.',
   f_name='Nom et prénom', f_email='E-mail', f_phone='Téléphone (facultatif)', f_topic='Sujet', f_msg='Votre message', pick='Choisir',
   topics=['Ateliers et camps', 'Études à l’étranger (ISL)', 'Inscription et paiement', 'Factures', 'Productions et collaborations', 'Presse et partenariats de marque', 'Autre'],
   kvkk='J’ai lu la <a href="/fr/legal/kvkk/" target="_blank" rel="noopener">politique de confidentialité</a> relative au traitement de mes données pour répondre à mon message.',
   send='Envoyer', ok='Votre message nous est parvenu. Merci ! Nous répondons par e-mail au plus vite.', err='Échec de l’envoi. Réessayez ou écrivez à hello@notiyatro.com.', need='Merci de remplir les champs obligatoires et de cocher la case de confidentialité.', bad_email='Merci d’indiquer une adresse e-mail valide.',
   offices='Nos bureaux', ist='Bureau d’Istanbul', fra='Bureau de Francfort', map='Ouvrir dans Maps ↗', direct='En direct', mail_g='Général', mail_f='Factures et paiements', wa='WhatsApp', wa_note='Nous préférons les messages aux appels : chaque question reçoit ainsi une réponse complète, que vous pouvez retrouver. Nous ne sommes qu’à un message.', follow='Suivez-nous', desc='Contact NO Theatre : bureaux d’Istanbul et de Francfort, e-mail, WhatsApp et formulaire.'),
 'es': dict(title='Contacto', kick='Contacto', h='Escríbenos, entre bastidores lo leemos todo.', lead='Talleres, campamentos, estudios en el extranjero, producciones o colaboraciones… Rellena el formulario y el equipo adecuado te responderá por correo. La forma más rápida de contactarnos es WhatsApp o el correo electrónico.',
   f_name='Nombre y apellidos', f_email='Correo electrónico', f_phone='Teléfono (opcional)', f_topic='Tema', f_msg='Tu mensaje', pick='Elige',
   topics=['Talleres y campamentos', 'Estudios en el extranjero (ISL)', 'Inscripción y pago', 'Facturas', 'Producciones y colaboraciones', 'Prensa y alianzas de marca', 'Otro'],
   kvkk='He leído la <a href="/es/legal/kvkk/" target="_blank" rel="noopener">política de privacidad</a> sobre el tratamiento de mis datos para responder a mi mensaje.',
   send='Enviar mensaje', ok='Tu mensaje nos ha llegado. ¡Gracias! Te responderemos por correo lo antes posible.', err='No se pudo enviar. Inténtalo de nuevo o escribe a hello@notiyatro.com.', need='Rellena los campos obligatorios y marca la casilla de privacidad.', bad_email='Introduce un correo electrónico válido.',
   offices='Nuestras oficinas', ist='Oficina de Estambul', fra='Oficina de Fráncfort', map='Abrir en Maps ↗', direct='Directo', mail_g='General', mail_f='Facturas y pagos', wa='WhatsApp', wa_note='Preferimos los mensajes a las llamadas: así cada pregunta recibe una respuesta completa que puedes consultar después. Estamos a un mensaje de distancia.', follow='Síguenos', desc='Contacto de NO Theatre: oficinas de Estambul y Fráncfort, correo, WhatsApp y formulario.'),
 'it': dict(title='Contatti', kick='Contatti', h='Scriveteci, dietro le quinte leggiamo tutto.', lead='Workshop, campi, studio all’estero, produzioni o collaborazioni… Compilate il modulo e il team giusto vi risponderà via e-mail. Il modo più rapido per raggiungerci è WhatsApp o l’e-mail.',
   f_name='Nome e cognome', f_email='E-mail', f_phone='Telefono (facoltativo)', f_topic='Argomento', f_msg='Il tuo messaggio', pick='Scegli',
   topics=['Workshop e campi', 'Studio all’estero (ISL)', 'Iscrizione e pagamento', 'Fatture', 'Produzioni e collaborazioni', 'Stampa e partnership con brand', 'Altro'],
   kvkk='Ho letto l’<a href="/it/legal/kvkk/" target="_blank" rel="noopener">informativa sulla privacy</a> sul trattamento dei miei dati per rispondere al mio messaggio.',
   send='Invia messaggio', ok='Il tuo messaggio è arrivato. Grazie! Ti rispondiamo via e-mail al più presto.', err='Invio non riuscito. Riprova o scrivi a hello@notiyatro.com.', need='Compila i campi obbligatori e spunta la casella privacy.', bad_email='Inserisci un indirizzo e-mail valido.',
   offices='I nostri uffici', ist='Ufficio di Istanbul', fra='Ufficio di Francoforte', map='Apri in Maps ↗', direct='Diretto', mail_g='Generale', mail_f='Fatture e pagamenti', wa='WhatsApp', wa_note='Preferiamo i messaggi alle telefonate: così ogni domanda riceve una risposta completa, sempre a portata di mano. Siamo a un messaggio di distanza.', follow='Seguici', desc='Contatti NO Theatre: uffici di Istanbul e Francoforte, e-mail, WhatsApp e modulo di contatto.'),
 'el': dict(title='Επικοινωνία', kick='Επικοινωνία', h='Γράψτε μας — στα παρασκήνια διαβάζουμε τα πάντα.', lead='Εργαστήρια, κατασκηνώσεις, σπουδές στο εξωτερικό, παραγωγές ή συνεργασίες… Συμπληρώστε τη φόρμα και η αρμόδια ομάδα θα σας απαντήσει με email. Ο πιο γρήγορος τρόπος να μας βρείτε είναι το WhatsApp ή το email.',
   f_name='Ονοματεπώνυμο', f_email='Email', f_phone='Τηλέφωνο (προαιρετικό)', f_topic='Θέμα', f_msg='Το μήνυμά σας', pick='Επιλέξτε',
   topics=['Εργαστήρια και κατασκηνώσεις', 'Σπουδές στο εξωτερικό (ISL)', 'Εγγραφή και πληρωμή', 'Τιμολόγια', 'Παραγωγές και συνεργασίες', 'Τύπος και συνεργασίες brand', 'Άλλο'],
   kvkk='Διάβασα την <a href="/el/legal/kvkk/" target="_blank" rel="noopener">Ενημέρωση απορρήτου</a> για την επεξεργασία των δεδομένων μου ώστε να απαντηθεί το μήνυμά μου.',
   send='Αποστολή', ok='Το μήνυμά σας έφτασε. Ευχαριστούμε! Θα απαντήσουμε με email το συντομότερο.', err='Η αποστολή απέτυχε. Δοκιμάστε ξανά ή γράψτε στο hello@notiyatro.com.', need='Συμπληρώστε τα υποχρεωτικά πεδία και επιλέξτε το πλαίσιο απορρήτου.', bad_email='Εισαγάγετε έγκυρο email.',
   offices='Τα γραφεία μας', ist='Γραφείο Κωνσταντινούπολης', fra='Γραφείο Φρανκφούρτης', map='Άνοιγμα στους χάρτες ↗', direct='Απευθείας', mail_g='Γενικά', mail_f='Τιμολόγια και πληρωμές', wa='WhatsApp', wa_note='Προτιμούμε τα μηνύματα από τις κλήσεις: έτσι κάθε ερώτηση παίρνει πλήρη απάντηση που μένει στη διάθεσή σας. Είμαστε μόνο ένα μήνυμα μακριά.', follow='Ακολουθήστε μας', desc='Επικοινωνία NO Theatre: γραφεία σε Κωνσταντινούπολη και Φρανκφούρτη, email, WhatsApp και φόρμα.'),
}
CSS = '''<style id="ct-css">body.ctpage main>*:not(#ct){display:none!important}body.ctpage #bgpop{display:none!important}
#ct{padding:clamp(48px,7vw,96px) 0 clamp(56px,8vw,110px);background:#F3EFD8}
#ct .ctk{font:700 13px/1 Gilroy,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#E4452F;margin:0 0 14px}
#ct h1{font-family:"Trim Web",Gilroy,sans-serif;font-weight:700;font-size:clamp(38px,6vw,76px);line-height:.98;letter-spacing:-.02em;margin:0 0 18px;max-width:14ch}
#ct .ctl{font:400 18px/1.55 Gilroy,sans-serif;max-width:62ch;margin:0 0 clamp(32px,4vw,52px)}
.ctg{display:grid;grid-template-columns:1.25fr 1fr;gap:clamp(18px,3vw,36px);align-items:start}
.ctf{background:#fff;border:2px solid #000;border-radius:24px;padding:clamp(22px,3vw,36px)}
.ctf .row{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.ctf label{display:block;font:700 13px/1.3 Gilroy,sans-serif;margin:0 0 14px}
.ctf input,.ctf select,.ctf textarea{display:block;width:100%;margin-top:6px;padding:13px 14px;border:2px solid #000;border-radius:14px;font:400 16px/1.4 Gilroy,sans-serif;background:#fff;color:#000;box-sizing:border-box}
.ctf textarea{min-height:150px;resize:vertical}
.ctf input:focus,.ctf select:focus,.ctf textarea:focus{outline:3px solid #E4452F;outline-offset:1px}
.ctf .ck{display:flex;gap:10px;align-items:flex-start;font-weight:400;font-size:14px}.ctf .ck input{width:18px;height:18px;margin:2px 0 0;flex:none}
.ctf .ck a{color:#000}
.ctf button{background:#E4452F;color:#fff;border:0;border-radius:999px;padding:16px 30px;font:800 16px Gilroy,sans-serif;cursor:pointer}.ctf button:disabled{opacity:.5}
.ctf .msg{margin:14px 0 0;font:700 15px Gilroy,sans-serif}.ctf .msg.ok{color:#1d7f4e}.ctf .msg.err{color:#E4452F}
.ctf .hp{position:absolute;left:-9999px}
.cts{display:grid;gap:14px}
.ctc{background:#fff;border:2px solid #000;border-radius:20px;padding:20px 22px}
.ctc h3{font-family:"Trim Web",Gilroy,sans-serif;font-size:22px;margin:0 0 8px}
.ctc p{font:400 15px/1.5 Gilroy,sans-serif;margin:0 0 10px}
.ctc a.lk{display:inline-block;font:700 14px Gilroy,sans-serif;color:#000;text-decoration:none;border-bottom:2px solid #E4452F;padding-bottom:2px}
.ctc dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 14px;font:400 15px/1.4 Gilroy,sans-serif}.ctc dt{font-weight:700}.ctc dd{margin:0}.ctc dd a{color:#000}
.ctc.dk{background:#000;color:#F3EFD8}.ctc.dk a{color:#F3EFD8}.ctc.dk h3{color:#55D8CA}
.ctc .wa{display:inline-flex;gap:8px;align-items:center;background:#E4452F;color:#fff!important;text-decoration:none;border-radius:999px;padding:11px 18px;font:800 15px Gilroy,sans-serif;margin-top:4px}
@media(max-width:860px){#ct .wrap{padding-left:20px;padding-right:20px}.ctg{grid-template-columns:1fr}.ctf .row{grid-template-columns:1fr}}</style>'''

def src(l): return ROOT / ('index.html' if l == 'tr' else f'{l}/index.html')
def url(l): return '/iletisim/' if l == 'tr' else f'/{l}/iletisim/'
def home(l): return '/' if l == 'tr' else f'/{l}/'

def section(l):
    t = T[l]
    opts = ''.join(f'<option>{x}</option>' for x in t['topics'])
    js = 'const M=%s;' % json.dumps({k: t[k] for k in ('ok', 'err', 'need', 'bad_email')}, ensure_ascii=False) + '''(()=>{const f=document.getElementById('ctform'),m=document.getElementById('ctmsg'),b=f.querySelector('button');
f.addEventListener('submit',async e=>{e.preventDefault();const v=n=>f.elements[n].value.trim();m.className='msg err';m.textContent='';
if(!v('name')||!v('email')||!v('topic')||v('message').length<5||!f.elements.kvkk.checked){m.textContent=M.need;return}
if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v('email'))){m.textContent=M.bad_email;return}
b.disabled=true;try{const r=await fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:v('name'),email:v('email'),phone:v('phone'),topic:v('topic'),message:v('message'),website:v('website'),lang:document.documentElement.lang,page:location.pathname})});
if(r.ok){m.className='msg ok';m.textContent=M.ok;f.reset()}else{const d=await r.json().catch(()=>({}));m.textContent=d.error==='email'?M.bad_email:M.err}}catch(_){m.textContent=M.err}b.disabled=false})})();'''
    return f'''<section id="ct"><div class="wrap">
<p class="ctk">{t["kick"]}</p><h1>{t["h"]}</h1><p class="ctl">{t["lead"]}</p>
<div class="ctg">
<form class="ctf" id="ctform" novalidate>
<div class="row"><label>{t["f_name"]} *<input name="name" autocomplete="name" required maxlength="100"></label><label>{t["f_email"]} *<input name="email" type="email" autocomplete="email" required maxlength="120"></label></div>
<div class="row"><label>{t["f_phone"]}<input name="phone" type="tel" autocomplete="tel" maxlength="25"></label><label>{t["f_topic"]} *<select name="topic" required><option value="">{t["pick"]}</option>{opts}</select></label></div>
<label>{t["f_msg"]} *<textarea name="message" required maxlength="4000"></textarea></label>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<label class="ck"><input type="checkbox" name="kvkk" required><span>{t["kvkk"]}</span></label>
<button type="submit">{t["send"]}</button><p class="msg" id="ctmsg" role="status" aria-live="polite"></p>
</form>
<div class="cts">
<div class="ctc"><h3>{t["fra"]} ({HQ[l]})</h3><p>{FRA}</p><a class="lk" href="{FRA_MAP}" target="_blank" rel="noopener">{t["map"]}</a></div>
<div class="ctc"><h3>{t["ist"]}</h3><p>{IST}</p><a class="lk" href="{IST_MAP}" target="_blank" rel="noopener">{t["map"]}</a></div>
<div class="ctc dk"><h3>{t["direct"]}</h3><dl><dt>{t["mail_g"]}</dt><dd><a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a></dd><dt>{t["wa"]}</dt><dd>+90 530 480 82 92</dd></dl>
<p style="margin:12px 0 10px;font-size:14px;opacity:.85">{t["wa_note"]}</p><a class="wa" href="{WA}" target="_blank" rel="noopener">WhatsApp ↗</a></div>
</div></div></div></section><script>{js}</script>'''

def build():
    n = 0
    for l in LANGS:
        t = T[l]; s = src(l).read_text()
        title = f'{t["title"]} — NO Tiyatro'
        s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{t["desc"]}">', s, count=1)
        def absu(m):
            u = m.group(2)
            if re.match(r'^(/|#|https?:|mailto:|tel:|data:|javascript:|whatsapp:|sms:|\$\{|\')', u) or '+' in u: return m.group(0)
            path = posixpath.normpath(posixpath.join(home(l), u)) + ('/' if u.endswith('/') else '')
            return m.group(1) + path.replace('//', '/') + m.group(3)
        s = re.sub(r'((?:href|src)=")([^"]*)(")', absu, s)
        s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{B}{url(l)}">', s)
        s = re.sub(r'(<link rel="alternate" hreflang="([a-z]{2})" href=")[^"]*(">)', lambda m: m.group(1) + B + url(m.group(2)) + m.group(3), s)
        s = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*(">)', lambda m: m.group(1) + B + url('en') + m.group(2), s)
        s = re.sub(r'(<meta property="og:url" content=")[^"]*(">)', lambda m: m.group(1) + B + url(l) + m.group(2), s)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + title + m.group(2), s)
        s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
        if re.search(r'<body[^>]*class="', s): s = re.sub(r'(<body[^>]*class=")', r'\1ctpage ', s, count=1)
        else: s = s.replace('<body', '<body class="ctpage"', 1)
        s = s.replace('</head>', CSS + '</head>', 1)
        s = s.replace('<main>', '<main>' + section(l), 1)
        s = re.sub(r'(<a href=")[^"]*(" hreflang="([a-z]{2})")', lambda m: m.group(1) + url(m.group(3)) + m.group(2), s)
        out = ROOT / url(l).strip('/') / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(s); n += 1
    return n

def relink():
    # Menüdeki ve sayfalardaki "#iletisim" bağlantıları iletişim sayfasına gider (altbilgi kimliği yerinde kalır).
    n = 0
    for f in ROOT.rglob('index.html'):
        rel = f.relative_to(ROOT).parts
        if rel[0] in ('tools', 'node_modules', 'netlify', 'yonetim'): continue
        l = rel[0] if rel[0] in LANGS[1:] else 'tr'
        s = f.read_text(); t = re.sub(r'href="(?:[^"#]*)#iletisim"', f'href="{url(l)}"', s)
        if t != s: f.write_text(t); n += 1
    return n

def sitemap():
    sm = ROOT / 'sitemap.xml'; s = sm.read_text()
    if '/iletisim/' in s: return 0
    d = datetime.date.today().isoformat()
    alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{B}{url(l)}"/>' for l in LANGS)
    add = ''.join(f'<url><loc>{B}{url(l)}</loc><lastmod>{d}</lastmod>{alt}<priority>0.6</priority></url>\n' for l in LANGS)
    sm.write_text(s.replace('</urlset>', add + '</urlset>')); return 8

if __name__ == '__main__':
    print('contact pages:', build(), 'relinked:', relink(), 'sitemap:', sitemap())
