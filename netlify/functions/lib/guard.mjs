// İstek sınırlama ve kaba kuvvet koruması.
// Sayaçlar Netlify Blobs'ta, IP + amaç + zaman penceresi anahtarıyla tutulur.
// Sayaç kesin değildir (atomik değil), ama otomatik saldırıları durdurmak için yeterlidir.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';

const store = () => getStore({ name: 'ratelimit', consistency: 'strong' });
const json = (status, body, extra = {}) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...extra } });

export const clientIp = (req) => String(req.headers.get('x-nf-client-connection-ip') || (req.headers.get('x-forwarded-for') || '').split(',')[0] || 'unknown').trim().slice(0, 64);
// IP adresi kayıtlarda açık tutulmaz, kısaltılmış özeti kullanılır.
const ipKey = (ip) => crypto.createHash('sha256').update(ip).digest('hex').slice(0, 24);
const key = (bucket, ip, windowSec) => `${bucket}/${ipKey(ip)}/${Math.floor(Date.now() / 1000 / windowSec)}`;

async function count(k) { try { return Number(await store().get(k)) || 0; } catch { return 0; } }
async function bump(k) { try { const n = (await count(k)) + 1; await store().set(k, String(n)); return n; } catch { return 0; } }

// Genel sınır: pencere içinde en fazla `max` istek. Aşılırsa 429 döner, aşılmazsa null.
export async function limit(req, bucket, max, windowSec) {
  const k = key(bucket, clientIp(req), windowSec);
  const n = await bump(k);
  if (n > max) return json(429, { error: 'rate_limited' }, { 'Retry-After': String(windowSec) });
  return null;
}

// Yönetim girişi: 15 dakikada 20 hatalı istekten (yaklaşık 5 giriş denemesi) denemeden sonra o IP 15 dakika kilitlenir.
const ADMIN_WIN = 15 * 60, ADMIN_MAX = 20;
export async function adminLocked(req) { return (await count(key('admin-fail', clientIp(req), ADMIN_WIN))) >= ADMIN_MAX; }
export async function adminFailed(req) { await bump(key('admin-fail', clientIp(req), ADMIN_WIN)); }
export const tooMany = () => json(429, { error: 'locked' }, { 'Retry-After': String(ADMIN_WIN) });
