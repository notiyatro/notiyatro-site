// Ödeme takibi (saatte bir): onaylanıp ödemesi yapılmayan başvurular.
//  • Onaydan 24 saat sonra: bir kez ödeme hatırlatması (e-posta + izin verdiyse WhatsApp), son tarih yazılı.
//  • Onaydan 72 saat sonra (ve hatırlatmadan en az 48 saat sonra): başvuru otomatik iptal, yer kontenjana döner;
//    kişiye e-posta + WhatsApp ile bilgi ve "kontenjan elverdiği sürece yeniden başvurabilirsiniz" notu gider.
//  • İptal edilen başvurular (status: cancelled) iptalden 30 gün sonra otomatik silinir; delil arşivi kalır.
// Panelden elle gönderilen hatırlatma da sayılır (tekrar gönderilmez). AUTO_FOLLOWUP=off ile kapatılabilir.
import { apps, tokens } from './lib/apps.mjs';
import { sendMail } from './lib/mail.mjs';
import { T as M } from './lib/templates.mjs';
import { waNotify } from './lib/wanotify.mjs';
import { removeApp } from './lib/remove.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { sweepPremium } from './lib/premium.mjs';

const H = 3600e3;
const PURGE_AFTER = 30 * 24 * H;
const REMIND_AFTER = 24 * H, CANCEL_AFTER = 72 * H, GRACE_AFTER_REMIND = 48 * H;
const base = () => process.env.URL || 'https://notiyatro.com';
const link = (a) => `${base()}${a.lang === 'en' ? '/en/payment/' : '/odeme/'}?b=${a.token}`;
const applyUrl = (a) => `${base()}${a.lang === 'en' ? '/en/apply/' : '/basvuru/'}?p=${encodeURIComponent(a.programId || '')}`;
const honOf = (a) => { const h = a.guardian && a.guardian.name ? a.guardian.hon : a.hon; return ['Bey', 'Hanım'].includes(h) ? h : ''; };

