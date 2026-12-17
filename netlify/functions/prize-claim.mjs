// Yeni Perde Çarkı eşya ödülü (çanta) teslim bilgisi.
// GET  /api/prize-claim?c=CODE            -> ödül var mı, durumu (kişisel bilgi döndürmez)
// POST /api/prize-claim {code,email,...}   -> kargo adresi ya da elden teslim tercihi kaydedilir
// Güvenlik: ödül kodu yalnızca kazanana e-postayla gitti; ayrıca kazanırken yazılan e-posta adresi eşleşmeli.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { limit, clientIp } from './lib/guard.mjs';
import { sendMail } from './lib/mail.mjs';

const store = () => getStore({ name: 'wheel', consistency: 'strong' });
const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
const norm = (c) => String(c || '').toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 20);

async function find(code) {
  const { blobs } = await store().list({ prefix: 'e/' });
  for (const { key } of blobs) {
    const e = await store().get(key, { type: 'json' }).catch(() => null);
    if (e && e.code === code && e.prize === 'bag') return { key, e };
  }
  return null;
}

export default async (req) => {
  const limited = await limit(req, 'prize', 20, 3600); if (limited) return limited;
  if (req.method === 'GET') {
    const code = norm(new URL(req.url).searchParams.get('c'));
    if (!code) return json(400, { error: 'code' });
    const f = await find(code);
    if (!f) return json(404, { error: 'not_found' });
    return json(200, { ok: true, done: !!f.e.delivery, expired: !!(f.e.until && f.e.until < new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' })) });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (clean(b.website, 50)) return json(200, { ok: true });
  const code = norm(b.code);
  const f = code ? await find(code) : null;
  if (!f) return json(404, { error: 'not_found' });
  const email = clean(b.email, 120).toLowerCase();
  if (!email || email !== String(f.e.email || '').toLowerCase()) return json(400, { error: 'email' });
  const method = b.method === 'elden' ? 'elden' : 'kargo';
  const d = { method, name: clean(b.name, 100), phone: clean(b.phone, 25), at: new Date().toISOString(), ip: crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24) };
  if (d.name.length < 3) return json(400, { error: 'name' });
  if (d.phone.replace(/\D/g, '').length < 10) return json(400, { error: 'phone' });
  if (method === 'kargo') {
    d.address = clean(b.address, 300); d.district = clean(b.district, 60); d.city = clean(b.city, 60); d.postal = clean(b.postal, 10);
    if (d.address.length < 10) return json(400, { error: 'address' });
    if (d.city.length < 2) return json(400, { error: 'city' });
    if (d.district.length < 2) return json(400, { error: 'district' });
  } else d.workshop = clean(b.workshop, 120);
  d.note = clean(b.note, 300);
  if (b.consent !== true) return json(400, { error: 'consent' });
  await store().setJSON(f.key, { ...f.e, delivery: d, status: method === 'kargo' ? 'adres alındı' : 'elden teslim', updatedAt: d.at });
  // Ekibe bildirim (hello@): gönderim için
  const lines = [`Ödül: ${code} · NO Tiyatro hediye çantası`, `Teslim: ${method === 'kargo' ? 'Kargo' : 'Elden (atölyede)'}`, `Ad soyad: ${d.name}`, `Telefon: ${d.phone}`, `E-posta: ${email}`,
    ...(method === 'kargo' ? [`Adres: ${d.address}`, `İlçe / İl: ${d.district} / ${d.city}`, d.postal ? `Posta kodu: ${d.postal}` : ''] : [d.workshop ? `Atölye: ${d.workshop}` : '']), d.note ? `Not: ${d.note}` : ''].filter(Boolean);
  await sendMail('hello@notiyatro.com', { subject: `Çanta teslim bilgisi geldi · ${code}`, text: lines.join('\n'), html: `<pre style="font:14px/1.6 Helvetica,Arial,sans-serif">${lines.map((x) => x.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]))).join('\n')}</pre>` }).catch(() => {});
  return json(200, { ok: true, method });
};
export const config = { path: '/api/prize-claim' };
