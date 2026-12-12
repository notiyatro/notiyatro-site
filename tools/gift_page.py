# "Bir atölye hediye et" sayfası: /hediye/ (TR) ve /en/gift/ (EN). make_payment.py içinden çağrılır.
import json

PRESETS = [2500, 5000, 10000, 20000]
G = {
 'tr': dict(title='Bir atölye hediye et — NO Tiyatro', kick='Hediye çeki', h1='Bir atölye hediye et',
   lede='Sevdiğin birine bir atölye ya da kamp hediye et. Hediye çeki ödeme onaylanır onaylanmaz e-postayla gelir; NO Tiyatro’nun tüm atölye, kamp ve üyelik kartlarında 12 ay boyunca kullanılabilir. Bakiye bitene kadar birden fazla programda kullanılabilir.',
   amount='Tutar', custom='Başka bir tutar', custom_ph='Tutar (TL)', minmax='En az {a}, en çok {b}.',
   to_h='Kime gidecek?', to='Alıcının adı', from_='Kimden (çekte görünecek isim)', from_ph='Senin adın', msg='Mesajın', opt='isteğe bağlı', msg_ph='Kısa bir not yaz…',
   send_q='Hediye çeki nereye gönderilsin?', send_r='Doğrudan alıcının e-postasına', send_b='Bana gönderilsin, ben ileteyim', to_email='Alıcının e-postası',
   you='Senin bilgilerin', name='Ad soyad', email='E-posta', phone='Telefon',
   card='Kart bilgileri', holder='Kart üzerindeki isim', cardno='Kart numarası', exp='Son kullanma', cvv='CVV',
   consent='<a href="{r}yasal/hediye-ceki/" target="_blank">Hediye Çeki Satış ve Kullanım Koşulları</a>’nı okudum, kabul ediyorum; kullanılmamış çek için 14 gün içinde cayma hakkım olduğunu biliyorum.',
   mkt='<b>İsteğe bağlı:</b> Gelecekteki atölye ve kamplar hakkında bilgilendirme almak istiyorum.',
   pay='öde', paying='Yönlendiriliyor…', secure='Kart bilgilerin NO Tiyatro’ya ulaşmaz; doğrudan Tosla 3D Secure sayfasına gönderilir.',
   prev='Önizleme', prev_for='Kime', prev_from='Kimden', prev_code='Kod e-postayla gelecek', valid='12 ay geçerli · tüm programlarda',
   how_h='Nasıl çalışır?', how=['Tutarı seç, alıcının adını ve istersen kısa bir mesaj yaz.', 'Kartla öde; hediye çeki ve kodu birkaç dakika içinde e-postayla gelir.', 'Alıcı istediği atölye ya da kampı seçer, ödeme sayfasında kodu girer. Tutar fiyattan düşer, artan bakiye kodda kalır.'],
   note='Hediye çeki nakde çevrilemez. Hediye çeki için fatura kesilmez; fatura, çek bir atölye ya da kampta kullanıldığında katılımcı adına düzenlenir.',
   err=dict(amount='Lütfen {a} ile {b} arasında bir tutar seç.', name='Lütfen adını ve soyadını yaz.', email='Lütfen geçerli bir e-posta adresi yaz.', phone='Lütfen telefon numaranı yaz.', toEmail='Lütfen alıcının e-posta adresini yaz.',
     holder='Kart üzerindeki ismi yaz.', cardno='Kart numarasını kontrol et.', exp='Son kullanma tarihini AA/YY biçiminde yaz.', expired='Kartının süresi dolmuş görünüyor.', cvv='CVV 3 ya da 4 haneli olmalı.', consent='Devam etmek için sözleşmeyi onaylaman gerekiyor.',
     not_configured='Kartla ödeme şu an kullanılamıyor. WhatsApp’tan yazarsan hediye çekini havaleyle hazırlayalım.', gateway='Ödeme sistemi şu an yanıt vermiyor. Biraz sonra tekrar dene ya da WhatsApp’tan yaz.', network='Bağlantı kurulamadı. İnternetini kontrol edip tekrar dene.'),
   lang_href='../en/gift/', root='../', exp_ph='AA/YY', loc='tr-TR'),
 'en': dict(title='Gift a workshop — NO Tiyatro', kick='Gift voucher', h1='Gift a workshop',
   lede='Give someone a workshop or a camp. The gift voucher arrives by email as soon as the payment is confirmed and can be used for any NO Tiyatro workshop, camp or membership card for 12 months. It can be spread across several programmes until the balance runs out.',
   amount='Amount', custom='Another amount', custom_ph='Amount (TL)', minmax='Minimum {a}, maximum {b}.',
   to_h='Who is it for?', to='Recipient’s name', from_='From (name shown on the voucher)', from_ph='Your name', msg='Your message', opt='optional', msg_ph='Write a short note…',
   send_q='Where should we send the voucher?', send_r='Straight to the recipient’s email', send_b='To me — I’ll pass it on', to_email='Recipient’s email',
   you='Your details', name='Full name', email='Email', phone='Phone',
   card='Card details', holder='Name on card', cardno='Card number', exp='Expiry', cvv='CVV',
   consent='I have read and accept the <a href="{r}legal/hediye-ceki/" target="_blank">Gift Voucher Terms of Sale and Use</a>, and I know I may withdraw within 14 days if the voucher is unused.',
   mkt='<b>Optional:</b> I would like to receive information about future workshops and camps.',
   pay='Pay', paying='Redirecting…', secure='Your card details never reach NO Tiyatro; they go straight to the Tosla 3D Secure page.',
   prev='Preview', prev_for='For', prev_from='From', prev_code='Code arrives by email', valid='Valid for 12 months · all programmes',
   how_h='How it works', how=['Choose an amount, add the recipient’s name and, if you like, a short message.', 'Pay by card; the voucher and its code arrive by email within minutes.', 'The recipient picks a workshop or camp and enters the code on the payment page. The amount is deducted and any remaining balance stays on the code.'],
   note='Gift vouchers cannot be exchanged for cash. No invoice is issued for the voucher itself; the invoice is issued to the participant when the voucher is used for a workshop or camp.',
   err=dict(amount='Please choose an amount between {a} and {b}.', name='Please enter your full name.', email='Please enter a valid email address.', phone='Please enter your phone number.', toEmail='Please enter the recipient’s email address.',
     holder='Enter the name on the card.', cardno='Please check the card number.', exp='Enter the expiry date as MM/YY.', expired='Your card appears to have expired.', cvv='The CVV must be 3 or 4 digits.', consent='Please accept the agreement to continue.',
     not_configured='Card payments are not available right now. Message us on WhatsApp and we will prepare your voucher by bank transfer.', gateway='The payment system isn’t responding. Please try again shortly or message us on WhatsApp.', network='Connection failed. Check your internet and try again.'),
   lang_href='../../hediye/', root='../', exp_ph='MM/YY', loc='en-GB'),
}

