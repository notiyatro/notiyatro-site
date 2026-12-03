// Üyelik kartı ödemesi tamamlanınca: üyeye sözleşme kopyası, yönetime bildirim.
import { MEMBERSHIP } from './contracts.mjs';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const day = (iso) => new Date(iso).toLocaleDateString('tr-TR', { day: '2-digit', month: '2-digit', year: 'numeric', timeZone: 'Europe/Istanbul' });
const stamp = (iso) => new Date(iso).toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul' });
const CONTACT = 'NO Tiyatro · notiyatro.com · WhatsApp +90 530 480 82 92';

export function contractHtml(o) {
  const lang = o.lang === 'en' ? 'en' : 'tr';
  const tier = String(o.program || '').replace(/^ISL Community · /, '');
  const v = { name: o.name, idno: o.member?.idno, address: o.member?.address, phone: o.phone, email: o.email, tier, start: day(o.updatedAt || o.createdAt), guardian: o.member?.guardian };
  let h = MEMBERSHIP[lang];
  if (!v.guardian) h = h.replace(/<div><dt>[^<]*<\/dt><dd>%%guardian%%<\/dd><\/div>/, '');
  return h.replace(/%%(\w+)%%/g, (_, k) => esc(v[k]));
}

const CSS = 'font-family:Helvetica,Arial,sans-serif;font-size:15px;line-height:1.55;color:#111;max-width:720px';
const acc = (o) => (o.acceptance ? `${stamp(o.acceptance.at)} · IP ${esc(o.acceptance.ip || '-')} · sürüm ${esc(o.acceptance.version || '-')}` : '-');

export function memberMail(o) {
  const en = o.lang === 'en';
  const first = esc(String(o.name || '').split(' ')[0]);
  const intro = en
    ? `<p>Hi ${first},</p><p>Welcome to ISL Community! Your payment for <b>${esc(o.program)}</b> (${esc(o.amount)} TL) has been received. Your membership will be activated after our team's approval and is valid until 31 August 2027.</p><p>Below is a copy of the ISL Community Membership Agreement you accepted electronically. Please keep this email.</p><p style="font-size:13px;color:#555">Electronic acceptance: ${acc(o)} · Order no: ${esc(o.orderId)}</p>`
    : `<p>Merhaba ${first},</p><p>ISL Community'ye hoş geldin! <b>${esc(o.program)}</b> ödemen (${esc(o.amount)} TL) alındı. Üyeliğin ekibimizin onayından sonra aktif olur ve 31 Ağustos 2027'ye kadar geçerlidir.</p><p>Aşağıda elektronik olarak onayladığın ISL Community Üyelik Sözleşmesi'nin bir kopyası var. Lütfen bu e-postayı sakla.</p><p style="font-size:13px;color:#555">Elektronik onay: ${acc(o)} · Sipariş no: ${esc(o.orderId)}</p>`;
  return {
    subject: en ? `ISL Community membership: your agreement (${o.orderId})` : `ISL Community üyeliğin: sözleşme kopyan (${o.orderId})`,
    html: `<div style="${CSS}">${intro}<hr>${contractHtml(o)}<hr><p>${CONTACT}</p></div>`,
  };
}

export function memberAdminMail(o) {
  const m = o.member || {};
  return {
    subject: `Yeni üyelik: ${o.program} · ${o.name} · ${o.amount} TL`,
    html: `<div style="${CSS}"><p><b>${esc(o.name)}</b> ${esc(o.program)} satın aldı (${esc(o.amount)} TL${o.installment > 1 ? ', ' + o.installment + ' taksit' : ''}${o.code ? ', kod ' + esc(o.code) : ''}).</p>
<p>E-posta: ${esc(o.email)}<br>Telefon: ${esc(o.phone)}<br>Kimlik no: ${esc(m.idno)}<br>Adres: ${esc(m.address)}${m.guardian ? '<br>Yasal temsilci (18 yaş altı): ' + esc(m.guardian) : ''}</p>
<p>Elektronik onay: ${acc(o)}<br>Sipariş no: ${esc(o.orderId)}</p><p>Faturayı kes, kartı ve ISL Community Kit'i hazırla. Üyeliği onayladığını üyeye bildir.</p><hr>${contractHtml(o)}</div>`,
  };
}
