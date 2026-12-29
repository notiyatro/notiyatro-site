# Havale: banka bilgileri (IBAN, QR, tutar) sözleşme onaylanmadan gösterilmez; onay sunucuya kaydedilir (29.12.2026).
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
JS = r"""<script id="bank-gate">(()=>{const B=new URLSearchParams(location.search).get("b");if(!B)return;const EN=document.documentElement.lang==="en";const $=i=>document.getElementById(i);
const L=EN?{note:"To see the bank transfer details, read the participation agreement above to the end and tick the box.",btn:"Accept the agreement and show bank details",need:"Please read the agreement to the end and tick the box first.",gc:"Please enter the parent / guardian name and tick the guardian box.",err:"Something went wrong, please try again."}:{note:"Havale bilgilerini görmek için yukarıdaki katılım sözleşmesini sonuna kadar okuyup kutuyu işaretle.",btn:"Sözleşmeyi onayla ve havale bilgilerini göster",need:"Önce sözleşmeyi sonuna kadar okuyup kutuyu işaretle.",gc:"Lütfen veli / yasal temsilci adını yazıp veli kutusunu işaretle.",err:"Bir sorun oldu, lütfen tekrar dene."};
const hideSel=[".bank .ibanbox",".bank .qr",".bank .bnote"];let open=false;
const show=v=>{hideSel.forEach(s=>{const e=document.querySelector(s);if(e)e.style.display=v?"":"none"});const d=$("b-done");if(d)d.style.display=v?"":"none";const g=$("b-gate");if(g)g.style.display=v?"none":"";const n=$("b-gate-note");if(n)n.style.display=v?"none":""};
const reveal=()=>{open=true;show(true);const c=$("b-consent");if(c){c.checked=true;c.disabled=true}const box=document.querySelector(".bank .ibanbox");if(box)box.scrollIntoView({behavior:"smooth",block:"center"})};
const init=async()=>{const bank=$("bank");const c=$("b-consent");if(!bank||!c||!$("b-done")||$("b-gate"))return !!$("b-gate");
let d=null;try{d=await (await fetch("/api/application?b="+encodeURIComponent(B))).json()}catch(_){}
if(!d||d.status==="paid")return true;
const n=document.createElement("p");n.id="b-gate-note";n.className="bnote";n.textContent=L.note;
const btn=document.createElement("button");btn.type="button";btn.id="b-gate";btn.className="btn paybtn";btn.textContent=L.btn;
const done=$("b-done");done.parentNode.insertBefore(btn,done);const ct=$("ctwrap");if(ct)ct.parentNode.insertBefore(n,ct);
if(d.consentDone||d.status==="payment_reported"){reveal();return true}
show(false);
btn.addEventListener("click",async()=>{const m=$("m-bconsent");if(!c.checked){if(m)m.textContent=L.need;const b=$("ctbox");if(b)b.focus();return}
let gc={};if(d.minor){const nm=($("gc-name")||{}).value||"";const ok=($("gc-ok")||{}).checked;if(nm.trim().length<3||!ok){if(m)m.textContent=L.gc;return}gc={guardianName:nm.trim(),guardianConsent:true}}
btn.disabled=true;let r=null;try{r=await (await fetch("/api/application",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({b:B,action:"consent",consent:true,media:!!($("b-media")||{}).checked,...gc})})).json()}catch(_){}
btn.disabled=false;if(r&&r.ok){if(m)m.textContent="";reveal()}else if(m)m.textContent=r&&r.error==="g_consent"?L.gc:L.err});return true};
let tries=0;const t=setInterval(async()=>{tries++;if(await init()||tries>600)clearInterval(t)},500)})()</script>"""
for f in ['odeme/index.html', 'en/payment/index.html']:
    p = ROOT / f; s = p.read_text(encoding='utf-8')
    if 'id="bank-gate"' in s: print(f, 'zaten var'); continue
    s = s.replace('</body>', JS + '</body>', 1); p.write_text(s, encoding='utf-8'); print(f, 'ok')
