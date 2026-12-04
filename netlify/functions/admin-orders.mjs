// Yönetim paneli için sipariş listesi. ADMIN_PASSWORD ortam değişkeniyle korunur.
import { orders } from './lib/store.mjs';
import { adminGate } from './lib/apps.mjs';
import { removeOrder } from './lib/remove.mjs';

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });


export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'POST') {
    let b = {}; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    if (b.action !== 'delete' || b.confirm !== true) return json(400, { error: 'action' });
    const id = String(b.id || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64);
    if (!id) return json(400, { error: 'id' });
    const r = await removeOrder(id);
    return json(r.ok ? 200 : 404, r);
  }
  const store = orders();
  const { blobs } = await store.list();
  const list = (await Promise.all(blobs.map((x) => store.get(x.key, { type: 'json' })))).filter(Boolean);
  list.sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
  return json(200, { orders: list });
};

export const config = { path: '/api/admin/orders' };
