// Panel: iade takibi (/api/admin/refunds)
// Her iade talebi: kişi, tutar, program, ödeme yöntemi, talep tarihi, söz verilen son gün, durum ve geçmiş.
// "İade yapıldı" işaretlenince istenirse kişiye "iadeniz gönderildi" e-postası gider. Her adım delil kaydına düşer.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { adminGate, json, clean, apps } from './lib/apps.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { actorLabel } from './lib/adminauth.mjs';

export const refunds = () => getStore({ name: 'refunds', consistency: 'strong' });
const METHODS = ['card', 'bank', 'other'];
const day = (v) => (/^\d{4}-\d{2}-\d{2}$/.test(String(v || '')) ? String(v) : null);
const today = () => new Date().toLocaleDateString('en-CA', { timeZone: 'Europe/Istanbul' });
const email = (v) => { const e = clean(v, 120).toLowerCase(); return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e) ? e : ''; };
const money = (v) => { const n = Number(String(v ?? '').replace(/\./g, '').replace(',', '.').replace(/[^\d.]/g, '')); return Number.isFinite(n) && n > 0 ? Math.round(n * 100) / 100 : 0; };
const all = async () => { const st = refunds(); const { blobs } = await st.list(); return (await Promise.all(blobs.map((b) => st.get(b.key, { type: 'json' }).catch(() => null)))).filter(Boolean); };
const order = (a, b) => (a.status === 'open') !== (b.status === 'open') ? (a.status === 'open' ? -1 : 1) : a.status === 'open' ? String(a.dueAt).localeCompare(String(b.dueAt)) : String(b.doneAt || b.updatedAt).localeCompare(String(a.doneAt || a.updatedAt));

async function linkApp(mail) {
  if (!mail) return null;
  const st = apps(); const { blobs } = await st.list(); let best = null;
  for (const b of blobs) {
    const a = await st.get(b.key, { type: 'json' }).catch(() => null);
    if (!a || a.suspect) continue;
    const m = [a.email, a.guardian && a.guardian.email].filter(Boolean).map((x) => String(x).toLowerCase());
    if (m.includes(mail) && (!best || String(a.createdAt) > String(best.createdAt))) best = a;
  }
  return best;
}

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'GET') {
    const list = (await all()).sort(order);
    return json(200, { refunds: list, today: today() });
  }
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const st = refunds(), by = actorLabel(req), now = new Date().toISOString();
  const act = clean(b.action, 20);

  if (act === 'create') {
    const name = clean(b.name, 120), amount = money(b.amount), dueAt = day(b.dueAt);
    if (!name) return json(400, { error: 'name' });
    if (!amount) return json(400, { error: 'amount' });
    if (!dueAt) return json(400, { error: 'due' });
    const mail = email(b.email);
    const app = await linkApp(mail).catch(() => null);
    const r = {
      id: 'R' + Date.now().toString(36).toUpperCase() + crypto.randomBytes(2).toString('hex').toUpperCase(),
      name, email: mail, phone: clean(b.phone, 40), amount,
      program: clean(b.program, 160) || (app && app.program) || '', appId: app ? app.id : null,
      method: METHODS.includes(b.method) ? b.method : 'card',
      lang: b.lang === 'en' ? 'en' : (app && app.lang === 'en' ? 'en' : 'tr'),
      hon: app ? (app.guardian && app.guardian.name ? app.guardian.hon : app.hon) || '' : '',
      reason: clean(b.reason, 400), note: clean(b.note, 600),
      requestedAt: day(b.requestedAt) || today(), dueAt, status: 'open',
      createdAt: now, updatedAt: now, history: [{ at: now, by, what: 'İade talebi kaydedildi' }],
    };
    await st.setJSON(r.id, r);
    await logEvidence('refund_created', r.id, { name: r.name, amount: r.amount, dueAt: r.dueAt, appId: r.appId, by }, req).catch(() => {});
    return json(200, { refund: r });
  }

  const r = await st.get(clean(b.id, 40), { type: 'json' }).catch(() => null);
  if (!r) return json(404, { error: 'not_found' });

  if (act === 'update') {
    const ch = [];
    if ('amount' in b) { const v = money(b.amount); if (!v) return json(400, { error: 'amount' }); if (v !== r.amount) { ch.push(`tutar ${r.amount} → ${v} TL`); r.amount = v; } }
    if ('dueAt' in b) { const v = day(b.dueAt); if (!v) return json(400, { error: 'due' }); if (v !== r.dueAt) { ch.push(`son gün ${r.dueAt} → ${v}`); r.dueAt = v; } }
    if ('method' in b && METHODS.includes(b.method) && b.method !== r.method) { ch.push('yöntem değişti'); r.method = b.method; }
    if ('email' in b) { const v = email(b.email); if (v !== r.email) { ch.push('e-posta değişti'); r.email = v; } }
    if ('note' in b) { const v = clean(b.note, 600); if (v !== r.note) { ch.push('not güncellendi'); r.note = v; } }
    if (!ch.length) return json(200, { refund: r });
    r.updatedAt = now; r.history = [...(r.history || []), { at: now, by, what: ch.join(', ') }];
    await st.setJSON(r.id, r);
    await logEvidence('refund_updated', r.id, { changes: ch, by }, req).catch(() => {});
    return json(200, { refund: r });
  }

  if (act === 'done') {
    if (r.status === 'done') return json(409, { error: 'already' });
    r.status = 'done'; r.doneAt = day(b.doneAt) ? `${b.doneAt}T12:00:00+03:00` : now; r.ref = clean(b.ref, 80);
    r.updatedAt = now; r.history = [...(r.history || []), { at: now, by, what: `İade yapıldı olarak işaretlendi${r.ref ? ` (işlem no: ${r.ref})` : ''}` }];
    let mailed = false;
    if (b.notify && r.email) {
      mailed = await sendMail(r.email, T.refundDone(r)).catch(() => false);
      r.history.push({ at: new Date().toISOString(), by, what: mailed ? `"İadeniz gönderildi" e-postası gönderildi (${r.email})` : 'E-posta gönderilemedi' });
      if (mailed) r.mailedAt = new Date().toISOString();
    }
    await st.setJSON(r.id, r);
    await logEvidence('refund_done', r.id, { name: r.name, amount: r.amount, ref: r.ref, mailed, by }, req).catch(() => {});
    return json(200, { refund: r, mailed });
  }

  if (act === 'mail') {
    if (r.status !== 'done') return json(409, { error: 'not_done' });
    if (!r.email) return json(400, { error: 'no_email' });
    const mailed = await sendMail(r.email, T.refundDone(r)).catch(() => false);
    r.history = [...(r.history || []), { at: now, by, what: mailed ? `"İadeniz gönderildi" e-postası gönderildi (${r.email})` : 'E-posta gönderilemedi' }];
    if (mailed) r.mailedAt = now;
    await st.setJSON(r.id, r);
    return json(200, { refund: r, mailed });
  }

  if (act === 'cancel' || act === 'reopen') {
    r.status = act === 'cancel' ? 'cancelled' : 'open';
    r.updatedAt = now;
    r.history = [...(r.history || []), { at: now, by, what: act === 'cancel' ? `Talep kapatıldı (iade yapılmayacak)${b.note ? ': ' + clean(b.note, 200) : ''}` : 'Yeniden açıldı' }];
    if (act === 'reopen') { delete r.doneAt; delete r.ref; }
    await st.setJSON(r.id, r);
    await logEvidence('refund_' + act, r.id, { by }, req).catch(() => {});
    return json(200, { refund: r });
  }
  return json(400, { error: 'action' });
};
export const config = { path: '/api/admin/refunds' };
