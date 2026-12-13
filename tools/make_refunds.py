# Panel: İadeler bölümü (iade takibi). /api/admin/refunds ile çalışır.
# Sol menüde "Kayıtlar" altına "İadeler" sekmesini ve görünümünü ekler; Özet ekranına son günü yaklaşan iadeler için uyarı koyar.
import re
from pathlib import Path
F = Path('/home/claude/notiyatro/yonetim/index.html')

CSS = r'''<style id="rf-css">
body.a2in #panel>#v-ref{background:none;padding:0;border:0!important;box-shadow:none!important}
#v-ref .rfk{display:flex;gap:12px;flex-wrap:wrap;margin:0 0 18px}#v-ref .rfk div{background:#fff;border:1.5px solid #e6e1c8;border-radius:16px;padding:14px 18px;min-width:150px;font-size:13px;color:#666}
#v-ref .rfk b{display:block;font:700 24px "Trim Web",Gilroy,sans-serif;color:#000}#v-ref .rfk .hot b{color:#E4452F}
#v-ref .rfbar{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:0 0 14px;flex-wrap:wrap}#v-ref h3{font:700 18px "Trim Web",Gilroy,sans-serif;margin:22px 0 10px}
#v-ref .rfc{background:#fff;border:1.5px solid #e6e1c8;border-radius:18px;padding:16px 18px;margin:0 0 12px}
#v-ref .rfc.hot{border-color:#E4452F;box-shadow:0 0 0 3px rgba(228,69,47,.08)}
#v-ref .rft{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;flex-wrap:wrap}#v-ref .rft b{font-size:16px}#v-ref .rfa{font:700 20px "Trim Web",Gilroy,sans-serif;white-space:nowrap}
#v-ref .rfm{font-size:13px;color:#555;margin:6px 0 0;line-height:1.6}#v-ref .rfm span+span:before{content:" · ";color:#bbb}
#v-ref .due{display:inline-block;font-size:12px;font-weight:800;padding:4px 10px;border-radius:999px;background:#eef6f0;color:#1d7a46;margin-top:8px}
#v-ref .due.soon{background:#fff3df;color:#9a5b00}#v-ref .due.late{background:#E4452F;color:#fff}
#v-ref .rfx{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}#v-ref .rfx button{font:700 13px Urbanist,system-ui,sans-serif;border-radius:999px;padding:8px 14px;cursor:pointer;border:1.5px solid #000;background:#fff;color:#000}
#v-ref .rfx button.pri{background:#000;color:#fff}#v-ref .rfx button.lt{border-color:#ccc;color:#555}
#v-ref form.rff{background:#faf8ef;border:1.5px dashed #d8d1ae;border-radius:14px;padding:14px;margin-top:12px;display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px;align-items:end}
#v-ref form.rff label{display:flex;flex-direction:column;gap:4px;font-size:12px;font-weight:700;color:#444}#v-ref form.rff .full{grid-column:1/-1}
#v-ref form.rff input,#v-ref form.rff select,#v-ref form.rff textarea{min-height:40px;border:1.5px solid #bdbdbd;border-radius:10px;padding:6px 10px;font:500 14px Urbanist,system-ui,sans-serif;background:#fff}
#v-ref form.rff textarea{min-height:60px}#v-ref form.rff .chk{flex-direction:row;align-items:flex-start;gap:8px;font-weight:600}#v-ref form.rff .chk input{min-height:auto;margin-top:2px}
#v-ref form.rff .err{color:#b3261e;font-size:13px;grid-column:1/-1}#v-ref .rfh{font-size:12px;color:#777;margin-top:10px}#v-ref .rfh summary{cursor:pointer;font-weight:700}
#v-ref .rfh li{margin:2px 0}#v-ref .empty{background:#ecf6ef;color:#1d7a46;font-weight:700;padding:14px 16px;border-radius:14px}
#v-ref .rfd{opacity:.85}#v-ref .ok{display:inline-block;font-size:12px;font-weight:800;padding:4px 10px;border-radius:999px;background:#ecf6ef;color:#1d7a46;margin-top:8px}
#v-ref .cx{background:#eee;color:#555}
#rfwarn{display:flex;gap:12px;align-items:center;justify-content:space-between;background:#fff1ee;border:1.5px solid #E4452F;border-radius:16px;padding:14px 18px;margin:0 0 16px;font-size:14px}
#rfwarn b{color:#E4452F}#rfwarn button{all:unset;cursor:pointer;font-weight:800;color:#E4452F;font-size:13px}
</style>'''

