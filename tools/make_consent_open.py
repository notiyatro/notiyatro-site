# Açık sözleşme onay sayfası: /onay/<slug>/ (TR) ve /en/consent/<slug>/ (EN).
# programs.json'da consentLink:true olan programlar için. Önceki kayıtlı katılımcılar (ör. Royal Central
# Şubat → 23–25 Nisan aktarımı) başvuru formu doldurmadan güncel sözleşmeyi onaylar; 18 yaş altında veli onaylar.
# WhatsApp'tan tek bir bağlantı olarak herkese gönderilir. build.sh'ta make_consent.py'dan sonra çalışır.
import pathlib, json
from make_consent import CSS
ROOT = pathlib.Path('/home/claude/notiyatro')
T = {
    'tr': dict(base='onay', legal='/yasal/', title='Güncel sözleşme onayı', h='Güncel sözleşmeni onayla',
               lead='<b>{p}</b> programının tarihi değiştiği için güncel katılım sözleşmesini onaylamanı rica ediyoruz. Başvuru formu doldurman gerekmiyor: bilgilerini yaz, sözleşmeyi oku ve onayla. Katılımcı 18 yaşından küçükse sözleşmeyi veli / yasal temsilci onaylar.',
               name='Katılımcının adı soyadı', birth='Katılımcının doğum tarihi', email='E-posta', phone='Telefon (WhatsApp)',
               minor='Katılımcı 18 yaşından küçük. Sözleşmeyi veli / yasal temsilci onaylayacak.',
               gname='Veli / yasal temsilcinin adı soyadı', grel='Yakınlık', rels=[['anne', 'Anne'], ['baba', 'Baba'], ['vasi', 'Yasal vasi'], ['diger', 'Diğer yasal temsilci']],
               gphone='Velinin telefonu (WhatsApp)', gemail='Velinin e-postası', pick='Seç',
               scroll='Onaylayabilmek için sözleşmeyi sonuna kadar kaydırarak oku.',
               cb='Atölye Katılım Sözleşmesi’ni ve <a href="/yasal/on-bilgilendirme/" target="_blank" rel="noopener">Ön Bilgilendirme Formu</a>’nu okudum, kabul ediyorum. <a href="/yasal/kvkk/" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a>’ni okudum.',
               cbg='Velisi / yasal temsilcisi olduğum katılımcı adına Atölye Katılım Sözleşmesi’ni ve <a href="/yasal/on-bilgilendirme/" target="_blank" rel="noopener">Ön Bilgilendirme Formu</a>’nu okudum, kabul ediyorum. <a href="/yasal/kvkk/" target="_blank" rel="noopener">KVKK Aydınlatma Metni</a>’ni okudum.',
               media='<b>İsteğe bağlı:</b> Program sırasında çekilen ve benim (veli isem katılımcının) yer aldığım fotoğraf ve videoların tanıtım amacıyla kullanılmasına açık rıza veriyorum. Bu onayı her zaman geri alabilirim.',
               wa='Kaydımın durumuyla ilgili bildirimleri WhatsApp’tan da almak istiyorum.',
               btn='Sözleşmeyi onayla', ok='Teşekkürler! Sözleşme onayın kaydedildi. Kaydını yeni tarihlere aktarıp onay e-postasını göndereceğiz.',
               err='Bir sorun oldu, lütfen tekrar dene.', bad='Bu bağlantı geçersiz.',
               errs=dict(name='Lütfen ad soyadı yaz.', birth='Lütfen doğum tarihini kontrol et.', email='Lütfen geçerli bir e-posta yaz.', phone='Lütfen telefon numarasını yaz.',
                         g_name='Lütfen velinin adını soyadını yaz.', g_relation='Lütfen yakınlığı seç.', g_phone='Lütfen velinin telefonunu yaz.', g_email='Lütfen velinin e-postasını yaz.',
                         consent='Lütfen onay kutusunu işaretle.', read='Önce sözleşmeyi sonuna kadar kaydır.', locked='Çok fazla deneme oldu, biraz sonra tekrar dene.')),
    'en': dict(base='en/consent', legal='/en/legal/', title='Updated agreement', h='Accept your updated agreement',
               lead='As the dates of <b>{p}</b> have changed, we kindly ask you to accept the updated participation agreement. No application form is needed: enter your details, read the agreement and confirm. If the participant is under 18, the parent or legal guardian accepts the agreement.',
               name='Participant’s full name', birth='Participant’s date of birth', email='Email', phone='Phone (WhatsApp)',
               minor='The participant is under 18. The parent or legal guardian will accept the agreement.',
               gname='Full name of the parent / legal guardian', grel='Relationship', rels=[['anne', 'Mother'], ['baba', 'Father'], ['vasi', 'Legal guardian'], ['diger', 'Other legal representative']],
               gphone='Guardian’s phone (WhatsApp)', gemail='Guardian’s email', pick='Select',
               scroll='Please scroll to the end of the agreement to accept it.',
               cb='I have read and accept the Workshop Participation Agreement and the <a href="/en/legal/on-bilgilendirme/" target="_blank" rel="noopener">Pre-Information Form</a>. I have read the <a href="/en/legal/kvkk/" target="_blank" rel="noopener">Privacy Notice</a>.',
               cbg='On behalf of the participant I am the parent / legal guardian of, I have read and accept the Workshop Participation Agreement and the <a href="/en/legal/on-bilgilendirme/" target="_blank" rel="noopener">Pre-Information Form</a>. I have read the <a href="/en/legal/kvkk/" target="_blank" rel="noopener">Privacy Notice</a>.',
               media='<b>Optional:</b> I consent to photos and videos of me (of the participant, if I am the parent / guardian) taken during the programme being used for promotional purposes. I can withdraw this at any time.',
               wa='I would like to receive updates about my registration on WhatsApp too.',
               btn='Accept the agreement', ok='Thank you! Your acceptance has been recorded. We will move your registration to the new dates and email you a confirmation.',
               err='Something went wrong, please try again.', bad='This link is invalid.',
               errs=dict(name='Please enter the full name.', birth='Please check the date of birth.', email='Please enter a valid email.', phone='Please enter the phone number.',
                         g_name='Please enter the guardian’s full name.', g_relation='Please select the relationship.', g_phone='Please enter the guardian’s phone.', g_email='Please enter the guardian’s email.',
                         consent='Please tick the box.', read='Please scroll to the end of the agreement first.', locked='Too many attempts, please try again later.')),
}
EXTRA = '''.f{display:grid;grid-template-columns:1fr 1fr;gap:12px 14px;margin:18px 0 6px}.f label{font-size:13px;font-weight:800;display:block}.f input,.f select{display:block;width:100%;margin-top:5px;padding:11px 13px;border:2px solid #000;border-radius:12px;font:300 15px Gilroy,Arial,sans-serif;background:#fff}
.full{grid-column:1/-1}.mn{grid-column:1/-1;background:#FFF4E5;border:2px solid #E4452F;border-radius:12px;padding:10px 14px;font-size:14px;font-weight:800}@media(max-width:620px){.f{grid-template-columns:1fr}.c{padding:22px}}'''

