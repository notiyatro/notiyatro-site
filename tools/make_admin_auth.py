# Yönetim paneli: kişiye özel giriş (e-posta + şifre + yeni cihazda e-posta kodu), şifre belirleme,
# "Hesap" çubuğu (tüm oturumları kapat, şifre değiştir). Idempotent: auth-css / auth-js bloklarını yeniler.
import re
from pathlib import Path
F = Path('/home/claude/notiyatro/yonetim/index.html')

CSS = '''<style id="auth-css">
#login .af{display:block;margin:0 0 14px}#login .af label{display:block;font:700 14px Gilroy,system-ui,sans-serif;margin:0 0 6px}
#login .af input{width:100%}#login .alink{display:inline-block;margin:12px 0 0;background:none;border:0;padding:0;color:#E4452F;font:700 14px Gilroy,system-ui,sans-serif;text-decoration:underline;cursor:pointer}
#login .ahint{margin:10px 0 0;font:500 13px/1.45 Gilroy,system-ui,sans-serif;color:#666}#login .aok{margin:12px 0 0;padding:12px 14px;border-radius:12px;background:#EAF6EC;color:#1f5d2c;font:600 14px/1.45 Gilroy,system-ui,sans-serif}
#login .acode{font:800 30px/1 Gilroy,system-ui,sans-serif!important;letter-spacing:10px;text-align:center}
#acct{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin:0 0 18px;padding:12px 16px;border:1px solid #ECE6CC;border-radius:14px;background:#fff;font:600 14px Gilroy,system-ui,sans-serif}
#acct b{font-weight:800}#acct .sp{flex:1}#acct button{background:none;border:1.5px solid #000;border-radius:999px;padding:7px 14px;font:700 13px Gilroy,system-ui,sans-serif;cursor:pointer}
#acct button.red{border-color:#E4452F;color:#E4452F}#acct .warn{flex-basis:100%;color:#9b2a18;font-weight:600}
#acct .users{flex-basis:100%;display:flex;flex-wrap:wrap;gap:8px;font-weight:500;color:#555}#acct .users span{background:#F6F4EA;border-radius:999px;padding:5px 12px}
</style>'''