GCSS = '''
.gwrap{display:grid;grid-template-columns:minmax(0,1fr) 400px;gap:40px;align-items:start;margin-top:30px}
.gamts{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:0 0 12px}
.gamt{border:1.5px solid #000;border-radius:14px;background:#fff;padding:16px 8px;font:800 18px Urbanist,system-ui,sans-serif;cursor:pointer}
.gamt[aria-checked="true"]{background:#000;color:#E0DBBA}
.gcustom{display:flex;gap:10px;align-items:center}.gcustom input{max-width:200px}
.gsend{display:flex;flex-direction:column;gap:8px;margin:4px 0 12px}.gsend label{display:flex;gap:10px;align-items:center;font-weight:700}
.gsend input{width:20px;height:20px;accent-color:#000}
.gcard{position:sticky;top:96px;background:#000;color:#E0DBBA;border-radius:22px;padding:28px 26px;min-height:250px;display:flex;flex-direction:column;gap:6px}
.gcard .k{font:800 12px Urbanist,system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;display:flex;justify-content:space-between;align-items:center}
.gcard .k svg{width:46px;height:auto;color:#E0DBBA}
.gcard .amt{font:800 48px Urbanist,system-ui,sans-serif;color:#fff;margin:16px 0 6px}
.gcard .who{font-size:15px}.gcard .who b{color:#fff}
.gcard .m{font-style:italic;color:#fff;margin:10px 0 0;line-height:1.5;word-break:break-word}.gcard .m:empty{display:none}
.gcard .code{margin-top:auto;padding-top:18px;font:800 15px Urbanist,system-ui,sans-serif;color:#FFE42B;letter-spacing:.06em}
.gcard .v{font-size:12px;opacity:.8}
.ghow{margin:22px 0 0;padding-left:20px;line-height:1.6}.ghow li{margin:0 0 6px}
.gnote{font-size:13px;color:#555;margin:14px 0 0}
.sumtag{font:800 13px Urbanist,system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#666;margin:24px 0 8px}
@media(max-width:900px){.gwrap{grid-template-columns:1fr}.gcard{position:static;order:-1}.gamts{grid-template-columns:repeat(2,1fr)}}
/* yeni tasarım */
.ghero{position:relative;isolation:isolate;background:#0b0b0b;color:#E0DBBA;overflow:hidden;padding-top:clamp(40px,6vw,88px);padding-bottom:clamp(40px,6vw,88px)}
.ghero::before{content:"";position:absolute;inset:0;z-index:-2;background:url(/img/s-lamda-2026.jpg) center 40%/cover no-repeat;filter:grayscale(.4)}
.ghero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(8,8,8,.97) 0%,rgba(8,8,8,.88) 50%,rgba(8,8,8,.6) 100%)}
.ghgrid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:clamp(28px,5vw,72px);align-items:center}
.ghero .kick2{color:#DC7781}
.ghero h1{color:#E0DBBA;font-size:clamp(44px,6.4vw,92px);line-height:1;margin:0 0 18px}
.ghero .lede{color:rgba(224,219,186,.84);max-width:640px;margin:0}
.gchips{list-style:none;display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 0;padding:0}
.gchips li{border:1.5px solid rgba(224,219,186,.45);color:#E0DBBA;border-radius:999px;padding:8px 16px;font-weight:700;font-size:14px}
.gchips li::before{content:"✦";color:#E4452F;margin-right:8px}
.gdemo{position:relative;padding:30px 10px}
.gdemo::before{content:"";position:absolute;inset:44px 30px 10px 40px;background:#DC7781;border-radius:18px;transform:rotate(7deg);box-shadow:0 30px 60px -20px rgba(0,0,0,.8)}
.gdemo .gcard{position:relative;transform:rotate(-4deg);box-shadow:0 40px 80px -24px rgba(0,0,0,.9);--notch:#0b0b0b}
.gbody{padding-top:clamp(36px,5vw,64px)}
/* bilet görünümlü çek */
.gcard{--notch:#fff;position:relative;background:#E0DBBA;color:#111;border-radius:18px;padding:26px 120px 24px 26px;min-height:240px;display:flex;flex-direction:column;gap:6px;overflow:hidden}
.gcard::after{content:"NO TİYATRO";position:absolute;top:0;right:0;bottom:0;width:88px;background:#E4452F;color:#fff;writing-mode:vertical-rl;display:flex;align-items:center;justify-content:center;font:700 22px "Trim Web",Urbanist,system-ui,sans-serif;letter-spacing:.24em;border-left:3px dashed #E0DBBA}
.gcard::before{content:"";position:absolute;top:0;bottom:0;right:76px;width:26px;z-index:1;background:radial-gradient(circle at 50% 0,var(--notch) 12px,transparent 12.5px),radial-gradient(circle at 50% 100%,var(--notch) 12px,transparent 12.5px)}
.gcard .k{color:#5c5640}.gcard .k svg{color:#111}
.gcard .amt{white-space:nowrap;font:700 clamp(40px,5vw,60px) "Trim Web",Urbanist,system-ui,sans-serif;color:#111;margin:14px 0 4px;line-height:1}
.gcard .who{color:#3a3628}.gcard .who b{color:#111}
.gcard .m{color:#111}
.gcard .code{color:#E4452F}
.gcard .v{color:#5c5640;opacity:1}
.gside{position:sticky;top:96px}
.gside .gcard{position:relative;top:auto}
/* adım adım form */
#gform{counter-reset:gs}
#gform fieldset{counter-increment:gs;border:1.5px solid #e2dfcf;border-radius:22px;padding:24px 26px 10px;margin:0 0 18px;background:#fff}
#gform legend{display:flex;align-items:center;gap:12px;font:700 24px "Trim Web",Urbanist,system-ui,sans-serif;padding:0 8px;margin-left:-8px}
#gform legend::before{content:counter(gs);display:inline-grid;place-items:center;width:34px;height:34px;border-radius:50%;background:#000;color:#E0DBBA;font:800 16px Urbanist,system-ui,sans-serif}
.gamt{border-radius:999px;white-space:nowrap;font-size:16px;transition:background .15s,color .15s,border-color .15s}@media(max-width:1180px){.gamts{grid-template-columns:repeat(2,1fr)}}
.gamt:hover{border-color:#E4452F}
.gamt[aria-checked="true"]{background:#E4452F;border-color:#E4452F;color:#fff}
#gform .paybtn{background:#E4452F;border-color:#E4452F;color:#fff}
#gform .paybtn:hover{background:#000;border-color:#000}
@media(max-width:900px){.ghgrid{grid-template-columns:1fr}.gdemo{max-width:420px;margin:0 auto;padding:10px}.gside{position:static}}
@media(max-width:520px){.gcard{padding-right:96px}.gcard::after{width:66px;font-size:17px}.gcard::before{right:54px}.gdemo{max-width:330px;padding:6px 18px 24px}.gdemo::before{inset:24px 24px 18px 34px}.gcard .amt{font-size:40px;white-space:nowrap}.ghero{padding-bottom:56px}}

'''

