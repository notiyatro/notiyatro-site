// Oyuncunun Yapay Zekâ Rehberi: e-posta ile rehber gönderimi.
// POST /api/guide { email, name?, lang, newsletter:boolean, website(bot tuzağı) }
// - Rehber, bülten izninden bağımsız olarak her geçerli e-postaya gönderilir (izin rehberin şartı değildir).
// - newsletter === true ise mevcut çift onaylı bülten kaydı başlatılır (kaynak "rehber");
//   kişi onay e-postasındaki düğmeye basınca EmailOctopus listesine "Rehber" etiketiyle eklenir.
// - Kayıt: tarih, dil, bülten kutusunun durumu ve metin sürümü (KVKK ispatı için). IP yalnızca özet (hash) olarak saklanır.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { sendMail } from './lib/mail.mjs';
import { limit, clientIp } from './lib/guard.mjs';
import { startSubscribe } from './subscribe.mjs';

export const GUIDE_TEXT_VERSION = '2026-12-22';
export const GUIDE_PDF = '/yapay-zeka-rehberi/oyuncunun-yapay-zeka-rehberi.pdf';
const leads = () => getStore({ name: 'guide-leads', consistency: 'strong' });
const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const EMAIL = /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]{2,}$/;
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];

const M = {
  tr: { s: 'Oyuncunun Yapay Zekâ Rehberi', hi: (n) => (n ? `Merhaba ${n},` : 'Merhaba,'),
    p: 'Oyuncunun Yapay Zekâ Rehberi’ni istediğiniz için teşekkür ederiz. Rehberi aşağıdaki düğmeden açıp indirebilirsiniz.',
    b: 'Rehberi indir (PDF)', d: 'Rehber genel bilgi verir, hukuki danışmanlık yerine geçmez. İmzalamadan önce sözleşmenizi bir avukata gösterin.',
    nl: 'Bültenimize de kaydolmak istediniz. Kaydınızı tamamlamak için ayrı gelen onay e-postasındaki düğmeye basın.',
    end: 'Görüşmek üzere,<br>NO Tiyatro' },
  en: { s: 'The Actor’s AI Guide', hi: (n) => (n ? `Hello ${n},` : 'Hello,'),
    p: 'Thank you for requesting the Actor’s AI Guide. You can open and download it with the button below. The guide is in Turkish and is based on Turkish law.',
    b: 'Download the guide (PDF)', d: 'The guide is general information, not legal advice. Show your contract to a lawyer before you sign.',
    nl: 'You also asked to join our newsletter. Please tap the button in the separate confirmation email to complete your subscription.',
    end: 'See you soon,<br>NO Tiyatro' },
};

function mailHtml(origin, lang, t, name, nl) {
  const link = origin + GUIDE_PDF;
  return `<!doctype html><html lang="${lang}"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="${origin}/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td></tr>
<tr><td style="padding:30px 28px;font-size:16px;line-height:1.6"><h1 style="margin:0 0 14px;font-size:26px">${esc(t.s)}</h1>
<p style="margin:0 0 12px">${esc(t.hi(name))}</p><p style="margin:0 0 24px">${esc(t.p)}</p>
<p style="margin:0 0 24px"><a href="${link}" style="display:inline-block;background:#E4452F;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:999px">${esc(t.b)}</a></p>
${nl ? `<p style="margin:0 0 18px">${esc(t.nl)}</p>` : ''}<p style="margin:0 0 22px;font-size:13px;color:#666">${esc(t.d)}</p>
<p style="margin:0">${t.end}</p></td></tr></table></td></tr></table></body></html>`;
}

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const limited = await limit(req, 'guide', 5, 3600); if (limited) return limited;
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (clean(b.website, 50)) return json(200, { ok: true }); // bot: sessizce yok say
  const email = clean(b.email, 120).toLowerCase();
  if (!EMAIL.test(email)) return json(400, { error: 'email' });
  const name = clean(b.name, 100);
  const lang = LANGS.includes(b.lang) ? b.lang : 'tr';
  const nl = b.newsletter === true;
  const origin = process.env.URL || new URL(req.url).origin;
  const ipHash = crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24);
  const now = new Date().toISOString();

  const old = await leads().get(email, { type: 'json' });
  const t = M[lang] || M.en;
  await sendMail(email, {
    subject: t.s, html: mailHtml(origin, lang, t, name.split(/\s+/)[0], nl),
    text: `${t.hi(name.split(/\s+/)[0])}\n\n${t.p}\n\n${origin}${GUIDE_PDF}\n\n${nl ? t.nl + '\n\n' : ''}${t.d}\n\nNO Tiyatro`,
  });
  await leads().setJSON(email, {
    email, name: name || old?.name || '', lang, src: 'rehber', textVersion: GUIDE_TEXT_VERSION,
    firstAt: old?.firstAt || now, lastAt: now, sent: (old?.sent || 0) + 1,
    newsletterBox: nl, newsletterBoxAt: nl ? now : (old?.newsletterBoxAt || null), ipHash,
  });
  if (nl) await startSubscribe({ email, name, lang, src: 'rehber', ipHash, origin, consentNote: 'Yapay zekâ rehberi formunda ayrı ve işaretsiz bülten kutusu kişi tarafından işaretlendi.' });
  return json(200, { ok: true });
};
export const config = { path: '/api/guide' };
