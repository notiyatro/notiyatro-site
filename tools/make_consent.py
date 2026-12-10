# Birlikte Gel sözleşme onay sayfası: /onay/?b=… (TR) ve /en/consent/?b=… (EN).
# Ücreti arkadaşı ödeyen katılımcı, kendi adına sözleşmeyi okuyup onaylar. Sözleşme metni sitedeki
# yasal sayfadan (o dilde) çekilip kaydırılabilir kutuda gösterilir. build.sh'ta make_legal'dan sonra çalışır.
import pathlib, json
ROOT = pathlib.Path('/home/claude/notiyatro')
T = {
    'tr': dict(path='onay', legal='/yasal/', title='Katılım sözleşmesi onayı', h='Sözleşmeni onayla', load='Yükleniyor…',
               lead='<b>{p}</b> kaydının ücreti Birlikte Gel ile ödendi. Kaydının tamamlanması için aşağıdaki sözleşmeyi kendi adına okuyup onaylaman gerekiyor.',
               lead_g='<b>{n}</b> adına <b>{p}</b> kaydının ücreti Birlikte Gel ile ödendi. Katılımcı 18 yaşından küçük olduğu için sözleşmeyi veli / yasal temsilci olarak sizin onaylamanız gerekiyor.',
               lead_tg='<b>{n}</b> adına yapılan <b>{p}</b> kaydı ve ödemesi yeni tarihlere aktarıldı. Katılımcı 18 yaşından küçük olduğu için güncel sözleşmeyi veli / yasal temsilci olarak sizin onaylamanız gerekiyor.',
               lead_t='<b>{p}</b> kaydın ve ödemen yeni tarihlere aktarıldı. Program tarihi değiştiği için aşağıdaki güncel sözleşmeyi kendi adına okuyup onaylaman gerekiyor.',
               scroll='Onaylayabilmek için sözleşmeyi sonuna kadar kaydırarak oku.',
               cb='{c}’ni ve <a href="{pre}on-bilgilendirme/" target="_blank" rel="noopener">Ön Bilgilendirme Formu</a>’nu okudum, kabul ediyorum. <a href="{pre}kvkk/" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a>’ni okudum.',
               g='Veli / yasal temsilcinin adı soyadı', btn='Sözleşmeyi onayla', ok='Teşekkürler! Sözleşme onayın kaydedildi. Kaydın tamamlandı; program bilgilerini e-postayla göndereceğiz.',
               done='Bu kayıt için sözleşme onayı zaten alınmış. Teşekkürler!', bad='Bu bağlantı geçersiz ya da süresi dolmuş. Lütfen hello@notiyatro.com adresine yaz.',
               err='Bir sorun oldu, lütfen tekrar dene.', need='Lütfen onay kutusunu işaretle.', gneed='Lütfen velinin adını soyadını yaz.',
               kamp='Kamp Katılım Sözleşmesi', atolye='Atölye Katılım Sözleşmesi'),
    'en': dict(path='en/consent', legal='/en/legal/', title='Participation agreement', h='Accept your agreement', load='Loading…',
               lead='Your place on <b>{p}</b> has been paid with the Come Together registration. To complete your registration, please read and accept the agreement below in your own name.',
               lead_g='The place of <b>{n}</b> on <b>{p}</b> has been paid with the Come Together registration. As the participant is under 18, the agreement must be accepted by you as parent or legal guardian.',
               lead_tg='The registration and payment of <b>{n}</b> for <b>{p}</b> have been moved to the new dates. As the participant is under 18, the updated agreement must be accepted by you as parent or legal guardian.',
               lead_t='Your registration and payment for <b>{p}</b> have been moved to the new dates. As the dates have changed, please read and accept the updated agreement below in your own name.',
               scroll='Please scroll to the end of the agreement to accept it.',
               cb='I have read and accept the {c} and the <a href="{pre}on-bilgilendirme/" target="_blank" rel="noopener">Pre-Information Form</a>. I have read the <a href="{pre}kvkk/" target="_blank" rel="noopener">Privacy Notice</a>.',
               g='Full name of the parent / legal guardian', btn='Accept the agreement', ok='Thank you! Your acceptance has been recorded and your registration is complete. We will email you the programme details.',
               done='The agreement has already been accepted for this registration. Thank you!', bad='This link is invalid or has expired. Please write to hello@notiyatro.com.',
               err='Something went wrong, please try again.', need='Please tick the box.', gneed='Please enter the guardian’s full name.',
               kamp='Camp Participation Agreement', atolye='Workshop Participation Agreement'),
}
CSS = '''@font-face{font-family:"Trim Web";font-display:swap;src:url(/img/fonts/trim-web-bold.woff2) format("woff2")}
@font-face{font-family:Gilroy;font-weight:300;font-display:swap;src:url(/img/fonts/gilroy-light.woff2) format("woff2")}
@font-face{font-family:Gilroy;font-weight:800;font-display:swap;src:url(/img/fonts/gilroy-extrabold.woff2) format("woff2")}
*{box-sizing:border-box}[hidden]{display:none!important}body{margin:0;background:#F3EFD8;color:#000;font:300 16px/1.6 Gilroy,Arial,sans-serif}
.top{padding:22px 24px}.top img{height:30px;display:block}
.c{max-width:780px;margin:0 auto 60px;background:#fff;border:2px solid #000;border-radius:22px;padding:30px}
h1{font:700 clamp(30px,5vw,46px)/1.05 "Trim Web",Arial,sans-serif;margin:0 0 14px}b{font-weight:800}
.box{height:420px;overflow:auto;border:1px solid #ccc;border-radius:12px;padding:18px 20px;margin:20px 0 8px;font-size:14px;line-height:1.6;background:#FBFAF4}
.box h1{font-size:26px}.box h2{font:700 18px/1.2 "Trim Web",Arial,sans-serif;margin:20px 0 8px}.box .kick2{display:none}.box dl,.box dd{margin:0}.box dt{font-weight:800;margin-top:6px}
.hint{font-size:13px;color:#7a5600;margin:0 0 16px}.hint.ok{color:#1d7f4e}
label.cb{display:flex;gap:12px;align-items:flex-start;font-size:14px;margin:6px 0 14px}label.cb input{margin-top:4px;width:18px;height:18px}
.g{display:block;font-size:14px;font-weight:800;margin:0 0 14px}.g input{display:block;width:100%;margin-top:6px;padding:12px 14px;border:2px solid #000;border-radius:12px;font:inherit}
button{background:#E4452F;color:#fff;border:0;border-radius:999px;font:800 16px Gilroy,Arial,sans-serif;padding:15px 28px;cursor:pointer}button:disabled{opacity:.45;cursor:default}
.msg{margin-top:14px;font-weight:800}.msg.err{color:#E4452F}.okbox{background:#E9FAF2;border:2px solid #1d7f4e;border-radius:14px;padding:18px;font-weight:800}'''

