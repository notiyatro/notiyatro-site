// E-bülten: kayıt (çift onay), onay ve abonelikten çıkış.
// POST /api/subscribe            { email, name?, lang, consent:true, src, website(bot tuzağı) }
// GET  /api/subscribe?confirm=T  -> abonelik onaylanır
// GET  /api/subscribe?unsub=T    -> abonelikten çıkılır (her bültenin altındaki bağlantı)
// Onay kaydı (tarih, metin sürümü, kaynak, IP özeti) İYS'ye yükleme ve KVKK ispatı için saklanır.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { sendMail } from './lib/mail.mjs';
import { limit, clientIp } from './lib/guard.mjs';
import { octopusSubscribe, octopusUnsubscribe } from './lib/octopus.mjs';

const subs = () => getStore({ name: 'subscribers', consistency: 'strong' });
const toks = () => getStore({ name: 'sub-tokens', consistency: 'strong' });
const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const EMAIL = /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]{2,}$/;
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];
export const CONSENT_VERSION = '2026-12-04';
const home = (l) => (l === 'tr' ? '/' : `/${l}/`);

const M = {
  tr: { s: 'NO Tiyatro bültenine kaydını onayla', h: 'Neredeyse tamam!', p: 'NO Tiyatro bültenine kaydolduğun için teşekkürler. Atölye, kamp ve prodüksiyon duyurularını almak için aşağıdaki düğmeye bas.', b: 'Kaydımı onayla', n: 'Bu isteği sen yapmadıysan bu e-postayı yok sayabilirsin; onaylamadığın sürece listeye eklenmezsin.' },
  en: { s: 'Confirm your NO Tiyatro newsletter subscription', h: 'Almost there!', p: 'Thanks for signing up to the NO Tiyatro newsletter. Tap the button below to start receiving news about our workshops, camps and productions.', b: 'Confirm my subscription', n: 'If you didn’t request this, just ignore this email; you won’t be added unless you confirm.' },
};

export default async (req) => {
  const url = new URL(req.url);
  const origin = process.env.URL || url.origin;
  if (req.method === 'GET') {
    const confirm = url.searchParams.get('confirm'), unsub = url.searchParams.get('unsub');
    const t = String(confirm || unsub || '').slice(0, 64);
    const email = t.length >= 20 ? await toks().get(t) : null;
    const s = email ? await subs().get(email, { type: 'json' }) : null;
    const lang = s?.lang || 'tr';
    if (!s) return Response.redirect(`${origin}${home(lang)}?bulten=hata#bulten`, 303);
    const now = new Date().toISOString();
    if (confirm) {
      const sync = await octopusSubscribe(email, s.name, lang, s.src === 'rehber' ? 'Rehber' : 'bulten formu');
      await subs().setJSON(email, { ...s, status: 'confirmed', confirmedAt: s.confirmedAt || now, confirmIp: crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24), octopus: sync });
    } else {
      const sync = await octopusUnsubscribe(email);
      await subs().setJSON(email, { ...s, status: 'unsubscribed', unsubscribedAt: now, octopus: sync });
    }
    return Response.redirect(`${origin}${home(lang)}?bulten=${confirm ? 'ok' : 'cikis'}#bulten`, 303);
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const limited = await limit(req, 'subscribe', 5, 3600); if (limited) return limited;
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (clean(b.website, 50)) return json(200, { ok: true }); // bot: sessizce yok say
  const email = clean(b.email, 120).toLowerCase();
  if (!EMAIL.test(email)) return json(400, { error: 'email' });
  if (b.consent !== true) return json(400, { error: 'consent' });
  const r = await startSubscribe({ email, name: b.name, lang: b.lang, src: b.src || 'site', ipHash: crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24), origin });
  if (r.already) return json(200, { ok: true, already: true });
  return json(200, { ok: true });
};
// Çift onaylı kayıt başlatır: kişi "bekliyor" olarak kaydedilir ve onay e-postası gider; listeye ancak onaylayınca girer.
// Site formu ve WhatsApp asistanı (sohbette e-postasını yazan kişi) bunu kullanır.
export async function startSubscribe({ email, name = '', lang = 'tr', src = 'site', ipHash = '', origin = process.env.URL || 'https://notiyatro.com', consentNote = '' }) {
  email = clean(email, 120).toLowerCase();
  if (!EMAIL.test(email)) return { ok: false, error: 'email' };
  lang = LANGS.includes(lang) ? lang : 'tr';
  const old = await subs().get(email, { type: 'json' });
  if (old && old.status === 'confirmed') return { ok: true, already: true };
  const token = old?.token || crypto.randomBytes(18).toString('base64url');
  const now = new Date().toISOString();
  await subs().setJSON(email, {
    ...(old || {}), email, name: clean(name, 100) || old?.name || '', lang, src: clean(src, 40) || 'site', status: 'pending', token,
    consentAt: now, consentVersion: CONSENT_VERSION, consentIp: ipHash, ...(consentNote ? { consentNote: clean(consentNote, 600) } : {}),
    createdAt: old?.createdAt || now,
  });
  await toks().set(token, email);
  const t = M[lang] || M.en, link = `${origin}/api/subscribe?confirm=${token}`;
  const html = `<!doctype html><html lang="${lang}"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="${origin}/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td></tr>
<tr><td style="padding:30px 28px;font-size:16px;line-height:1.6"><h1 style="margin:0 0 12px;font-size:26px">${esc(t.h)}</h1><p style="margin:0 0 24px">${esc(t.p)}</p>
<p style="margin:0 0 24px"><a href="${link}" style="display:inline-block;background:#E4452F;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:999px">${esc(t.b)}</a></p>
<p style="margin:0;font-size:13px;color:#666">${esc(t.n)}</p></td></tr></table></td></tr></table></body></html>`;
  await sendMail(email, { subject: t.s, html, text: `${t.h}\n\n${t.p}\n\n${link}\n\n${t.n}` });
  return { ok: true };
}
export const config = { path: '/api/subscribe' };
