// Panel: katılımcı yorumları. GET tümü; POST düzenle / onayla / gizle / öne çıkar (yalnız sahip).
import { adminGate, json } from './lib/apps.mjs';
import { reviews } from './review.mjs';

const STATUS = ['bekliyor', 'onaylandı', 'gizli'];
export default async (req) => {
  if (req.method === 'POST') {
    const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const r = b.id && await reviews().get(String(b.id).slice(0, 20), { type: 'json' });
    if (!r) return json(404, { error: 'not_found' });
    if (b.status !== undefined) { if (!STATUS.includes(b.status)) return json(400, { error: 'status' }); r.status = b.status; }
    if (typeof b.text === 'string' && b.text.trim().length >= 10) r.text = b.text.trim().slice(0, 1500);
    if (typeof b.program === 'string' && b.program.trim()) r.program = b.program.trim().slice(0, 140);
    if (b.featured !== undefined) r.featured = !!b.featured;
    r.updatedAt = new Date().toISOString();
    await reviews().setJSON(r.id, r);
    return json(200, { ok: true });
  }
  const denied = await adminGate(req); if (denied) return denied;
  const { blobs } = await reviews().list();
  const rows = (await Promise.all(blobs.map(({ key }) => reviews().get(key, { type: 'json' })))).filter(Boolean)
    .sort((a, b) => String(b.at).localeCompare(String(a.at))).map(({ ip, ...r }) => r);
  return json(200, { statuses: STATUS, rows });
};
export const config = { path: '/api/admin/reviews' };
