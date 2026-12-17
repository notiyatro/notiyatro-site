// Katılımcı yorumları. POST: sitedeki "Deneyimini paylaş" formu (yayın izni zorunlu) → "reviews" deposu, durum "bekliyor", ekibe e-posta.
// GET: yalnızca panelde onaylanmış yorumlar (ad + soyadın baş harfi, program, metin). Yorumlar onaylanmadan sitede görünmez.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { sendMail } from './lib/mail.mjs';
import { limit, clientIp } from './lib/guard.mjs';

export const reviews = () => getStore({ name: 'reviews', consistency: 'strong' });
const json = (s, b, h = {}) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...h } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const shortName = (n) => { const p = String(n || '').trim().split(/\s+/); return p.length > 1 ? `${p.slice(0, -1).join(' ')} ${p[p.length - 1][0].toLocaleUpperCase('tr')}.` : p[0] || ''; };

export default async (req) => {
  if (req.method === 'GET') {
    const { blobs } = await reviews().list();
    const rows = (await Promise.all(blobs.map(({ key }) => reviews().get(key, { type: 'json' })))).filter((r) => r && r.status === 'onaylandı' && r.publish)
      .sort((a, b) => (b.featured ? 1 : 0) - (a.featured ? 1 : 0) || String(b.at).localeCompare(String(a.at)))
      .map((r) => ({ id: r.id, name: r.anon ? '' : shortName(r.name), program: r.program, text: r.text, city: r.city || '' }));
    return json(200, { rows }, { 'Cache-Control': 'public, max-age=120' });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.website) return json(200, { ok: true });
  const limited = await limit(req, 'review', 4, 3600); if (limited) return limited;
  const f = { name: clean(b.name, 80), email: clean(b.email, 120).toLowerCase(), program: clean(b.program, 140), city: clean(b.city, 60), text: clean(b.text, 1500), lang: clean(b.lang, 5) || 'tr', consent: b.consent === true, publish: b.publish === true };
  if (f.name.length < 2 || f.program.length < 2 || f.text.length < 20 || !f.consent || !f.publish) return json(400, { error: 'fields' });
  if (f.email && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return json(400, { error: 'email' });
  const at = new Date().toISOString();
  const id = `R${at.slice(2, 10).replace(/-/g, '')}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
  await reviews().setJSON(id, { id, at, ...f, original: f.text, status: 'bekliyor', consentText: 'Yorumun ad ve soyadın baş harfiyle, programla birlikte notiyatro.com ve NO Tiyatro sosyal medya hesaplarında yayınlanmasına izin; yayından önce yazım düzeltmesi yapılabilir; dilediğinde kaldırılmasını isteyebilir.', ip: clientIp(req) });
  await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', {
    subject: `Yeni katılımcı yorumu · ${f.program} · ${f.name}`,
    replyTo: f.email || undefined,
    text: `${f.name}${f.email ? ' <' + f.email + '>' : ''}\n${f.program}${f.city ? ' · ' + f.city : ''}\n\n${f.text}\n\nOnaylamak için: notiyatro.com/yonetim → İletişim → Yorumlar`,
    html: `<p><b>${esc(f.name)}</b>${f.email ? ' &lt;' + esc(f.email) + '&gt;' : ''}<br>${esc(f.program)}${f.city ? ' · ' + esc(f.city) : ''}</p><p style="white-space:pre-wrap">${esc(f.text)}</p><p style="color:#777;font-size:12px">Yayın izni verildi. Sitede görünmesi için panelden onaylanmalı: notiyatro.com/yonetim → İletişim → Yorumlar.</p>`,
  }).catch(() => false);
  return json(200, { ok: true });
};
export const config = { path: '/api/reviews' };
