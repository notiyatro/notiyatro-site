// Panel: hediye çarkı — durum (açık/kapalı, bitiş tarihi, eşya stokları), katılımcı listesi, eşya ödüllerinin teslimi.
// Okuma tüm panel hesaplarına açık; her değişiklik yalnızca sahip hesabıyla ve delil kaydına yazılır.
import { getStore } from '@netlify/blobs';
import { adminGate, json, clean } from './lib/apps.mjs';
import { codes } from './lib/codes.mjs';
import { logEvidence } from './lib/evidence.mjs';

const store = () => getStore({ name: 'wheel', consistency: 'strong' });
const num = (v) => (v === '' || v == null ? null : Math.max(0, Math.min(100000, Number.parseInt(v, 10) || 0)));

export default async (req) => {
  const denied = await adminGate(req, { ownerOnly: req.method !== 'GET' }); if (denied) return denied;
  const cfg = (await store().get('cfg', { type: 'json' }).catch(() => null)) || {};
  if (req.method === 'GET') {
    const { blobs } = await store().list({ prefix: 'e/' });
    const items = (await Promise.all(blobs.map(async (x) => { const e = await store().get(x.key, { type: 'json' }).catch(() => null); return e ? { ...e, key: x.key } : null; }))).filter(Boolean);
    const used = new Set();
    await Promise.all(items.filter((e) => e.pct).map(async (e) => { const c = await codes().get(e.code, { type: 'json' }).catch(() => null); if (c && c.uses > 0) used.add(e.code); }));
    const counts = (await store().get('counts', { type: 'json' }).catch(() => null)) || {};
    items.sort((a, b) => String(b.at).localeCompare(String(a.at)));
    return json(200, { active: cfg.active !== false, until: cfg.until || null, stock: cfg.stock || {}, counts,
      items: items.map((e) => ({ key: e.key, at: e.at, name: e.name || '', email: e.email || '', prize: e.prize || (e.pct === 10 ? 'p10' : 'p5'), code: e.code, until: e.until, news: !!e.news, status: e.status || null, used: used.has(e.code), lang: e.lang })) });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.action === 'status') {
    const key = clean(b.key, 60); if (!/^e\/[a-f0-9]{32}$/.test(key)) return json(400, { error: 'key' });
    const e = await store().get(key, { type: 'json' }); if (!e) return json(404, { error: 'not_found' });
    const status = ['bekliyor', 'teslim edildi', 'iptal'].includes(b.status) ? b.status : 'bekliyor';
    await store().setJSON(key, { ...e, status, statusAt: new Date().toISOString(), statusNote: clean(b.note, 200) || e.statusNote || '' });
    await logEvidence('wheel_status', e.code, { prize: e.prize, before: e.status, after: status, note: clean(b.note, 200) }, req);
    return json(200, { ok: true });
  }
  const next = { active: b.active !== false, until: /^\d{4}-\d{2}-\d{2}$/.test(clean(b.until, 10)) ? clean(b.until, 10) : null,
    stock: { bag: num(b.stock && b.stock.bag), ticket: num(b.stock && b.stock.ticket) }, updatedAt: new Date().toISOString() };
  await store().setJSON('cfg', next);
  await logEvidence('wheel_cfg', 'wheel', { before: cfg, after: next }, req);
  return json(200, next);
};
export const config = { path: '/api/admin/wheel' };
