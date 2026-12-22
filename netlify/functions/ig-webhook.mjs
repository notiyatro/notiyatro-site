// Instagram: yorumda anahtar kelime ("liste", "kamp", "hediye"…) yazana DM'den bağlantı (Private Reply) ve
// yoruma kısa herkese açık yanıt. Meta'nın resmî Instagram API'si, Facebook "birleşik giriş" (Graph API) ile.
// Netlify'da: IG_TOKEN (sistem kullanıcısı / sayfa erişim anahtarı), IG_USER_ID (Instagram işletme hesabı kimliği),
// IG_PAGE_ID (bağlı Facebook sayfası; özel yanıt bu kimlikten gönderilir), IG_APP_SECRET, IG_VERIFY_TOKEN.
// Instagram Login'li eski kurulum için IG_GRAPH=https://graph.instagram.com/v24.0 verilebilir.
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';

// Instagram kullanıcı anahtarı (IGAA…) graph.instagram.com'da, sayfa / sistem kullanıcısı anahtarı graph.facebook.com'da çalışır.
const igToken = () => String(process.env.IG_TOKEN || '').startsWith('IG');
const G = process.env.IG_GRAPH || (igToken() ? 'https://graph.instagram.com/v24.0' : 'https://graph.facebook.com/v24.0');
const store = () => getStore({ name: 'instagram', consistency: 'strong' });
const norm = (s) => String(s || '').toLocaleLowerCase('tr').replace(/[çğıöşü]/g, (c) => ({ ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u' }[c])).replace(/[^a-z0-9\s]/g, ' ');
const utm = (path, kw) => `https://notiyatro.com${path}${path.includes('?') ? '&' : '?'}utm_source=instagram&utm_medium=dm&utm_campaign=${kw}`;

// Anahtar kelime → DM metni (yeni kelime eklemek için buraya bir satır yeterli)
export const KEYWORDS = {
  liste: { url: '/hazirlik/', dm: (u) => `Merhaba! 🎟️ İstediğin *Seçmelere Hazırlık Kontrol Listesi* burada:\n\n${u}\n\nE-posta adresini bırakman yeterli, liste hemen gelen kutuna düşüyor. Sahnede görüşmek üzere!\n\n*NO Tiyatro*` },
  kamp: { url: '/program/isc-winter-2027/', dm: (u) => `Merhaba! ❄️ *International Stage Camp — Winter Edition* tüm ayrıntılarıyla burada:\n\n${u}\n\nKontenjan sınırlı; aklına takılan her şeyi buradan sorabilirsin.\n\n*NO Tiyatro*` },
  rehber: { url: '/yapay-zeka-rehberi/', reply: 'Rehberin bağlantısını mesaj olarak gönderdik. Göremezseniz mesaj isteklerinize bakabilirsiniz.', dm: (u) => `Merhaba, ilginiz için teşekkür ederiz. Oyuncunun Yapay Zeka Rehberi'ni buradan ücretsiz alabilirsiniz:\n\n${u}\n\nSevgiyle,\nNO Tiyatro` },
  hediye: { url: '/hediye/', dm: (u) => `Merhaba! 🎁 Sevdiğin birine bir atölye hediye etmek için:\n\n${u}\n\nHediye çeki anında e-postayla gönderilir.\n\n*NO Tiyatro*` },
};
const PUBLIC_REPLY = ['DM\'den gönderdik ✨', 'Mesaj kutuna bak, gönderdik ✨', 'Gönderdik, DM\'ine bak 🎟️'];

function validSig(req, raw) {
  const sec = process.env.IG_APP_SECRET; if (!sec) return false;
  const got = (req.headers.get('x-hub-signature-256') || '').replace(/^sha256=/, '');
  const want = crypto.createHmac('sha256', sec).update(raw).digest('hex');
  return got.length === want.length && crypto.timingSafeEqual(Buffer.from(got), Buffer.from(want));
}
const api = (path, body) => fetch(`${G}${path}`, { method: 'POST', headers: { 'content-type': 'application/json', authorization: `Bearer ${process.env.IG_TOKEN}` }, body: JSON.stringify(body) }).then(async (r) => ({ ok: r.ok, d: await r.json().catch(() => ({})) }));

async function onComment(v) {
  const me = process.env.IG_USER_ID;
  if (!v || !v.id || (v.from && String(v.from.id) === String(me))) return; // kendi yanıtlarımız
  const words = norm(v.text).split(/\s+/);
  const kw = Object.keys(KEYWORDS).find((k) => words.includes(k));
  if (!kw) return;
  const seen = `c/${v.id}`;
  if (await store().get(seen)) return;
  await store().set(seen, '1');
  const k = KEYWORDS[kw];
  const dm = await api(`/${(!igToken() && process.env.IG_PAGE_ID) || me}/messages`, { recipient: { comment_id: v.id }, message: { text: k.dm(utm(k.url, kw)) } });
  if (dm.ok) await api(`/${v.id}/replies`, { message: k.reply || PUBLIC_REPLY[Math.floor(Math.random() * PUBLIC_REPLY.length)] });
  const day = new Date().toISOString().slice(0, 10);
  const ck = `n/${day}/${kw}`; await store().set(ck, String((Number(await store().get(ck)) || 0) + 1));
  if (!dm.ok) console.error('ig private reply', kw, JSON.stringify(dm.d).slice(0, 300));
}

export default async (req, context) => {
  const url = new URL(req.url);
  if (req.method === 'GET') {
    const want = process.env.IG_VERIFY_TOKEN || '';
    if (want && url.searchParams.get('hub.mode') === 'subscribe' && url.searchParams.get('hub.verify_token') === want) return new Response(url.searchParams.get('hub.challenge') || '', { status: 200 });
    return new Response('forbidden', { status: 403 });
  }
  const raw = await req.text();
  if (!validSig(req, raw)) return new Response('signature', { status: 401 });
  let body; try { body = JSON.parse(raw); } catch { return new Response('bad', { status: 400 }); }
  const work = (async () => { for (const e of body.entry || []) for (const ch of e.changes || []) if (ch.field === 'comments' || ch.field === 'live_comments') await onComment(ch.value).catch((x) => console.error('ig', x)); })();
  if (context && typeof context.waitUntil === 'function') context.waitUntil(work); else await work;
  return new Response('ok');
};
export const config = { path: '/api/ig/webhook' };