JS = r'''<script id="auth-js">(()=>{const $=i=>document.getElementById(i),L=$("login"),P=$("panel");if(!L||!P)return;
const st=(k,v)=>{try{v===undefined?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(_){}},gt=k=>{try{return localStorage.getItem(k)||""}catch(_){return ""}};
const post=(b,tok)=>fetch("/api/admin/auth",{method:"POST",headers:Object.assign({"Content-Type":"application/json"},tok?{Authorization:"Bearer "+tok}:{}),body:JSON.stringify(b)}).then(async r=>({ok:r.ok,status:r.status,d:await r.json().catch(()=>({}))}));
const err=$("lerr"),pw=$("pw"),btn=L.querySelector("button[type=submit]");
const show=(m,ok)=>{err.hidden=false;err.textContent=m;err.style.background=ok?"#EAF6EC":"";err.style.color=ok?"#1f5d2c":"";err.style.borderColor=ok?"#bfe3c6":""};
const hide=()=>{err.hidden=true;err.style.background="";err.style.color="";err.style.borderColor=""};
const M={bad_login:"E-posta ya da şifre hatalı.",no_password:"Bu hesap için henüz şifre belirlenmemiş. Aşağıdaki “Şifre belirle / unuttum” bağlantısını kullan.",locked:"Çok fazla hatalı deneme. 15 dakika sonra tekrar dene.",rate_limited:"Çok fazla deneme. Biraz bekleyip tekrar dene.",mail_failed:"Kod e-postası gönderilemedi. Biraz sonra tekrar dene.",code_expired:"Kodun süresi doldu. Tekrar giriş yap.",legacy_off:"Ortak şifreyle giriş kapatıldı. E-posta adresin ve kendi şifrenle gir.",link_expired:"Bağlantının süresi dolmuş. Yeni bir bağlantı iste.",weak_password:"Şifre en az 10 karakter olmalı, harf ve rakam içermeli."};
// E-posta alanı
const lab=L.querySelector('label[for="pw"]');if(lab)lab.textContent="Şifre";
const ef=document.createElement("div");ef.className="af";ef.innerHTML='<label for="aem">E-posta</label><input id="aem" type="email" autocomplete="username" inputmode="email" placeholder="ornek@notiyatro.com">';
L.insertBefore(ef,lab||pw);$("aem").value=gt("no_adm_email");
const links=document.createElement("div");links.innerHTML='<button type="button" class="alink" id="aforgot">Şifre belirle / unuttum</button><p class="ahint">Yeni bir cihazdan girişte e-postana 6 haneli bir kod gelir. “Beni hatırla” işaretliyse bu cihaz 30 gün koda sormaz.</p>';
L.appendChild(links);
let pass=false,step="pw",CID="";
const finish=d=>{const rem=!!d.remember;try{sessionStorage.setItem("no_adm",d.token)}catch(_){}st("no_adm_rem",rem?"1":"0");if(rem){st("no_adm_keep",d.token);if(d.device)st("no_adm_dev",d.device)}else st("no_adm_keep");
pw.value=d.token;pass=true;restore();L.requestSubmit?L.requestSubmit():btn.click()};
const codeUI=(to)=>{step="code";ef.hidden=true;if(lab)lab.textContent="E-postana ("+to+") gelen 6 haneli kod";pw.type="text";pw.value="";pw.autocomplete="one-time-code";pw.inputMode="numeric";pw.maxLength=6;pw.classList.add("acode");btn.textContent="Kodu doğrula";$("aforgot").textContent="Baştan başla";pw.focus()};
const restore=()=>{step="pw";ef.hidden=false;if(lab)lab.textContent="Şifre";pw.type="password";pw.autocomplete="current-password";pw.removeAttribute("inputmode");pw.removeAttribute("maxlength");pw.classList.remove("acode");btn.textContent="Giriş yap";$("aforgot").textContent="Şifre belirle / unuttum"};
L.addEventListener("submit",async e=>{if(pass){pass=false;return}e.preventDefault();e.stopImmediatePropagation();hide();
 const rem=!!($("rem")&&$("rem").checked);btn.disabled=true;
 try{if(step==="code"){const r=await post({action:"verify",cid:CID,code:pw.value,remember:rem});if(r.ok)return finish(r.d);
   if(r.d.error==="bad_code"){show("Kod hatalı. Kalan deneme: "+r.d.left);pw.value="";return}show(M[r.d.error]||"Giriş yapılamadı.");restore();return}
  const em=$("aem").value.trim();
  if(!em){// geçiş dönemi: ortak şifre
   const r=await fetch("/api/admin/auth",{headers:{Authorization:"Bearer "+pw.value}}).then(async x=>({ok:x.ok,d:await x.json().catch(()=>({}))}));
   if(r.ok){pass=true;L.requestSubmit?L.requestSubmit():btn.click();return}show(r.d.error==="legacy_off"?M.legacy_off:"E-posta adresini yaz.");return}
  st("no_adm_email",em);
  const r=await post({action:"login",email:em,password:pw.value,device:gt("no_adm_dev")});
  if(r.ok&&r.d.token)return finish(r.d);
  if(r.ok&&r.d.code){CID=r.d.cid;codeUI(r.d.to);show("Kodu e-postana gönderdik. 10 dakika geçerli.",true);return}
  show(M[r.d.error]||"Giriş yapılamadı.")}catch(_){show("Bağlantı hatası. Tekrar dene.")}finally{btn.disabled=false}},true);
$("aforgot").addEventListener("click",async()=>{hide();if(step==="code"){restore();pw.value="";return}const em=$("aem").value.trim();if(!em){show("Önce e-posta adresini yaz.");$("aem").focus();return}
 const r=await post({action:"start",email:em});show(r.ok?"Bu adres panele kayıtlıysa, şifre belirleme bağlantısı e-postana gönderildi (30 dakika geçerli).":(M[r.d.error]||"Gönderilemedi."),r.ok)});
// Şifre belirleme bağlantısı (?sifre=...)
const q=new URLSearchParams(location.search),T=q.get("sifre");
if(T){history.replaceState(null,"",location.pathname);const box=document.createElement("form");box.className="adm-login fld";box.id="setpw";box.innerHTML='<h2 style="margin:0 0 6px;font:800 22px Gilroy,system-ui,sans-serif">Yeni şifreni belirle</h2><p class="ahint" style="margin:0 0 14px">En az 10 karakter; harf ve rakam içersin. Başka bir sitede kullandığın bir şifre olmasın.</p><div class="af"><label for="np1">Yeni şifre</label><input id="np1" type="password" autocomplete="new-password" required minlength="10"></div><div class="af"><label for="np2">Yeni şifre (tekrar)</label><input id="np2" type="password" autocomplete="new-password" required minlength="10"></div><p class="pay-alert" id="nperr" hidden></p><button class="btn solid" type="submit" style="width:100%">Şifremi kaydet</button>';
 L.hidden=true;L.parentNode.insertBefore(box,L);
 box.addEventListener("submit",async e=>{e.preventDefault();const a=$("np1").value,b=$("np2").value,ne=$("nperr");ne.hidden=true;if(a!==b){ne.hidden=false;ne.textContent="İki şifre aynı değil.";return}
  const r=await post({action:"setpw",t:T,password:a});if(!r.ok){ne.hidden=false;ne.textContent=M[r.d.error]||"Kaydedilemedi.";return}
  box.remove();L.hidden=false;if(r.d.email){$("aem").value=r.d.email;st("no_adm_email",r.d.email)}st("no_adm_dev");show("Şifren kaydedildi. Şimdi e-posta adresin ve yeni şifrenle giriş yap.",true);pw.focus()})}
// Hesap çubuğu
const tok=()=>{try{return sessionStorage.getItem("no_adm")||""}catch(_){return ""}};
const acct=async()=>{let a=$("acct");if(!a){a=document.createElement("div");a.id="acct";P.insertBefore(a,P.firstChild)}
 const r=await fetch("/api/admin/auth",{headers:{Authorization:"Bearer "+tok()}}).then(x=>x.ok?x.json():null).catch(()=>null);if(!r||!r.user){a.hidden=true;return}a.hidden=false;
 const u=r.user,own=u.role==="owner";
 a.innerHTML='<span><b>'+u.name.replace(/[<>&]/g,"")+'</b> olarak giriş yapıldı'+(own?" · tam yetki":" · WhatsApp hariç tüm bölümler")+'</span><span class="sp"></span>'+(r.personal?'<button type="button" id="apw">Şifremi değiştir</button><button type="button" class="red" id="aall">Tüm oturumlarımı kapat</button>':'')+(own&&r.personal?'<button type="button" class="red" id="aevery">Herkesin oturumunu kapat</button>':'')+(r.personal?'':'<span class="warn">Ortak şifreyle girdin. Lütfen “Çıkış” yapıp e-posta adresinle “Şifre belirle” bağlantısını kullan; sen kişisel hesabınla girdiğinde ortak şifreler kapanır.</span>')+'<div class="users" id="ausers"></div>';
 const bye=()=>{try{sessionStorage.removeItem("no_adm")}catch(_){}st("no_adm_keep");st("no_adm_dev");location.reload()};
 $("apw")&&($("apw").onclick=async()=>{const em=gt("no_adm_email")||"";if(!em)return alert("E-posta adresi bulunamadı.");await post({action:"start",email:em});alert("Şifre değiştirme bağlantısı "+em+" adresine gönderildi (30 dakika geçerli).")});
 $("aall")&&($("aall").onclick=async()=>{if(!confirm("Bu cihaz dahil, hesabındaki tüm oturumlar kapanacak ve hatırlanan cihazlar unutulacak. Devam?"))return;const x=await post({action:"logoutAll"},tok());if(x.ok)bye()});
 $("aevery")&&($("aevery").onclick=async()=>{if(!confirm("Senin ve Karen'ın tüm oturumları kapanacak; herkes yeniden kodla giriş yapacak. Devam?"))return;const x=await post({action:"logoutAll",everyone:true},tok());if(x.ok)bye()});
 if(own&&r.personal){const s=await post({action:"status"},tok());if(s.ok){$("ausers").innerHTML=s.d.users.map(x=>'<span>'+x.name.replace(/[<>&]/g,"")+': '+(x.hasPassword?(x.lastLogin?"son giriş "+new Date(x.lastLogin).toLocaleString("tr-TR",{dateStyle:"short",timeStyle:"short"}):"şifre belirlendi"):"şifre henüz belirlenmedi")+'</span>').join("")}}};
let was=P.hidden;new MutationObserver(()=>{if(was&&!P.hidden)acct();was=P.hidden}).observe(P,{attributes:true,attributeFilter:["hidden"]});if(!P.hidden)acct();
const o=$("out");o&&o.addEventListener("click",()=>{st("no_adm_keep");const a=$("acct");a&&(a.hidden=true);restore()});
})()</script>'''

