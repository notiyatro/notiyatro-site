// E-posta metinleri (TR / EN). Hepsi hello@notiyatro.com'dan gider.
const WA = '+90 530 480 82 92';
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const first = (n) => String(n || '').trim().split(/\s+/)[0].replace(/[.,;:!?]+$/, '');

function wrap(lang, paras, button) {
  const html = `<!doctype html><html><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f2ea;padding:28px 12px"><tr><td align="center">
<table width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="https://notiyatro.com/img/mail-logo.png" width="170" height="36" alt="NO Tiyatro" style="display:block;border:0;width:170px;height:auto"></td></tr>
<tr><td style="padding:28px;font-size:16px;line-height:1.6">
${paras.slice(0, -1).map((p) => `<p style="margin:0 0 16px">${p}</p>`).join('')}
${button ? `<p style="margin:24px 0"><a href="${esc(button.href)}" style="display:inline-block;background:#000;color:#fff;text-decoration:none;font-weight:700;padding:14px 24px;border-radius:999px">${esc(button.label)}</a></p><p style="margin:0 0 16px;font-size:13px;color:#666">${lang === 'en' ? 'If the button does not work, copy this link:' : 'Buton çalışmazsa bu linki kopyalayabilirsin:'}<br><a href="${esc(button.href)}" style="color:#666;word-break:break-all">${esc(button.href)}</a></p>` : ''}
<p style="margin:8px 0 0">${paras[paras.length - 1]}</p>
</td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #eee;font-size:13px;color:#666"><b style="color:#111">NO Tiyatro &amp; Vajra Theatre</b><br>International Stage Lab.<br>hello@notiyatro.com · WhatsApp ${WA}<br>Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul</td></tr>
</table></td></tr></table></body></html>`;
  const strip = (s) => s.replace(/<\/td>\s*<td[^>]*>/g, ': ').replace(/<\/tr>/g, '\n').replace(/<br\s*\/?>/g, '\n').replace(/<[^>]+>/g, '').replace(/&amp;/g, '&');
  const text = paras.map(strip).join('\n\n') + (button ? `\n\n${button.label}: ${button.href}` : '') + `\n\nNO Tiyatro & Vajra Theatre · International Stage Lab.\nhello@notiyatro.com · WhatsApp ${WA}`;
  return { html, text };
}

// 18 yaş altı katılımcı: e-posta veliye gider; selamlama veliye, açıklama katılımcıyı anar.
function greet(a, lang) {
  if (!a || !a.guardian || !a.guardian.name) return [lang === 'en' ? `Hi ${esc(first(a && a.name))},` : `Merhaba ${esc(first(a && a.name))},`];
  return lang === 'en'
    ? [`Hi ${esc(first(a.guardian.name))},`, `We are writing about the registration of <b>${esc(a.name)}</b>. As the participant is under 18, we handle all correspondence with you as their parent or legal guardian.`]
    : [`Merhaba ${esc(first(a.guardian.name))},`, `<b>${esc(a.name)}</b> adına yapılan kayıtla ilgili yazıyoruz. Katılımcı 18 yaşından küçük olduğu için tüm yazışmaları veli olarak sizinle yürütüyoruz.`];
}