MEDIA = {'tr': '<b>İsteğe bağlı:</b> Program sırasında çekilen ve benim (veli isem katılımcının) yer aldığım fotoğraf ve videoların tanıtım amacıyla kullanılmasına açık rıza veriyorum. Bu onayı her zaman geri alabilirim.',
         'en': '<b>Optional:</b> I consent to photos and videos of me (of the participant, if I am the parent / guardian) taken during the programme being used for promotional purposes. I can withdraw this at any time.'}

def page(l):
    t = T[l]
    js = '''const T=%s;const $=i=>document.getElementById(i);const b=new URLSearchParams(location.search).get('b')||'';let A=null,READ=false;
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function fail(m){$('main').innerHTML='<p class="msg err">'+m+'</p>'}
(async()=>{try{const r=await fetch('/api/consent?b='+encodeURIComponent(b));if(!r.ok)return fail(T.bad);A=await r.json();
if(A.done){$('main').innerHTML='<div class="okbox">'+T.done+'</div>';return}
$('lead').innerHTML=(A.reason==='transfer'?(A.minor?T.lead_tg:T.lead_t):A.minor?T.lead_g:T.lead).replace('{p}',esc(A.program)).replace('{n}',esc(A.name));
const cname=T[A.kind];$('cbt').innerHTML=T.cb.replace('{c}',cname).replace(/\\{pre\\}/g,T.legal);
if(A.minor)$('gw').hidden=false;
const h=await (await fetch(T.legal+(A.kind==='kamp'?'kamp':'atolye')+'-sozlesmesi/')).text();const d=new DOMParser().parseFromString(h,'text/html');const m=d.querySelector('main');
m.querySelectorAll('a[href^="../"]').forEach(a=>{a.setAttribute('target','_blank')});$('box').innerHTML=m.innerHTML;$('form').hidden=false;$('load').hidden=true;
const chk=()=>{const x=$('box');if(x.scrollTop+x.clientHeight>=x.scrollHeight-24&&!READ){READ=true;$('cb').disabled=false;$('hint').classList.add('ok');$('hint').textContent='✓'}};$('box').addEventListener('scroll',chk);chk();
}catch(e){fail(T.err)}})();
$('form').addEventListener('submit',async e=>{e.preventDefault();$('msg').textContent='';$('msg').className='msg err';
if(!$('cb').checked)return $('msg').textContent=T.need;const g=$('gn').value.trim();if(A.minor&&g.length<3)return $('msg').textContent=T.gneed;
$('go').disabled=true;try{const r=await fetch('/api/consent',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({b,consent:true,media:$('media').checked,guardianName:g||undefined})});
if(!r.ok)throw 0;$('main').innerHTML='<div class="okbox">'+T.ok+'</div>'}catch(_){$('go').disabled=false;$('msg').textContent=T.err}});''' % json.dumps(t, ensure_ascii=False)
    return f'''<!DOCTYPE html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>{t["title"]} — NO Tiyatro</title><link rel="icon" href="/favicon.svg"><style>{CSS}</style></head><body>
<div class="top"><a href="{'/' if l == 'tr' else '/en/'}"><img src="/img/mail-mark.png" alt="NO Tiyatro"></a></div>
<div class="c" id="main"><h1>{t["h"]}</h1><p id="lead"></p><p id="load">{t["load"]}</p>
<form id="form" hidden novalidate><div class="box" id="box" tabindex="0"></div><p class="hint" id="hint">{t["scroll"]}</p>
<label class="cb"><input type="checkbox" id="cb" disabled><span id="cbt"></span></label>
<label class="g" id="gw" hidden>{t["g"]}<input id="gn" autocomplete="name"></label>
<label class="cb"><input type="checkbox" id="media"><span>{MEDIA[l]}</span></label>
<button id="go" type="submit">{t["btn"]}</button><p class="msg" id="msg"></p></form></div>
<script>{js}</script></body></html>'''

if __name__ == '__main__':
    for l in T:
        out = ROOT / T[l]['path'] / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page(l))
    print('consent pages: 2')
