import data from '../../../data/programs.json' with { type: 'json' };
export const findProgram = (id) => data.programs.find((p) => p.id === id && typeof p.price === 'number' && p.price > 0);

// Birlikte Gel: iki kişilik kayıt. Programın "pair" (KDV dahil, 2 kişi toplam) fiyatı varsa geçerli.
export const PAIR_LABEL = { tr: 'Birlikte Gel (2 kişi)', en: 'Come Together (2 people)' };
export const pairOf = (p) => (p && typeof p.pair === 'number' && p.pair > 0 ? { ...p, price: p.pair, net: p.pairNet ?? null, isPair: true } : null);
const cleanP = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
// İkinci katılımcının bilgileri; hatalıysa { error } döner.
export function readPartner(x, payerEmail) {
  const m = x || {};
  const name = cleanP(m.name, 100), email = cleanP(m.email, 120).toLowerCase(), phone = cleanP(m.phone, 25);
  if (name.length < 3) return { error: 'p_name' };
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return { error: 'p_email' };
  if (email === String(payerEmail || '').toLowerCase()) return { error: 'p_same' };
  if (phone.replace(/\D/g, '').length < 7) return { error: 'p_phone' };
  return { partner: { name, email, phone } };
}
