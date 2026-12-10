// Hediye çeki e-postaları: alıcıya (ya da satın alana) çek, satın alana makbuz, yönetime bildirim.
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const tl = (n) => `${Number(n).toLocaleString('tr-TR')} TL`;
const dt = (d, en) => new Date(d + 'T12:00:00+03:00').toLocaleDateString(en ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long', year: 'numeric' });
const CSS = 'font-family:Helvetica,Arial,sans-serif;font-size:15px;line-height:1.55;color:#111;max-width:620px';
const SITE = 'https://notiyatro.com';

function card(o, en) {
  const g = o.gift || {};
  return `<div style="background:#000;color:#E0DBBA;border-radius:18px;padding:28px 26px;margin:18px 0;font-family:Helvetica,Arial,sans-serif">
<div style="font-size:13px;letter-spacing:.12em;text-transform:uppercase">NO Tiyatro · ${en ? 'Gift voucher' : 'Hediye çeki'}</div>
<div style="font-size:40px;font-weight:800;margin:10px 0 4px;color:#fff">${tl(o.amount)}</div>
${g.to ? `<div style="font-size:15px">${en ? 'For' : 'Kime'}: <b>${esc(g.to)}</b> · ${en ? 'From' : 'Kimden'}: <b>${esc(g.from || o.name)}</b></div>` : ''}
${g.message ? `<p style="font-style:italic;color:#fff;margin:14px 0 0">“${esc(g.message)}”</p>` : ''}
<div style="margin-top:20px;font-size:13px">${en ? 'Code' : 'Kod'}</div>
<div style="font-size:26px;font-weight:800;letter-spacing:.08em;color:#FFE42B">${esc(o.giftCode)}</div>
<div style="font-size:13px;margin-top:8px">${en ? 'Valid until' : 'Son kullanma'}: ${dt(o.giftUntil, en)}</div></div>`;
}
const how = (en) => en
  ? `<p><b>How to use it:</b> choose a workshop or camp on <a href="${SITE}/en/workshops/">notiyatro.com</a>. On the payment page, tap “Have a discount code?” and enter the code. The amount is deducted from the price; any remaining balance stays on the code for a later programme. If the voucher covers the full price, no card is needed.</p>`
  : `<p><b>Nasıl kullanılır?</b> <a href="${SITE}/atolyeler/">notiyatro.com</a>'dan bir atölye ya da kamp seç. Ödeme sayfasında “İndirim kodun var mı?” bağlantısına dokunup kodu gir. Tutar fiyattan düşer; artan bakiye bir sonraki program için kodda kalır. Çek fiyatın tamamını karşılıyorsa kart gerekmez.</p>`;

export function giftMail(o) {
  const en = o.lang === 'en', g = o.gift || {};
  const hi = g.to ? (en ? `Hi ${esc(g.to.split(' ')[0])},` : `Merhaba ${esc(g.to.split(' ')[0])},`) : (en ? 'Hello,' : 'Merhaba,');
  const p = en ? `<p>${hi}</p><p><b>${esc(g.from || o.name)}</b> has given you a NO Tiyatro workshop gift voucher!</p>` : `<p>${hi}</p><p><b>${esc(g.from || o.name)}</b> sana bir NO Tiyatro atölye hediye çeki gönderdi!</p>`;
  return { subject: en ? `A gift for you: NO Tiyatro voucher (${tl(o.amount)})` : `Sana bir hediye var: NO Tiyatro hediye çeki (${tl(o.amount)})`,
    html: `<div style="${CSS}">${p}${card(o, en)}${how(en)}<p>NO Tiyatro · notiyatro.com · WhatsApp +90 530 480 82 92</p></div>` };
}
// Onaylanan koşulların onay anındaki sürümü (cayma hakkı: kullanılmamışsa 14 gün)
const terms = (o, en) => { const t = ((o.acceptance && o.acceptance.texts) || []).find((x) => x.doc === 'hediye-ceki'); const site = process.env.URL || 'https://notiyatro.com';
  return `<p style="font-size:13px;color:#555">${en ? 'You may withdraw within 14 days of purchase if the voucher is unused, by writing to hello@notiyatro.com.' : 'Çek hiç kullanılmamışsa satın almadan itibaren 14 gün içinde hello@notiyatro.com adresine yazarak cayabilirsin.'}${t ? `<br><a href="${site}${esc(t.path)}" style="color:#555">${en ? 'Gift Voucher Terms you accepted' : 'Onayladığın Hediye Çeki Koşulları'}</a> · SHA-256 ${esc(String(t.hash).slice(0, 16))}…` : ''}</p>`; };
export function giftBuyerMail(o) {
  const en = o.lang === 'en', g = o.gift || {}, sent = g.toEmail && g.toEmail !== o.email;
  const p = en
    ? `<p>Hi ${esc(String(o.name).split(' ')[0])},</p><p>Thank you! Your payment of ${tl(o.amount)} has been received (order ${esc(o.orderId)}).${sent ? ` We have emailed the voucher to ${esc(g.toEmail)}.` : ' You can forward this email or print the voucher below.'}</p>`
    : `<p>Merhaba ${esc(String(o.name).split(' ')[0])},</p><p>Teşekkürler! ${tl(o.amount)} tutarındaki ödemen alındı (sipariş ${esc(o.orderId)}).${sent ? ` Hediye çekini ${esc(g.toEmail)} adresine gönderdik.` : ' Bu e-postayı iletebilir ya da aşağıdaki çeki yazdırabilirsin.'}</p>`;
  return { subject: en ? `Your NO Tiyatro gift voucher (${o.orderId})` : `NO Tiyatro hediye çekin (${o.orderId})`, html: `<div style="${CSS}">${p}${card(o, en)}${how(en)}${terms(o, en)}<p>NO Tiyatro · notiyatro.com</p></div>` };
}
export function giftAdminMail(o) {
  const g = o.gift || {};
  return { subject: `Hediye çeki satıldı: ${tl(o.amount)} · ${o.name}`,
    html: `<div style="${CSS}"><p><b>${esc(o.name)}</b> ${tl(o.amount)} tutarında hediye çeki aldı (kart, sipariş ${esc(o.orderId)}).</p><p>Satın alan: ${esc(o.email)} · ${esc(o.phone)}<br>Alıcı: ${esc(g.to || '-')} ${g.toEmail ? '· ' + esc(g.toEmail) : ''}<br>Kod: <b>${esc(o.giftCode)}</b> · son kullanma ${esc(o.giftUntil)}</p>${g.message ? `<p>Mesaj: ${esc(g.message)}</p>` : ''}<p>Kod, yönetim panelindeki İndirim kodları sekmesinde bakiyesiyle görünür.</p></div>` };
}