def gift_page(lang, shell, CSS, LOCK, nstar):
    x = G[lang]; r = x['root'] if lang == 'tr' else '../'
    lt = lambda n: f"{n:,}".replace(',', '.') + ' TL'
    amts = ''.join(f'<button type="button" class="gamt" role="radio" aria-checked="{"true" if a == 5000 else "false"}" data-a="{a}">{lt(a)}</button>' for a in PRESETS)
    body = f'''<section class="band ghero" aria-labelledby="h-gift">
  <div class="wrap ghgrid">
    <div>
      <p class="kick2">{x["kick"]}</p>
      <h1 id="h-gift">{x["h1"]}</h1>
      <p class="lede">{x["lede"]}</p>
      <ul class="gchips">{"".join(f'<li>{c.strip()}</li>' for c in (x["valid"].split("·") + [x["prev_code"]]))}</ul>
    </div>
    <div class="gdemo" aria-hidden="true">
      <div class="gcard gfake"><div class="k"><span>NO Tiyatro · {x["kick"]}</span>{nstar}</div><div class="amt">{lt(5000)}</div><div class="code">HEDIYE-••••••</div><div class="v">{x["valid"]}</div></div>
    </div>
  </div>
</section>
<section class="band gbody" aria-label="{x["h1"]}">
  <div class="wrap">
    <div class="gwrap">
      <form class="pay-form" id="gform" novalidate>
        <p class="pay-alert" id="alert" role="alert" hidden></p>
        <fieldset>
          <legend>{x["amount"]}</legend>
          <div class="gamts" role="radiogroup" aria-label="{x["amount"]}">{amts}</div>
          <div class="fld"><label for="g-custom">{x["custom"]}</label><div class="gcustom"><input id="g-custom" inputmode="numeric" placeholder="{x["custom_ph"]}" maxlength="7"><span class="hint" id="g-mm"></span></div><div class="msg" id="m-amount"></div></div>
        </fieldset>
        <fieldset>
          <legend>{x["to_h"]}</legend>
          <div class="fgrid">
            <div class="fld half-m"><label for="g-to">{x["to"]}</label><input id="g-to" maxlength="100" autocomplete="off"></div>
            <div class="fld half-m"><label for="g-from">{x["from_"]}</label><input id="g-from" maxlength="100" placeholder="{x["from_ph"]}" autocomplete="off"></div>
            <div class="fld full"><label for="g-msg">{x["msg"]} <small>({x["opt"]})</small></label><textarea id="g-msg" rows="3" maxlength="400" placeholder="{x["msg_ph"]}"></textarea></div>
          </div>
          <p style="font-weight:800;margin:6px 0 8px">{x["send_q"]}</p>
          <div class="gsend"><label><input type="radio" name="send" value="recipient" checked> {x["send_r"]}</label><label><input type="radio" name="send" value="buyer"> {x["send_b"]}</label></div>
          <div class="fld" id="g-toemail-w"><label for="g-toemail">{x["to_email"]}</label><input id="g-toemail" type="email" inputmode="email" maxlength="120" autocomplete="off"><div class="msg" id="m-toEmail"></div></div>
        </fieldset>
        <fieldset>
          <legend>{x["you"]}</legend>
          <div class="fgrid">
            <div class="fld full"><label for="f-name">{x["name"]}</label><input id="f-name" autocomplete="name"><div class="msg" id="m-name"></div></div>
            <div class="fld half-m"><label for="f-email">{x["email"]}</label><input id="f-email" type="email" autocomplete="email" inputmode="email"><div class="msg" id="m-email"></div></div>
            <div class="fld half-m"><label for="f-phone">{x["phone"]}</label><input id="f-phone" type="tel" autocomplete="tel" inputmode="tel"><div class="msg" id="m-phone"></div></div>
          </div>
        </fieldset>
        <fieldset>
          <legend>{x["card"]}</legend>
          <div class="fgrid">
            <div class="fld full"><label for="c-holder">{x["holder"]}</label><input id="c-holder" autocomplete="cc-name"><div class="msg" id="m-holder"></div></div>
            <div class="fld full"><label for="c-no">{x["cardno"]}</label><input id="c-no" class="cardno" autocomplete="cc-number" inputmode="numeric" maxlength="23" placeholder="0000 0000 0000 0000"><div class="msg" id="m-cardno"></div></div>
            <div class="fld"><label for="c-exp">{x["exp"]}</label><input id="c-exp" autocomplete="cc-exp" inputmode="numeric" maxlength="5" placeholder="{x["exp_ph"]}"><div class="msg" id="m-exp"></div></div>
            <div class="fld"><label for="c-cvv">{x["cvv"]}</label><input id="c-cvv" autocomplete="cc-csc" inputmode="numeric" maxlength="4" placeholder="000"><div class="msg" id="m-cvv"></div></div>
          </div>
        </fieldset>
        <label class="consent"><input type="checkbox" id="f-consent"><span>{x["consent"].format(r=r if lang == 'tr' else '../')}</span></label>
        <div class="msg" id="m-consent" style="color:var(--red);font-weight:700;font-size:13px;margin:-12px 0 14px"></div>
        <label class="consent"><input type="checkbox" id="f-mkt"><span>{x["mkt"]}</span></label>
        <button class="btn paybtn" id="paybtn" type="submit"></button>
        <p class="sec" style="margin-top:14px">{LOCK}<span>{x["secure"]}</span></p>
      </form>
      <aside class="gside">
        <p class="sumtag">{x["prev"]}</p>
        <div class="gcard" aria-live="polite">
          <div class="k"><span>NO Tiyatro · {x["kick"]}</span>{nstar}</div>
          <div class="amt" id="p-amt"></div>
          <div class="who" id="p-who"></div>
          <p class="m" id="p-msg"></p>
          <div class="code">HEDIYE-•••••• <span class="v" style="color:#E0DBBA;letter-spacing:0;font-weight:600"> · {x["prev_code"]}</span></div>
          <div class="v">{x["valid"]}</div>
        </div>
        <h2 style="font-size:20px;margin:28px 0 0">{x["how_h"]}</h2>
        <ol class="ghow">{"".join(f"<li>{h}</li>" for h in x["how"])}</ol>
        <p class="gnote">{x["note"]}</p>
      </aside>
    </div>
  </div>
</section>'''
    T = dict(err=x['err'], pay=x['pay'], paying=x['paying'], minmax=x['minmax'], prev_for=x['prev_for'], prev_from=x['prev_from'], loc=x['loc'])
    js = '''<script>
{
  const T = %s, LANG = '%s', MIN = 1000, MAX = 150000;
  const $ = id => document.getElementById(id);
  const fmt = n => new Intl.NumberFormat(T.loc).format(n) + ' TL';
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const digits = s => s.replace(/\\D/g, '');
  let AMT = 5000;
  $('g-mm').textContent = T.minmax.replace('{a}', fmt(MIN)).replace('{b}', fmt(MAX));
  const send = () => document.querySelector('input[name=send]:checked').value;
  const render = () => {
    $('p-amt').textContent = AMT ? fmt(AMT) : '—';
    const to = $('g-to').value.trim(), fr = $('g-from').value.trim() || $('f-name').value.trim();
    $('p-who').innerHTML = (to ? esc(T.prev_for) + ': <b>' + esc(to) + '</b>' : '') + (to && fr ? ' · ' : '') + (fr ? esc(T.prev_from) + ': <b>' + esc(fr) + '</b>' : '');
    $('p-msg').textContent = $('g-msg').value.trim() ? '“' + $('g-msg').value.trim() + '”' : '';
    $('paybtn').textContent = LANG === 'tr' ? (AMT ? fmt(AMT) + ' ' : '') + T.pay : T.pay + (AMT ? ' ' + fmt(AMT) : '');
    $('g-toemail-w').hidden = send() !== 'recipient';
  };
  document.querySelectorAll('.gamt').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.gamt').forEach(x => x.setAttribute('aria-checked', String(x === b)));
    AMT = +b.dataset.a; $('g-custom').value = ''; setErr('amount', ''); render();
  }));
  $('g-custom').addEventListener('input', e => {
    e.target.value = digits(e.target.value).slice(0, 6); const v = +e.target.value;
    document.querySelectorAll('.gamt').forEach(x => x.setAttribute('aria-checked', 'false')); AMT = v || 0; setErr('amount', ''); render();
  });
  ['g-to','g-from','g-msg','f-name'].forEach(id => $(id).addEventListener('input', render));
  document.querySelectorAll('input[name=send]').forEach(r => r.addEventListener('change', render));
  $('c-no').addEventListener('input', e => { e.target.value = digits(e.target.value).slice(0, 19).replace(/(.{4})/g, '$1 ').trim(); });
  $('c-exp').addEventListener('input', e => { let d = digits(e.target.value).slice(0, 4); if (d.length > 2) d = d.slice(0, 2) + '/' + d.slice(2); e.target.value = d; });
  $('c-cvv').addEventListener('input', e => { e.target.value = digits(e.target.value).slice(0, 4); });
  const luhn = n => { let s = 0, alt = false; for (let i = n.length - 1; i >= 0; i--) { let d = +n[i]; if (alt) { d *= 2; if (d > 9) d -= 9; } s += d; alt = !alt; } return s %% 10 === 0; };
  const fields = {amount:'g-custom', toEmail:'g-toemail', name:'f-name', email:'f-email', phone:'f-phone', holder:'c-holder', cardno:'c-no', exp:'c-exp', cvv:'c-cvv', consent:'f-consent'};
  function setErr(k, msg) { const el = $(fields[k]); if (el) el.setAttribute('aria-invalid', !!msg); const m = $('m-' + k); if (m) m.textContent = msg || ''; }
  Object.entries(fields).forEach(([k, id]) => $(id).addEventListener('input', () => setErr(k, '')));
  const alertBox = msg => { const a = $('alert'); a.textContent = msg; a.hidden = !msg; if (msg) a.scrollIntoView({block:'center', behavior:'smooth'}); };
  $('gform').addEventListener('submit', async e => {
    e.preventDefault(); alertBox('');
    const v = {name:$('f-name').value.trim(), email:$('f-email').value.trim(), phone:$('f-phone').value.trim(), toEmail:$('g-toemail').value.trim(), holder:$('c-holder').value.trim(), cardno:digits($('c-no').value), exp:$('c-exp').value.trim(), cvv:$('c-cvv').value.trim()};
    const E = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/, errs = {};
    if (!(AMT >= MIN && AMT <= MAX)) errs.amount = T.err.amount.replace('{a}', fmt(MIN)).replace('{b}', fmt(MAX));
    if (send() === 'recipient' && !E.test(v.toEmail)) errs.toEmail = T.err.toEmail;
    if (v.name.length < 3) errs.name = T.err.name;
    if (!E.test(v.email)) errs.email = T.err.email;
    if (digits(v.phone).length < 7) errs.phone = T.err.phone;
    if (v.holder.length < 3) errs.holder = T.err.holder;
    if (v.cardno.length < 13 || v.cardno.length > 19 || !luhn(v.cardno)) errs.cardno = T.err.cardno;
    const m = /^(\\d{2})\\/(\\d{2})$/.exec(v.exp);
    if (!m || +m[1] < 1 || +m[1] > 12) errs.exp = T.err.exp;
    else { const now = new Date(), y = 2000 + +m[2]; if (y < now.getFullYear() || (y === now.getFullYear() && +m[1] < now.getMonth() + 1)) errs.exp = T.err.expired; }
    if (!/^\\d{3,4}$/.test(v.cvv)) errs.cvv = T.err.cvv;
    if (!$('f-consent').checked) errs.consent = T.err.consent;
    Object.keys(fields).forEach(k => setErr(k, errs[k]));
    const first = Object.keys(errs)[0]; if (first) { $(fields[first]).focus(); return; }
    const btn = $('paybtn'); btn.disabled = true; btn.textContent = T.paying;
    try {
      // Kart bilgileri bu isteğe EKLENMEZ.
      const r = await fetch('/api/gift-start', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({amount: AMT, name: v.name, email: v.email, phone: v.phone,
        to: $('g-to').value.trim(), from: $('g-from').value.trim(), message: $('g-msg').value.trim(), send: send(), toEmail: v.toEmail, consent: true, marketing: $('f-mkt').checked, lang: LANG})});
      const d = await r.json().catch(() => ({error: r.status === 404 ? 'not_configured' : 'gateway'}));
      if (!r.ok || !d.sessionId) { if (d.error && fields[d.error]) { btn.disabled = false; render(); setErr(d.error, T.err[d.error] || T.err.gateway); $(fields[d.error]).focus(); return; } throw new Error(d.error || 'gateway'); }
      const f = document.createElement('form'); f.method = 'POST'; f.action = d.gateway; f.style.display = 'none';
      const add = (n, val) => { const i = document.createElement('input'); i.type = 'hidden'; i.name = n; i.value = val; f.appendChild(i); };
      add('ThreeDSessionId', d.sessionId); add('CardHolderName', v.holder); add('CardNo', v.cardno); add('ExpireDate', v.exp); add('Cvv', v.cvv);
      document.body.appendChild(f); f.submit();
    } catch (err) {
      const k = err && err.message in T.err ? err.message : (err instanceof TypeError ? 'network' : 'gateway');
      alertBox(T.err[k]); btn.disabled = false; render();
    }
  });
  addEventListener('pageshow', ev => { if (ev.persisted) { $('paybtn').disabled = false; render(); } });
  render();
}
</script>''' % (json.dumps(T, ensure_ascii=False), lang)
    prefix = '../' if lang == 'tr' else '../'
    return shell(lang, prefix, x['lang_href'], x['title'], CSS + GCSS, body, js)