export async function followup({ dry = false } = {}) {
  const store = apps();
  const { blobs } = await store.list();
  const now = Date.now(), iso = new Date(now).toISOString();
  const out = { reminded: [], cancelled: [], purged: [] };
  // Premium Pass sahiplerinin başvuruları önce 0 TL "ödendi" yapılır; onlara hatırlatma/iptal gitmez.
  out.premium = await sweepPremium({ dry }).catch((e) => { console.error('premium sweep', e.message); return []; });
  for (const b of blobs) {
    const a = await store.get(b.key, { type: 'json' }).catch(() => null);
    if (a && a.status === 'cancelled') {
      const at = Date.parse(a.cancelledAt || ([...(a.history || [])].reverse().find((h) => h.status === 'cancelled') || {}).at || '');
      if (at && now - at >= PURGE_AFTER) {
        out.purged.push({ id: a.id, name: a.name, program: a.program });
        if (dry) continue;
        await logEvidence('auto_delete', a.id, { reason: 'cancelled_30d', name: a.name, program: a.program, cancelledAt: new Date(at).toISOString() }, null);
        await removeApp(a.id).catch((e) => console.error('purge', a.id, e.message));
      }
      continue;
    }
    if (!a || a.status !== 'approved' || !a.token || !a.approvedAt) continue;
    if (a.payCash) continue; // Rusya'dan katılımcı: atölye günü nakit öder (01.01.2027), hatırlatma/iptal yok
    const age = now - Date.parse(a.approvedAt);
    const rem = (a.reminders || [])[0];
    // Panelden bu başvuruya özel son ödeme tarihi verildiyse (a.payUntil) 72 saat kuralı yerine o geçerli.
    const until = a.payUntil ? Date.parse(a.payUntil) : 0;
    if (until && now < until) {
      if (!rem && age >= REMIND_AFTER && until - now <= 36 * H) {
        const deadline = new Date(until).toISOString();
        out.reminded.push({ id: a.id, name: a.name, program: a.program, deadline });
        if (dry) continue;
        const hon = honOf(a);
        const mailed = await sendMail(a.email, M.reminder(a, link(a), hon, deadline)).catch(() => false);
        const wa = await waNotify(a, 'reminder', { link: link(a), hon });
        a.reminders = [{ at: iso, mail: !!mailed, wa: !!wa, hon, auto: true, deadline }];
        if (mailed) a.mails = [...(a.mails || []), { at: iso, type: 'reminder' }];
        if (wa) a.waSent = [...(a.waSent || []), { at: iso, type: 'reminder' }];
        a.history = [...(a.history || []), { at: iso, status: 'approved', by: `otomatik · ödeme hatırlatması (son tarih ${deadline})` }];
        await store.setJSON(a.id, a);
      }
      continue;
    }
    if (!rem && age >= REMIND_AFTER) {
      const deadline = new Date(Math.max(Date.parse(a.approvedAt) + CANCEL_AFTER, now + GRACE_AFTER_REMIND)).toISOString();
      out.reminded.push({ id: a.id, name: a.name, program: a.program, deadline });
      if (dry) continue;
      const hon = honOf(a);
      const mailed = await sendMail(a.email, M.reminder(a, link(a), hon, deadline)).catch(() => false);
      const wa = await waNotify(a, 'reminder', { link: link(a), hon });
      a.reminders = [{ at: iso, mail: !!mailed, wa: !!wa, hon, auto: true, deadline }];
      if (mailed) a.mails = [...(a.mails || []), { at: iso, type: 'reminder' }];
      if (wa) a.waSent = [...(a.waSent || []), { at: iso, type: 'reminder' }];
      a.history = [...(a.history || []), { at: iso, status: 'approved', by: `otomatik · ödeme hatırlatması (son tarih ${deadline})` }];
      await store.setJSON(a.id, a);
      continue;
    }
    if (until ? now >= until : rem && age >= CANCEL_AFTER && now - Date.parse(rem.at) >= GRACE_AFTER_REMIND) {
      out.cancelled.push({ id: a.id, name: a.pairSplitWith ? `${a.name} (Birlikte Gel: eşi kendi payını ödemişti, eşin kaydı için karar senin)` : a.name, program: a.program });
      if (dry) continue;
      const hon = honOf(a);
      a.status = 'cancelled';
      a.cancelledAt = iso;
      a.cancelReason = 'payment_timeout';
      a.history = [...(a.history || []), { at: iso, status: 'cancelled', by: until ? 'otomatik · özel son ödeme tarihine kadar ödeme yapılmadı' : 'otomatik · 72 saat içinde ödeme yapılmadı' }];
      const mailed = await sendMail(a.email, M.expired(a, hon, applyUrl(a))).catch(() => false);
      const wa = await waNotify(a, 'expired', { hon });
      if (mailed) a.mails = [...(a.mails || []), { at: iso, type: 'expired' }];
      if (wa) a.waSent = [...(a.waSent || []), { at: iso, type: 'expired' }];
      await store.setJSON(a.id, a);
      await tokens().delete(a.token).catch(() => {}); // ödeme bağlantısı artık çalışmaz
    }
  }
  return out;
}

export default async () => {
  if ((process.env.AUTO_FOLLOWUP || '').toLowerCase() === 'off') return new Response('off');
  const r = await followup();
  console.log('payment-followup', JSON.stringify({ reminded: r.reminded.map((x) => x.id), cancelled: r.cancelled.map((x) => x.id), purged: r.purged.map((x) => x.id) }));
  if (r.premium && r.premium.length) {
    await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', {
      subject: `Premium Pass · ${r.premium.length} başvuru 0 TL olarak işlendi`,
      text: `Premium Pass sahibi olduğu için şu başvurular ödendi (Premium Pass · 0 TL) yapıldı. Ödeme mesajı gitmedi. Üyelik onaylıysa kişiye tek bir onay e-postası gider; atölye sözleşmesi istenmez.\n\n${r.premium.map((x) => `• ${x.name} · ${x.program} (${x.id})`).join('\n')}`,
    }).catch(() => {});
  }
  if (r.reminded.length || r.cancelled.length) {
    const to = process.env.ADMIN_EMAIL || 'hello@notiyatro.com';
    const line = (x) => `• ${x.name} · ${x.program} (${x.id})`;
    await sendMail(to, {
      subject: `Ödeme takibi · ${r.reminded.length} hatırlatma, ${r.cancelled.length} iptal`,
      text: [r.reminded.length ? `Ödeme hatırlatması gönderildi:\n${r.reminded.map(line).join('\n')}` : '', r.cancelled.length ? `72 saatte ödeme yapılmadığı için iptal edildi:\n${r.cancelled.map(line).join('\n')}` : ''].filter(Boolean).join('\n\n'),
    }).catch(() => {});
  }
  return new Response('ok');
};
export const config = { schedule: '17 * * * *' };
