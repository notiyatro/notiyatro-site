// 18 yaş altı katılımcılar: yaş hesabı ve veli (yasal temsilci) bilgileri.
const cl = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
export const RELATIONS = ['anne', 'baba', 'vasi', 'diger'];
export const REL_TR = { anne: 'Anne', baba: 'Baba', vasi: 'Yasal vasi', diger: 'Diğer yasal temsilci' };

// Programın başladığı gün itibarıyla yaş (başlangıç yoksa bugün).
export function ageAt(birth, onDate) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(birth || ''); if (!m) return null;
  const d = onDate ? new Date(`${onDate}T12:00:00Z`) : new Date();
  if (Number.isNaN(d.getTime())) return null;
  let a = d.getUTCFullYear() - +m[1];
  if (d.getUTCMonth() + 1 < +m[2] || (d.getUTCMonth() + 1 === +m[2] && d.getUTCDate() < +m[3])) a--;
  return a;
}

// Veli bilgilerini doğrular. Döner { guardian } ya da { error: 'g_name' | 'g_relation' | 'g_phone' | 'g_email' }
export function readGuardian(g, { needEmail = true } = {}) {
  const x = g || {};
  const name = cl(x.name, 100), relation = cl(x.relation, 10), phone = cl(x.phone, 25), email = cl(x.email, 120).toLowerCase();
  if (name.length < 3) return { error: 'g_name' };
  if (!RELATIONS.includes(relation)) return { error: 'g_relation' };
  if (phone.replace(/\D/g, '').length < 7) return { error: 'g_phone' };
  if ((needEmail || email) && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return { error: 'g_email' };
  const hon = ['Bey', 'Hanım'].includes(x.hon) ? x.hon : '';
  return { guardian: { name, relation, phone, email, hon } };
}

// Sözleşme onayının kaydı (kim, ne zaman, hangi IP'den).
export const consentRecord = (req, by, name) => ({
  by, name: name || null, at: new Date().toISOString(),
  ip: req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || null,
});