PWA_HEAD = ('<!--pwa--><link rel="manifest" href="/yonetim/manifest.webmanifest"><meta name="theme-color" content="#000000">'
  '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
  '<meta name="apple-mobile-web-app-status-bar-style" content="black"><meta name="apple-mobile-web-app-title" content="NO Panel">'
  '<link rel="apple-touch-icon" href="/yonetim/apple-icon.png"><!--/pwa-->')
PWA_JS = r'''<script id="pwa-js">(()=>{if("serviceWorker"in navigator)navigator.serviceWorker.register("/yonetim/sw.js",{scope:"/yonetim/"}).catch(()=>{});
const app=matchMedia("(display-mode: standalone)").matches||navigator.standalone;if(app)return;let ev=null;
const ios=/iPhone|iPad|iPod/.test(navigator.userAgent);
const put=()=>{if(document.getElementById("pwabtn"))return;const L=document.getElementById("login");if(!L)return;const d=document.createElement("div");d.id="pwabtn";d.style.cssText="margin:16px 0 0;padding:14px 16px;border-radius:14px;background:#000;color:#E0DBBA;font:600 14px/1.45 Gilroy,system-ui,sans-serif;max-width:440px";
d.innerHTML=ios?'<b style="color:#fff">NO Panel’i ana ekrana ekle:</b> Safari’de alttaki <b>Paylaş</b> simgesine, sonra <b>Ana Ekrana Ekle</b>’ye dokun.':'<b style="color:#fff">NO Panel’i uygulama olarak yükle</b><br><button type="button" style="margin-top:10px;background:#E4452F;color:#fff;border:0;border-radius:999px;padding:10px 18px;font:800 14px Gilroy,system-ui,sans-serif;cursor:pointer">Uygulamayı yükle</button>';
L.after(d);const b=d.querySelector("button");b&&(b.onclick=async()=>{if(!ev)return;ev.prompt();await ev.userChoice.catch(()=>{});ev=null;d.remove()})};
addEventListener("beforeinstallprompt",e=>{e.preventDefault();ev=e;put()});if(ios)put();addEventListener("appinstalled",()=>{const d=document.getElementById("pwabtn");d&&d.remove()})})()</script>'''

def main():
    s = F.read_text()
    s = re.sub(r'<style id="auth-css">.*?</style>|<script id="auth-js">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<!--pwa-->.*?<!--/pwa-->|<script id="pwa-js">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<link rel="apple-touch-icon"[^>]*>', '', s)
    s = s.replace('</head>', PWA_HEAD + CSS + '</head>', 1)
    j = s.rindex('</body>')
    s = s[:j] + JS + PWA_JS + s[j:]
    F.write_text(s)
    print('admin auth: kişiye özel giriş')

if __name__ == '__main__':
    main()
