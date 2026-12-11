// Ziyaretçi sayacı ortak yardımcıları (hit.mjs ve admin-analytics.mjs)
import { getStore } from '@netlify/blobs';
export const store = () => getStore({ name: 'analytics', consistency: 'eventual' });
// İstanbul saatine göre gün (YYYY-MM-DD)
export const trDay = (d = new Date()) => new Date(d.getTime() + 3 * 3600e3).toISOString().slice(0, 10);

const decode = (key) => {
  const i = key.indexOf('~'); if (i < 0) return null;
  try { const r = JSON.parse(Buffer.from(key.slice(i + 1), 'base64url').toString()); r.t = key.slice(13, 19); return r; } catch { return null; }
};
export async function rawDay(day) {
  const res = await store().list({ prefix: `h/${day}/` }).catch(() => null);
  return ((res && res.blobs) || []).map((b) => decode(b.key)).filter(Boolean);
}
export const inc = (o, k, n = 1) => { if (k) o[k] = (o[k] || 0) + n; };
// Bir günün kayıtlarından özet
export function summarize(rows) {
  const vis = new Map();
  const pages = {}, hours = Array(24).fill(0), events = {};
  let pv = 0;
  for (const r of rows.sort((a, b) => (a.t < b.t ? -1 : 1))) {
    let x = vis.get(r.v);
    if (!x) { x = { s: null, d: r.d, c: r.c, ci: r.ci, l: r.l, n: 0, paths: new Set(), ev: new Set() }; vis.set(r.v, x); }
    if (!x.s && r.s && r.s !== 'internal') x.s = r.s;
    if (r.e) { inc(events, r.e); x.ev.add(r.e); continue; }
    pv++; x.n++; x.paths.add(r.p); inc(pages, r.p);
    hours[parseInt(r.t.slice(0, 2), 10) || 0]++;
  }
  const sources = {}, devices = {}, countries = {}, cities = {}, langs = {};
  const funnel = { visitors: vis.size, program: 0, apply: 0, applied: 0, pay: 0, paid: 0 };
  let bounce = 0;
  for (const x of vis.values()) {
    inc(sources, x.s || 'direct'); inc(devices, x.d); inc(countries, x.c || '?'); if (x.ci) inc(cities, x.ci); inc(langs, x.l || '?');
    if (x.n <= 1) bounce++;
    const ps = [...x.paths];
    if (ps.some((p) => /\/(program|atolyeler|kamplar|workshops|camps)\//.test(p) || /^\/(?:[a-z]{2}\/)?(?:program|atolye)/.test(p))) funnel.program++;
    if (ps.some((p) => /\/(basvuru|apply)\//.test(p))) funnel.apply++;
    if (x.ev.has('apply')) funnel.applied++;
    if (ps.some((p) => /\/(odeme|payment|checkout|siparis)\//.test(p) && !/sonuc|result/.test(p))) funnel.pay++;
    if (x.ev.has('purchase') || ps.some((p) => /\/(odeme|payment)\/(sonuc|result)/.test(p))) funnel.paid++;
  }
  return { pv, uv: vis.size, bounce, pages, hours, events, sources, devices, countries, cities, langs, funnel };
}

// Biten günlerin özetleri: eksik olanları (son `days` gün, bugün hariç) üretip kaydeder, tüm özetleri döndürür.
export async function summaries(days = 8) {
  const today = trDay();
  for (let i = 1; i <= days; i++) {
    const day = trDay(new Date(Date.now() - i * 864e5));
    if (day === today) continue;
    const have = await store().get(`s/${day}`, { type: 'json' }).catch(() => null);
    if (!have) await store().setJSON(`s/${day}`, summarize(await rawDay(day))).catch(() => {});
  }
  const out = {};
  const res = await store().list({ prefix: 's/' }).catch(() => null);
  for (const b of (res && res.blobs) || []) out[b.key.slice(2)] = await store().get(b.key, { type: 'json' }).catch(() => null);
  return out;
}
