// "Kayıtlar açılınca haber ver" listesi (ör. GITIS, kayıtlar 17.12.2026 16:00 TSİ).
// POST /api/notify { program, name, email, phone?, lang, consent:true, website(bot tuzağı) }
// Veri yalnızca kayıtların açıldığını bildirmek için kullanılır (e-posta; numara yazana WhatsApp); bülten aboneliği değildir.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { limit, clientIp } from './lib/guard.mjs';
import data from '../../data/programs.json' with { type: 'json' };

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
  return json(200, { ok: true, already: !!old });
};
export const config = { path: '/api/notify' };
