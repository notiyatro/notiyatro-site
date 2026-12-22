// Yönetim paneli: bülten listesi. Üç kaynaktan yalnızca izin vermiş kişiler birleştirilir:
// 1) Sitedeki bülten formu (çift onaylı), 2) başvuru formunda "bilgilendirme izni" verenler,
// 3) ödeme / hediye çeki / mağaza siparişinde izin kutusunu işaretleyenler.
// Abonelikten çıkanlar her durumda listeden düşer.
import { getStore } from '@netlify/blobs';
import { adminGate, json, apps } from './lib/apps.mjs';
import { orders } from './lib/store.mjs';
import { octopusReady, octopusAdd } from './lib/octopus.mjs';

const all = async (store) => {
  const { blobs } = await store.list();
  return (await Promise.all(blobs.map((x) => store.get(x.key, { type: 'json' })))).filter(Boolean);
};

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const [subs, applications, ords] = await Promise.all([all(getStore({ name: 'subscribers', consistency: 'strong' })), all(apps()), all(orders())]);
  const out = new Set(subs.filter((s) => s.status === 'unsubscribed').map((s) => s.email));
  const map = new Map();
  const add = (email, name, lang, src, at) => {
    email = String(email || '').toLowerCase().trim();
    if (!email || out.has(email)) return;
    const cur = map.get(email);
    if (cur) { if (!cur.sources.includes(src)) cur.sources.push(src); if (!cur.name && name) cur.name = name; return; }
    map.set(email, { email, name: name || '', lang: lang || 'tr', sources: [src], consentAt: at || '' });
  };
  subs.filter((s) => s.status === 'confirmed').forEach((s) => add(s.email, s.name, s.lang, s.src === 'whatsapp' ? 'WhatsApp' : s.src === 'rehber' ? 'Rehber' : 'bülten formu', s.confirmedAt));
  applications.filter((a) => a.marketing === true).forEach((a) => add(a.email, a.name, a.lang, 'başvuru formu', a.createdAt));
  ords.filter((o) => o.marketing === true && (o.status === 'paid' || o.type === 'shop')).forEach((o) => add(o.email, o.name, o.lang, o.type === 'gift' ? 'hediye çeki' : o.type === 'shop' ? 'mağaza' : 'ödeme', o.createdAt));
  const list = [...map.values()].sort((a, b) => String(b.consentAt).localeCompare(String(a.consentAt)));
  // EmailOctopus'a aktar: yalnızca orada olmayanlar eklenir; süre sınırı için parça parça (offset ile devam).
  if (req.method === 'POST') {
    if (!octopusReady()) return json(400, { error: 'octopus_not_configured' });
    let b = {}; try { b = await req.json(); } catch {}
    const start = Math.max(0, parseInt(b.offset, 10) || 0), t0 = Date.now(), res = { added: 0, exists: 0, errors: 0, codes: {} };
    let i = start;
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    // EmailOctopus hız sınırı (429): tek tek, aralıklı; 429 gelirse bekleyip yeniden dene.
    for (; i < list.length && Date.now() - t0 < 7000; i += 1) {
      const x0 = list[i];
      let one = await octopusAdd(x0.email, x0.name, x0.lang, x0.sources);
      for (let k = 0; k < 3 && one === 'error 429'; k++) { await wait(1200); one = await octopusAdd(x0.email, x0.name, x0.lang, x0.sources); }
      await wait(250);
      [one].forEach((x) => { if (x === 'added') res.added++; else if (x === 'exists') res.exists++; else { res.errors++; res.codes[x] = (res.codes[x] || 0) + 1; } });
    }
    return json(200, { ...res, next: i < list.length ? i : null, total: list.length });
  }
  return json(200, { octopus: octopusReady(),
    list,
    stats: { total: list.length, confirmed: subs.filter((s) => s.status === 'confirmed').length, pending: subs.filter((s) => s.status === 'pending').length, unsubscribed: out.size },
  });
};
export const config = { path: '/api/admin/subscribers' };
