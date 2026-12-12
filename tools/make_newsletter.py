# E-bülten kayıt bandı (8 dil): sitedeki herkese açık sayfalarda alt bilginin hemen üstüne eklenir.
# Çift onaylıdır: /api/subscribe onay e-postası gönderir. Idempotent: eski bant silinip yeniden eklenir.
import re
from pathlib import Path

ROOT = Path('/home/claude/notiyatro')
SKIP = ('yonetim', 'odeme', 'payment', 'tools', 'node_modules')
KVKK = {'tr': '/yasal/kvkk/', 'en': '/en/legal/kvkk/', 'de': '/de/legal/kvkk/', 'ru': '/ru/legal/kvkk/', 'fr': '/fr/legal/kvkk/', 'es': '/es/legal/kvkk/', 'it': '/it/legal/kvkk/', 'el': '/el/legal/kvkk/'}
T = {
 'tr': dict(k='E-bülten', h='Yeni atölyeleri ilk sen duy!', p='Atölye, kamp ve prodüksiyon duyuruları; kayıtlar açılmadan önce. Ayda en fazla dört e-posta.', ph='E-posta adresin', b='Kaydol',
            c='NO Yapım ve Organizasyon Ltd. Şti.’nin atölye, kamp ve etkinlik duyurularını e-postayla göndermesine onay veriyorum. <a href="{k}">KVKK Aydınlatma Metni</a>’ni okudum. İstediğim zaman tek tıkla ayrılabilirim.',
            ok='Neredeyse tamam! Gelen kutuna bir onay e-postası gönderdik; kaydını tamamlamak için içindeki düğmeye bas.', err_e='Geçerli bir e-posta adresi yaz.', err_c='Devam etmek için onay kutusunu işaretle.', err='Şu an kaydedemedik, birazdan tekrar dene.',
            q_ok='Kaydın onaylandı. Bültene hoş geldin! 🎭', q_out='Bültenden ayrıldın. Bir daha e-posta göndermeyeceğiz.', q_err='Bu bağlantı geçersiz ya da süresi dolmuş.'),
 'en': dict(k='Newsletter', h='Be the first to hear about new workshops!', p='Workshops, camps and productions, before registration opens. At most four emails a month.', ph='Your email address', b='Sign up',
            c='I agree that NO Yapım ve Organizasyon Ltd. Şti. may email me news about workshops, camps and events. I have read the <a href="{k}">privacy notice</a>. I can unsubscribe at any time with one click.',
            ok='Almost there! We’ve sent you a confirmation email; tap the button inside to complete your sign-up.', err_e='Please enter a valid email address.', err_c='Please tick the consent box to continue.', err='We couldn’t sign you up right now. Please try again shortly.',
            q_ok='Your subscription is confirmed. Welcome! 🎭', q_out='You’ve unsubscribed. We won’t email you again.', q_err='This link is invalid or has expired.'),
 'de': dict(k='Newsletter', h='Erfahre als Erste:r von neuen Workshops!', p='Workshops, Camps und Produktionen – noch bevor die Anmeldung öffnet. Höchstens vier E-Mails im Monat.', ph='Deine E-Mail-Adresse', b='Anmelden',
            c='Ich willige ein, dass mir NO Yapım ve Organizasyon Ltd. Şti. Neuigkeiten zu Workshops, Camps und Veranstaltungen per E-Mail sendet. Ich habe die <a href="{k}">Datenschutzhinweise</a> gelesen. Ich kann mich jederzeit mit einem Klick abmelden.',
            ok='Fast geschafft! Wir haben dir eine Bestätigungs-E-Mail geschickt; klicke auf den Button darin, um die Anmeldung abzuschließen.', err_e='Bitte gib eine gültige E-Mail-Adresse ein.', err_c='Bitte setze das Häkchen bei der Einwilligung.', err='Die Anmeldung hat gerade nicht geklappt. Bitte versuche es gleich noch einmal.',
            q_ok='Deine Anmeldung ist bestätigt. Willkommen! 🎭', q_out='Du hast dich abgemeldet. Wir schreiben dir nicht mehr.', q_err='Dieser Link ist ungültig oder abgelaufen.'),
 'ru': dict(k='Рассылка', h='Узнавайте о новых мастер-классах первыми!', p='Мастер-классы, лагеря и постановки — ещё до открытия регистрации. Не более четырёх писем в месяц.', ph='Ваш e-mail', b='Подписаться',
            c='Я согласен(на) получать от NO Yapım ve Organizasyon Ltd. Şti. письма о мастер-классах, лагерях и событиях. Я ознакомился(ась) с <a href="{k}">уведомлением о конфиденциальности</a>. Отписаться можно в любой момент одним кликом.',
            ok='Почти готово! Мы отправили вам письмо для подтверждения; нажмите кнопку в нём, чтобы завершить подписку.', err_e='Введите корректный адрес e-mail.', err_c='Отметьте согласие, чтобы продолжить.', err='Сейчас не удалось оформить подписку. Попробуйте чуть позже.',
            q_ok='Подписка подтверждена. Добро пожаловать! 🎭', q_out='Вы отписались. Мы больше не будем вам писать.', q_err='Ссылка недействительна или устарела.'),
 'fr': dict(k='Newsletter', h='Soyez les premiers informés des nouveaux ateliers !', p='Ateliers, stages et productions, avant l’ouverture des inscriptions. Quatre e-mails par mois au maximum.', ph='Votre adresse e-mail', b='S’inscrire',
            c='J’accepte que NO Yapım ve Organizasyon Ltd. Şti. m’envoie par e-mail des actualités sur ses ateliers, stages et événements. J’ai lu la <a href="{k}">notice de confidentialité</a>. Je peux me désinscrire à tout moment en un clic.',
            ok='Presque terminé ! Nous vous avons envoyé un e-mail de confirmation ; cliquez sur le bouton qu’il contient pour finaliser votre inscription.', err_e='Veuillez saisir une adresse e-mail valide.', err_c='Veuillez cocher la case de consentement.', err='L’inscription n’a pas abouti. Réessayez dans un instant.',
            q_ok='Votre inscription est confirmée. Bienvenue ! 🎭', q_out='Vous êtes désinscrit(e). Nous ne vous écrirons plus.', q_err='Ce lien est invalide ou a expiré.'),
 'es': dict(k='Boletín', h='¡Entérate el primero de los nuevos talleres!', p='Talleres, campamentos y producciones, antes de que se abran las inscripciones. Cuatro correos al mes como máximo.', ph='Tu correo electrónico', b='Suscribirme',
            c='Acepto que NO Yapım ve Organizasyon Ltd. Şti. me envíe por correo novedades sobre talleres, campamentos y eventos. He leído el <a href="{k}">aviso de privacidad</a>. Puedo darme de baja en cualquier momento con un clic.',
            ok='¡Casi listo! Te hemos enviado un correo de confirmación; pulsa el botón que contiene para completar la suscripción.', err_e='Escribe un correo electrónico válido.', err_c='Marca la casilla de consentimiento para continuar.', err='No hemos podido suscribirte ahora. Inténtalo de nuevo en un momento.',
            q_ok='Tu suscripción está confirmada. ¡Bienvenido/a! 🎭', q_out='Te has dado de baja. No volveremos a escribirte.', q_err='Este enlace no es válido o ha caducado.'),
 'it': dict(k='Newsletter', h='Scopri per primo i nuovi workshop!', p='Workshop, campus e produzioni, prima dell’apertura delle iscrizioni. Al massimo quattro e-mail al mese.', ph='Il tuo indirizzo e-mail', b='Iscriviti',
            c='Acconsento a ricevere da NO Yapım ve Organizasyon Ltd. Şti. e-mail con novità su workshop, campus ed eventi. Ho letto l’<a href="{k}">informativa sulla privacy</a>. Posso cancellarmi in qualsiasi momento con un clic.',
            ok='Quasi fatto! Ti abbiamo inviato un’e-mail di conferma; premi il pulsante al suo interno per completare l’iscrizione.', err_e='Inserisci un indirizzo e-mail valido.', err_c='Spunta la casella del consenso per continuare.', err='Non siamo riusciti a iscriverti ora. Riprova tra poco.',
            q_ok='Iscrizione confermata. Benvenuto/a! 🎭', q_out='Ti sei cancellato/a. Non ti scriveremo più.', q_err='Questo link non è valido o è scaduto.'),
 'el': dict(k='Newsletter', h='Μάθε πρώτος για τα νέα εργαστήρια!', p='Εργαστήρια, κατασκηνώσεις και παραγωγές, πριν ανοίξουν οι εγγραφές. Το πολύ τέσσερα email τον μήνα.', ph='Το email σου', b='Εγγραφή',
            c='Συμφωνώ να λαμβάνω από τη NO Yapım ve Organizasyon Ltd. Şti. email με νέα για εργαστήρια, κατασκηνώσεις και εκδηλώσεις. Διάβασα την <a href="{k}">ενημέρωση απορρήτου</a>. Μπορώ να διαγραφώ οποτεδήποτε με ένα κλικ.',
            ok='Σχεδόν έτοιμο! Σου στείλαμε email επιβεβαίωσης· πάτησε το κουμπί μέσα για να ολοκληρώσεις την εγγραφή.', err_e='Γράψε ένα έγκυρο email.', err_c='Τσέκαρε τη συγκατάθεση για να συνεχίσεις.', err='Δεν ήταν δυνατή η εγγραφή τώρα. Δοκίμασε ξανά σε λίγο.',
            q_ok='Η εγγραφή σου επιβεβαιώθηκε. Καλώς ήρθες! 🎭', q_out='Διαγράφηκες. Δεν θα σου ξαναστείλουμε email.', q_err='Ο σύνδεσμος δεν είναι έγκυρος ή έχει λήξει.'),
}
CSS = '''<style id="nl-css">
#bulten{background:#E4452F;color:#fff;padding:clamp(44px,6vw,80px) max(5vw,18px)}
#bulten .nlw{max-width:1180px;margin:0 auto;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(24px,5vw,64px);align-items:center}
#bulten .nlk{color:#F3EFD8;font-weight:800;letter-spacing:.06em;text-transform:uppercase;font-size:14px;margin:0 0 10px}
#bulten h2{color:#fff;font-size:clamp(32px,4vw,52px);line-height:1.02;margin:0 0 14px}
#bulten .nlp{color:#fff;margin:0;font-size:17px;line-height:1.55;max-width:520px}
#bulten form{display:flex;flex-direction:column;gap:12px}
#bulten .nlr{display:flex;gap:10px}
#bulten input[type=email]{flex:1;min-width:0;min-height:54px;border-radius:999px;border:2px solid #000;background:#F3EFD8;color:#000;padding:0 22px;font:600 16px Urbanist,system-ui,sans-serif}
#bulten input[type=email]::placeholder{color:#6b6550}
#bulten input[type=email]:focus{outline:3px solid #fff;outline-offset:2px;background:#fff}
#bulten button{min-height:54px;border-radius:999px;border:2px solid #000;background:#000;color:#fff;font:800 16px Urbanist,system-ui,sans-serif;padding:0 28px;cursor:pointer}
#bulten button:hover{background:#fff;color:#000;border-color:#fff}
#bulten button[disabled]{opacity:.6;cursor:wait}
#bulten .nlc{display:flex;gap:10px;align-items:flex-start;font-size:13px;line-height:1.5;color:#fff}
#bulten .nlc input{margin-top:3px;accent-color:#000;flex:none;width:18px;height:18px}
#bulten .nlc a{color:#fff;font-weight:700}
#bulten .nlm{min-height:20px;font-size:15px;font-weight:800;margin:0}#bulten .nlm:not(:empty){background:#fff;border-radius:14px;padding:12px 16px}
#bulten .nlc.need{outline:3px solid #000;outline-offset:6px;border-radius:6px;animation:nlsh .35s}@keyframes nlsh{25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
#bulten .nlm.ok{color:#0b3d22}#bulten .nlm.bad{color:#9b2a18}
#bulten .nlhp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
@media(max-width:820px){#bulten .nlw{grid-template-columns:1fr}#bulten .nlr{flex-direction:column}}
</style>'''
RX = re.compile(r'<style id="nl-css">.*?</style>|<section id="bulten".*?</section><script id="nl-js">.*?</script>', re.S)

