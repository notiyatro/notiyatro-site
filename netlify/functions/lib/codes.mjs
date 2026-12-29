// İndirim kodları: "discount-codes" deposu (anahtar = KOD). Kodlar yönetim panelinden üretilir.
// İndirim her zaman sunucuda hesaplanır; tarayıcıdan gelen tutara güvenilmez.
import { getStore } from '@netlify/blobs';

export const codes = () => getStore({ name: 'discount-codes', consistency: 'strong' });
// Türkçe harfler (İ, ı, Ş, Ğ, Ü, Ö, Ç) Latin karşılığına çevrilir: "ISC-AİLE" ile "ISC-AILE" aynı koddur.
const TRMAP = { İ: 'I', ı: 'I', Ş: 'S', ş: 'S', Ğ: 'G', ğ: 'G', Ü: 'U', ü: 'U', Ö: 'O', ö: 'O', Ç: 'C', ç: 'C', Â: 'A', â: 'A', Î: 'I', î: 'I', Û: 'U', û: 'U' };
export const norm = (c) => String(c ?? '').replace(/[İıŞşĞğÜüÖöÇçÂâÎîÛû]/g, (x) => TRMAP[x]).toUpperCase().replace(/[–—_\s]/g, (x) => (x === ' ' ? '' : '-')).replace(/[^A-Z0-9-]/g, '').slice(0, 24);
// Eski kayıtlar: Türkçe harf silinerek kaydedilmiş olabilir (ör. "ISC-AİLE" → "ISC-ALE").
const legacy = (c) => String(c ?? '').toUpperCase().replace(/[^A-Z0-9-]/g, '').slice(0, 24);
const r2 = (n) => Math.round(n * 100) / 100;
// Kişiye özel kodlar: liste ad soyad, e-posta ya da telefon içerebilir (her satıra bir).
// Ad soyad büyük/küçük harf ve Türkçe karakter farkı gözetmeden karşılaştırılır; telefonlar son 10 haneyle.
const ph = (v) => String(v || '').replace(/\D/g, '').slice(-10);
export const nameKey = (v) => String(v || '').toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g, (c) => ({ ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' }[c])).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z\s]/g, ' ').replace(/\s+/g, ' ').trim();
// Panelde kayıtlı listeyi tekrar kaydedince "n:" öneki ikiye katlanıyordu (n:n ad soyad); önek ayıklanır (29.12.2026).
const entry = (x) => (x = x.replace(/^(?:n:\s*(?:n\s+)?)+/i, ''), x.includes('@') ? x.toLowerCase() : /[a-zA-ZçğıöşüÇĞİÖŞÜ]/.test(x) ? 'n:' + nameKey(x) : ph(x));
export const parseList = (raw) => [...new Set(String(raw || '').split(/[\n;]+/).map((x) => x.trim()).filter(Boolean).map(entry).filter((x) => x.length >= 5))].slice(0, 3000);
const listed = (c, email, phone, name) => (c.allow || []).map((x) => String(x).replace(/^n:(?:n )+/, 'n:')).some((x) => (x.startsWith('n:') ? !!name && x === 'n:' + nameKey(name) : x.includes('@') ? x === String(email || '').toLowerCase() : !!ph(phone) && x === ph(phone)));

// Sonuç: { ok:true, code, discount, total, label } ya da { ok:false, reason }
// reason: invalid | inactive | expired | not_started | used_up | program | used_by_you | min_total | need_contact | not_listed
export async function evaluate(raw, program, email, phone, name) {
  let code = norm(raw);
  if (code.length < 3) return { ok: false, reason: 'invalid' };
  let c = await codes().get(code, { type: 'json' });
  if (!c && legacy(raw) !== code && legacy(raw).length >= 3) { const l = legacy(raw); c = await codes().get(l, { type: 'json' }); if (c) code = l; }
  if (!c) return { ok: false, reason: 'invalid' };
  if (!c.active) return { ok: false, reason: 'inactive' };
  const now = Date.now();
  if (c.from && now < new Date(c.from + 'T00:00:00+03:00').getTime()) return { ok: false, reason: 'not_started' };
  if (c.until && now > new Date(c.until + 'T23:59:59+03:00').getTime()) return { ok: false, reason: 'expired' };
  if (c.maxUses && (c.uses || 0) >= c.maxUses) return { ok: false, reason: 'used_up' };
  if (Array.isArray(c.programs) && c.programs.length && !c.programs.includes(program.id)) return { ok: false, reason: 'program' };
  if (Array.isArray(c.types) && c.types.length && !c.types.includes(program.type || 'atolye')) return { ok: false, reason: 'program' };
  // Kişiye bağlı avantaj kodları (Ankara ikilisi, Kamp → GITIS): liste boşken herkese açık DEĞİLDİR (29.12.2026).
  const perkCode = !!c.perk || norm(code) === ISC_GITIS_CODE;
  if ((Array.isArray(c.allow) && c.allow.length) || perkCode) {
    if (!email && !phone && !name) return { ok: false, reason: 'need_contact' };
    if (!listed(c, email, phone, name) && !(c.perk === 'ankara' && await ankaraEligible(code, c, email, phone, name))) return { ok: false, reason: 'not_listed' };
  }
  if (c.onePerPerson && email && (c.usedBy || []).includes(String(email).toLowerCase())) return { ok: false, reason: 'used_by_you' };
  const price = program.price;
  // Üyelik kartı (Premium/Stage Pass) kodu: kapsadığı programlarda ücretin tamamı düşer (0 TL, kart gerekmez).
  // Kapsam: passTypes (ör. tüm atölyeler) + passPrograms (ör. tek bir kış kampı). Her program kişi başı bir kez.
  if (c.type === 'pass') {
    const okProg = (c.passTypes || []).includes(program.type || 'atolye') || (c.passPrograms || []).includes(program.id);
    if (!okProg || program.isPair) return { ok: false, reason: 'program' };
    if ((c.passUsed || []).includes(program.id)) return { ok: false, reason: 'used_by_you' };
    return { ok: true, code, discount: r2(price), total: 0, pass: true, label: c.passLabel || 'Üyelik kartı' };
  }
  // Hediye çeki: bakiyesi kadar düşer; programın tamamını karşılayabilir (toplam 0 TL olabilir).
  if (c.type === 'gift') {
    const bal = available(c);
    if (bal <= 0) return { ok: false, reason: 'used_up' };
    const discount = r2(Math.min(bal, price));
    return { ok: true, code, discount, total: r2(price - discount), gift: true, noBank: !!c.noBank, balance: bal, label: `${bal} TL` };
  }
  let discount = c.type === 'amount' ? Number(c.value) : price * Number(c.value) / 100;
  // Üst sınır (cap): elle tanımlanan kodlarda uygulanır.
  // Hediye çarkı kodlarında üst sınır 15.12.2026'da kaldırıldı (önceden verilmiş kodlar dahil).
  if (Number(c.cap) > 0 && !c.wheel) discount = Math.min(discount, Number(c.cap));
  discount = r2(Math.min(discount, price));
  const total = r2(price - discount);
  if (total < 1) return { ok: false, reason: 'min_total' };
  return { ok: true, code, discount, total, noBank: !!c.noBank, label: c.type === 'amount' ? `${c.value} TL` : `%${c.value}` };
}

// Hediye çeki bakiyesi aynı anda iki ödemede harcanmasın diye ödeme başlarken bakiye 30 dakikalığına
// "ayrılır" (hold). Ödeme onaylanınca ayrılan tutar bakiyeden düşer, başarısız olursa ayrılan tutar serbest kalır.
// Süresi dolan ayırmalar kendiliğinden geçersiz olur. Yazmalar koşullu (etag) yapılır, çakışmada yeniden denenir.
const HOLD_MS = 30 * 60 * 1000;
const liveHolds = (c, except) => (c.holds || []).filter((h) => Date.now() - new Date(h.at).getTime() < HOLD_MS && h.orderId !== except);
export const available = (c, except) => r2((Number(c.balance) || 0) - liveHolds(c, except).reduce((a, h) => a + (Number(h.amount) || 0), 0));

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

export async function holdGift(raw, orderId, amount) {
  const code = norm(raw);
  return update(code, (c) => {
    if (c.type !== 'gift') return c;
    if (available(c, orderId) < amount) return false;
    return { ...c, holds: [...liveHolds(c, orderId), { orderId, amount: r2(amount), at: new Date().toISOString() }] };
  });
}

export async function releaseGift(raw, orderId) {
  const code = norm(raw); if (!code) return;
  await update(code, (c) => (c.type === 'gift' ? { ...c, holds: liveHolds(c, orderId) } : false));
}

// Ödeme tamamlandığında (kart) ya da havale bildiriminde kullanım sayısını artırır.
// Hediye çekinde kullanılan tutar (amount) bakiyeden düşülür ve varsa o siparişin ayırması kaldırılır.
export async function markUsed(raw, email, amount, orderId, programId) {
  const code = norm(raw); if (!code) return;
  await update(code, (c) => {
    const n = { ...c, uses: (c.uses || 0) + 1, lastUsedAt: new Date().toISOString() };
    if (c.type === 'pass' && programId) n.passUsed = [...new Set([...(c.passUsed || []), programId])];
    if (c.type === 'gift') { n.balance = Math.max(0, r2((Number(c.balance) || 0) - (Number(amount) || 0))); n.holds = liveHolds(c, orderId); }
    if (email) n.usedBy = [...new Set([...(c.usedBy || []), String(email).toLowerCase()])].slice(-2000);
    return n;
  });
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

// Kamp → GITIS: ISC Winter Edition kaydı kesinleşen herkes GITIS atölyesinde %50 indirim kodunu kullanabilir.
// Katılımcı kod yazmaz: GITIS ödeme sayfası bu kodu başvurudaki e-posta/telefon/ad ile sessizce dener; eşleşirse %50 kendiliğinden uygulanır.
export const ISC_GITIS_CODE = 'KAMP-GITIS50';
export async function addIscPerk(...people) {
  const ent = parseList(people.flatMap((x) => [x && x.email, x && x.phone, x && x.name]).filter(Boolean).join('\n'));
  if (!ent.length) return false;
  return update(ISC_GITIS_CODE, (c) => {
    const allow = [...new Set([...(c.allow || []), ...ent])];
    return allow.length === (c.allow || []).length ? false : { ...c, allow };
  });
}

// 24.12.2026 (Serkan): "Ankara ikilisi". David Glass (3–4 Nisan 2027) ve Konstantinos Moraitis (8–9 Mayıs 2027)
// atölyeleri birbirine bağlı: birine katılan (ödemesi tamamlanan), Ankara'daki diğer atölyede %50 indirim alır.
// Kod, diğer atölyenin ödeme sayfasında kişiye otomatik uygulanır; kişi listesi ödeme anında dolar,
// daha önce ödeme yapmış olanlar ise ilk denemede kayıtlardan bulunup listeye eklenir.
export const ANKARA_OTHER = { 'glass-2027-03': 'moraitis-2027-05', 'moraitis-2027-05': 'glass-2027-03' };
export const ANKARA_CODE = { 'glass-2027-03': 'ANKARA-GLASS50', 'moraitis-2027-05': 'ANKARA-MORAITIS50' }; // kod: geçerli olduğu atölye
const ANKARA_NAME = { 'glass-2027-03': 'David Glass', 'moraitis-2027-05': 'Konstantinos Moraitis' };
async function ensureAnkara(target) {
  const code = ANKARA_CODE[target];
  const from = ANKARA_OTHER[target];
  await codes().setJSON(code, { code, type: 'percent', value: 50, active: true, from: null, until: null, maxUses: 0, onePerPerson: true, programs: [target], types: [], allow: [], uses: 0, usedBy: [],
    perk: 'ankara', perkFrom: from, note: `Ankara ikilisi: ${ANKARA_NAME[from]} katılımcılarına ${ANKARA_NAME[target]} atölyesinde %50 (otomatik)`, createdAt: new Date().toISOString() }, { onlyIfNew: true }).catch(() => {});
  return code;
}
const peopleOf = (people) => parseList(people.flatMap((x) => [x && x.email, x && x.phone, x && x.name]).filter(Boolean).join('\n'));
export async function addAnkaraPerk(programId, ...people) {
  const target = ANKARA_OTHER[programId];
  if (!target) return false;
  const ent = peopleOf(people);
  if (!ent.length) return false;
  const code = await ensureAnkara(target);
  return update(code, (c) => {
    const allow = [...new Set([...(c.allow || []), ...ent])];
    return allow.length === (c.allow || []).length ? false : { ...c, allow };
  });
}
// Ödemesi tamamlanmış başvuru ya da sipariş var mı (kaynak atölye)? Varsa kişi listeye eklenir.
async function ankaraEligible(code, c, email, phone, name) {
  const from = c.perkFrom; if (!from) return false;
  const e = String(email || '').trim().toLowerCase();
  const p = String(phone || '').replace(/\D/g, '').slice(-10);
  const nk = name ? nameKey(name) : '';
  const hit = (x) => x && ((e && String(x.email || '').toLowerCase() === e) || (p.length >= 10 && String(x.phone || '').replace(/\D/g, '').slice(-10) === p));
  const scan = async (store, ok) => {
    const s = getStore({ name: store, consistency: 'strong' });
    const { blobs } = await s.list();
    for (const b of blobs) {
      const x = await s.get(b.key, { type: 'json' }).catch(() => null);
      if (!x || x.programId !== from || !ok(x)) continue;
      if (hit(x) || hit(x.partner)) return true;
    }
    return false;
  };
  const found = await scan('applications', (a) => a.status === 'paid').catch(() => false) || await scan('orders', (o) => o.status === 'paid').catch(() => false);
  if (found) await update(code, (cur) => { const allow = [...new Set([...(cur.allow || []), ...peopleOf([{ email, phone, name }])])]; return { ...cur, allow }; }).catch(() => {});
  return found;
}
export async function ensureAnkaraCodes() { await ensureAnkara('glass-2027-03'); await ensureAnkara('moraitis-2027-05'); }
