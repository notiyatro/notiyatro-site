// Fatura (e-Arşiv / e-Fatura) bilgileri: ödeme sırasında alınır, siparişe/başvuruya yazılır.
// Kurumsal alıcı e-Fatura mükellefiyse e-Fatura, değilse e-Arşiv düzenlenir (GİB kuralı);
// Fatura, ödemeyi yapan / hizmeti satın alan adına kesilir (katılımcı olmak zorunda değil):
// 18 yaş altı için veli adına, kurumsal için şirket adına; açıklamada program + katılımcı adı yazılır.
// bu ayrım fatura kesilirken entegratör (eLogo) üzerinden mükellef sorgusuyla yapılır.
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
export const tcOk = (v) => { if (!/^[1-9][0-9]{10}$/.test(v)) return false; const d = [...v].map(Number); return ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10 === d[9] && d.slice(0, 10).reduce((a, x) => a + x, 0) % 10 === d[10]; };
export const vknOk = (v) => { if (!/^[0-9]{10}$/.test(v)) return false; const d = [...v].map(Number); let s = 0; for (let i = 0; i < 9; i++) { const t = (d[i] + 9 - i) % 10; let q = (t * 2 ** (9 - i)) % 9; if (t !== 0 && q === 0) q = 9; s += q; } return (10 - (s % 10)) % 10 === d[9]; };

// Döner: { inv } ya da { error: 'inv_<alan>' }. Bilgi hiç gelmediyse { inv: null } (eski sayfalar için).
export function readInvoice(raw, fallbackName = '') {
  if (!raw || typeof raw !== 'object') return { inv: null };
  const type = raw.type === 'corp' ? 'corp' : 'ind';
  const inv = { type, address: clean(raw.address, 300), district: clean(raw.district, 60), city: clean(raw.city, 60), country: clean(raw.country, 60) || 'Türkiye', countryCode: /^[A-Z]{2}$/.test(raw.countryCode) ? raw.countryCode : 'TR' };
  if (type === 'ind') {
    inv.name = clean(raw.name, 120) || clean(fallbackName, 120);
    inv.foreign = raw.foreign === true;
    inv.tckn = inv.foreign ? '' : clean(raw.tckn, 11).replace(/\D/g, '');
    if (inv.name.length < 3) return { error: 'inv_name' };
    if (!inv.foreign && !tcOk(inv.tckn)) return { error: 'inv_tckn' };
  } else {
    inv.title = clean(raw.title, 200);
    inv.vkn = clean(raw.vkn, 11).replace(/\D/g, '');
    inv.office = clean(raw.office, 80);
    if (inv.title.length < 2) return { error: 'inv_title' };
    if (!(vknOk(inv.vkn) || tcOk(inv.vkn))) return { error: 'inv_vkn' };
    if (inv.office.length < 2) return { error: 'inv_office' };
  }
  if (inv.address.length < 8) return { error: 'inv_addr' };
  if (inv.countryCode === 'TR' && inv.district.length < 2) return { error: 'inv_dist' };
  if (inv.city.length < 2) return { error: 'inv_city' };
  return { inv };
}

// Panelde ve e-postalarda tek satır özet
export const invoiceLine = (inv) => !inv ? '' : (inv.type === 'corp'
  ? `${inv.title} · VKN ${inv.vkn} · ${inv.office} VD`
  : `${inv.name} · ${inv.foreign ? 'Yabancı uyruklu' : 'TCKN ' + inv.tckn}`) + ` · ${inv.address}, ${[inv.district, inv.city].filter(Boolean).join('/')}, ${inv.country}`;
