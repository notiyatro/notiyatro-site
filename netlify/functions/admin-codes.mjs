// Panel: indirim kodları — listele, oluştur/güncelle, aç/kapat, sil.
import { adminGate, json, clean } from './lib/apps.mjs';
import { codes, norm, parseList } from './lib/codes.mjs';
import data from '../../data/programs.json' with { type: 'json' };
import { applyOverrides } from './lib/progcfg.mjs';

const day = (v) => (/^\d{4}-\d{2}-\d{2}$/.test(String(v || '')) ? String(v) : null);

export default async (req) => {
  await applyOverrides();
  const denied = await adminGate(req, { ownerOnly: req.method !== 'GET' }); if (denied) return denied;
  const s = codes();
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const code = norm(b.code);
    if (code.length < 3) return json(400, { error: 'code' });
    const old = await s.get(code, { type: 'json' });
    if (b.action === 'delete') { await s.delete(code); }
    else if (b.action === 'toggle') { if (!old) return json(404, { error: 'not_found' }); old.active = !old.active; await s.setJSON(code, old); }
    else {
      if (b.isNew && old) return json(409, { error: 'exists' });
      // Hediye çekinin tutarı/bakiyesi panelden değişmez; yalnızca bitiş tarihi, not ve durum düzenlenir.
      if (old && old.type === 'gift') { const types = Array.isArray(b.types) ? b.types.filter((x) => ['atolye', 'kamp'].includes(x)) : old.types; await s.setJSON(code, { ...old, until: day(b.until) || old.until, note: clean(b.note, 120) || old.note, active: b.active !== false, ...(types ? { types } : {}), ...(b.allow !== undefined ? { allow: parseList(b.allow) } : {}), ...(Array.isArray(b.programs) ? { programs: b.programs.map(String).slice(0, 30) } : {}), ...(b.noBank !== undefined ? { noBank: b.noBank === true } : {}) }); return json(200, { ok: true }); }
      // Panelden tanımlanan hediye çeki: bakiyeli, birden fazla ödemede kullanılabilir.
      if (b.isNew && b.type === 'gift') {
        const amt = Math.round(Number(b.value));
        if (!(amt > 0 && amt <= 1000000)) return json(400, { error: 'value' });
        await s.setJSON(code, { code, type: 'gift', value: amt, balance: amt, active: true, from: null, until: day(b.until), maxUses: 0, onePerPerson: false, programs: Array.isArray(b.programs) ? b.programs.map(String).slice(0, 30) : [], noBank: b.noBank === true, allow: parseList(b.allow), uses: 0, usedBy: [],
          note: clean(b.note, 120) || 'Hediye çeki (panel)', gift: { orderId: null, buyer: 'NO Tiyatro', to: clean(b.to, 100), toEmail: clean(b.toEmail, 120) }, createdAt: new Date().toISOString() });
        return json(200, { ok: true });
      }
      if (b.type === 'pass') {
        // Üyelik kartı kodu: kapsadığı programlarda ücretsiz katılım (0 TL)
        const ids0 = new Set(data.programs.map((p) => p.id));
        await s.setJSON(code, { ...(old || { uses: 0, usedBy: [], passUsed: [], createdAt: new Date().toISOString() }), code, type: 'pass', value: 100,
          passTypes: (Array.isArray(b.passTypes) ? b.passTypes : []).filter((x) => ['atolye', 'kamp'].includes(x)),
          passPrograms: (Array.isArray(b.passPrograms) ? b.passPrograms : []).filter((x) => ids0.has(x)), passLabel: clean(b.passLabel, 60) || 'Üyelik kartı',
          programs: [], types: [], from: day(b.from), until: day(b.until), maxUses: 0, onePerPerson: false, active: b.active !== false, note: clean(b.note, 120), allow: parseList(b.allow) });
        return json(200, { ok: true });
      }
      const type = b.type === 'amount' ? 'amount' : 'percent';
      const value = Number(b.value);
      if (!(value > 0) || (type === 'percent' && value > 99)) return json(400, { error: 'value' });
      const ids = new Set(data.programs.map((p) => p.id));
      await s.setJSON(code, {
        ...(old || { uses: 0, usedBy: [], createdAt: new Date().toISOString() }), code, type, value,
        programs: (Array.isArray(b.programs) ? b.programs : []).filter((x) => ids.has(x)),
        from: day(b.from), until: day(b.until),
        maxUses: Math.max(0, Math.min(100000, parseInt(b.maxUses, 10) || 0)),
        onePerPerson: b.onePerPerson === true, active: b.active !== false, note: clean(b.note, 120),
        allow: parseList(b.allow),
        noBank: b.noBank === undefined ? !!(old && old.noBank) : b.noBank === true, // net fiyatlı kampanya: havale indirimi eklenmez
        types: Array.isArray(b.types) ? b.types.filter((x) => ['atolye', 'kamp', 'uyelik'].includes(x)) : ((old && old.types) || []),
      });
    }
  }
  const { blobs } = await s.list();
  const list = (await Promise.all(blobs.map((x) => s.get(x.key, { type: 'json' })))).filter(Boolean)
    .map(({ usedBy, ...c }) => ({ ...c, people: (usedBy || []).length, allowCount: (c.allow || []).length }))
    .sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
  return json(200, { codes: list, programs: data.programs.filter((p) => typeof p.price === 'number' && p.price > 0).map((p) => ({ id: p.id, title: p.title.tr })) });
};
export const config = { path: '/api/admin/codes' };