def page(l, pid, start, title):
    t = T[l]
    tj = json.dumps(dict(t, pid=pid, start=start), ensure_ascii=False)
    rel = ''.join(f'<option value="{v}">{n}</option>' for v, n in t['rels'])
    js = '''const T=%s;const $=i=>document.getElementById(i);let READ=false,MINOR=false;
function age(b){const m=/^(\\d{4})-(\\d{2})-(\\d{2})$/.exec(b);if(!m)return null;const d=new Date(T.start+'T12:00:00Z');let a=d.getUTCFullYear()-+m[1];if(d.getUTCMonth()+1<+m[2]||(d.getUTCMonth()+1===+m[2]&&d.getUTCDate()<+m[3]))a--;return a}
function upd(){const a=age($('birth').value);MINOR=a!==null&&a<18;$('gw').hidden=!MINOR;$('cbt').innerHTML=MINOR?T.cbg:T.cb;const opt=T.base==='onay'?' (katılımcının, isteğe bağlı)':' (participant, optional)';$('em').textContent=T.email+(MINOR?opt:'');$('ph').textContent=T.phone+(MINOR?opt:'')}
$('birth').addEventListener('change',upd);$('birth').addEventListener('input',upd);upd();
(async()=>{try{const h=await (await fetch(T.legal+'atolye-sozlesmesi/')).text();const m=new DOMParser().parseFromString(h,'text/html').querySelector('main');m.querySelectorAll('a').forEach(a=>a.setAttribute('target','_blank'));$('box').innerHTML=m.innerHTML;
const chk=()=>{const x=$('box');if(x.scrollTop+x.clientHeight>=x.scrollHeight-24&&!READ){READ=true;$('cb').disabled=false;$('hint').classList.add('ok');$('hint').textContent='✓'}};$('box').addEventListener('scroll',chk);chk()}catch(e){$('box').textContent=T.err}})();
$('form').addEventListener('submit',async e=>{e.preventDefault();const M=$('msg');M.className='msg err';M.textContent='';
if(!READ)return M.textContent=T.errs.read;if(!$('cb').checked)return M.textContent=T.errs.consent;
const v=i=>$(i).value.trim();const body={p:T.pid,lang:T.base==='onay'?'tr':'en',name:v('name'),birth:v('birth'),email:v('email'),phone:v('phone'),consent:true,waOptIn:$('wa').checked,media:$('media').checked};
if(MINOR)body.guardian={name:v('gname'),relation:$('grel').value,phone:v('gphone'),email:v('gemail')};
$('go').disabled=true;try{const r=await fetch('/api/consent',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const d=await r.json().catch(()=>({}));
if(!r.ok){$('go').disabled=false;M.textContent=T.errs[d.error]||T.err;return}$('main').innerHTML='<div class="okbox">'+T.ok+'</div>';window.scrollTo(0,0)}catch(_){$('go').disabled=false;M.textContent=T.err}});''' % tj
    return f'''<!DOCTYPE html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>{t["title"]} · {title} — NO Tiyatro</title><link rel="icon" href="/favicon.svg"><style>{CSS}{EXTRA}</style></head><body>
<div class="top"><a href="{'/' if l == 'tr' else '/en/'}"><img src="/img/mail-mark.png" alt="NO Tiyatro"></a></div>
<div class="c" id="main"><h1>{t["h"]}</h1><p>{t["lead"].replace('{p}', title)}</p>
<form id="form" novalidate><div class="f">
<label class="full">{t["name"]}<input id="name" autocomplete="name" required></label>
<label class="full">{t["birth"]}<input id="birth" type="date" required></label>
<div class="mn" id="gw" hidden><span>{t["minor"]}</span><div class="f" style="margin:10px 0 2px">
<label class="full">{t["gname"]}<input id="gname"></label>
<label>{t["grel"]}<select id="grel"><option value="">{t["pick"]}</option>{rel}</select></label>
<label>{t["gphone"]}<input id="gphone" type="tel" autocomplete="tel"></label>
<label class="full">{t["gemail"]}<input id="gemail" type="email" autocomplete="email"></label></div></div>
<label><span id="em">{t["email"]}</span><input id="email" type="email" autocomplete="email"></label>
<label><span id="ph">{t["phone"]}</span><input id="phone" type="tel" autocomplete="tel"></label>
</div>
<div class="box" id="box" tabindex="0"></div><p class="hint" id="hint">{t["scroll"]}</p>
<label class="cb"><input type="checkbox" id="cb" disabled><span id="cbt"></span></label>
<label class="cb"><input type="checkbox" id="media"><span>{t["media"]}</span></label>
<label class="cb"><input type="checkbox" id="wa" checked><span>{t["wa"]}</span></label>
<button id="go" type="submit">{t["btn"]}</button><p class="msg" id="msg"></p></form></div>
<script>{js}</script></body></html>'''

if __name__ == '__main__':
    d = json.loads((ROOT / 'data/programs.json').read_text())
    n = 0
    for p in d['programs']:
        if not p.get('consentLink'):
            continue
        slug = p.get('consentSlug') or p['id']
        for l in T:
            out = ROOT / T[l]['base'] / slug / 'index.html'
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(l, p['id'], p.get('start') or '', p['title'][l]))
            n += 1
    print('open consent pages:', n)
