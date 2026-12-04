// Yönetim paneli için sipariş listesi. ADMIN_PASSWORD ortam değişkeniyle korunur.
import { orders } from './lib/store.mjs';
import { adminGate } from './lib/apps.mjs';

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });


export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const store = orders();
  const { blobs } = await store.list();
  const list = (await Promise.all(blobs.map((x) => store.get(x.key, { type: 'json' })))).filter(Boolean);
  list.sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
  return json(200, { orders: list });
};

export const config = { path: '/api/admin/orders' };
