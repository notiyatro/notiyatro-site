import { logEvidence } from './evidence.mjs';
// Ödeme tamamlandığında yapılacak işler (kart callback'i ve hediye çekiyle 0 TL'lik kayıtlar ortak kullanır).
import { orders } from './store.mjs';
import { apps, syncPartnerApp, findAppForOrder, requestPartnerConsent, linkSplitPartner } from './apps.mjs';
import { customerMail, adminMail } from './shopmail.mjs';
import { sendMail } from './mail.mjs';
import { T } from './templates.mjs';
import { markUsed, createGift, addIscPerk, addAnkaraPerk } from './codes.mjs';
import { memberMail, memberAdminMail } from './membermail.mjs';
import { giftMail, giftBuyerMail, giftAdminMail } from './giftmail.mjs';
import { waNotify } from './wanotify.mjs';
import { recordPlanPayment, planMail, tl as ptl } from './plan.mjs';

const ADMIN = () => process.env.ADMIN_EMAIL || 'hello@notiyatro.com';

export async function afterPaid(order) {
  await logEvidence('payment', order.orderId, { appId: order.appId || null, programId: order.programId, program: order.program, name: order.name, email: order.email, amount: order.amount, installment: order.installment, paidBy: order.paidBy || 'card', bankCode: order.bankCode || null, mdStatus: order.mdStatus || null, acceptance: order.acceptance || null, consent: order.consent || null });
  const orderId = order.orderId;
  // Parçalı ödeme: plan başvuruya işlenir; kamp→GITIS indirimi ödemeler tamamlanınca tanımlanır.
  if (order.plan === 'first' || order.plan === 'part') {
    const r = await recordPlanPayment(order).catch((e) => { console.error('plan record', orderId, e); return null; });
    if (!r) { await sendMail(ADMIN(), { subject: `Kontrol et: parçalı ödeme işlenemedi · ${order.name} · ${orderId}`, html: `<p>${order.name} · ${order.email}<br>${order.program} · ${order.amount} TL · ${orderId}</p>` }).catch(() => {}); return; }
    if (r.dup) return;
    // Parçalı ödemede kullanılan hediye/kredi çeki ilk ödemeyle düşülür.
    if (r.first && order.code) await markUsed(order.code, order.email, order.discount, order.orderId, order.programId).catch((e) => console.error('code use', e));
    if (r.first && order.split && order.partnerAppId) await linkSplitPartner({ url: process.env.URL || 'https://notiyatro.com' }, { id: r.a.id, name: r.a.name, plan: true, pairSplitShare: order.splitShare, pairSplitShareText: ptl(order.splitShare) }, order.partnerAppId, !!order.splitSecond, { sendMail, label: order.program }).catch((e) => console.error('plan split partner', e));
    const m = planMail(r.done ? 'done' : r.first ? 'first' : 'part', r.a, { amount: order.amount });
    await sendMail(r.a.email, T.custom(m.lang, m.subject, m.paras, m.button)).catch((e) => console.error('plan mail', e));
    if (r.done && order.programId === 'isc-winter-2027') await addIscPerk(r.a).catch((e) => console.error('isc perk', e));
    await sendMail(ADMIN(), { subject: `Parçalı ödeme${r.done ? ' tamamlandı' : ''}: ${order.name} · ${ptl(order.amount)} · ${r.plan.paid}/${r.plan.total} TL`, html: `<p>${order.name} · ${order.email} · ${order.phone || ''}<br>${order.program}<br>Bu ödeme: ${ptl(order.amount)} · Ödenen: ${ptl(r.plan.paid)} · Kalan: ${ptl(r.plan.remaining)} · Son gün: ${r.plan.due}<br>Sipariş: ${orderId}</p>` }).catch(() => {});
    return;
  }
  if (order.programId === 'isc-winter-2027') await addIscPerk(order, order.partner).catch((e) => console.error('isc perk', e));
  // Ankara ikilisi: David Glass ⇄ Konstantinos Moraitis, diğer atölyede %50
  await addAnkaraPerk(order.programId, order, order.partner).catch((e) => console.error('ankara perk', e));
  if (order.code) await markUsed(order.code, order.email, order.discount, order.orderId, order.programId).catch((e) => console.error('code use', e));
  if (order.type === 'uyelik') {
    await sendMail(order.email, memberMail(order)).catch((e) => console.error('member mail', e));
    await sendMail(ADMIN(), memberAdminMail(order)).catch((e) => console.error('member admin mail', e));
  }
  if (!order.appId && order.type !== 'uyelik' && order.type !== 'gift' && order.programId) {
    const m = await findAppForOrder(order).catch(() => null);
    if (m) {
      order = { ...order, appId: m.id, appMatched: true };
      const cur = (await orders().get(orderId, { type: 'json' })) || {};
      await orders().setJSON(orderId, { ...cur, appId: m.id, appMatched: true }).catch(() => {});
    }
  }
  if (order.appId) {
    const a = await apps().get(order.appId, { type: 'json' });
    if (a && a.status !== 'paid') {
      const now = new Date().toISOString(), by = order.amount > 0 ? 'card' : 'gift';
      const pairFields = order.pair ? { pair: true, partner: order.partner, partnerAppId: order.partnerAppId || null, seats: order.partnerAppId ? 1 : 2, program: order.program } : {};
      if (order.split) Object.assign(pairFields, { pairSplit: true, pairSplitShare: order.splitShare || order.amount, ...(order.splitSecond ? { pairWith: order.partnerAppId, pairSplitDone: true } : {}) });
      await apps().setJSON(a.id, { ...a, ...pairFields, status: 'paid', paidAt: now, paidBy: by, orderId, media: (order.acceptance && typeof order.acceptance.media === 'boolean') ? order.acceptance.media : (a.media ?? null), consent: a.consent || order.consent || (order.acceptance && order.acceptance.at ? { by: 'participant', name: order.name, at: order.acceptance.at, ip: order.acceptance.ip || null, orderId } : null), history: [...(a.history || []), { at: now, status: 'paid', by }] });
      await sendMail(a.email, T.receipt({ ...order, lang: order.lang || a.lang, program: order.program || a.program, name: order.name || a.name })).catch((e) => console.error('paid mail', e));
      await waNotify({ ...a, lang: order.lang || a.lang }, 'paid', { program: order.program || a.program });
      // Birlikte Gel: arkadaşın başvurusu da ödendi olur, ona da onay e-postası gider
      if (order.partnerAppId && order.split) {
        // Herkes kendi payını ödüyor: eşin kaydı ödendi olmaz; eşe kendi payını ödemesi için e-posta gider (ikinci ödemede yalnızca kayıtlar bağlanır).
        const tl = (n) => Number(n).toLocaleString('tr-TR', { minimumFractionDigits: 0, maximumFractionDigits: 2 }) + ' TL';
        await linkSplitPartner({ url: process.env.URL || 'https://notiyatro.com' }, { id: a.id, name: a.name, pairSplitShare: order.splitShare || order.amount, pairSplitShareText: tl(order.splitShare || order.amount) }, order.partnerAppId, !!order.splitSecond, { sendMail, label: order.program }).catch((e) => console.error('split partner', e));
      } else if (order.partnerAppId) {
        const p = await syncPartnerApp(order.partnerAppId, { status: 'paid', paidAt: now, paidBy: 'pair', orderId, pair: true, pairWith: a.id, program: order.program }, `Birlikte Gel · ${a.name} ödedi`);
        if (p) await sendMail(p.email, T.receipt({ ...order, lang: p.lang || order.lang, name: p.name, partner: { name: a.name } })).catch((e) => console.error('partner mail', e));
        if (p) await requestPartnerConsent({ url: process.env.URL || 'https://notiyatro.com' }, p, a.name, sendMail, T).catch((e) => console.error('pair consent', e));
      }
    }
  }
  if (order.type === 'shop') {
    await sendMail(order.email, customerMail('paid', order)).catch(() => {});
    await sendMail(ADMIN(), adminMail('paid', order)).catch(() => {});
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
    // Doğrudan program ödemesi: müşteriye sipariş bilgili onay, yönetime kısa bilgi
    await sendMail(order.email, T.receipt(order)).catch((e) => console.error('receipt mail', e));
    await sendMail(ADMIN(), { subject: `Ödeme alındı: ${order.program} · ${order.name} · ${order.amount} TL`, html: `<p>${order.name} · ${order.email} · ${order.phone}<br>Program: ${order.program}<br>Tutar: ${order.amount} TL${order.code ? ' (kod ' + order.code + ', −' + order.discount + ' TL)' : ''}${order.partner ? '<br>2. katılımcı: ' + order.partner.name + ' · ' + order.partner.email + ' · ' + order.partner.phone : ''}<br>Sipariş: ${orderId}</p>` }).catch(() => {});
  }
}
