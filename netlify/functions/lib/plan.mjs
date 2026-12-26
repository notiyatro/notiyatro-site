// Parçalı ödeme (26.12.2026, Serkan): yalnızca International Stage Camp — Winter Edition, yalnızca kredi kartı.
//  • Kayıtta 7.000 TL alınır; kalan tutar kamp tarihinden 3 gün öncesine (25 Ocak 2027, 23.59) kadar
//    katılımcının seçtiği tutarlarla (her ödeme en az 5.000 TL; kalan 5.000 TL'nin altındaysa kalanın tamamı) ödenir.
//  • Parçalı ödemede indirim kodu, Birlikte Gel, havale indirimi ve taksit uygulanmaz.
//  • Son güne kadar tamamlanmazsa kayıt iptal edilir; ödenen tutardan program bedelinin %10'u hizmet bedeli
//    olarak düşülür, kalanı kişiye özel kredi kodu (KREDI-…) olarak verilir.
import crypto from 'node:crypto';
import { apps } from './apps.mjs';
import { codes, parseList } from './codes.mjs';

export const PLANS = {
  'isc-winter-2027': { first: 7000, min: 5000, due: '2027-01-25', dueEnd: '2027-01-25T23:59:59+03:00', feePct: 10 },
};
export const planFor = (programId) => PLANS[programId] || null;
export const r2 = (n) => Math.round(Number(n) * 100) / 100;
export const tl = (n) => Number(n).toLocaleString('tr-TR', { maximumFractionDigits: 2 }) + ' TL';
export const dueText = (cfg, lang) => new Date(cfg.due + 'T12:00:00+03:00').toLocaleDateString(lang === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Istanbul' });
export const isOpen = (cfg, now = Date.now()) => now <= Date.parse(cfg.dueEnd);
// Bir sonraki ödemede izin verilen en düşük ve en yüksek tutar.
export const bounds = (plan, cfg) => { const rem = r2(plan.total - plan.paid); return { rem, min: Math.min(cfg.min, rem), max: rem }; };

// Kartla yapılan bir parçalı ödemeyi başvuruya işler. İlk ödemede plan açılır, başvuru "ödendi" (yer ayrıldı) olur.
// Aynı sipariş iki kez işlenmez. Dönen değer: { a, plan, first, done }.
export async function recordPlanPayment(order) {
  const cfg = planFor(order.programId); if (!cfg || !order.appId) return null;
  const store = apps();
  const a = await store.get(order.appId, { type: 'json' }); if (!a) return null;
  const now = new Date().toISOString();
  const plan = a.plan && a.plan.kind === 'parcali' ? { ...a.plan } : { kind: 'parcali', total: order.planTotal, paid: 0, due: cfg.due, min: cfg.min, feePct: cfg.feePct, payments: [], openedAt: now, invoice: order.invoice || null };
  if ((plan.payments || []).some((p) => p.orderId === order.orderId)) return { a, plan, first: false, done: !!plan.done, dup: true };
  const first = !(plan.payments || []).length;
  plan.payments = [...(plan.payments || []), { orderId: order.orderId, amount: r2(order.amount), at: now }];
  plan.paid = r2(plan.payments.reduce((s, p) => s + Number(p.amount || 0), 0));
  plan.remaining = r2(Math.max(0, plan.total - plan.paid));
  if (plan.remaining <= 0 && !plan.done) { plan.done = true; plan.doneAt = now; }
  const label = first ? `Parçalı ödeme · ilk ödeme ${tl(order.amount)}` : `Parçalı ödeme · ${tl(order.amount)} (toplam ${tl(plan.paid)} / ${tl(plan.total)})`;
  const next = { ...a, plan, history: [...(a.history || []), { at: now, status: first ? 'paid' : a.status, by: plan.done ? `${label} · tamamlandı` : label }] };
  if (first) Object.assign(next, { status: 'paid', paidAt: now, paidBy: 'card_plan', orderId: order.orderId, media: (order.acceptance && typeof order.acceptance.media === 'boolean') ? order.acceptance.media : (a.media ?? null), consent: a.consent || order.consent || (order.acceptance && order.acceptance.at ? { by: 'participant', name: order.name, at: order.acceptance.at, ip: order.acceptance.ip || null, orderId: order.orderId } : null) });
  // Birlikte Gel (herkes kendi payını öder): ilk parçalı ödemede eşli kayıt bilgileri başvuruya yazılır.
  if (first && order.pair) Object.assign(next, { pair: true, partner: order.partner || null, partnerAppId: order.partnerAppId || null, seats: 1, program: order.program || a.program,
    pairSplit: !!order.split, pairSplitShare: order.splitShare || null, ...(order.splitSecond ? { pairWith: order.partnerAppId, pairSplitDone: true } : {}) });
  await store.setJSON(a.id, next);
  return { a: next, plan, first, done: !!plan.done };
}

// Son gün geçti, plan tamamlanmadı: kredi kodu (ödenen − program bedelinin %10'u). Kod KREDI-XXXXXX, 12 ay geçerli, kişiye özel.
export async function createPlanCredit(a) {
  const plan = a.plan; const fee = r2(plan.total * (plan.feePct || 10) / 100);
  const value = r2(Math.max(0, plan.paid - fee));
  if (value <= 0) return { code: null, value: 0, fee };
  const s = codes(); const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let code;
  for (let i = 0; i < 8; i++) { code = 'KREDI-' + [...crypto.getRandomValues(new Uint8Array(6))].map((x) => A[x % A.length]).join(''); if (!(await s.get(code))) break; }
  const until = new Date(Date.now() + 365 * 864e5).toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' });
  const allow = parseList([a.email, a.phone, a.name].filter(Boolean).join('\n'));
  await s.setJSON(code, { code, type: 'gift', value, balance: value, active: true, from: null, until, maxUses: 0, onePerPerson: false, programs: [], allow, uses: 0, usedBy: [],
    note: `Parçalı ödeme tamamlanmadı · ${a.name} · ${a.program} · ödenen ${tl(plan.paid)} − %${plan.feePct || 10} hizmet bedeli ${tl(fee)}`, credit: { appId: a.id, paid: plan.paid, fee }, createdAt: new Date().toISOString() });
  return { code, value, fee, until };
}

// Katılımcıya ve yönetime giden e-postalar (panel tasarımı, T.custom).
export const planLink = (a) => `${process.env.URL || 'https://notiyatro.com'}${a.lang === 'en' ? '/en/payment/part/' : '/odeme/parcali/'}?b=${a.token}`;
const SIG = { tr: 'Görüşmek üzere,\n\nLara Berktaş\nParticipant Relations', en: 'See you soon,\n\nLara Berktaş\nParticipant Relations' };
const hi = (a, en) => { const n = String((a.guardian && a.guardian.name) || a.name || '').trim().split(/\s+/)[0]; return en ? `Hi ${n},` : `Merhaba ${n},`; };
export function planMail(kind, a, extra = {}) {
  const en = a.lang === 'en', cfg = planFor(a.programId) || {}, p = a.plan || {}, d = dueText(cfg, a.lang), prog = a.program || 'International Stage Camp — Winter Edition';
  const btn = { href: planLink(a), label: en ? 'Make a payment' : 'Ödeme yap' };
  const L = {
    first: en ? [`Your first payment of ${tl(extra.amount)} for ${prog} has been received. Your place is reserved.`, `Amount paid: ${tl(p.paid)} · Remaining: ${tl(p.remaining)} · Total: ${tl(p.total)}`, `You can pay the remaining amount by card in as many payments as you like, choosing the amount each time (minimum ${tl(cfg.min)} per payment). All payments must be completed by ${d}, 23:59 (Turkey time). You can always use the button below to make a payment and see your balance.`, `If the full amount is not paid by ${d}, your registration will be cancelled; ${cfg.feePct}% of the programme fee (${tl(r2(p.total * cfg.feePct / 100))}) will be deducted as a service fee from the amount you have paid, and the rest will be given to you as a personal credit code you can use for our programmes.`]
               : [`${prog} için ${tl(extra.amount)} tutarındaki ilk ödemen alındı, yerin ayrıldı.`, `Ödenen: ${tl(p.paid)} · Kalan: ${tl(p.remaining)} · Toplam: ${tl(p.total)}`, `Kalan tutarı kredi kartıyla, her seferinde tutarı kendin belirleyerek istediğin kadar parçada ödeyebilirsin (her ödeme en az ${tl(cfg.min)}). Tüm ödemelerin ${d} saat 23.59'a kadar tamamlanması gerekiyor. Aşağıdaki butondan istediğin zaman ödeme yapabilir, kalan tutarını görebilirsin.`, `${d} tarihine kadar tutarın tamamı ödenmezse kaydın iptal edilir; ödediğin tutardan program bedelinin %${cfg.feePct}'u (${tl(r2(p.total * cfg.feePct / 100))}) hizmet bedeli olarak düşülür, kalanı programlarımızda kullanabileceğin kişiye özel bir kredi kodu olarak verilir.`],
    part: en ? [`Your payment of ${tl(extra.amount)} for ${prog} has been received. Thank you!`, `Amount paid: ${tl(p.paid)} · Remaining: ${tl(p.remaining)} · Deadline: ${d}`]
              : [`${prog} için ${tl(extra.amount)} tutarındaki ödemen alındı, teşekkürler!`, `Ödenen: ${tl(p.paid)} · Kalan: ${tl(p.remaining)} · Son gün: ${d}`],
    done: en ? [`Your payment of ${tl(extra.amount)} has been received and your payments for ${prog} are now complete (${tl(p.total)}). Your registration is confirmed. See you at camp!`]
              : [`${tl(extra.amount)} tutarındaki ödemen alındı; ${prog} ödemelerin tamamlandı (${tl(p.total)}). Kaydın kesinleşti, kampta görüşmek üzere!`],
    remind: en ? [`This is a reminder about your instalment payments for ${prog}.`, `Amount paid: ${tl(p.paid)} · Remaining: ${tl(p.remaining)}`, `All payments must be completed by ${d}, 23:59 (Turkey time). Otherwise your registration will be cancelled, ${cfg.feePct}% of the programme fee will be deducted as a service fee from the amount paid, and the rest will be given as a credit code.`]
                : [`${prog} parçalı ödemen için kısa bir hatırlatma.`, `Ödenen: ${tl(p.paid)} · Kalan: ${tl(p.remaining)}`, `Tüm ödemelerin ${d} saat 23.59'a kadar tamamlanması gerekiyor. Tamamlanmazsa kaydın iptal edilir, ödediğin tutardan program bedelinin %${cfg.feePct}'u hizmet bedeli olarak düşülür ve kalanı kredi kodu olarak verilir.`],
    cancel: en ? [`As the instalment payments for ${prog} were not completed by ${d}, your registration has been cancelled in line with the participation agreement.`, `Amount paid: ${tl(p.paid)} · Service fee (${cfg.feePct}% of the programme fee): ${tl(extra.fee)}`, extra.code ? `The remaining ${tl(extra.value)} has been issued as a personal credit code: ${extra.code} (valid until ${extra.until}). You can use it when paying for any of our workshops or camps.` : 'As the amount paid does not exceed the service fee, no credit code could be issued.']
                : [`${prog} parçalı ödemelerin ${d} tarihine kadar tamamlanmadığı için katılım sözleşmesi gereği kaydın iptal edildi.`, `Ödenen: ${tl(p.paid)} · Hizmet bedeli (program bedelinin %${cfg.feePct}'u): ${tl(extra.fee)}`, extra.code ? `Kalan ${tl(extra.value)} kişiye özel kredi kodu olarak tanımlandı: ${extra.code} (${extra.until} tarihine kadar geçerli). Atölye ve kamplarımızın ödemesinde kullanabilirsin.` : 'Ödediğin tutar hizmet bedelini aşmadığı için kredi kodu oluşturulamadı.'],
  }[kind];
  const subj = {
    first: en ? `First payment received · ${prog}` : `İlk ödemen alındı · ${prog}`,
    part: en ? `Payment received · ${prog}` : `Ödemen alındı · ${prog}`,
    done: en ? `Payments complete · ${prog}` : `Ödemelerin tamamlandı · ${prog}`,
    remind: en ? `Reminder: instalment payments due ${d}` : `Hatırlatma: parçalı ödemelerin son günü ${d}`,
    cancel: en ? `Your registration has been cancelled · ${prog}` : `Kaydın iptal edildi · ${prog}`,
  }[kind];
  const withBtn = ['first', 'part', 'remind'].includes(kind);
  return { subject: subj, paras: [hi(a, en), ...L, en ? SIG.en : SIG.tr], button: withBtn ? btn : null, lang: en ? 'en' : 'tr' };
}
