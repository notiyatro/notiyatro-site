// Yurt Dışı Eğitim — ücretsiz ön değerlendirme formu (/yurt-disi-egitim/ ve */study-abroad/).
// Talep "abroad" deposunda saklanır, ekibe (ADMIN_EMAIL ya da hello@) "Yanıtla" ile kişiye dönecek şekilde iletilir,
// kişiye de alındı e-postası gider. Bot tuzağı ve IP başına sınır var.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { sendMail } from './lib/mail.mjs';
import { limit, clientIp } from './lib/guard.mjs';

const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// Ekibe giden e-postada Türkçe etiketler
const L = {
  who: { s18: 'Öğrenci (18+)', s17: 'Öğrenci (18 yaş altı, veliyle)', parent: 'Veli', teacher: 'Öğretmen' },
  age: { a14: '14–15', a16: '16–17', a18: '18–20', a21: '21+' },
  goal: { ba: 'Lisans', ma: 'Yüksek lisans (MA/MFA)', short: 'Yaz okulu / kısa program', unsure: 'Henüz bilmiyor' },
  co: { uk: 'İngiltere', de: 'Almanya', fr: 'Fransa', undecided: 'Karar vermedi' },
  when: { y1: '1 yıl içinde', y2: '1–2 yıl içinde', y3: '2 yıldan sonra', unsure: 'Belli değil' },
  lvl: { l1: 'Başlangıç', l2: 'Orta', l3: 'İleri', l4: 'Akıcı' },
};
const pick = (k, v) => (L[k][v] ? v : '');

const MAIL = {
  tr: (n) => ({ s: 'Ön değerlendirme talebini aldık · Yurt dışında oyunculuk eğitimi', p: [`Merhaba ${n},`, 'Yurt dışında oyunculuk eğitimi için ücretsiz ön değerlendirme talebini aldık, teşekkürler.', 'Kısa süre içinde e-posta ya da WhatsApp üzerinden sana ulaşıp 30–45 dakikalık görüşme için bir zaman belirleyeceğiz. Görüşmede hedefini, deneyimini, dil seviyeni ve bütçeni konuşacağız; istersen hazırladığın bir monolog ya da self-tape varsa onu da getirebilirsin.', 'Görüşmek üzere,<br><br>Lara Berktaş<br>Participant Relations'] }),
  en: (n) => ({ s: 'We received your request · Study acting abroad', p: [`Hello ${n},`, 'Thank you, we have received your request for a free initial assessment about studying acting abroad.', 'We will contact you soon by email or WhatsApp to arrange a 30–45 minute meeting. We will talk about your goal, experience, language level and budget; if you have a monologue or self-tape ready, feel free to bring it along.', 'See you soon,<br><br>Lara Berktaş<br>Participant Relations'] }),
};
const page = (lang, origin) => `<!doctype html><html lang="${lang}"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:540px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="${origin}/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td></tr>
<tr><td style="padding:30px 28px;font-size:16px;line-height:1.6">__BODY__</td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #eee;font-size:13px;color:#666"><b style="color:#111">NO Tiyatro</b> · hello@notiyatro.com</td></tr></table></td></tr></table></body></html>`;

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.website) return json(200, { ok: true }); // bot
  const limited = await limit(req, 'abroad', 5, 3600); if (limited) return limited;
  const co = Array.isArray(b.co) ? [...new Set(b.co.map((x) => pick('co', x)).filter(Boolean))] : [];
  const f = {
    who: pick('who', b.who), age: pick('age', b.age), goal: pick('goal', b.goal), co, when: pick('when', b.when), lvl: pick('lvl', b.lvl),
    name: clean(b.name, 100), email: clean(b.email, 120).toLowerCase(), phone: clean(b.phone, 25), msg: clean(b.msg, 2000),
    lang: ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'].includes(b.lang) ? b.lang : 'tr', consent: b.consent === true,
  };
  if (!f.who || !f.age || !f.goal || f.name.length < 2 || !f.consent) return json(400, { error: 'fields' });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return json(400, { error: 'email' });
  const at = new Date().toISOString();
  const id = `Y${at.slice(2, 10).replace(/-/g, '')}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
  const rec = { id, at, ...f, status: 'yeni', consentText: 'KVKK Aydınlatma Metni okundu (ön değerlendirme amacıyla)', ip: clientIp(req) };
  await getStore({ name: 'abroad', consistency: 'strong' }).setJSON(id, rec).catch(() => {});
  const origin = process.env.URL || new URL(req.url).origin;
  const rows = [['Formu dolduran', L.who[f.who]], ['Yaş', L.age[f.age]], ['Eğitim', L.goal[f.goal]], ['Ülke', f.co.map((x) => L.co[x]).join(', ') || '-'], ['Başlangıç', L.when[f.when] || '-'], ['Dil seviyesi', L.lvl[f.lvl] || '-'], ['Telefon', f.phone || '-'], ['Sayfa dili', f.lang]];
  const to = process.env.ADMIN_EMAIL || 'hello@notiyatro.com';
  const ok = await sendMail(to, {
    subject: `Yurt dışı ön değerlendirme · ${L.goal[f.goal]} · ${f.name}`,
    replyTo: f.email,
    text: `${f.name} <${f.email}>\n${rows.map((r) => r.join(': ')).join('\n')}\n\n${f.msg}\n\n${id} · ${at}`,
    html: `<p><b>${esc(f.name)}</b> &lt;${esc(f.email)}&gt;</p><table cellpadding="4" style="border-collapse:collapse">${rows.map(([k, v]) => `<tr><td style="color:#777">${k}</td><td><b>${esc(v)}</b></td></tr>`).join('')}</table>${f.msg ? `<p style="white-space:pre-wrap">${esc(f.msg)}</p>` : ''}<p style="color:#777;font-size:12px">${id} · ${at} · “Yanıtla” dediğinizde e-posta doğrudan kişiye gider. Kişiye alındı e-postası gönderildi.</p>`,
  }).catch(() => false);
  const T = (f.lang === 'tr' ? MAIL.tr : MAIL.en)(esc(f.name.split(/\s+/)[0]));
  const body = T.p.map((x) => `<p style="margin:0 0 14px">${x}</p>`).join('');
  await sendMail(f.email, { subject: T.s, html: page(f.lang === 'tr' ? 'tr' : 'en', origin).replace('__BODY__', body), text: T.p.join('\n\n').replace(/<br>/g, '\n') }).catch(() => false);
  return ok ? json(200, { ok: true }) : json(502, { error: 'mail' });
};
export const config = { path: '/api/abroad' };