JS = r'''<script id="rf-js">(()=>{const $=i=>document.getElementById(i),P=$("panel");if(!P)return;
const tok=()=>{try{return sessionStorage.getItem("no_adm")||""}catch(_){return ""}};
const call=(m,b)=>fetch("/api/admin/refunds",{method:m,headers:{Authorization:"Bearer "+tok(),...(b?{"Content-Type":"application/json"}:{})},body:b?JSON.stringify(b):undefined});
const E=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const tl=n=>Number(n).toLocaleString("tr-TR",{maximumFractionDigits:2})+" TL";
const fd=d=>d?new Date(String(d).length===10?d+"T12:00:00+03:00":d).toLocaleDateString("tr-TR",{day:"numeric",month:"long",year:"numeric",timeZone:"Europe/Istanbul"}):"";
const ft=d=>new Date(d).toLocaleString("tr-TR",{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit",timeZone:"Europe/Istanbul"});
const left=(t,d)=>Math.round((Date.parse(d+"T00:00:00Z")-Date.parse(t+"T00:00:00Z"))/864e5);
const MET={card:"Kart iadesi",bank:"Havale / EFT",other:"Diğer"};
let rt=null,rv=null,data=null;
function boot(){const side=$("a2side"),tabs=side&&side.querySelector(".adm-tabs");if(!tabs||$("v-ref"))return !!$("v-ref");
 rt=document.createElement("button");rt.className="tab";rt.setAttribute("role","tab");rt.dataset.v="ref";rt.setAttribute("aria-selected","false");
 rt.innerHTML='<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/><path d="M12 8v4l3 2"/></svg>İadeler <span class="n" id="n-ref"></span>';
 const after=tabs.querySelector('.tab[data-v="bank"]')||tabs.querySelector('.tab[data-v="orders"]');after?after.after(rt):tabs.append(rt);
 rv=document.createElement("div");rv.id="v-ref";rv.hidden=true;P.append(rv);
 rt.addEventListener("click",()=>{tabs.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-selected",x===rt));P.querySelectorAll(":scope>[id^='v-']").forEach(v=>{v.hidden=v!==rv});
  const t=$("a2t"),d=$("a2d");if(t)t.textContent="İadeler";if(d)d.textContent="İade talepleri, söz verilen son günler ve durumları. Son günü yaklaşan iadeler için her sabah hello@ adresine hatırlatma gider; iade yapılınca buradan işaretle, istersen kişiye e-posta da gitsin.";
  const h=$("a2head");if(h)h.classList.remove("big");load();window.scrollTo({top:0})});
 tabs.querySelectorAll(".tab").forEach(x=>{if(x!==rt)x.addEventListener("click",()=>{rv.hidden=true;rt.setAttribute("aria-selected","false")})});
 badge();return true}
async function fetchList(){const r=await call("GET").catch(()=>null);if(!r||!r.ok)return null;data=await r.json();return data}
async function badge(){const d=await fetchList();if(!d)return;const open=d.refunds.filter(x=>x.status==="open"),hot=open.filter(x=>left(d.today,x.dueAt)<=2);const n=$("n-ref");if(n){n.textContent=open.length||"";n.style.background=hot.length?"#E4452F":"";n.style.color=hot.length?"#fff":""}warn(d)}
function warn(d){const hv=$("v-home");if(!hv)return;const old=$("rfwarn");if(old)old.remove();const hot=d.refunds.filter(x=>x.status==="open"&&left(d.today,x.dueAt)<=2);if(!hot.length)return;
 const late=hot.filter(x=>left(d.today,x.dueAt)<0).length;const w=document.createElement("div");w.id="rfwarn";
 w.innerHTML=`<span><b>${hot.length} iade</b>${late?` (${late} tanesinin son günü geçti)`:" için son gün yaklaşıyor"}: ${hot.map(x=>E(x.name)+" · "+tl(x.amount)).join(", ")}</span><button type="button">İadelere git →</button>`;
 w.querySelector("button").onclick=()=>rt&&rt.click();hv.prepend(w)}
function dueTag(t,x){const l=left(t,x.dueAt);const c=l<0?"late":l<=2?"soon":"";return `<span class="due ${c}">Son gün ${fd(x.dueAt)} · ${l<0?(-l)+" gün geçti":l===0?"bugün":l===1?"yarın":l+" gün kaldı"}</span>`}
function hist(x){return `<details class="rfh"><summary>Geçmiş</summary><ul>${(x.history||[]).map(h=>`<li>${ft(h.at)} · ${E(h.what)} <i>(${E(h.by||"")})</i></li>`).join("")}</ul></details>`}
function card(t,x){const l=left(t,x.dueAt);const meta=[x.program?E(x.program):"",MET[x.method]||"",x.email?E(x.email):"",x.phone?E(x.phone):"","Talep: "+fd(x.requestedAt)].filter(Boolean).map(s=>`<span>${s}</span>`).join("");
 return `<div class="rfc${l<=2?" hot":""}" data-id="${E(x.id)}"><div class="rft"><div><b>${E(x.name)}</b><div class="rfm">${meta}</div>${dueTag(t,x)}</div><div class="rfa">${tl(x.amount)}</div></div>
 ${x.reason?`<div class="rfm">Neden: ${E(x.reason)}</div>`:""}${x.note?`<div class="rfm">Not: ${E(x.note)}</div>`:""}
 <div class="rfx"><button type="button" class="pri" data-a="done">İade yapıldı</button><button type="button" data-a="edit">Düzenle</button><button type="button" class="lt" data-a="cancel">Talebi kapat</button></div><div class="slot"></div>${hist(x)}</div>`}
function doneCard(x){return `<div class="rfc rfd" data-id="${E(x.id)}"><div class="rft"><div><b>${E(x.name)}</b><div class="rfm">${[x.program?E(x.program):"",MET[x.method]||"",x.email?E(x.email):""].filter(Boolean).map(s=>`<span>${s}</span>`).join("")}</div>
 ${x.status==="done"?`<span class="ok">İade yapıldı · ${fd(x.doneAt)}${x.ref?" · işlem no "+E(x.ref):""}${x.mailedAt?" · e-posta gönderildi":""}</span>`:`<span class="ok cx">Kapatıldı (iade yapılmadı)</span>`}</div><div class="rfa">${tl(x.amount)}</div></div>
 <div class="rfx">${x.status==="done"&&x.email?`<button type="button" class="lt" data-a="mail">${x.mailedAt?"E-postayı tekrar gönder":"“İadeniz gönderildi” e-postası gönder"}</button>`:""}<button type="button" class="lt" data-a="reopen">Yeniden aç</button></div>${hist(x)}</div>`}
function render(){const d=data;if(!d){rv.innerHTML='<p class="sub">Yüklenemedi.</p>';return}
 const open=d.refunds.filter(x=>x.status==="open"),closed=d.refunds.filter(x=>x.status!=="open"),hot=open.filter(x=>left(d.today,x.dueAt)<=2);
 const sum=open.reduce((t,x)=>t+Number(x.amount),0);
 rv.innerHTML=`<div class="rfk"><div><b>${open.length}</b>açık iade</div><div><b>${tl(sum)}</b>ödenecek toplam</div><div class="${hot.length?"hot":""}"><b>${hot.length}</b>son günü yakın / geçmiş</div></div>
 <div class="rfbar"><h3 style="margin:0">Açık iadeler</h3><button type="button" class="btn solid" id="rfnew">+ Yeni iade talebi</button></div><div id="rfnewslot"></div>
 ${open.length?open.map(x=>card(d.today,x)).join(""):'<div class="empty">Açık iade yok.</div>'}
 ${closed.length?`<h3>Tamamlananlar</h3>${closed.slice(0,40).map(doneCard).join("")}`:""}`;
 $("rfnew").onclick=()=>newForm()}
async function load(){rv.innerHTML='<p class="sub">Yükleniyor…</p>';await fetchList();render();badge()}
const today=()=>new Date().toLocaleDateString("en-CA",{timeZone:"Europe/Istanbul"});
const addDays=(n)=>{const d=new Date(Date.now()+n*864e5);return d.toLocaleDateString("en-CA",{timeZone:"Europe/Istanbul"})};
function newForm(){const s=$("rfnewslot");if(s.innerHTML){s.innerHTML="";return}
 s.innerHTML=`<form class="rff" id="rfform"><label>Ad soyad<input name="name" required></label><label>E-posta<input name="email" type="email" placeholder="başvurudaki e-posta"></label><label>Telefon<input name="phone"></label>
 <label>Tutar (TL)<input name="amount" inputmode="decimal" required placeholder="24.000"></label><label>Program<input name="program" placeholder="boş bırakırsan başvurudan alınır"></label>
 <label>İade yöntemi<select name="method"><option value="card">Kart iadesi</option><option value="bank">Havale / EFT</option><option value="other">Diğer</option></select></label>
 <label>Talep tarihi<input name="requestedAt" type="date" value="${today()}"></label><label>Söz verilen son gün<input name="dueAt" type="date" required value="${addDays(7)}"></label>
 <label>E-posta dili<select name="lang"><option value="tr">Türkçe</option><option value="en">English</option></select></label>
 <label class="full">Neden<input name="reason" placeholder="ör. kamp iptali, cayma hakkı"></label><label class="full">Not<textarea name="note"></textarea></label>
 <p class="full rfm">E-posta bir başvuruyla eşleşirse kayıt o başvuruya bağlanır; program adı ve hitap oradan alınır.</p><div class="err" id="rferr"></div><div class="full"><button class="btn solid" type="submit">Kaydet</button></div></form>`;
 $("rfform").onsubmit=async e=>{e.preventDefault();const f=e.target,b=Object.fromEntries(new FormData(f));b.action="create";const btn=f.querySelector("button");btn.disabled=true;
  const r=await call("POST",b).catch(()=>null);const x=r?await r.json().catch(()=>({})):{};if(!r||!r.ok){$("rferr").textContent={name:"Ad soyad gerekli.",amount:"Geçerli bir tutar yaz.",due:"Son günü seç."}[x.error]||"Kaydedilemedi.";btn.disabled=false;return}load()}}
rvClick();
function rvClick(){document.addEventListener("click",async e=>{const b=e.target.closest("#v-ref [data-a]");if(!b)return;const c=b.closest(".rfc"),id=c.dataset.id,x=data.refunds.find(r=>r.id===id);if(!x)return;const slot=c.querySelector(".slot");const a=b.dataset.a;
 if(a==="done"){if(slot.innerHTML){slot.innerHTML="";return}
  slot.innerHTML=`<form class="rff"><label>İade tarihi<input name="doneAt" type="date" value="${today()}"></label><label>İşlem / dekont no (isteğe bağlı)<input name="ref"></label>
  ${x.email?`<label class="chk full"><input type="checkbox" name="notify" checked> ${E(x.name)} kişisine (${E(x.email)}) “İadeniz gönderildi” e-postası gönder: ${tl(x.amount)}${x.program?" · "+E(x.program):""}, ${x.method==="card"?"ödeme yaptığı karta":x.method==="bank"?"banka hesabına":""} gönderildiği yazar.</label>`:'<p class="full rfm">E-posta adresi yok; kişiye e-posta gitmez.</p>'}
  <div class="err"></div><div class="full"><button class="btn solid" type="submit">Onayla: iade yapıldı</button></div></form>`;
  slot.querySelector("form").onsubmit=async ev=>{ev.preventDefault();const f=ev.target,bt=f.querySelector("button");bt.disabled=true;
   const r=await call("POST",{action:"done",id,doneAt:f.doneAt.value,ref:f.ref.value,notify:!!(f.notify&&f.notify.checked)}).catch(()=>null);const y=r?await r.json().catch(()=>({})):{};
   if(!r||!r.ok){f.querySelector(".err").textContent="Kaydedilemedi.";bt.disabled=false;return}if(f.notify&&f.notify.checked&&!y.mailed)alert("İade işaretlendi ama e-posta gönderilemedi. Tamamlananlar bölümünden tekrar deneyebilirsin.");load()};return}
 if(a==="edit"){if(slot.innerHTML){slot.innerHTML="";return}
  slot.innerHTML=`<form class="rff"><label>Tutar (TL)<input name="amount" value="${x.amount}"></label><label>Söz verilen son gün<input name="dueAt" type="date" value="${E(x.dueAt)}"></label>
  <label>İade yöntemi<select name="method">${Object.entries(MET).map(([k,v])=>`<option value="${k}"${k===x.method?" selected":""}>${v}</option>`).join("")}</select></label><label>E-posta<input name="email" value="${E(x.email)}"></label>
  <label class="full">Not<textarea name="note">${E(x.note||"")}</textarea></label><div class="err"></div><div class="full"><button class="btn solid" type="submit">Kaydet</button></div></form>`;
  slot.querySelector("form").onsubmit=async ev=>{ev.preventDefault();const f=ev.target;const r=await call("POST",{action:"update",id,amount:f.amount.value,dueAt:f.dueAt.value,method:f.method.value,email:f.email.value,note:f.note.value}).catch(()=>null);
   if(!r||!r.ok){f.querySelector(".err").textContent="Kaydedilemedi: tutarı ve tarihi kontrol et.";return}load()};return}
 if(a==="cancel"){const why=prompt(x.name+" için iade talebi kapatılsın mı? (İade yapılmayacaksa.) İstersen nedenini yaz:","");if(why===null)return;await call("POST",{action:"cancel",id,note:why});load();return}
 if(a==="reopen"){if(!confirm("Kayıt yeniden açık iadelere alınsın mı?"))return;await call("POST",{action:"reopen",id});load();return}
 if(a==="mail"){if(!confirm(x.email+" adresine “İadeniz gönderildi” e-postası gönderilsin mi?"))return;b.disabled=true;const r=await call("POST",{action:"mail",id}).catch(()=>null);const y=r?await r.json().catch(()=>({})):{};alert(y.mailed?"E-posta gönderildi.":"E-posta gönderilemedi.");load()}})}
const tick=()=>{if(boot())clearInterval(iv)};const iv=setInterval(tick,300);tick();
new MutationObserver(()=>{if(data&&!$("rfwarn")&&$("v-home")&&!$("v-home").hidden)warn(data)}).observe(P,{childList:true,subtree:true});
setInterval(()=>{if(!document.hidden&&rt)badge()},300000);
})()</script>'''

s = F.read_text()
s = re.sub(r'<style id="rf-css">.*?</style>|<script id="rf-js">.*?</script>', '', s, flags=re.S)
s = s.replace('</head>', CSS + '</head>', 1)
j = s.rindex('</body>')
s = s[:j] + JS + s[j:]
F.write_text(s)
print('refunds panel')
