// Panel: kaynak raporu (/api/admin/sources?days=30)
// Başvuruların hangi kanaldan geldiği (Google reklamı, Google arama, Instagram, WhatsApp…), kaçının onaylandığı,
// kaçının ödendiği ve ne kadar ciro getirdiği; aynı dönemde o kanaldan gelen ziyaretçi sayısıyla birlikte.
import { adminGate, json, apps } from './lib/apps.mjs';
import { orders } from './lib/store.mjs';
import { store, trDay, rawDay, summarize, inc } from './lib/analytics.mjs';

const OK = ['approved', 'payment_reported', 'paid'];
const all = async (st) => { const { blobs } = await st.list(); return (await Promise.all(blobs.map((b) => st.get(b.key, { type: 'json' }).catch(() => null)))).filter(Boolean); };

async function visitorSources(days) {
  const today = trDay(), out = {};
  for (let i = days - 1; i >= 0; i--) {
    const day = trDay(new Date(Date.now() - i * 864e5));
    let s;
    if (day === today) s = summarize(await rawDay(day));
    else {
      s = await store().get(`s/${day}`, { type: 'json' }).catch(() => null);
      if (!s) { s = summarize(await rawDay(day)); await store().setJSON(`s/${day}`, s).catch(() => {}); }
    }
    for (const [k, n] of Object.entries(s.sources || {})) inc(out, k, n);
  }
  return out;
}

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const u = new URL(req.url);
  const days = Math.max(1, Math.min(365, parseInt(u.searchParams.get('days'), 10) || 30));
  const since = Date.now() - days * 864e5;
  const [list, ords, vis] = await Promise.all([all(apps()), all(orders()), visitorSources(Math.min(days, 90))]);
  const paidOrder = new Map();
  for (const o of ords) if (o.appId && o.status === 'paid' && o.amount > 0) paidOrder.set(o.appId, (paidOrder.get(o.appId) || 0) + Number(o.amount));

  const rows = {}, progs = {}, camps = {}, refs = {};
  let tracked = 0, total = 0;
  for (const a of list) {
    if (a.suspect || !a.createdAt || Date.parse(a.createdAt) < since) continue;
    total++;
    const s = (a.src && a.src.s) || 'unknown';
    if (a.src) tracked++;
    const r = rows[s] || (rows[s] = { source: s, apps: 0, approved: 0, paid: 0, revenue: 0 });
    r.apps++;
    if (OK.includes(a.status)) r.approved++;
    if (a.status === 'paid') {
      r.paid++;
      const amt = paidOrder.get(a.id) || (a.paidBy === 'bank' || a.paidBy === 'transfer' ? Number(a.amountDue) || 0 : 0);
      r.revenue += amt;
    }
    const pk = `${s}|${a.programId}`;
    const pr = progs[pk] || (progs[pk] = { source: s, program: a.program || a.programId, apps: 0, paid: 0 });
    pr.apps++; if (a.status === 'paid') pr.paid++;
    if (a.src && a.src.campaign) inc(camps, `${s} · ${a.src.campaign}`);
    if (a.src && a.src.ref) inc(refs, a.src.ref);
  }
  const sources = Object.values(rows).map((r) => ({ ...r, visitors: vis[r.source] || 0 }));
  for (const [k, n] of Object.entries(vis)) if (k !== 'internal' && !rows[k]) sources.push({ source: k, apps: 0, approved: 0, paid: 0, revenue: 0, visitors: n });
  sources.sort((x, y) => y.apps - x.apps || y.visitors - x.visitors);
  return json(200, {
    days, total, tracked, visitorsDays: Math.min(days, 90),
    sources,
    programs: Object.values(progs).sort((x, y) => y.apps - x.apps),
    campaigns: Object.entries(camps).sort((a, b) => b[1] - a[1]),
    refs: Object.entries(refs).sort((a, b) => b[1] - a[1]),
  });
};
export const config = { path: '/api/admin/sources' };
