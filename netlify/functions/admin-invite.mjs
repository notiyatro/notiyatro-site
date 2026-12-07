// Yönetim paneli: eski başvuranlara TEK SEFERLİK izin isteme maili.
// Liste panelden CSV olarak gönderilir (repoda kişisel veri tutulmaz).
// Her adrese en fazla bir kez gider; zaten abone olan, onay bekleyen veya çıkan kişiye gitmez.
import { getStore } from '@netlify/blobs';
import { adminGate, json } from './lib/apps.mjs';
import { sendMail, mailReady } from './lib/mail.mjs';

const MAILRE = /^[^@\s<>"]+@[^@\s<>"]+\.[a-z]{2,}$/i;
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const key = (e) => e.replace(/[^a-z0-9@._+-]/g, '_').slice(0, 200);

function body(name) {
  const hi = name ? `Merhaba ${name},` : 'Merhaba,';
  const link = 'https://notiyatro.com/#bulten';
  const text = `${hi}

Daha önce International Stage Lab atölyelerimizden birine başvurmuş ya da katılmıştın, ilgin için tekrar teşekkürler.

Yeni atölye, kamp ve programlarımızı açıklandığı anda e-postayla duymak ister misin? İstersen aşağıdaki bağlantıdan kaydolabilirsin. Ayda en fazla dört e-posta gönderiyoruz, istediğin an tek tıkla ayrılabilirsin.

${link}

Kaydolmazsan sana bir daha bu konuda yazmayacağız.

Sevgiler,
NO Tiyatro
hello@notiyatro.com`;
  const html = `<!doctype html><html><body style="margin:0;background:#f6f3ef;font-family:Arial,Helvetica,sans-serif;color:#1a1a1a">
<div style="max-width:560px;margin:0 auto;padding:32px 22px">
<p style="font-size:16px;line-height:1.6;margin:0 0 16px">${esc(hi)}</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px">Daha önce International Stage Lab atölyelerimizden birine başvurmuş ya da katılmıştın, ilgin için tekrar teşekkürler.</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 22px">Yeni atölye, kamp ve programlarımızı açıklandığı anda e-postayla duymak ister misin? İstersen aşağıdaki bağlantıdan kaydolabilirsin. Ayda en fazla dört e-posta gönderiyoruz, istediğin an tek tıkla ayrılabilirsin.</p>
<p style="margin:0 0 24px"><a href="${link}" style="display:inline-block;background:#DC7781;color:#fff;text-decoration:none;font-weight:bold;padding:13px 24px;border-radius:999px">Bültene kaydol</a></p>
<p style="font-size:14px;line-height:1.6;color:#555;margin:0 0 22px">Kaydolmazsan sana bir daha bu konuda yazmayacağız.</p>
<p style="font-size:15px;line-height:1.6;margin:0">Sevgiler,<br><b>NO Tiyatro</b><br><a href="mailto:hello@notiyatro.com" style="color:#1a1a1a">hello@notiyatro.com</a></p>
</div></body></html>`;
  return { text, html };
}

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const invites = getStore({ name: 'invites', consistency: 'strong' });
  const subs = getStore({ name: 'subscribers', consistency: 'strong' });
  if (req.method === 'GET') {
    const { blobs } = await invites.list();
    return json(200, { sent: blobs.length, mail: mailReady() });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  if (!mailReady()) return json(400, { error: 'mail_not_configured' });
  let b = {}; try { b = await req.json(); } catch {}
  const list = Array.isArray(b.recipients) ? b.recipients.slice(0, 8) : [];
  const res = { sent: 0, skipped: 0, invalid: 0, failed: 0 };
  for (const r of list) {
    const email = String(r?.email || '').trim().toLowerCase();
    const name = String(r?.name || '').trim().slice(0, 40).replace(/[\r\n<>]/g, '');
    if (!MAILRE.test(email) || email.length > 200) { res.invalid++; continue; }
    if (await invites.get(key(email))) { res.skipped++; continue; }
    const s = await subs.get(email, { type: 'json' }).catch(() => null);
    if (s) { res.skipped++; continue; }
    const { text, html } = body(name);
    const ok = await sendMail(email, { subject: "NO Tiyatro'dan kısa bir soru", text, html });
    if (ok) { await invites.setJSON(key(email), { email, at: new Date().toISOString() }); res.sent++; }
    else res.failed++;
  }
  return json(200, res);
};
export const config = { path: '/api/admin/invite' };
