// İndirim kodları: "discount-codes" deposu (anahtar = KOD). Kodlar yönetim panelinden üretilir.
// İndirim her zaman sunucuda hesaplanır; tarayıcıdan gelen tutara güvenilmez.
import { getStore } from '@netlify/blobs';

export const codes = () => getStore({ name: 'discount-codes', consistency: 'strong' });
export const norm = (c) => String(c ?? '').toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 24);
const r2 = (n) => Math.round(n * 100) / 100;

// Sonuç: { ok:true, code, discount, total, label } ya da { ok:false, reason }
// reason: invalid | inactive | expired | not_started | used_up | program | used_by_you | min_total
export async function evaluate(raw, program, email) {
  const code = norm(raw);
  if (code.length < 3) return { ok: false, reason: 'invalid' };
  const c = await codes().get(code, { type: 'json' });
  if (!c) return { ok: false, reason: 'invalid' };
  if (!c.active) return { ok: false, reason: 'inactive' };
  const now = Date.now();
  if (c.from && now < new Date(c.from + 'T00:00:00+03:00').getTime()) return { ok: false, reason: 'not_started' };
  if (c.until && now > new Date(c.until + 'T23:59:59+03:00').getTime()) return { ok: false, reason: 'expired' };
  if (c.maxUses && (c.uses || 0) >= c.maxUses) return { ok: false, reason: 'used_up' };
  if (Array.isArray(c.programs) && c.programs.length && !c.programs.includes(program.id)) return { ok: false, reason: 'program' };
  if (c.onePerPerson && email && (c.usedBy || []).includes(String(email).toLowerCase())) return { ok: false, reason: 'used_by_you' };
  const price = program.price;
  let discount = c.type === 'amount' ? Number(c.value) : price * Number(c.value) / 100;
  discount = r2(Math.min(discount, price));
  const total = r2(price - discount);
  if (total < 1) return { ok: false, reason: 'min_total' };
  return { ok: true, code, discount, total, label: c.type === 'amount' ? `${c.value} TL` : `%${c.value}` };
}

// Ödeme tamamlandığında (kart) ya da havale bildiriminde kullanım sayısını artırır.
export async function markUsed(code, email) {
  code = norm(code); if (!code) return;
  const s = codes(); const c = await s.get(code, { type: 'json' }); if (!c) return;
  c.uses = (c.uses || 0) + 1;
  if (email) c.usedBy = [...new Set([...(c.usedBy || []), String(email).toLowerCase()])].slice(-2000);
  c.lastUsedAt = new Date().toISOString();
  await s.setJSON(code, c);
}
