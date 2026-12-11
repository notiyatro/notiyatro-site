// Bilet paylaşımı: WhatsApp'tan gelen ücretsiz bilet paylaşımlarının kaydı, doğrulaması ve kanal metni.
// Kayıtlar "whatsapp" deposunda ticket/<id> anahtarıyla tutulur. E-posta gönderilmez; her şey otomatik.
// Kanala otomatik paylaşım için (isteğe bağlı) WHAPI_TOKEN + WA_CHANNEL_ID tanımlanır; yoksa metin panelde hazır bekler.
import crypto from 'node:crypto';
import { waStore } from './wa.mjs';

export const tKey = (id) => `ticket/${id}`;
export async function saveTicket(t) { t.updatedAt = new Date().toISOString(); await waStore().setJSON(tKey(t.id), t); return t; }
export async function getTicket(id) { return waStore().get(tKey(id), { type: 'json' }).catch(() => null); }
export async function listTickets() {
  const { blobs } = await waStore().list({ prefix: 'ticket/' });
  const out = await Promise.all(blobs.map((b) => waStore().get(b.key, { type: 'json' }).catch(() => null)));
  return out.filter(Boolean).sort((a, b) => (a.createdAt < b.createdAt ? 1 : -1));
}
export async function latestTicketOf(waid) {
  const all = await listTickets();
  return all.find((t) => t.waid === waid && t.status !== 'done' && t.status !== 'rejected') || null;
}
export const newTicket = (waid, name, text) => ({ id: `T${Date.now().toString(36).toUpperCase()}${crypto.randomBytes(2).toString('hex').toUpperCase()}`, waid, name: name || '', raw: String(text || '').slice(0, 2000), status: 'checking', createdAt: new Date().toISOString() });

// Kanal paylaşım metni (marka şablonu, kalın başlıklar)
export function postText(t) {
  const f = t.fields || {};
  const L = [`🎟️ *BİLET PAYLAŞIMI*`, ''];
  if (f.event) L.push(`*Etkinlik:* ${f.event}`);
  if (f.when) L.push(`*Tarih ve saat:* ${f.when}`);
  if (f.venue) L.push(`*Mekân:* ${f.venue}`);
  if (f.count) L.push(`*Ücretsiz bilet:* ${f.count}`);
  if (f.how) L.push(`*Biletler için:* ${f.how}`);
  if (f.note) L.push(`*Not:* ${f.note}`);
  L.push('', '_Ücretsiz paylaşımdır. NO Tiyatro yalnızca duyurur; biletlerin verilmesinden paylaşan kişi sorumludur._');
  return L.join('\n');
}

// Doğrulama: Claude + web araması ile etkinliğin gerçekten var olduğunu (Biletix, Passo, Bubilet, tiyatrolar.com.tr,
// mekânın kendi sitesi) kontrol eder ve formu alanlara ayırır. Dönüş: { ok, found, fields, source, reason }
export async function verifyTicket(raw) {
  if (!process.env.ANTHROPIC_API_KEY) return { ok: false, reason: 'no_key' };
  const today = new Date().toLocaleDateString('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', year: 'numeric' });
  const prompt = `Bugün ${today}. Biri NO Tiyatro'nun WhatsApp kanalında ücretsiz bilet paylaşmak için şu mesajı gönderdi:\n\n"""${raw}"""\n\n` +
    `1) Mesajdan şu alanları çıkar: event (oyun/etkinlik adı), when (tarih ve saat, olduğu gibi), venue (mekân ve şehir), count (bilet adedi), how (biletleri almak için ne yapılmalı), note (varsa kısa not).\n` +
    `2) Web'de ara ve bu etkinliğin bu tarihte bu mekânda gerçekten olduğunu doğrula. Öncelik: biletix.com, passo.com.tr, bubilet.com.tr, tiyatrolar.com.tr, mobilet, biletinial, mekânın ya da topluluğun resmî sitesi/sosyal hesabı.\n` +
    `3) Tarih geçmişse found=false. Emin değilsen found=false.\n` +
    `Yalnızca şu JSON'u yaz, başka hiçbir şey yazma:\n{"found":true|false,"fields":{"event":"","when":"","venue":"","count":"","how":"","note":""},"source":"doğrulayan sayfanın adresi ya da boş","reason":"kısa Türkçe açıklama"}`;
  const ctrl = new AbortController(); const tm = setTimeout(() => ctrl.abort(), 120000);
  try {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST', signal: ctrl.signal,
      headers: { 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({ model: process.env.TICKET_MODEL || 'claude-sonnet-5-5', max_tokens: 1500, tools: [{ type: 'web_search_20250305', name: 'web_search', max_uses: 5 }], messages: [{ role: 'user', content: prompt }] }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) return { ok: false, reason: `api ${r.status} ${d.error?.message || ''}` };
    const text = (d.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('');
    const m = text.match(/\{[\s\S]*\}/);
    if (!m) return { ok: false, reason: 'no_json' };
    const j = JSON.parse(m[0]);
    const clean = (v, n) => String(v ?? '').replace(/[*_~`]/g, '').trim().slice(0, n);
    const f = j.fields || {};
    return { ok: true, found: j.found === true, source: clean(j.source, 300), reason: clean(j.reason, 300),
      fields: { event: clean(f.event, 120), when: clean(f.when, 80), venue: clean(f.venue, 120), count: clean(f.count, 30), how: clean(f.how, 160), note: clean(f.note, 160) } };
  } catch (e) { return { ok: false, reason: e.name }; } finally { clearTimeout(tm); }
}

// İsteğe bağlı kanal bağlantısı (Whapi.Cloud). Tanımlı değilse false döner, metin panelde bekler.
export const channelReady = () => !!(process.env.WHAPI_TOKEN && process.env.WA_CHANNEL_ID);
async function whapi(path, body) {
  const r = await fetch(`https://gate.whapi.cloud${path}`, { method: 'POST', headers: { authorization: `Bearer ${process.env.WHAPI_TOKEN}`, 'content-type': 'application/json', accept: 'application/json' }, body: JSON.stringify(body) });
  const d = await r.json().catch(() => ({}));
  return { ok: r.ok, d };
}
export async function postToChannel(text) {
  if (!channelReady()) return { ok: false, reason: 'not_configured' };
  const r = await whapi('/messages/text', { to: process.env.WA_CHANNEL_ID, body: text });
  return { ok: r.ok, id: r.d?.message?.id || r.d?.id || null };
}
// Biletler bitti: kanaldaki paylaşımın altına ❌ ile "biletler bitti" yanıtı
export async function markChannelDone(t) {
  if (!channelReady() || !t.channelMsgId) return { ok: false, reason: 'not_configured' };
  const r = await whapi('/messages/text', { to: process.env.WA_CHANNEL_ID, body: `❌ *Biletler bitti:* ${t.fields?.event || ''}`, quoted: t.channelMsgId });
  return { ok: r.ok };
}
