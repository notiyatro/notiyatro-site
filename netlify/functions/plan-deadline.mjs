// Parçalı ödeme takibi (saatte bir): tamamlanmamış planlar.
//  • Son günden 7 gün ve 2 gün önce: birer hatırlatma e-postası (kalan tutar + ödeme bağlantısı).
//  • Son gün (25 Ocak 2027, 23.59) geçince: kayıt iptal edilir; ödenen tutardan program bedelinin %10'u
//    hizmet bedeli olarak düşülür, kalanı kişiye özel kredi kodu (KREDI-…) olarak tanımlanır ve kişiye e-postayla bildirilir.
// AUTO_PLAN=off ile kapatılabilir.
import { apps } from './lib/apps.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { planFor, planMail, createPlanCredit, tl } from './lib/plan.mjs';

const DAY = 864e5;
const ADMIN = () => process.env.ADMIN_EMAIL || ['hello', 'notiyatro.com'].join('@');

export async function planDeadline({ dry = false, now = Date.now() } = {}) {
  const store = apps(); const { blobs } = await store.list();
  const out = { reminded: [], cancelled: [] };
  for (const b of blobs) {
    const a = await store.get(b.key, { type: 'json' }).catch(() => null);
    if (!a || a.status !== 'paid' || !a.plan || a.plan.kind !== 'parcali' || a.plan.done || a.plan.cancelled) continue;
    const cfg = planFor(a.programId); if (!cfg) continue;
    const end = Date.parse(cfg.dueEnd), left = end - now;
    if (left <= 0) {
      out.cancelled.push({ id: a.id, name: a.name, paid: a.plan.paid });
      if (dry) continue;
      const cr = await createPlanCredit(a);
      const at = new Date(now).toISOString();
      const plan = { ...a.plan, cancelled: true, cancelledAt: at, fee: cr.fee, creditCode: cr.code, creditValue: cr.value };
      const next = { ...a, plan, status: 'cancelled', cancelledAt: at, cancelReason: 'Parçalı ödeme son günde tamamlanmadı', history: [...(a.history || []), { at, status: 'cancelled', by: `Parçalı ödeme tamamlanmadı · ödenen ${tl(a.plan.paid)} · %${a.plan.feePct || 10} hizmet bedeli ${tl(cr.fee)}${cr.code ? ` · kredi kodu ${cr.code} (${tl(cr.value)})` : ''}` }] };
      await store.setJSON(a.id, next);
      await logEvidence('plan_cancel', a.id, { name: a.name, email: a.email, program: a.program, paid: a.plan.paid, total: a.plan.total, fee: cr.fee, creditCode: cr.code, creditValue: cr.value, due: cfg.dueEnd }, null);
      const m = planMail('cancel', next, cr);
      await sendMail(a.email, T.custom(m.lang, m.subject, m.paras, m.button)).catch((e) => console.error('plan cancel mail', e));
      continue;
    }
    const step = left <= 2 * DAY ? 'r2' : left <= 7 * DAY ? 'r7' : null;
    if (!step || (a.plan.reminders || []).includes(step)) continue;
    out.reminded.push({ id: a.id, name: a.name, step });
    if (dry) continue;
    const plan = { ...a.plan, reminders: [...new Set([...(a.plan.reminders || []), 'r7', ...(step === 'r2' ? ['r2'] : [])])] };
    const next = { ...a, plan };
    await store.setJSON(a.id, next);
    const m = planMail('remind', next);
    await sendMail(a.email, T.custom(m.lang, m.subject, m.paras, m.button)).catch((e) => console.error('plan remind mail', e));
  }
  return out;
}

export default async () => {
  if ((process.env.AUTO_PLAN || '').toLowerCase() === 'off') return new Response('off');
  const r = await planDeadline();
  if (r.reminded.length || r.cancelled.length) {
    const line = (x) => `• ${x.name} (${x.id})${x.paid != null ? ` · ödenen ${tl(x.paid)}` : ''}`;
    await sendMail(ADMIN(), { subject: `Parçalı ödeme takibi · ${r.reminded.length} hatırlatma, ${r.cancelled.length} iptal`,
      text: [r.reminded.length ? `Hatırlatma gönderildi:\n${r.reminded.map(line).join('\n')}` : '', r.cancelled.length ? `Son günde tamamlanmadığı için iptal edildi, kredi kodu tanımlandı:\n${r.cancelled.map(line).join('\n')}` : ''].filter(Boolean).join('\n\n') }).catch(() => {});
  }
  return new Response('ok');
};
export const config = { schedule: '41 * * * *' };
