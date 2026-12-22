// Yeni Perde Çarkı tiyatro bileti ödülü: kazananın hangi ilde oyuna gitmek istediği.
// GET  /api/ticket-claim?c=CODE   -> ödül var mı, il daha önce seçildi mi (kişisel bilgi döndürmez)
// POST /api/ticket-claim {code,email,city,website}
// Güvenlik: ödül kodu yalnızca kazanana e-postayla gitti; ayrıca çarkta yazılan e-posta adresi eşleşmeli.
// Seçilen il çark kaydına delivery {method:'bilet', city} olarak yazılır (panel > Çark'ta görünür).
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { limit, clientIp } from './lib/guard.mjs';

export const ILLER = ['Adana', 'Adıyaman', 'Afyonkarahisar', 'Ağrı', 'Aksaray', 'Amasya', 'Ankara', 'Antalya', 'Ardahan', 'Artvin', 'Aydın', 'Balıkesir', 'Bartın', 'Batman', 'Bayburt', 'Bilecik', 'Bingöl', 'Bitlis', 'Bolu', 'Burdur', 'Bursa', 'Çanakkale', 'Çankırı', 'Çorum', 'Denizli', 'Diyarbakır', 'Düzce', 'Edirne', 'Elazığ', 'Erzincan', 'Erzurum', 'Eskişehir', 'Gaziantep', 'Giresun', 'Gümüşhane', 'Hakkari', 'Hatay', 'Iğdır', 'Isparta', 'İstanbul', 'İzmir', 'Kahramanmaraş', 'Karabük', 'Karaman', 'Kars', 'Kastamonu', 'Kayseri', 'Kilis', 'Kırıkkale', 'Kırklareli', 'Kırşehir', 'Kocaeli', 'Konya', 'Kütahya', 'Malatya', 'Manisa', 'Mardin', 'Mersin', 'Muğla', 'Muş', 'Nevşehir', 'Niğde', 'Ordu', 'Osmaniye', 'Rize', 'Sakarya', 'Samsun', 'Şanlıurfa', 'Siirt', 'Sinop', 'Şırnak', 'Sivas', 'Tekirdağ', 'Tokat', 'Trabzon', 'Tunceli', 'Uşak', 'Van', 'Yalova', 'Yozgat', 'Zonguldak'];

const store = () => getStore({ name: 'wheel', consistency: 'strong' });
const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
const norm = (c) => String(c || '').toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 20);

async function find(code) {
  const { blobs } = await store().list({ prefix: 'e/' });
  for (const { key } of blobs) {
    const e = await store().get(key, { type: 'json' }).catch(() => null);
    if (e && e.code === code && e.prize === 'ticket') return { key, e };
  }
  return null;
}

export default async (req) => {
  const limited = await limit(req, 'ticket', 20, 3600); if (limited) return limited;
  if (req.method === 'GET') {
    const code = norm(new URL(req.url).searchParams.get('c'));
    if (!code) return json(400, { error: 'code' });
    const f = await find(code);
    if (!f) return json(404, { error: 'not_found' });
    return json(200, { ok: true, done: !!(f.e.delivery && f.e.delivery.city) });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (clean(b.website, 50)) return json(200, { ok: true });
  const code = norm(b.code);
  const f = code ? await find(code) : null;
  if (!f) return json(404, { error: 'not_found' });
  const email = clean(b.email, 120).toLowerCase();
  if (!email || email !== String(f.e.email || '').toLowerCase()) return json(400, { error: 'email' });
  const city = clean(b.city, 40);
  if (!ILLER.includes(city)) return json(400, { error: 'city' });
  const at = new Date().toISOString();
  const d = { ...(f.e.delivery || {}), method: 'bilet', city, at, ip: crypto.createHash('sha256').update(clientIp(req)).digest('hex').slice(0, 24) };
  await store().setJSON(f.key, { ...f.e, delivery: d, status: 'il seçildi', updatedAt: at });
  return json(200, { ok: true });
};
export const config = { path: '/api/ticket-claim' };
