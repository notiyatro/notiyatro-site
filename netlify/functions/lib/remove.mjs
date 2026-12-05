// Yönetim panelinden silme (ör. kendi denediğin test başvurusu/ödemesi).
// Silinen kaydın siteye bıraktığı izler de temizlenir:
// - indirim kodu kullanımı geri alınır (kullanım sayısı, kişi listesi, hediye çeki bakiyesi, bakiye ayırması)
// - silinen hediye çeki siparişinin ürettiği kod: hiç kullanılmadıysa silinir, kullanıldıysa kapatılır
// - başvuruya bağlı kart ödemesi silinirse başvuru "Ödendi"den "Onaylandı"ya döner
// - başvuru silinirse ödeme linki, CV dosyası ve bağlı ödemeler de silinir
// Kontenjan her istekte başvurulardan yeniden hesaplandığı için silmeyle kendiliğinden açılır.
import { getStore } from '@netlify/blobs';
import { orders } from './store.mjs';
import { apps, tokens } from './apps.mjs';
import { codes, norm } from './codes.mjs';

const r2 = (n) => Math.round(n * 100) / 100;

async function update(code, fn) {
  const s = codes();
  for (let i = 0; i < 6; i++) {
    const r = await s.getWithMetadata(code, { type: 'json' });
    if (!r || !r.data) return false;
    const next = fn(r.data);
    if (next === false) return false;
    const w = await s.setJSON(code, next, r.etag ? { onlyIfMatch: r.etag } : {});
    if (!w || w.modified !== false) return true;
    await new Promise((res) => setTimeout(res, 40 + Math.random() * 120));
  }
  return false;
}

// Bir kod kullanımını geri al. used=false ise yalnızca bakiye ayırması kaldırılır.
export async function undoCode(raw, { email, amount, orderId, used }) {
  const code = norm(raw); if (!code) return false;
  return update(code, (c) => {
    const n = { ...c, holds: (c.holds || []).filter((h) => !orderId || h.orderId !== orderId) };
    if (!used) return n;
    n.uses = Math.max(0, (Number(c.uses) || 0) - 1);
    if (c.type === 'gift') {
      const cap = Number(c.value) || Infinity;
      n.balance = Math.min(cap, r2((Number(c.balance) || 0) + (Number(amount) || 0)));
    }
    if (email) n.usedBy = (c.usedBy || []).filter((e) => e !== String(email).toLowerCase());
    return n;
  });
}

export async function removeOrder(id, { revertApp = true } = {}) {
  const o = await orders().get(id, { type: 'json' });
  if (!o) return { ok: false, error: 'not_found' };
  const done = [];
  if (o.code) {
    if (await undoCode(o.code, { email: o.email, amount: o.discount, orderId: o.orderId, used: o.status === 'paid' }))
      done.push(o.status === 'paid' ? `${o.code} kod kullanımı geri alındı` : `${o.code} bakiye ayırması kaldırıldı`);
  }
  if (o.type === 'gift' && o.giftCode) {
    const g = await codes().get(o.giftCode, { type: 'json' });
    if (g && g.gift?.orderId === o.orderId) {
      if (!(Number(g.uses) > 0)) { await codes().delete(o.giftCode); done.push(`${o.giftCode} hediye kodu silindi`); }
      else { await codes().setJSON(o.giftCode, { ...g, active: false }); done.push(`${o.giftCode} kullanılmış olduğu için kapatıldı`); }
    }
  }
  if (revertApp && o.appId) {
    const a = await apps().get(o.appId, { type: 'json' });
    if (a && a.status === 'paid' && a.orderId === o.orderId) {
      const now = new Date().toISOString();
      const { paidAt, paidBy, orderId, ...rest } = a;
      await apps().setJSON(a.id, { ...rest, status: 'approved', history: [...(a.history || []), { at: now, status: 'approved', by: 'panel · ödeme silindi' }] });
      done.push('bağlı başvuru "Onaylandı"ya döndü');
      if (o.partnerAppId) {
        const pa = await apps().get(o.partnerAppId, { type: 'json' });
        if (pa && pa.orderId === o.orderId) { const { paidAt: _p, paidBy: _b, orderId: _o, pairWith: _w, ...r2 } = pa; await apps().setJSON(pa.id, { ...r2, status: 'approved', history: [...(pa.history || []), { at: now, status: 'approved', by: 'panel · ödeme silindi' }] }); done.push('arkadaşın başvurusu da "Onaylandı"ya döndü'); }
      }
    }
  }
  await orders().delete(id);
  return { ok: true, done };
}

export async function removeApp(id) {
  const a = await apps().get(id, { type: 'json' });
  if (!a) return { ok: false, error: 'not_found' };
  const done = [];
  // Bağlı kart ödemeleri
  const { blobs } = await orders().list();
  const linked = (await Promise.all(blobs.map((b) => orders().get(b.key, { type: 'json' })))).filter((o) => o && o.appId === a.id);
  for (const o of linked) { await removeOrder(o.orderId, { revertApp: false }); done.push(`ödeme ${o.orderId} silindi`); }
  // Havale bildiriminde kullanılan kod (kart ödemesinde kod siparişte tutulur)
  if (a.code && ['payment_reported', 'paid'].includes(a.status) && !linked.some((o) => o.code)) {
    if (await undoCode(a.code, { email: a.email, amount: a.discount, used: true })) done.push(`${a.code} kod kullanımı geri alındı`);
  }
  if (a.token) await tokens().delete(a.token).catch(() => {});
  if (a.cv) { await getStore({ name: 'cvs', consistency: 'strong' }).delete(a.cv).catch(() => {}); done.push('CV silindi'); }
  await apps().delete(a.id);
  return { ok: true, done };
}
