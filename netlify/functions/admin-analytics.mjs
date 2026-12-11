// Panel: ziyaretçi istatistikleri (/api/admin/analytics?days=7)
// Günün kayıtları "analytics" deposunda h/<gün>/ önekiyle tutulur (bkz. hit.mjs). Biten günlerin özeti
// s/<gün> anahtarına bir kez yazılır; sonraki açılışlarda yeniden sayılmaz.
import { adminGate, json } from './lib/apps.mjs';
import { store, trDay, rawDay, summarize, inc } from './lib/analytics.mjs';

const merge = (list) => {
  const t = { pv: 0, uv: 0, bounce: 0, pages: {}, hours: Array(24).fill(0), events: {}, sources: {}, devices: {}, countries: {}, cities: {}, langs: {}, funnel: {} };
  for (const s of list) {
    t.pv += s.pv; t.uv += s.uv; t.bounce += s.bounce;
    for (const k of ['pages', 'events', 'sources', 'devices', 'countries', 'cities', 'langs', 'funnel']) for (const [a, n] of Object.entries(s[k] || {})) inc(t[k], a, n);
    (s.hours || []).forEach((n, i) => { t.hours[i] += n; });
  }
  return t;
};
const top = (o, n = 12) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, n);

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const u = new URL(req.url);
  const days = Math.max(1, Math.min(90, parseInt(u.searchParams.get('days'), 10) || 7));
  const today = trDay();
  const list = [];
  for (let i = days - 1; i >= 0; i--) list.push(trDay(new Date(Date.now() - i * 864e5)));
  const per = [];
  let todayRows = [];
  for (const day of list) {
    if (day === today) { todayRows = await rawDay(day); per.push({ day, ...summarize(todayRows) }); continue; }
    let s = await store().get(`s/${day}`, { type: 'json' }).catch(() => null);
    if (!s) { s = summarize(await rawDay(day)); await store().setJSON(`s/${day}`, s).catch(() => {}); }
    per.push({ day, ...s });
  }
  // Şu an sitede: son 5 dakikada sayfa açan farklı ziyaretçiler
  const nowT = new Date(Date.now() + 3 * 3600e3 - 5 * 60e3).toISOString().slice(11, 19).replace(/:/g, '');
  const live = new Map();
  if (trDay(new Date(Date.now() - 5 * 60e3)) === today) for (const r of todayRows) if (!r.e && r.t >= nowT) live.set(r.v, { p: r.p, s: r.s, d: r.d, ci: r.ci, c: r.c });
  const all = merge(per);
  return json(200, {
    days, today,
    live: { n: live.size, pages: top(Object.fromEntries([...live.values()].reduce((m, x) => m.set(x.p, (m.get(x.p) || 0) + 1), new Map())), 8) },
    daily: per.map((s) => ({ day: s.day, pv: s.pv, uv: s.uv })),
    total: { pv: all.pv, uv: all.uv, bounce: all.uv ? Math.round((all.bounce / all.uv) * 100) : 0 },
    hours: all.hours, funnel: all.funnel, events: all.events,
    pages: top(all.pages, 15), sources: top(all.sources, 10), devices: top(all.devices, 3), countries: top(all.countries, 10), cities: top(all.cities, 10), langs: top(all.langs, 8),
  });
};
export const config = { path: '/api/admin/analytics' };
