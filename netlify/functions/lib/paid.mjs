// Ödeme tamamlandığında yapılacak işler (kart callback'i ve hediye çekiyle 0 TL'lik kayıtlar ortak kullanır).
import { orders } from './store.mjs';
import { apps } from './apps.mjs';
import { customerMail } from './shopmail.mjs';
import { sendMail } from './mail.mjs';
import { T } from './templates.mjs';
import { markUsed, createGift } from './codes.mjs';
import { memberMail, memberAdminMail } from './membermail.mjs';
import { giftMail, giftBuyerMail, giftAdminMail } from './giftmail.mjs';

const ADMIN = () => process.env.ADMIN_EMAIL || 'hello@notiyatro.com';

export async function afterPaid(order) {
  const orderId = order.orderId;
  if (order.code) await markUsed(order.code, order.email, order.discount).catch((e) => console.error('code use', e));
  if (order.type === 'uyelik') {
    await sendMail(order.email, memberMail(order)).catch((e) => console.error('member mail', e));
    await sendMail(ADMIN(), memberAdminMail(order)).catch((e) => console.error('member admin mail', e));
  }
  if (order.appId) {
    const a = await apps().get(order.appId, { type: 'json' });
    if (a && a.status !== 'paid') {
      const now = new Date().toISOString(), by = order.amount > 0 ? 'card' : 'gift';
      await apps().setJSON(a.id, { ...a, status: 'paid', paidAt: now, paidBy: by, orderId, history: [...(a.history || []), { at: now, status: 'paid', by }] });
      await sendMail(a.email, T.paid(a)).catch((e) => console.error('paid mail', e));
    }
  }
  if (order.type === 'shop') {
    const list = (order.items || []).map((i) => `${i.qty}× ${i.name}${i.size ? ' (' + i.size + ')' : ''}`).join('<br>');
    await sendMail(order.email, customerMail('paid', order)).catch(() => {});
    await sendMail(ADMIN(), { subject: `Hediye siparişi: kartla ödendi ${orderId} · ${order.amount} TL`, html: `<p>${list}</p><p>${order.name} · ${order.email} · ${order.phone}<br>${order.delivery === 'pickup' ? 'Atölyede elden teslim' : 'Kargo (' + (order.delivery === 'ist' ? 'İstanbul içi' : 'şehir dışı') + ', ' + order.shipping + ' TL): ' + order.address + ', ' + order.city}</p>` }).catch(() => {});
  }
  if (order.type === 'gift' && !order.giftCode) {
    const { code, until } = await createGift(order);
    const cur = (await orders().get(orderId, { type: 'json' })) || order;
    const o = { ...cur, status: 'paid', giftCode: code, giftUntil: until };
    await orders().setJSON(orderId, o);
    const to = order.gift?.toEmail;
    if (to && to !== order.email) await sendMail(to, giftMail(o)).catch((e) => console.error('gift mail', e));
    await sendMail(order.email, giftBuyerMail(o)).catch((e) => console.error('gift buyer mail', e));
    await sendMail(ADMIN(), giftAdminMail(o)).catch(() => {});
  }
  if (order.type !== 'shop' && order.type !== 'gift' && !order.appId && order.type !== 'uyelik') {
    // Doğrudan program ödemesi: yönetime kısa bilgi
    await sendMail(ADMIN(), { subject: `Ödeme alındı: ${order.program} · ${order.name} · ${order.amount} TL`, html: `<p>${order.name} · ${order.email} · ${order.phone}<br>Program: ${order.program}<br>Tutar: ${order.amount} TL${order.code ? ' (kod ' + order.code + ', −' + order.discount + ' TL)' : ''}<br>Sipariş: ${orderId}</p>` }).catch(() => {});
  }
}