export const T = {
  // Panelden serbest metinli, markalı e-posta (paragraflar düz metin; satır sonları korunur).
  custom(lang, subject, paras, button) {
    // 30.12.2026: <b>, <i>, <br> ve **kalın** yazımı biçim olarak uygulanır; başka HTML kaçışlanır (e-postada kod görünmesin).
    const fmt = (x) => esc(x).replace(/&lt;(\/?)(b|strong|i|em)&gt;/gi, '<$1$2>').replace(/&lt;br\s*\/?&gt;/gi, '<br>').replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>');
    return { subject, ...wrap(lang === 'en' ? 'en' : 'tr', paras.map(fmt), button || null) };
  },
  // Birlikte Gel: ücreti arkadaşı ödeyen katılımcıdan kendi sözleşme onayı istenir.
  pairConsent(a, link, payerName) {
    return a.lang === 'en'
      ? { subject: `Please accept your participation agreement · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `Your place on <b>${esc(a.program)}</b> has been paid by <b>${esc(payerName)}</b> with the Come Together registration. Welcome!`, 'To complete your registration, the participation agreement must also be accepted in your own name. It takes a minute: open the link, read the agreement and confirm.', 'Thank you,<br>NO Tiyatro'], { href: link, label: 'Read and accept the agreement' }) }
      : { subject: `Katılım sözleşmeni onaylar mısın? · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `<b>${esc(a.program)}</b> kaydının ücretini Birlikte Gel ile <b>${esc(payerName)}</b> ödedi. Aramıza hoş geldin!`, 'Kaydının tamamlanması için katılım sözleşmesinin senin adına da onaylanması gerekiyor. Bir dakikanı alır: bağlantıyı aç, sözleşmeyi oku ve onayla.', 'Teşekkürler,<br>NO Tiyatro'], { href: link, label: 'Sözleşmeyi oku ve onayla' }) };
  },
  // Havale (ya da panelden işlenen ödeme) sözleşme onayı olmadan kesinleşti: kayıt onayı + sözleşme onay bağlantısı (29.12.2026).
  bankConsent(a, link) {
    return a.lang === 'en'
      ? { subject: `Your registration is confirmed: one last step · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `We have received your payment and your place on <b>${esc(a.program)}</b> is confirmed.`, 'One last step: please read and accept the participation agreement' + (a.minor ? ' as parent / legal guardian' : '') + '. It takes a minute: open the link, read the agreement and confirm.', ...this._iscPerk(a, true), 'See you soon,<br>NO Tiyatro &amp; Vajra Theatre'], { href: link, label: 'Read and accept the agreement' }) }
      : { subject: `Kaydın kesinleşti: son bir adım · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `Ödemen bize ulaştı; <b>${esc(a.program)}</b> kaydın kesinleşti.`, 'Son bir adım kaldı: Katılım sözleşmesini ' + (a.minor ? 'veli / yasal temsilci olarak ' : '') + 'okuyup onaylaman gerekiyor. Bir dakikanı alır: bağlantıyı aç, sözleşmeyi oku ve onayla.', ...this._iscPerk(a, false), 'Görüşmek üzere,<br>NO Tiyatro &amp; Vajra Theatre'], { href: link, label: 'Sözleşmeyi oku ve onayla' }) };
  },
  // Ödeme hatırlatması (onaydan 24 saat sonra, panelden elle). hon: 'Bey' | 'Hanım' | '' — kibar, baskısız.
  // deadline: ISO tarih verilirse "bu tarihe kadar tamamlanmazsa yer açılır" notu eklenir (otomatik hatırlatma).
  reminder(a, link, hon, deadline) {
    const who = a.guardian && a.guardian.name ? a.guardian.name : a.name;
    const nm = esc(first(who));
    const dl = deadline ? new Date(deadline).toLocaleString(a.lang === 'en' ? 'en-GB' : 'tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }) : '';
    if (a.lang === 'en') {
      return { subject: `A gentle reminder · ${a.program}`, ...wrap('en', [`Hello ${nm},`, ...(a.guardian && a.guardian.name ? [`We are writing about the registration of <b>${esc(a.name)}</b>.`] : []), `We were delighted to approve the application for <b>${esc(a.program)}</b>. We noticed the payment has not been completed yet, so we wanted to send a gentle reminder in case the email slipped through.`, 'If you still wish to join, you can secure the place using the link below. If your plans have changed, no problem at all — simply let us know by replying to this email.', ...(dl ? [`Places are limited, so we can hold your place until <b>${esc(dl)}</b> (Istanbul time). After that the application is cancelled automatically and the place is offered to others.`] : []), 'Warm regards,<br>NO Tiyatro &amp; Vajra Theatre'], { href: link, label: 'Complete payment' }) };
    }
    const hitap = hon ? `${nm} ${esc(hon)}` : nm;
    return { subject: `Küçük bir hatırlatma · ${a.program}`, ...wrap('tr', [`Merhaba ${hitap},`, ...(a.guardian && a.guardian.name ? [`<b>${esc(a.name)}</b> adına yapılan kayıtla ilgili yazıyoruz.`] : []), `<b>${esc(a.program)}</b> başvurunuzu onaylamaktan mutluluk duyduk. Ödemenin henüz tamamlanmadığını gördük; e-posta gözden kaçmış olabilir diye küçük bir hatırlatma yapmak istedik.`, 'Katılmak isterseniz yerinizi aşağıdaki bağlantıdan ayırtabilirsiniz. Planlarınız değiştiyse hiç sorun değil, bu e-postayı yanıtlayarak bize haber vermeniz yeterli.', ...(dl ? [`Kontenjanımız sınırlı olduğu için yerinizi <b>${esc(dl)}</b> tarihine kadar ayırabiliyoruz. Bu süre içinde ödeme tamamlanmazsa başvuru kendiliğinden iptal olur ve yer bekleyenlere açılır.`] : []), 'Sevgiyle,<br>NO Tiyatro &amp; Vajra Theatre'], { href: link, label: 'Ödemeyi tamamla' }) };
  },
  // Ödeme süresi doldu: başvuru otomatik iptal (onaydan 72 saat sonra). Kontenjan varsa yeniden başvurabilir.
  expired(a, hon, applyUrl) {
    const who = a.guardian && a.guardian.name ? a.guardian.name : a.name;
    const nm = esc(first(who));
    if (a.lang === 'en') {
      return { subject: `Your application has been cancelled · ${a.program}`, ...wrap('en', [`Hello ${nm},`, `Your application for <b>${esc(a.program)}</b> had been approved, but as the payment was not completed within 72 hours, we have cancelled it and released the place.`, 'If you would still like to join, you are very welcome to apply again on notiyatro.com, subject to availability.', 'If you have already paid, or think this is a mistake, simply reply to this email and we will sort it out.', 'Warm regards,<br>NO Tiyatro &amp; Vajra Theatre'], { href: applyUrl, label: 'Apply again' }) };
    }
    const hitap = hon ? `${nm} ${esc(hon)}` : nm;
    return { subject: `Başvurunuz iptal edildi · ${a.program}`, ...wrap('tr', [`Merhaba ${hitap},`, `<b>${esc(a.program)}</b> başvurunuz onaylanmıştı; ancak ödeme 72 saat içinde tamamlanmadığı için başvurunuzu iptal ettik ve yerinizi bekleyenlere açtık.`, 'Hâlâ katılmak isterseniz kontenjan elverdiği sürece notiyatro.com üzerinden yeniden başvurabilirsiniz.', 'Ödemeyi zaten yaptıysanız ya da bir yanlışlık olduğunu düşünüyorsanız bu e-postayı yanıtlamanız yeterli, hemen ilgileniriz.', 'Sevgiyle,<br>NO Tiyatro &amp; Vajra Theatre'], { href: applyUrl, label: 'Yeniden başvur' }) };
  },
  received(a, list) {
    const items = list.map((x) => `<b>${esc(x.program)}</b> (${esc(x.id)})`).join('<br>');
    return a.lang === 'en'
      ? { subject: 'We have received your application · NO Tiyatro', ...wrap('en', [...greet(a, 'en'), `Thank you for applying. We have received your application for:<br>${items}`, 'Our team will review it carefully and get back to you by email and WhatsApp as soon as possible.', 'Warm regards,<br>NO Tiyatro &amp; Vajra Theatre'], null) }
      : { subject: 'Başvurun bize ulaştı · NO Tiyatro', ...wrap('tr', [...greet(a, 'tr'), `Başvurun için teşekkür ederiz. Aşağıdaki program(lar) için başvurun bize ulaştı:<br>${items}`, 'Ekibimiz başvurunu dikkatle inceleyip en kısa sürede e-posta ve WhatsApp üzerinden sana dönüş yapacak.', 'Sevgiyle,<br>NO Tiyatro &amp; Vajra Theatre'], null) };
  },
  approved(a, link) {
    return a.lang === 'en'
      ? { subject: `Your application has been approved · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `Good news: your application for <b>${esc(a.program)}</b> has been approved.`,...(a.guardian ? ['The participation agreement on the payment page must be <b>accepted by you</b> as the participant’s parent or legal guardian.'] : []), 'To secure your place, please complete your payment using the link below <b>within 24 hours</b>. Your registration is confirmed once the payment reaches us.', 'Please note: if payment is not made within 24 hours, we cannot guarantee your place or the current fee.', 'We look forward to seeing you,<br>NO Tiyatro &amp; Vajra Theatre'], { href: link, label: 'Complete registration' }) }
      : { subject: `Başvurun onaylandı · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `Güzel bir haberimiz var: <b>${esc(a.program)}</b> başvurun onaylandı.`, ...(a.guardian ? ['Ödeme sayfasındaki katılım sözleşmesini katılımcının velisi / yasal temsilcisi olarak <b>sizin onaylamanız</b> gerekiyor.'] : []), 'Yerini ayırmak için ödemeni aşağıdaki linkten <b>24 saat içinde</b> tamamlaman gerekiyor. Ödemen bize ulaştığında kaydın kesinleşir.', '24 saat içinde ödeme yapılmaması durumunda kontenjan ve fiyat garantisi verilmez.', 'Görüşmek üzere,<br>NO Tiyatro &amp; Vajra Theatre'], { href: link, label: 'Kaydımı tamamla' }) };
  },
  rejected(a) {
    return a.lang === 'en'
      ? { subject: `About your application · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `Thank you for your interest in <b>${esc(a.program)}</b> and for the time you put into your application.`, 'Taking into account the limited number of places and the profile of this programme, we are unable to offer you a place this time.', 'This is not a judgement of your potential. We would be delighted to see your application again for our upcoming workshops and camps, which we announce on Instagram @notiyatro and on our WhatsApp channel.', 'Warm regards,<br>NO Tiyatro &amp; Vajra Theatre'], null) }
      : { subject: `Başvurun hakkında · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `<b>${esc(a.program)}</b> için gösterdiğin ilgi ve başvuruna ayırdığın zaman için teşekkür ederiz.`, 'Programın sınırlı kontenjanı ve katılımcı profili göz önünde bulundurulduğunda, bu dönem başvurunu olumlu değerlendiremedik.', 'Bu karar senin potansiyelinle ilgili bir değerlendirme değil. Instagram @notiyatro hesabımızda ve WhatsApp kanalımızda duyurduğumuz yeni atölye ve kamplarımızda başvurunu yeniden görmekten mutluluk duyarız.', 'Sevgiyle,<br>NO Tiyatro &amp; Vajra Theatre'], null) };
  },
  paid(a) {
    return a.lang === 'en'
      ? { subject: `Your registration is confirmed · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `We have received your payment and your place on <b>${esc(a.program)}</b> is confirmed.`, ...this._iscPerk(a, true), 'Before the programme starts, we will send you the schedule, venue details and everything you need to know by email and WhatsApp.', 'See you soon,<br>NO Tiyatro &amp; Vajra Theatre'], null) }
      : { subject: `Kaydın kesinleşti · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `Ödemen bize ulaştı; <b>${esc(a.program)}</b> kaydın kesinleşti.`, ...this._iscPerk(a, false), 'Program başlamadan önce program akışını, mekân bilgilerini ve bilmen gereken her şeyi e-posta ve WhatsApp üzerinden paylaşacağız.', 'Görüşmek üzere,<br>NO Tiyatro &amp; Vajra Theatre'], null) };
  },
  // Önceki kayıttan yeni tarihe aktarım (ör. Royal Central Şubat → 23–25 Nisan 2027): ödeme geçerli, kayıt onaylı.
  // Kamp → GITIS %50 avantajı (ISC Winter Edition kaydı kesinleşenlere)
  _iscPerk(a, en) {
    if (!a || a.programId !== 'isc-winter-2027') return [];
    const site = process.env.URL || 'https://notiyatro.com';
    return en
      ? [`<b>Camp perk: 50% off GITIS.</b> As an ISC Winter Edition participant, you get 50% off the <a href="${site}/en/program/gitis-2027-02/">GITIS — Stanislavski Technique</a> workshop on 19–21 February 2027 in Istanbul. Just apply with the same full name you registered for the camp with: the discount is applied automatically on the payment page, no code needed.`]
      : [`<b>Kampa özel: GITIS’te %50 indirim.</b> ISC Winter Edition katılımcısı olarak 19–21 Şubat 2027’de İstanbul’daki <a href="${site}/program/gitis-2027-02/">GITIS — Stanislavski Technique</a> atölyesinde ücretin yarısını ödersin. GITIS’e kampa kayıtlı olduğun aynı ad soyadla başvurman yeterli: indirim ödeme sayfasında kendiliğinden uygulanır, kod yazmana gerek yok.`];
  },
  transferred(a, link) {
    const en = a.lang === 'en';
    // ISC Winter Edition: tarih değil eğitmen değişti (Benedict Andrews → Max Webster, Yönetmenlik Atölyesi).
    if (a.programId === 'isc-winter-2027') {
      const c2 = link ? (en ? ['One last step: please read and accept the updated participation agreement. It takes a minute.'] : ['Son bir adım kaldı: Güncel katılım sözleşmesini okuyup onaylaman gerekiyor. Bir dakikanı alır.']) : [];
      return en
        ? { subject: `Your registration has been carried over · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `Your earlier registration and payment for <b>${esc(a.program)}</b> have been carried over under the updated agreement, and your place is confirmed. There is nothing more to pay.`, 'Due to Benedict Andrews’ newly confirmed theatre schedule, the Directing Workshop will be led by <b>Max Webster</b>, director of <i>Life of Pi</i>, winner of 5 Olivier Awards in the West End and 3 Tony Awards on Broadway. Everything else stays the same: 28–31 January 2027, Narköy.', ...c2, ...this._iscPerk(a, true), 'Before the camp starts, we will send you the schedule and everything you need to know by email and WhatsApp.', 'See you soon,<br>NO Tiyatro &amp; Vajra Theatre'], link ? { href: link, label: 'Read and accept the agreement' } : null) }
        : { subject: `Kaydın aktarıldı · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `Önceki kaydın ve ödemen güncel sözleşmeyle <b>${esc(a.program)}</b> programına aktarıldı; kaydın onaylandı. Ek bir ödeme yapmana gerek yok.`, 'Benedict Andrews’un son anda netleşen yeni oyun takvimi nedeniyle Yönetmenlik Atölyesi’ni <b>Max Webster</b> yürütecek. Max Webster, West End’de 5 Olivier, Broadway’de 3 Tony Ödülü kazanan <i>Life of Pi</i>’ın yönetmeni. Bunun dışında hiçbir şey değişmedi: 28–31 Ocak 2027, Narköy.', ...c2, ...this._iscPerk(a, false), 'Kamp başlamadan önce program akışını ve bilmen gereken her şeyi e-posta ve WhatsApp üzerinden paylaşacağız.', 'Görüşmek üzere,<br>NO Tiyatro &amp; Vajra Theatre'], link ? { href: link, label: 'Sözleşmeyi oku ve onayla' } : null) };
    }
    const c = link ? (en ? ['One last step: as the programme dates have changed, please read and accept the updated participation agreement in your own name. It takes a minute.'] : ['Son bir adım kaldı: Program tarihi değiştiği için güncel katılım sözleşmesini kendi adına okuyup onaylaman gerekiyor. Bir dakikanı alır.']) : [];
    return en
      ? { subject: `Your registration has been moved to the new dates · ${a.program}`, ...wrap('en', [...greet(a, 'en'), `Your earlier registration and payment have been carried over to the new dates of <b>${esc(a.program)}</b>, and your place is confirmed. There is nothing more to pay.`, 'The hours, venue and tutors stay exactly the same; only the dates have changed, at Royal Central’s request.', ...c, 'Before the programme starts, we will send you the schedule and everything you need to know by email and WhatsApp.', 'See you soon,<br>NO Tiyatro &amp; Vajra Theatre'], link ? { href: link, label: 'Read and accept the agreement' } : null) }
      : { subject: `Kaydın yeni tarihe aktarıldı · ${a.program}`, ...wrap('tr', [...greet(a, 'tr'), `Önceki kaydın ve ödemen <b>${esc(a.program)}</b> programının yeni tarihlerine aktarıldı; kaydın onaylandı. Ek bir ödeme yapmana gerek yok.`, 'Saat, mekân ve eğitmenlerde hiçbir değişiklik yok; yalnızca tarih, Royal Central’ın talebi üzerine değişti.', ...c, 'Program başlamadan önce program akışını ve bilmen gereken her şeyi e-posta ve WhatsApp üzerinden paylaşacağız.', 'Görüşmek üzere,<br>NO Tiyatro &amp; Vajra Theatre'], link ? { href: link, label: 'Sözleşmeyi oku ve onayla' } : null) };
  },
  // Kart / hediye çekiyle program ödemesi: sipariş bilgileriyle kayıt onayı (makbuz)
  receipt(o) {
    const en = o.lang === 'en';
    const tl = (n) => `${Number(n || 0).toLocaleString(en ? 'en-GB' : 'tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${o.currency && o.currency !== 'TRY' ? o.currency : 'TL'}`;
    const when = new Date(o.createdAt || o.updatedAt || Date.now()).toLocaleString(en ? 'en-GB' : 'tr-TR', { timeZone: 'Europe/Istanbul', dateStyle: 'long', timeStyle: 'short' });
    const L = en
      ? { no: 'Order no', prog: 'Programme', name: 'Name', date: 'Payment date', method: 'Payment', card: o.installment > 1 ? `Card · ${o.installment} instalments` : 'Card', gift: 'Gift voucher', code: 'Discount', total: 'Amount paid' }
      : { no: 'Sipariş no', prog: 'Program', name: 'Ad soyad', date: 'Ödeme tarihi', method: 'Ödeme', card: o.installment > 1 ? `Kart · ${o.installment} taksit` : 'Kart', gift: 'Hediye çeki', code: 'İndirim', total: 'Ödenen tutar' };
    const rows = [[L.no, `<b>${esc(o.orderId)}</b>`], [L.prog, esc(o.program)], [L.name, esc(o.name)], [L.date, esc(when)], [L.method, o.paidBy === 'gift' || Number(o.amount) === 0 ? L.gift : L.card]]
      .concat(o.partner ? [[en ? 'Second participant' : '2. katılımcı', esc(o.partner.name)]] : [])
      .concat(o.code ? [[L.code, `${esc(o.code)} · −${tl(o.discount)}`]] : [])
      .concat([[L.total, `<b>${tl(o.amount)}</b>`]]);
    const table = `<table cellpadding="0" cellspacing="0" style="width:100%;border-collapse:collapse;font-size:15px;background:#f8f7f2;border-radius:12px">${rows.map(([k, v], i) => `<tr><td style="padding:10px 14px;color:#666;${i ? 'border-top:1px solid #ebe8de;' : ''}white-space:nowrap">${k}</td><td style="padding:10px 14px;text-align:right;${i ? 'border-top:1px solid #ebe8de;' : ''}">${v}</td></tr>`).join('')}</table>`;
    const T_ = (o.acceptance && o.acceptance.texts) || [];
    const NM = { tr: { 'atolye-sozlesmesi': 'Atölye Katılım Sözleşmesi', 'kamp-sozlesmesi': 'Kamp Katılım Sözleşmesi', 'uyelik-sozlesmesi': 'Üyelik Sözleşmesi', 'on-bilgilendirme': 'Ön Bilgilendirme Formu', kvkk: 'KVKK Aydınlatma Metni', 'hediye-ceki': 'Hediye Çeki Koşulları' }, en: { 'atolye-sozlesmesi': 'Workshop Participation Agreement', 'kamp-sozlesmesi': 'Camp Participation Agreement', 'uyelik-sozlesmesi': 'Membership Agreement', 'on-bilgilendirme': 'Pre-Information Form', kvkk: 'Privacy Notice', 'hediye-ceki': 'Gift Voucher Terms' } }[en ? 'en' : 'tr'];
    const site = process.env.URL || 'https://notiyatro.com';
    const docs = T_.length ? `<p style="font-size:13px;color:#555">${en ? 'The texts you accepted, as they stood at the time of acceptance (keep this email):' : 'Onayladığın metinlerin onay anındaki hâli (bu e-postayı saklamanı öneririz):'}<br>${T_.map((x) => `<a href="${site}${esc(x.path)}" style="color:#555">${esc(NM[x.doc] || x.doc)}</a> <span style="font-size:11px">· SHA-256 ${esc(String(x.hash).slice(0, 16))}…</span>`).join('<br>')}</p>` : '';
    return en
      ? { subject: `Payment received, registration confirmed · ${o.program} · ${o.orderId}`, ...wrap('en', [...greet(o, 'en'), `We have received your payment and your place on <b>${esc(o.program)}</b> is confirmed.`, table, docs, ...this._iscPerk(o, true), 'Before the programme starts, we will send you the schedule, venue details and everything you need to know by email and WhatsApp. Please keep your order number for any questions.', 'See you soon,<br>NO Tiyatro &amp; Vajra Theatre'], null) }
      : { subject: `Ödemen alındı, kaydın kesinleşti · ${o.program} · ${o.orderId}`, ...wrap('tr', [...greet(o, 'tr'), `Ödemen bize ulaştı; <b>${esc(o.program)}</b> kaydın kesinleşti.`, table, docs, ...this._iscPerk(o, false), 'Program başlamadan önce program akışını, mekân bilgilerini ve bilmen gereken her şeyi e-posta ve WhatsApp üzerinden paylaşacağız. Bir sorun olursa sipariş numaranla bize yazabilirsin.', 'Görüşmek üzere,<br>NO Tiyatro &amp; Vajra Theatre'], null) };
  },
  adminNew(a, list, url) {
    const t = `${a.name} (${a.email}, ${a.phone}) başvurdu:\n${list.map((x) => `- ${x.program} (${x.id})`).join('\n')}\n\nPanel: ${url}/yonetim/`;
    return { subject: `${a.suspect ? '[Şüpheli] ' : ''}Yeni başvuru: ${a.name}`, text: (a.suspect ? 'Not: Bu başvuru otomatik bot kontrolüne takıldı (gizli alan dolu ya da form çok hızlı gönderildi). Gerçek biri olabilir; panelden kontrol et.\n\n' : '') + t, html: `<pre style="font-family:Helvetica,Arial,sans-serif;font-size:15px">${esc((a.suspect ? 'Not: otomatik bot kontrolüne takıldı; panelden kontrol et.\n\n' : '') + t)}</pre>` };
  },
  adminReported(a, url) {
    const t = `${a.name} (${a.program}) havale/EFT yaptığını bildirdi. Başvuru no: ${a.id}\n${a.partner ? `2. katılımcı: ${a.partner.name} · ${a.partner.email} · ${a.partner.phone}\n` : ''}${a.code ? `İndirim kodu: ${a.code} (−${a.discount} TL)\n` : ''}${a.amountDue ? `Beklenen tutar (havale %5 indirimli): ${a.amountDue} TL\n` : ''}Hesabı kontrol edip panelden "Ödendi" olarak işaretle: ${url}/yonetim/`;
    return { subject: `Ödeme bildirimi: ${a.name}`, text: t, html: `<pre style="font-family:Helvetica,Arial,sans-serif;font-size:15px">${esc(t)}</pre>` };
  },
  // İade yapıldı bilgisi (panelden "İade yapıldı" işaretlenirken gönderilir)
  refundDone(r) {
    const nm = esc(first(r.name)), amt = Number(r.amount).toLocaleString(r.lang === 'en' ? 'en-US' : 'tr-TR');
    const day = new Date(r.doneAt || Date.now()).toLocaleDateString(r.lang === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Istanbul' });
    if (r.lang === 'en') {
      const where = r.method === 'card' ? 'to the card you paid with' : r.method === 'bank' ? 'to your bank account' : '';
      return { subject: `Your refund has been sent${r.program ? ' · ' + r.program : ''}`, ...wrap('en', [`Hello ${nm},`, `Your refund of <b>${amt} TL</b>${r.program ? ` for <b>${esc(r.program)}</b>` : ''} was sent ${where} on ${day}.`, r.method === 'card' ? 'Depending on your bank, it can take a few business days to appear on your card statement.' : 'Depending on your bank, it can take up to one business day to appear in your account.', 'If you have any questions, simply reply to this email.', 'Warm regards,<br>NO Tiyatro &amp; Vajra Theatre']) };
    }
    const hitap = ['Bey', 'Hanım'].includes(r.hon) ? `${nm} ${esc(r.hon)}` : nm;
    const where = r.method === 'card' ? 'ödeme yaptığınız karta' : r.method === 'bank' ? 'banka hesabınıza' : '';
    return { subject: `İadeniz gönderildi${r.program ? ' · ' + r.program : ''}`, ...wrap('tr', [`Merhaba ${hitap},`, `${r.program ? `<b>${esc(r.program)}</b> için ` : ''}<b>${amt} TL</b> tutarındaki iadeniz ${day} tarihinde ${where} gönderildi.`, r.method === 'card' ? 'Bankanıza bağlı olarak kart ekstrenize yansıması birkaç iş günü sürebilir.' : 'Bankanıza bağlı olarak hesabınıza yansıması bir iş gününü bulabilir.', 'Herhangi bir sorunuz olursa bu e-postayı yanıtlamanız yeterli.', 'Sevgiyle,<br>NO Tiyatro &amp; Vajra Theatre']) };
  },
};
