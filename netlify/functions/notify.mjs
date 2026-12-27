// "Kayıtlar açılınca haber ver" listesi (ör. GITIS, kayıtlar 17.12.2026 16:00 TSİ).
// POST /api/notify { program, name, email, phone?, lang, consent:true, website(bot tuzağı) }
// Veri yalnızca kayıtların açıldığını bildirmek için kullanılır (e-posta; numara yazana WhatsApp); bülten aboneliği değildir.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { limit, clientIp } from './lib/guard.mjs';
import data from '../../data/programs.json' with { type: 'json' };
import { sendMail } from './lib/mail.mjs';
import { octopusSubscribe } from './lib/octopus.mjs';

// Listeye katılım onayı e-postası + isteğe bağlı bülten katılımı (çift onay: düğmeye basan bültene eklenir).
const subs = () => getStore({ name: 'subscribers', consistency: 'strong' });
const toks = () => getStore({ name: 'sub-tokens', consistency: 'strong' });
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const CT = {
  tr: (n, t, d) => ({ s: `Listedesin · ${t}`, h: `Merhaba ${n},`, p: [`<b>${t}</b> için haber listesine katıldın, teşekkürler!`, `Kayıtlar <b>${d}’da</b> açılıyor. Açıldığı an başvuru bağlantısını bu adrese göndereceğiz. Kontenjan sınırlı.`, 'Atölye, kamp ve yeni program duyurularımızı da kaçırmamak istersen NO Tiyatro e-bültenine katılabilirsin:'], b: 'Bültene de katıl', f: 'Görüşmek üzere,<br>NO Tiyatro', pg: 'Program sayfası' }),
  en: (n, t, d) => ({ s: `You’re on the list · ${t}`, h: `Hello ${n},`, p: [`Thank you, you’ve joined the notification list for <b>${t}</b>!`, `Registration opens on <b>${d} (Istanbul time)</b>. We’ll email you the application link the moment it opens. Places are limited.`, 'If you’d also like to hear about our workshops, camps and new programmes, you can join the NO Tiyatro newsletter:'], b: 'Join the newsletter too', f: 'See you soon,<br>NO Tiyatro', pg: 'Programme page' }),
};
export async function confirmMail(r, p, origin) {
  const tr = r.lang === 'tr';
  let token = null;
  const old = await subs().get(r.email, { type: 'json' });
  if (!old || old.status !== 'confirmed') {
    token = old?.token || crypto.randomBytes(18).toString('base64url');
    if (!old) await subs().setJSON(r.email, { email: r.email, name: r.name, lang: r.lang, src: `haber-listesi ${p.id}`, status: 'pending', token, createdAt: new Date().toISOString(), consentNote: 'Bülten onayı e-postadaki düğmeye basınca verilir (çift onay).' });
    await toks().set(token, r.email);
  }
  // Açılış zamanı programdan (opensAt) okunur, ör. "31 Aralık, saat 16:00" / "31 December at 16:00".
  const od = new Date(p.opensAt), tz = { timeZone: 'Europe/Istanbul' };
  const d = tr ? `${od.toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', ...tz })}, saat ${od.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit', ...tz })}` : `${od.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', ...tz })} at ${od.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', ...tz })}`;
  const T = (tr ? CT.tr : CT.en)(esc(String(r.name).split(/\s+/)[0]), esc(p.title.en), d);
  const page = `${origin}/${tr ? '' : (r.lang || 'en') + '/'}program/${p.id}/`;
  const btn = token ? `<p style="margin:6px 0 24px"><a href="${origin}/api/subscribe?confirm=${token}" style="display:inline-block;background:#E4452F;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:999px">${T.b}</a></p>` : '';
  const paras = token ? T.p : T.p.slice(0, 2);
  const html = `<!doctype html><html lang="${r.lang}"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="${origin}/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td></tr>
<tr><td style="padding:30px 28px;font-size:16px;line-height:1.6"><p style="margin:0 0 14px">${T.h}</p>${paras.map((x) => `<p style="margin:0 0 14px">${x}</p>`).join('')}${btn}<p style="margin:0 0 14px;font-size:14px"><a href="${page}" style="color:#111">${T.pg}</a></p><p style="margin:0">${T.f}</p></td></tr></table></td></tr></table></body></html>`;
  return sendMail(r.email, { subject: T.s, html, text: `${T.h}\n\n${paras.join('\n\n').replace(/<[^>]+>/g, '')}\n\n${page}` }).catch(() => false);
}

