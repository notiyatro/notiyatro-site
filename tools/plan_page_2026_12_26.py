# Parçalı ödeme ara/son ödeme sayfası: /odeme/parcali/?b=… (TR) ve /en/payment/part/?b=… (EN).
import json, pathlib
R = pathlib.Path('/home/claude/notiyatro-site')
T = {
 'tr': dict(path='odeme/parcali/index.html', lang='tr', loc='tr-TR', title='Parçalı ödeme · NO Tiyatro', other='/en/payment/part/', h='Parçalı ödeme',
   paid='Ödenen', rem='Kalan', total='Toplam', due='Son gün', amt='Bu ödemede ödemek istediğin tutar (TL)', hint='En az {m}, en fazla {x}. Kalan tutarın tamamını da ödeyebilirsin.',
   all='Kalanın tamamı', holder='Kart üzerindeki isim', no='Kart numarası', exp='Son kullanma (AA/YY)', cvv='CVV', pay='{a} öde', paying='Bankaya yönlendiriliyorsun…',
   hist='Ödemelerin', done='Ödemelerin tamamlandı, kaydın kesinleşti. Kampta görüşmek üzere!', closed='Parçalı ödemenin son günü geçti. Lütfen hello@notiyatro.com adresine yaz.',
   bad='Bu ödeme bağlantısı geçersiz. Bağlantıyı e-postandaki butondan açtığından emin ol.', rule='Son güne kadar tamamlanmazsa kaydın iptal edilir; ödediğin tutardan toplam tutarın (yukarıda) %{p}’u hizmet bedeli olarak düşülür, kalanı kişiye özel kredi kodu olarak verilir (Kamp Katılım Sözleşmesi, madde 4.1.3).',
   sec='Kart bilgilerin NO Tiyatro’nun sunucularına iletilmez. Ödeme, Tosla İşim altyapısında 3D Secure ile alınır. Taksit uygulanmaz.',
   err=dict(amount='Tutarı kontrol et: en az {m}, en fazla {x}.', holder='Kart üzerindeki ismi yaz.', cardno='Kart numarası geçersiz görünüyor.', exp='Son kullanma tarihini AA/YY olarak yaz.', expired='Kartın son kullanma tarihi geçmiş.', cvv='CVV 3 ya da 4 haneli olmalı.', gateway='Ödeme sistemi şu an yanıt vermiyor. Biraz sonra tekrar dene.', network='Bağlantı kurulamadı. İnternetini kontrol edip tekrar dene.')),
 'en': dict(path='en/payment/part/index.html', lang='en', loc='en-GB', title='Instalment payment · NO Theatre', other='/odeme/parcali/', h='Instalment payment',
   paid='Paid', rem='Remaining', total='Total', due='Deadline', amt='Amount you want to pay now (TL)', hint='Minimum {m}, maximum {x}. You can also pay the full remaining amount.',
   all='Full remaining amount', holder='Name on card', no='Card number', exp='Expiry (MM/YY)', cvv='CVV', pay='Pay {a}', paying='Redirecting you to the bank…',
   hist='Your payments', done='Your payments are complete and your registration is confirmed. See you at camp!', closed='The deadline for instalment payments has passed. Please write to hello@notiyatro.com.',
   bad='This payment link is not valid. Make sure you opened it from the button in your email.', rule='If the full amount is not paid by the deadline, your registration is cancelled; {p}% of your total (shown above) is deducted from the amount paid as a service fee and the rest is issued as a personal credit code (Camp Participation Agreement, clause 4.1.3).',
   sec='Your card details are never sent to NO Theatre’s servers. Payment is taken with 3D Secure on the Tosla İşim platform. No card instalments.',
   err=dict(amount='Check the amount: minimum {m}, maximum {x}.', holder='Enter the name on the card.', cardno='The card number looks invalid.', exp='Enter the expiry date as MM/YY.', expired='This card has expired.', cvv='CVV must be 3 or 4 digits.', gateway='The payment system is not responding. Please try again shortly.', network='Could not connect. Check your internet and try again.')),
}
CSS = """@font-face{font-family:"Trim Web";font-weight:100 900;font-display:swap;src:url(/img/fonts/trim-web-bold.woff2) format("woff2")}@font-face{font-family:"Gilroy";font-weight:100 500;font-display:swap;src:url(/img/fonts/gilroy-light.woff2) format("woff2")}@font-face{font-family:"Gilroy";font-weight:600 900;font-display:swap;src:url(/img/fonts/gilroy-extrabold.woff2) format("woff2")}
*{box-sizing:border-box}body{margin:0;background:#f4f2ea;color:#111;font:16px/1.55 Gilroy,Arial,sans-serif}header{background:#000;padding:18px 22px}header img{display:block;width:150px;height:auto}main{max-width:560px;margin:0 auto;padding:28px 18px 60px}h1{font:700 40px/1.05 "Trim Web",Gilroy,Arial,sans-serif;margin:0 0 6px}.prog{margin:0 0 22px;font-weight:700}
.box{background:#fff;border-radius:18px;padding:20px 22px;margin:0 0 16px}.sum{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.sum div small{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:#666;font-weight:800}.sum div b{font:700 24px/1.1 "Trim Web",Gilroy,Arial,sans-serif}.sum .rem b{color:#E4452F}
.bar{grid-column:1/-1;height:10px;border-radius:99px;background:#eee;overflow:hidden}.bar i{display:block;height:100%;background:#000}
label{display:block;font-weight:800;font-size:14px;margin:14px 0 6px}input{width:100%;font:inherit;font-size:17px;padding:12px 14px;border:1.5px solid #bbb;border-radius:12px;background:#fff}input:focus{outline:none;border-color:#000}input[aria-invalid=true]{border-color:#E4452F}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}.hint{font-size:13px;color:#555;margin:6px 0 0}.msg{color:#E4452F;font-size:13px;font-weight:700;min-height:0;margin-top:4px}.all{appearance:none;border:0;background:none;color:#111;text-decoration:underline;font:inherit;font-size:13px;font-weight:800;cursor:pointer;padding:0;margin-left:6px}
button.pay{width:100%;margin-top:20px;appearance:none;border:0;border-radius:999px;background:#000;color:#fff;font:800 17px Gilroy,Arial,sans-serif;padding:16px;cursor:pointer}button.pay:disabled{opacity:.5}.sec,.rule{font-size:13px;color:#555;margin:14px 0 0}.alert{background:#fde8e5;color:#8a1f12;border-radius:12px;padding:12px 14px;font-weight:700;margin:0 0 14px}.ok{background:#e6f4ea;color:#1d5f3a;border-radius:14px;padding:16px 18px;font-weight:700}
ol.hist{margin:0;padding-left:20px;font-size:14px}h2{font:700 20px "Trim Web",Gilroy,Arial,sans-serif;margin:0 0 8px}"""
JS = r"""(()=>{const T=__T__,$=i=>document.getElementById(i),B=new URLSearchParams(location.search).get('b');
const f=n=>new Intl.NumberFormat(T.loc,{maximumFractionDigits:2}).format(n)+' TL',dd=d=>new Date(d+'T12:00:00+03:00').toLocaleDateString(T.loc,{day:'numeric',month:'long',year:'numeric',timeZone:'Europe/Istanbul'});
const show=(id,t)=>{const e=$(id);e.hidden=false;if(t!=null)e.textContent=t};let MIN=0,MAX=0;
(async()=>{let d=null;try{const r=await fetch('/api/application?b='+encodeURIComponent(B||''));if(r.ok)d=await r.json()}catch(_){}
if(!d||!d.plan||!d.plan.active){show('bad',T.bad);return}
const P=d.plan;$('prog').textContent=(d.title&&(d.title[T.lang]||d.title.tr))||'';$('s-paid').textContent=f(P.paid);$('s-rem').textContent=f(P.remaining);$('s-total').textContent=f(P.total);$('s-due').textContent=dd(P.due)+(T.lang==='tr'?', 23.59':', 23:59');$('bar').style.width=Math.min(100,P.paid/P.total*100)+'%';
$('hist').innerHTML=(P.payments||[]).map(x=>'<li>'+new Date(x.at).toLocaleDateString(T.loc,{day:'numeric',month:'long',timeZone:'Europe/Istanbul'})+' · '+f(x.amount)+'</li>').join('');$('sum').hidden=false;$('hw').hidden=!(P.payments||[]).length;
if(P.done||P.remaining<=0){show('done',T.done);return}if(!P.open){show('bad',T.closed);return}
MIN=P.nextMin;MAX=P.remaining;$('hint').textContent=T.hint.replace('{m}',f(MIN)).replace('{x}',f(MAX));$('rule').textContent=T.rule.replace('{p}',P.feePct);$('amt').min=MIN;$('amt').max=MAX;$('amt').value=MIN;$('form').hidden=false;btn()})();
const val=()=>Math.round(Number(String($('amt').value).replace(',','.'))*100)/100;const btn=()=>{const v=val();$('pay').textContent=T.pay.replace('{a}',v>0?f(v):'')};
$('amt').addEventListener('input',()=>{$('amt').setAttribute('aria-invalid','false');$('m-amount').textContent='';btn()});$('all').addEventListener('click',()=>{$('amt').value=MAX;btn()});
const dg=s=>s.replace(/\D/g,'');$('c-no').addEventListener('input',e=>{e.target.value=dg(e.target.value).slice(0,19).replace(/(.{4})/g,'$1 ').trim()});$('c-exp').addEventListener('input',e=>{let x=dg(e.target.value).slice(0,4);if(x.length>2)x=x.slice(0,2)+'/'+x.slice(2);e.target.value=x});$('c-cvv').addEventListener('input',e=>{e.target.value=dg(e.target.value).slice(0,4)});
const luhn=n=>{let s=0,a=false;for(let i=n.length-1;i>=0;i--){let d=+n[i];if(a){d*=2;if(d>9)d-=9}s+=d;a=!a}return s%10===0};
$('form').addEventListener('submit',async e=>{e.preventDefault();$('alert').hidden=true;const v={amount:val(),holder:$('c-holder').value.trim(),cardno:dg($('c-no').value),exp:$('c-exp').value.trim(),cvv:$('c-cvv').value.trim()},er={};
if(!(v.amount>=MIN&&v.amount<=MAX))er.amount=T.err.amount.replace('{m}',f(MIN)).replace('{x}',f(MAX));if(v.holder.length<3)er.holder=T.err.holder;if(v.cardno.length<13||v.cardno.length>19||!luhn(v.cardno))er.cardno=T.err.cardno;
const m=/^(\d{2})\/(\d{2})$/.exec(v.exp);if(!m||+m[1]<1||+m[1]>12)er.exp=T.err.exp;else{const n=new Date(),y=2000+ +m[2];if(y<n.getFullYear()||(y===n.getFullYear()&&+m[1]<n.getMonth()+1))er.exp=T.err.expired}if(!/^\d{3,4}$/.test(v.cvv))er.cvv=T.err.cvv;
const ids={amount:'amt',holder:'c-holder',cardno:'c-no',exp:'c-exp',cvv:'c-cvv'};Object.keys(ids).forEach(k=>{$(ids[k]).setAttribute('aria-invalid',String(!!er[k]));$('m-'+k).textContent=er[k]||''});const fk=Object.keys(er)[0];if(fk){$(ids[fk]).focus();return}
const b=$('pay');b.disabled=true;b.textContent=T.paying;
try{const r=await fetch('/api/pay-start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({b:B,planPay:true,amount:v.amount,lang:T.lang})});const d=await r.json().catch(()=>({error:'gateway'}));
if(d.error==='plan_amount'){MIN=d.min;MAX=d.max;throw Object.assign(new Error('amount'),{k:'amount'})}if(!r.ok||!d.sessionId)throw new Error('gateway');
const fm=document.createElement('form');fm.method='POST';fm.action=d.gateway;fm.style.display='none';const add=(n,x)=>{const i=document.createElement('input');i.type='hidden';i.name=n;i.value=x;fm.appendChild(i)};add('ThreeDSessionId',d.sessionId);add('CardHolderName',v.holder);add('CardNo',v.cardno);add('ExpireDate',v.exp);add('Cvv',v.cvv);document.body.appendChild(fm);fm.submit()}
catch(x){b.disabled=false;btn();if(x.k==='amount'){$('m-amount').textContent=T.err.amount.replace('{m}',f(MIN)).replace('{x}',f(MAX));$('amt').focus();return}$('alert').textContent=x instanceof TypeError?T.err.network:T.err.gateway;$('alert').hidden=false}});
addEventListener('pageshow',ev=>{if(ev.persisted){$('pay').disabled=false;btn()}})})()"""
for k, t in T.items():
    tj = json.dumps({'lang': t['lang'], 'loc': t['loc'], 'hint': t['hint'], 'pay': t['pay'], 'paying': t['paying'], 'done': t['done'], 'closed': t['closed'], 'bad': t['bad'], 'rule': t['rule'], 'err': t['err']}, ensure_ascii=False)
    html = f"""<!DOCTYPE html><html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title><meta name="robots" content="noindex,nofollow"><link rel="icon" href="/favicon.svg?v=2" type="image/svg+xml"><link rel="alternate" hreflang="{'en' if k=='tr' else 'tr'}" href="{t['other']}"><style>{CSS}</style></head><body>
<header><a href="{'/' if k=='tr' else '/en/'}"><img src="/img/mail-logo.png" width="150" height="32" alt="NO Tiyatro"></a></header>
<main><h1>{t['h']}</h1><p class="prog" id="prog"></p>
<div class="alert" id="bad" hidden></div>
<div class="box sum" id="sum" hidden><div><small>{t['paid']}</small><b id="s-paid"></b></div><div class="rem"><small>{t['rem']}</small><b id="s-rem"></b></div><div><small>{t['total']}</small><b id="s-total"></b></div><div><small>{t['due']}</small><b id="s-due" style="font-size:18px"></b></div><div class="bar"><i id="bar"></i></div></div>
<div class="ok" id="done" hidden></div>
<form class="box" id="form" hidden novalidate><div class="alert" id="alert" hidden></div>
<label for="amt">{t['amt']}</label><input id="amt" type="number" inputmode="decimal" step="0.01"><p class="hint"><span id="hint"></span> <button type="button" class="all" id="all">{t['all']}</button></p><div class="msg" id="m-amount"></div>
<label for="c-holder">{t['holder']}</label><input id="c-holder" autocomplete="cc-name" maxlength="60"><div class="msg" id="m-holder"></div>
<label for="c-no">{t['no']}</label><input id="c-no" inputmode="numeric" autocomplete="cc-number" maxlength="23"><div class="msg" id="m-cardno"></div>
<div class="row"><div><label for="c-exp">{t['exp']}</label><input id="c-exp" inputmode="numeric" autocomplete="cc-exp" maxlength="5" placeholder="{'AA/YY' if k=='tr' else 'MM/YY'}"><div class="msg" id="m-exp"></div></div><div><label for="c-cvv">{t['cvv']}</label><input id="c-cvv" inputmode="numeric" autocomplete="cc-csc" maxlength="4"><div class="msg" id="m-cvv"></div></div></div>
<button class="pay" id="pay" type="submit"></button><p class="rule" id="rule"></p><p class="sec">{t['sec']}</p></form>
<div class="box" id="hw" hidden><h2>{t['hist']}</h2><ol class="hist" id="hist"></ol></div>
</main><script>{JS.replace('__T__', tj)}</script></body></html>"""
    (R / t['path']).write_text(html); print('ok', t['path'])
