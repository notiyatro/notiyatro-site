// Yönetim paneli için sipariş listesi. ADMIN_PASSWORD ortam değişkeniyle korunur.
import { orders } from './lib/store.mjs';
import { adminGate } from './lib/apps.mjs';
import { removeOrder } from './lib/remove.mjs';
import { afterPaid } from './lib/paid.mjs';
import { sweepPremium } from './lib/premium.mjs';

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });


export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'POST') {
    let b = {}; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const id = String(b.id || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64);
    if (!id || b.confirm !== true) return json(400, { error: 'id' });
    if (b.action === 'markPaid') {
      // Tosla'da çekim görünüp sitede sonuç işlenmediyse: elle "ödendi" yapılır, normal ödeme sonrası işlemler çalışır (e-postalar, başvuru, kod).
      const store = orders();
      const o = await store.get(id, { type: 'json' });
      if (!o) return json(404, { error: 'not_found' });
      if (o.status === 'paid') return json(200, { ok: true, already: true });
      const now = new Date().toISOString();
      const next = { ...o, status: 'paid', needsCheck: false, paidManually: now, updatedAt: now };
      await store.setJSON(id, next);
      await afterPaid(next).catch((e) => console.error('afterPaid manual', id, e));
      return json(200, { ok: true });
    }
    if (b.action === 'approveMember') {
      // Üyelik kartını onayla (yalnızca sahip). Premium Pass ise kişinin atölye başvuruları 0 TL işlenir
      // ve kişiye tek bir "üyeliğin ve atölye kayıtların onaylandı" e-postası gider.
      const deniedOwner = await adminGate(req, { ownerOnly: true }); if (deniedOwner) return deniedOwner;
      const store = orders();
      const o = await store.get(id, { type: 'json' });
      if (!o || !String(o.programId || '').startsWith('pass-')) return json(404, { error: 'not_found' });
      if (o.status !== 'paid') return json(400, { error: 'not_paid' });
      if (!o.memberApproved) await store.setJSON(id, { ...o, memberApproved: { at: new Date().toISOString(), by: 'panel' } });
      const done = o.programId === 'pass-premium' ? await sweepPremium({ onlyEmail: o.email }).catch((e) => { console.error('premium', e.message); return []; }) : [];
      return json(200, { ok: true, workshops: done.length });
    }
    if (b.action !== 'delete') return json(400, { error: 'action' });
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