export const notifyStore = () => getStore({ name: 'notify-list', consistency: 'strong' });
const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
const EMAIL = /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]{2,}$/;
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const limited = await limit(req, 'notify', 8, 3600); if (limited) return limited;
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (clean(b.website, 50)) return json(200, { ok: true });
  const p = data.programs.find((x) => x.id === clean(b.program, 60));
  if (!p || !p.opensAt) return json(400, { error: 'program' });
  const email = clean(b.email, 120).toLowerCase();
  if (!EMAIL.test(email)) return json(400, { error: 'email' });
  const name = clean(b.name, 100);
  if (name.length < 2) return json(400, { error: 'name' });
  if (b.consent !== true) return json(400, { error: 'consent' });
  const key = `${p.id}/${email}`;
  const old = await notifyStore().get(key, { type: 'json' });
  const now = new Date().toISOString();
  await notifyStore().setJSON(key, {
    ...(old || {}), program: p.id, email, name, phone: clean(b.phone, 25) || old?.phone || '', waOptIn: !!(clean(b.phone, 25) || old?.phone), lang: LANGS.includes(b.lang) ? b.lang : 'tr',
    at: old?.at || now, updatedAt: now, ip: crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24), sentAt: old?.sentAt || null,
  });
  // Ayrı, isteğe bağlı bülten kutusu işaretlendiyse: açık rıza kaydıyla bültene eklenir (İYS/KVKK ispatı için tarih, sürüm, IP özeti).
  if (b.newsletter === true) {
    const so = await subs().get(email, { type: 'json' });
    if (!so || so.status !== 'confirmed') {
      const sync = await octopusSubscribe(email, name, LANGS.includes(b.lang) ? b.lang : 'tr', `haber listesi ${p.id}`);
      await subs().setJSON(email, { ...(so || {}), email, name, lang: LANGS.includes(b.lang) ? b.lang : 'tr', src: `haber-listesi ${p.id}`, status: 'confirmed', token: so?.token || crypto.randomBytes(18).toString('base64url'),
        consentAt: now, confirmedAt: now, consentVersion: 'haber-listesi-2026-12-16', consentText: 'NO Tiyatro e-bültenine (atölye, kamp ve program duyuruları) katılmak istiyorum.', consentIp: crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24), createdAt: so?.createdAt || now, octopus: sync });
      const t2 = (await subs().get(email, { type: 'json' })).token; await toks().set(t2, email);
    }
  }
  const rec = await notifyStore().get(key, { type: 'json' });
  if (!rec.confMailAt) {
    const ok = await confirmMail(rec, p, process.env.URL || new URL(req.url).origin);
    if (ok) await notifyStore().setJSON(key, { ...rec, confMailAt: new Date().toISOString() });
  }
  // Yönetime bildirim (Serkan, 27.12.2026): listeye her yeni kayıtta e-posta; kaçıncı kişi olduğu da yazılır.
  if (!old) {
    const { blobs } = await notifyStore().list({ prefix: `${p.id}/` }).catch(() => ({ blobs: [] }));
    const e = (x) => esc(x);
    await sendMail(process.env.ADMIN_EMAIL || ['hello', 'notiyatro.com'].join('@'), {
      subject: `Haber listesi: ${p.title.tr} · ${blobs.length}. kişi`,
      html: `<p><b>${e(name)}</b> “kayıtlar açılınca haber ver” listesine yazıldı.</p><p>Program: ${e(p.title.tr)}<br>E-posta: ${e(email)}${rec.phone ? `<br>WhatsApp: ${e(rec.phone)}` : ''}<br>Dil: ${e(rec.lang)}${b.newsletter === true ? '<br>E-bültene de katıldı' : ''}</p><p>Bu programın listesinde şu an <b>${blobs.length}</b> kişi var.</p>`,
    }).catch(() => {});
  }
  return json(200, { ok: true, already: !!old });
};
export const config = { path: '/api/notify' };