def band(l):
    t = T[l]
    js = ('<script id="nl-js">(()=>{const f=document.getElementById("nlf");if(!f)return;const m=document.getElementById("nlm"),b=f.querySelector("button"),M=' +
          __import__('json').dumps({k: t[k] for k in ('ok', 'err_e', 'err_c', 'err', 'q_ok', 'q_out', 'q_err')}, ensure_ascii=False) +
          ';const say=(x,ok)=>{m.textContent=x;m.className="nlm "+(ok?"ok":"bad")};'
          'const q=new URLSearchParams(location.search).get("bulten");if(q){say(q==="ok"?M.q_ok:q==="cikis"?M.q_out:M.q_err,q!=="hata");}'
          'f.consent.addEventListener("change",()=>f.querySelector(".nlc").classList.remove("need"));f.addEventListener("submit",async e=>{e.preventDefault();const em=f.email.value.trim();'
          'if(!/^[^\\s@,;]+@[^\\s@,;]+\\.[^\\s@,;]{2,}$/.test(em))return say(M.err_e);if(!f.consent.checked){const c=f.querySelector(".nlc");c.classList.remove("need");void c.offsetWidth;c.classList.add("need");f.consent.focus();return say(M.err_c)}'
          'b.disabled=true;try{const r=await fetch("/api/subscribe",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({email:em,consent:true,lang:document.documentElement.lang||"tr",src:location.pathname.slice(0,40),website:f.website.value})});'
          'if(r.ok){say(M.ok,true);f.reset()}else{const d=await r.json().catch(()=>({}));say(d.error==="email"?M.err_e:M.err)}}catch(_){say(M.err)}b.disabled=false})})()</script>')
    return (f'<section id="bulten" aria-labelledby="nl-h"><div class="nlw"><div><p class="nlk">{t["k"]}</p><h2 id="nl-h">{t["h"]}</h2><p class="nlp">{t["p"]}</p></div>'
            f'<form id="nlf" novalidate><div class="nlr"><label class="nlhp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>'
            f'<input type="email" name="email" inputmode="email" autocomplete="email" placeholder="{t["ph"]}" aria-label="{t["ph"]}" required><button type="submit">{t["b"]}</button></div>'
            f'<label class="nlc"><input type="checkbox" name="consent"><span>{t["c"].format(k=KVKK[l])}</span></label><p class="nlm" id="nlm" role="status" aria-live="polite"></p></form></div></section>' + js)

def main():
    n = 0
    for f in ROOT.rglob('index.html'):
        if any(p in f.parts for p in SKIP): continue
        s = f.read_text()
        if '<footer' not in s or '</head>' not in s: continue
        m = re.search(r'<html lang="([a-z]{2})', s); l = m.group(1) if m and m.group(1) in T else 'tr'
        s = RX.sub('', s)
        s = s.replace('</head>', CSS + '</head>', 1)
        i = s.find('<footer')
        s = s[:i] + band(l) + s[i:]
        f.write_text(s); n += 1
    print('newsletter band', n)

if __name__ == '__main__':
    main()
