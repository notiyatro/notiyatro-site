// Panel: Yurt dışı eğitim ön değerlendirme talepleri. GET liste (herkes), POST durum/not güncelleme (yalnız sahip).
import { getStore } from '@netlify/blobs';
import { adminGate, json } from './lib/apps.mjs';
import { ABROAD_LABELS as L } from './abroad.mjs';

const store = () => getStore({ name: 'abroad', consistency: 'strong' });
const STATUS = ['yeni', 'arandı', 'görüşme yapıldı', 'teklif gönderildi', 'anlaşıldı', 'olumsuz'];

export default async (req) => {
  if (req.method === 'POST') {
    const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const r = b.id && await store().get(String(b.id).slice(0, 20), { type: 'json' });
    if (!r) return json(404, { error: 'not_found' });
    if (b.status !== undefined) { if (!STATUS.includes(b.status)) return json(400, { error: 'status' }); r.status = b.status; }
    if (b.note !== undefined) r.note = String(b.note).slice(0, 1000);
    r.updatedAt = new Date().toISOString();
    await store().setJSON(r.id, r);
    return json(200, { ok: true });
  }
  const denied = await adminGate(req); if (denied) return denied;
  const { blobs } = await store().list();
  const rows = (await Promise.all(blobs.map(({ key }) => store().get(key, { type: 'json' })))).filter(Boolean)
    .sort((a, b) => String(b.at).localeCompare(String(a.at)))
    .map(({ ip, ...r }) => ({
      ...r,
      t: { pk: L.pk?.[r.pk] || '', who: L.who[r.who] || '', age: L.age[r.age] || '', stat: L.stat?.[r.stat] || '', exp: L.exp?.[r.exp] || '', goal: L.goal[r.goal] || '', when: L.when[r.when] || '', lvl: L.lvl[r.lvl] || '', bud: L.bud?.[r.bud] || '', ref: L.ref?.[r.ref] || '',
        co: (r.co || []).map((x) => L.co[x]).join(', '), need: (r.need || []).map((x) => L.need?.[x] || x).join(', ') },
    }));
  return json(200, { count: rows.length, statuses: STATUS, rows });
};
export const config = { path: '/api/admin/abroad' };
