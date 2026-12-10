// İletişim formu (/iletisim/): mesaj, yönetim e-posta adresine (ADMIN_EMAIL, yoksa hello@) "Yanıtla" ile gönderene dönecek şekilde iletilir.
// Mesajlar ayrıca "contact" deposunda saklanır (kaybolmasın diye). Bot tuzağı (website) ve IP başına sınır var.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { sendMail } from './lib/mail.mjs';
import { limit, clientIp } from './lib/guard.mjs';

const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.website) return json(200, { ok: true }); // bot
  const limited = await limit(req, 'contact', 6, 3600); if (limited) return limited;
  const f = { name: clean(b.name, 100), email: clean(b.email, 120).toLowerCase(), phone: clean(b.phone, 25), topic: clean(b.topic, 80), message: clean(b.message, 4000), lang: clean(b.lang, 5), page: clean(b.page, 80) };
  if (f.name.length < 2 || !f.topic || f.message.length < 5) return json(400, { error: 'fields' });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return json(400, { error: 'email' });
  const at = new Date().toISOString();
  const id = `C${at.slice(2, 10).replace(/-/g, '')}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
  await getStore({ name: 'contact', consistency: 'strong' }).setJSON(id, { id, at, ...f, ip: clientIp(req) }).catch(() => {});
  const to = process.env.ADMIN_EMAIL || 'hello@notiyatro.com';
  const ok = await sendMail(to, {
    subject: `İletişim formu · ${f.topic} · ${f.name}`,
    replyTo: f.email,
    text: `${f.name} <${f.email}>${f.phone ? ' · ' + f.phone : ''}\nKonu: ${f.topic}\nDil: ${f.lang} · ${at}\n\n${f.message}\n\n(Yanıtla dediğinizde e-posta doğrudan gönderene gider.)`,
    html: `<p><b>${esc(f.name)}</b> &lt;${esc(f.email)}&gt;${f.phone ? ' · ' + esc(f.phone) : ''}<br>Konu: <b>${esc(f.topic)}</b><br><span style="color:#777">Dil: ${esc(f.lang)} · ${esc(at)} · ${esc(id)}</span></p><p style="white-space:pre-wrap">${esc(f.message)}</p><p style="color:#777;font-size:12px">“Yanıtla” dediğinizde e-posta doğrudan gönderene gider.</p>`,
  }).catch(() => false);
  return ok ? json(200, { ok: true }) : json(502, { error: 'mail' });
};
export const config = { path: '/api/contact' };
