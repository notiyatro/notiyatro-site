// Panel: program yönetimi — kontenjan (kapasite, site dışı kayıt, durum modu), fiyat, Birlikte Gel fiyatı,
// taksit sayısı ve kayıtların otomatik kapanacağı zaman.
import { adminGate, json, clean } from './lib/apps.mjs';
import { computeStatus, readCfg, settings, MODES } from './lib/status.mjs';
import data from '../../data/programs.json' with { type: 'json' };
import { applyOverrides, readOverrides, saveOverrides, editable, baseOf } from './lib/progcfg.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { actorLabel } from './lib/adminauth.mjs';

const int = (v, max) => { const x = parseInt(String(v ?? '').replace(/[^\d]/g, ''), 10); return Number.isFinite(x) ? Math.max(0, Math.min(max, x)) : null; };
// Panelden gelen "YYYY-AA-GGTSS:DD" İstanbul saatidir.
const isoTR = (v) => { const m = /^(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})$/.exec(String(v || '')); return m ? `${m[1]}T${m[2]}:${m[3]}:00+03:00` : null; };

export default async (req) => {
  await applyOverrides();
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const id = clean(b.id, 60);
    const p = data.programs.find((x) => x.id === id);
    if (!p) return json(404, { error: 'not_found' });
    const cfg = await readCfg();
    const n = (v) => Math.max(0, Math.min(9999, parseInt(v, 10) || 0));
    const beforeCap = cfg[id] || {};
    cfg[id] = { capacity: n(b.capacity), offline: n(b.offline), mode: MODES.includes(b.mode) ? b.mode : 'auto' };

    const ov = await readOverrides();
    const before = { ...(ov[id] || {}) };
    const o = { ...(ov[id] || {}) };
    if ('closeAt' in b) { const c = isoTR(b.closeAt); if (c) o.closeAt = c; else delete o.closeAt; }
    if (editable(p)) {
      const base = baseOf(id) || {};
      if ('net' in b) {
        const v = int(b.net, 10000000);
        if (v === null || v === base.net) delete o.net; else if (v < 100) return json(400, { error: 'net' }); else o.net = v;
      }
      if ('pairNet' in b) {
        const v = int(b.pairNet, 20000000);
        if (v === null || v === base.pairNet) delete o.pairNet; else o.pairNet = v; // 0 = Birlikte Gel kapalı
        const net = o.net ?? base.net;
        if (o.pairNet > 0 && net && o.pairNet > net * 2) return json(400, { error: 'pair' });
      }
      if ('maxInstallment' in b) {
        const v = int(b.maxInstallment, 12);
        if (!v || v === (base.maxInstallment ?? 1)) delete o.maxInstallment; else o.maxInstallment = v;
      }
    }
    if (Object.keys(o).length) ov[id] = o; else delete ov[id];
    await Promise.all([settings().setJSON('capacity', cfg), saveOverrides(ov)]);
    await logEvidence('admin_program', id, { program: p.title.tr, by: actorLabel(req), before: { ...beforeCap, ...before }, after: { ...cfg[id], ...o } }, req).catch(() => {});
    await applyOverrides();
  }
  const st = await computeStatus();
  return json(200, {
    programs: data.programs.map((p) => {
      const base = baseOf(p.id) || {};
      return {
        id: p.id, title: p.title.tr, ...st[p.id], editable: editable(p),
        net: p.net ?? null, pairNet: p.pairNet ?? null, vat: p.vat ?? null, price: p.price ?? null, pair: p.pair ?? null,
        maxInstallment: p.maxInstallment ?? 1, closeAt: p.closeAt || null,
        base: { net: base.net ?? null, pairNet: base.pairNet ?? null, maxInstallment: base.maxInstallment ?? 1 },
      };
    }),
  });
};
export const config = { path: '/api/admin/status' };
