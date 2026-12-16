// EmailOctopus bağlantısı (bülten gönderim aracı).
// Netlify ortam değişkenleri: EMAILOCTOPUS_API_KEY ve EMAILOCTOPUS_LIST_ID. Ayar yoksa sessizce atlanır.
// Kural: biri EmailOctopus'tan abonelikten çıktıysa toplu aktarım onu asla geri eklemez (yalnızca "oluştur" çağrısı).
// Yalnızca kişi sitede bülten onayına kendisi bastığında durumu "subscribed" yapılır.
const BASE = 'https://api.emailoctopus.com';
export const octopusReady = () => !!(process.env.EMAILOCTOPUS_API_KEY && process.env.EMAILOCTOPUS_LIST_ID);
const url = () => `${BASE}/lists/${encodeURIComponent(process.env.EMAILOCTOPUS_LIST_ID)}/contacts`;
const headers = () => ({ Authorization: `Bearer ${process.env.EMAILOCTOPUS_API_KEY}`, 'Content-Type': 'application/json' });
const slug = (x) => String(x).toLocaleLowerCase('tr').replace(/[çğıöşü]/g, (c) => ({ ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u' }[c])).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const first = (n) => String(n || '').trim().split(/\s+/)[0] || null;

async function call(method, body) {
  const ctrl = new AbortController(); const t = setTimeout(() => ctrl.abort(), 8000);
  try {
    const r = await fetch(url(), { method, headers: headers(), body: JSON.stringify(body), signal: ctrl.signal });
    if (r.status >= 400 && r.status !== 409) { try { console.error('emailoctopus', method, r.status, (await r.text()).slice(0, 300)); } catch {} }
    return r.status;
  } catch (e) { console.error('emailoctopus', method, e.message); return 0; }
  finally { clearTimeout(t); }
}

// Kişi sitede onayladı: varsa güncelle, yoksa oluştur, durumu "subscribed".
export async function octopusSubscribe(email, name, lang, source) {
  if (!octopusReady()) return 'off';
  const s = await call('PUT', { email_address: email, fields: { FirstName: first(name) }, tags: { [`dil-${lang || 'tr'}`]: true, [slug(source || 'site')]: true }, status: 'subscribed' });
  return s === 200 ? 'ok' : `error ${s}`;
}

// Kişi sitedeki bağlantıyla abonelikten çıktı.
export async function octopusUnsubscribe(email) {
  if (!octopusReady()) return 'off';
  const s = await call('PUT', { email_address: email, status: 'unsubscribed' });
  return s === 200 ? 'ok' : `error ${s}`;
}

// Toplu aktarım: yalnızca listede olmayanları ekler; var olanlara (abonelikten çıkmış olanlar dahil) dokunmaz.
export async function octopusAdd(email, name, lang, sources) {
  if (!octopusReady()) return 'off';
  const s = await call('POST', { email_address: email, fields: { FirstName: first(name) }, tags: [`dil-${lang || 'tr'}`, ...sources.map(slug)], status: 'subscribed' });
  return s === 200 || s === 201 ? 'added' : s === 409 ? 'exists' : `error ${s}`;
}
