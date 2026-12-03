// İndirim kodları: "discount-codes" deposu (anahtar = KOD). Kodlar yönetim panelinden üretilir.
// İndirim her zaman sunucuda hesaplanır; tarayıcıdan gelen tutara güvenilmez.
import { getStore } from '@netlify/blobs';

export const codes = () => getStore({ name: 'discount-codes', consistency: 'strong' });
export const norm = (c) => String(c ?? '').toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 24);
const r2 = (n) => Math.round(n * 100) / 100;
// Kişiye özel kodlar: liste ad soyad, e-posta ya da telefon içerebilir (her satıra bir).
// Ad soyad büyük/küçük harf ve Türkçe karakter farkı gözetmeden karşılaştırılır; telefonlar son 10 haneyle.
const ph = (v) => String(v || '').replace(/\D/g, '').slice(-10);
export const nameKey = (v) => String(v || '').toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g, (c) => ({ ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' }[c])).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z\s]/g, ' ').replace(/\s+/g, ' ').trim();
const entry = (x) => (x.includes('@') ? x.toLowerCase() : /[a-zA-ZçğıöşüÇĞİÖŞÜ]/.test(x) ? 'n:' + nameKey(x) : ph(x));
export const parseList = (raw) => [...new Set(String(raw || '').split(/[\n;]+/).map((x) => x.trim()).filter(Boolean).map(entry).filter((x) => x.length >= 5))].slice(0, 3000);
const listed = (c, email, phone, name) => (c.allow || []).some((x) => (x.startsWith('n:') ? !!name && x === 'n:' + nameKey(name) : x.includes('@') ? x === String(email || '').toLowerCase() : !!ph(phone) && x === ph(phone)));

// Sonuç: { ok:true, code, discount, total, label } ya da { ok:false, reason }
// reason: invalid | inactive | expired | not_started | used_up | program | used_by_you | min_total | need_contact | not_listed
export async function evaluate(raw, program, email, phone, name) {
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
  if (Array.isArray(c.allow) && c.allow.length) {
    if (!email && !phone && !name) return { ok: false, reason: 'need_contact' };
    if (!listed(c, email, phone, name)) return { ok: false, reason: 'not_listed' };
  }
  if (c.onePerPerson && email && (c.usedBy || []).includes(String(email).toLowerCase())) return { ok: false, reason: 'used_by_you' };
  const price = program.price;
  // Hediye çeki: bakiyesi kadar düşer; programın tamamını karşılayabilir (toplam 0 TL olabilir).
  if (c.type === 'gift') {
    const bal = r2(Number(c.balance) || 0);
    if (bal <= 0) return { ok: false, reason: 'used_up' };
    const discount = r2(Math.min(bal, price));
    return { ok: true, code, discount, total: r2(price - discount), gift: true, balance: bal, label: `${bal} TL` };
  }
  let discount = c.type === 'amount' ? Number(c.value) : price * Number(c.value) / 100;
  discount = r2(Math.min(discount, price));
  const total = r2(price - discount);
  if (total < 1) return { ok: false, reason: 'min_total' };
  return { ok: true, code, discount, total, label: c.type === 'amount' ? `${c.value} TL` : `%${c.value}` };
}

// Ödeme tamamlandığında (kart) ya da havale bildiriminde kullanım sayısını artırır.
// Hediye çekinde kullanılan tutar (amount) bakiyeden düşülür.
export async function markUsed(code, email, amount) {
  code = norm(code); if (!code) return;
  const s = codes(); const c = await s.get(code, { type: 'json' }); if (!c) return;
  c.uses = (c.uses || 0) + 1;
  if (c.type === 'gift') c.balance = Math.max(0, r2((Number(c.balance) || 0) - (Number(amount) || 0)));
  if (email) c.usedBy = [...new Set([...(c.usedBy || []), String(email).toLowerCase()])].slice(-2000);
  c.lastUsedAt = new Date().toISOString();
  await s.setJSON(code, c);
}

// Hediye çeki üretimi (ödeme tamamlanınca). Kod: HEDIYE-XXXXXX, 12 ay geçerli, tek kod birden çok kez bakiyesi bitene kadar kullanılabilir.
export async function createGift(o) {
  const s = codes(); const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let code;
  for (let i = 0; i < 8; i++) {
    const rnd = crypto.getRandomValues(new Uint8Array(6));
    code = 'HEDIYE-' + [...rnd].map((x) => A[x % A.length]).join('');
    if (!(await s.get(code))) break;
  }
  const until = new Date(Date.now() + 365 * 864e5).toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' });
  await s.setJSON(code, { code, type: 'gift', value: o.amount, balance: o.amount, active: true, from: null, until, maxUses: 0, onePerPerson: false, programs: [], allow: [], uses: 0, usedBy: [],
    note: `Hediye çeki · ${o.name} → ${o.gift?.to || '-'}`, gift: { orderId: o.orderId, buyer: o.name, buyerEmail: o.email, to: o.gift?.to || '', toEmail: o.gift?.toEmail || '' }, createdAt: new Date().toISOString() });
  return { code, until };
}
