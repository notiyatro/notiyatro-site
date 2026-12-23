// Panel: bir kişiye serbest metinli, NO Tiyatro şablonlu e-posta (ör. geçmiş olsun + indirim kodu).
// Yalnızca yönetici; her gönderim delil arşivine yazılır.
import { adminGate, json, clean } from './lib/apps.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';
import { logEvidence } from './lib/evidence.mjs';

export default async (req) => {
  const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const to = clean(b.to, 120).toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(to)) return json(400, { error: 'to' });
  const subject = clean(b.subject, 160);
  const paras = (Array.isArray(b.paragraphs) ? b.paragraphs : []).map((x) => String(x ?? '').slice(0, 3000)).filter(Boolean).slice(0, 20);
  if (!subject || !paras.length) return json(400, { error: 'content' });
  const button = b.button && b.button.href && /^https:\/\//.test(b.button.href) ? { href: String(b.button.href).slice(0, 500), label: clean(b.button.label, 60) } : null;
  const ok = await sendMail(to, T.custom(b.lang, subject, paras, button)).catch(() => false);
  await logEvidence('admin_mail', clean(b.ref || to.replace(/[^a-z0-9]/g, ''), 60), { to, subject, paras, ok }, req);
  return json(ok ? 200 : 502, { mailed: !!ok });
};
export const config = { path: '/api/admin/mail' };
