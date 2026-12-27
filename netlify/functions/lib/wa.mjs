// WhatsApp mesajlaşma: sohbet kaydı, mesaj gönderme, webhook doğrulama.
// İki bağlantı yolu desteklenir:
//  1) 360dialog (mevcut WhatsApp Business numarası, "coexistence"): Netlify'da yalnızca WA_360_KEY (360dialog API anahtarı).
//     Webhook adresi yönetim panelindeki "Bağlantıyı kur" düğmesiyle 360dialog'a kaydedilir; gelen istekler gizli bir başlıkla doğrulanır.
//  2) Doğrudan Meta Cloud API: WA_TOKEN, WA_PHONE_ID, WA_APP_SECRET, WA_VERIFY_TOKEN (isteğe bağlı WA_API_VERSION).
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';

export const waStore = () => getStore({ name: 'whatsapp', consistency: 'strong' });
export const via360 = () => !!process.env.WA_360_KEY;
export const waReady = () => via360() || !!(process.env.WA_TOKEN && process.env.WA_PHONE_ID);
const D360 = 'https://waba-v2.360dialog.io';
// 360dialog webhook'u için gizli başlık değeri: API anahtarından türetilir, ayrıca bir anahtar girmek gerekmez.
export const hookSecret = () => process.env.WA_360_KEY ? crypto.createHmac('sha256', process.env.WA_360_KEY).update('notiyatro-webhook').digest('hex').slice(0, 40) : '';
export function validHook(req, raw) {
  if (via360()) {
    const got = String(req.headers.get('x-no-hook') || '');
    const want = hookSecret();
    return got.length === want.length && crypto.timingSafeEqual(Buffer.from(got), Buffer.from(want));
  }
  return validSignature(raw, req.headers.get('x-hub-signature-256'));
}
export async function setup360Webhook(url) {
  const r = await fetch(`${D360}/v1/configs/webhook`, { method: 'POST', headers: { 'D360-API-KEY': process.env.WA_360_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ url, headers: { 'X-NO-Hook': hookSecret() } }) });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) console.error('360 webhook setup failed', r.status, JSON.stringify(d).slice(0, 300));
  return { ok: r.ok, status: r.status, detail: r.ok ? '' : (d.meta?.developer_message || d.error?.message || JSON.stringify(d).slice(0, 200)) };
}
const VER = () => process.env.WA_API_VERSION || 'v23.0';
const MAX_MSGS = 300;

export const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

// Telefon numarasını WhatsApp biçimine çevirir: 0555 123 45 67 -> 905551234567
export function waId(phone) {
  let d = String(phone || '').replace(/\D/g, '');
  if (d.startsWith('00')) d = d.slice(2);
  if (d.length === 11 && d.startsWith('0')) d = '90' + d.slice(1);
  if (d.length === 10 && d.startsWith('5')) d = '90' + d;
  return /^\d{8,15}$/.test(d) ? d : '';
}

export function validSignature(raw, header) {
  const secret = process.env.WA_APP_SECRET || '';
  if (!secret || !header || !header.startsWith('sha256=')) return false;
  const want = crypto.createHmac('sha256', secret).update(raw).digest();
  let got; try { got = Buffer.from(header.slice(7), 'hex'); } catch { return false; }
  return got.length === want.length && crypto.timingSafeEqual(got, want);
}

// Kullanıcı kimliği: telefon numarası (yalnızca rakam) ya da kullanıcı adı açan kişiler için Meta'nın BSUID'si (ör. TR.1A2B...).
export const userKey = (v) => { const t = String(v ?? '').trim(); if (!t || t === 'undefined' || t === 'null') return ''; return /^\+?[\d\s()-]+$/.test(t) ? t.replace(/\D/g, '') : t.replace(/[^A-Za-z0-9._-]/g, '').slice(0, 80); };
const isPhone = (id) => /^\d+$/.test(String(id));
const to = (id) => (isPhone(id) ? { to: String(id) } : { recipient: String(id) });
const chatKey = (id) => `chat/${id}`;
export async function getChat(id) { const c = (await waStore().get(chatKey(id), { type: 'json' })) || null; if (c && !c.waid) c.waid = String(id); return c; }
export async function saveChat(c) { await waStore().setJSON(chatKey(c.waid), c); await touchIndex(c.waid, chatSummary(c)); }

// Panel hızlı açılsın diye tüm sohbetlerin özeti tek bir "index" kaydında tutulur.
// Yazmalar koşullu (etag) yapılır; çakışmada yeniden denenir. Index 15 dakikada bir baştan kurulur.
export const chatSummary = (c) => ({ waid: c.waid, name: c.name || '', lastAt: c.lastAt || null, lastText: String(c.lastText || '').slice(0, 140), lastDir: c.lastDir || null, unread: c.unread || 0,
  botOff: !!c.botOff, pausedUntil: c.pausedUntil || null, handoff: !!c.handoff, teamQ: !!c.teamQ, ticket: c.ticket || null, optOut: !!c.optOut, lastInAt: c.lastInAt || null });
export async function touchIndex(waid, sum) {
  const st = waStore();
  for (let i = 0; i < 5; i++) {
    const r = await st.getWithMetadata('index', { type: 'json' });
    if (!r || !r.data) return; // henüz kurulmadı; panel ilk açılışta kurar
    const idx = r.data; idx.chats = idx.chats || {};
    if (sum === null) { if (!(waid in idx.chats)) return; delete idx.chats[waid]; }
    else { if (JSON.stringify(idx.chats[waid]) === JSON.stringify(sum)) return; idx.chats[waid] = sum; }
    const w = await st.setJSON('index', idx, r.etag ? { onlyIfMatch: r.etag } : {});
    if (!w || w.modified !== false) return;
    await new Promise((ok) => setTimeout(ok, 30 + Math.random() * 100));
  }
}
export async function readIndex() {
  const st = waStore();
  const cur = await st.get('index', { type: 'json' });
  if (cur && cur.builtAt && Date.now() - Date.parse(cur.builtAt) < 15 * 60e3) return Object.values(cur.chats || {});
  const { blobs } = await st.list({ prefix: 'chat/' });
  const chats = {};
  const keys = blobs.map((b) => b.key);
  for (let i = 0; i < keys.length; i += 40) {
    const part = await Promise.all(keys.slice(i, i + 40).map((k) => st.get(k, { type: 'json' })));
    part.forEach((c, j) => { if (!c) return; if (!c.waid) c.waid = keys[i + j].slice(5); if (c.waid === 'undefined') return; chats[c.waid] = chatSummary(c); });
  }
  await st.setJSON('index', { builtAt: new Date().toISOString(), chats });
  return Object.values(chats);
}

export async function getConfig() {
  return { botEnabled: true, ...((await waStore().get('config', { type: 'json' })) || {}) };
}
export async function setConfig(patch) {
  const c = { ...(await getConfig()), ...patch };
  await waStore().setJSON('config', c);
  return c;
}

// Aynı mesaj Meta tarafından tekrar gönderilirse ikinci kez işlenmesin.
export async function firstTime(msgId) {
  if (!msgId) return true;
  const k = `seen/${String(msgId).slice(0, 120)}`;
  if (await waStore().get(k)) return false;
  await waStore().set(k, '1');
  return true;
}

// Sohbete mesaj ekler (yoksa sohbeti oluşturur).
// Telefondaki rehberden gelen isim: sohbet varsa adını günceller, yoksa sonradan açılacak sohbet için saklar.
export async function setContactName(waid, name) {
  const c = await getChat(waid);
  if (c) { if (!c.contactName) { c.contactName = name; if (!c.name) c.name = name; await saveChat(c); } return; }
  await waStore().set(`contact/${waid}`, String(name).slice(0, 100));
}

// past=true: geçmiş aktarımı (okunmamış sayılmaz, sıra tarihe göre düzeltilir)
export async function addMessage(waid, msg, extra = {}, past = false) {
  waid = userKey(waid); if (!waid) return null;
  const now = new Date().toISOString();
  let c = await getChat(waid);
  if (!c) {
    const saved = await waStore().get(`contact/${waid}`);
    c = { waid, name: saved || '', contactName: saved || '', createdAt: now, msgs: [], unread: 0, botOff: false, pausedUntil: null, handoff: false };
  }
  const m = { id: msg.id || 'local-' + crypto.randomBytes(6).toString('hex'), dir: msg.dir, by: msg.by, type: msg.type || 'text', text: String(msg.text || '').slice(0, 4000), at: msg.at || now, status: msg.status || null, ...(msg.media ? { media: msg.media } : {}), ...(msg.pick ? { pick: String(msg.pick).slice(0, 200) } : {}) };
  if (c.msgs.some((x) => x.id === m.id)) return c;
  c.msgs.push(m);
  if (past) c.msgs.sort((a, b) => String(a.at).localeCompare(String(b.at)));
  if (c.msgs.length > MAX_MSGS) c.msgs = c.msgs.slice(-MAX_MSGS);
  const last = c.msgs[c.msgs.length - 1];
  c.lastAt = last.at; c.lastText = String(last.text).slice(0, 140); c.lastDir = last.dir;
  if (m.dir === 'in') { if (!past) c.unread = (c.unread || 0) + 1; if (!c.lastInAt || m.at > c.lastInAt) c.lastInAt = m.at; }
  if (c.contactName && extra.name) extra = { ...extra, name: c.contactName }; // rehberdeki isim öncelikli
  Object.assign(c, extra);
  await saveChat(c);
  return c;
}

// Geçmiş aktarımı: bir sohbete çok sayıda eski mesajı tek kayıtla ekler (okunmamış sayılmaz).
export async function addHistory(waid, list) {
  waid = userKey(waid); if (!waid) return null;
  const now = new Date().toISOString();
  let c = await getChat(waid);
  if (!c) {
    const saved = await waStore().get(`contact/${waid}`);
    c = { waid, name: saved || '', contactName: saved || '', createdAt: now, msgs: [], unread: 0, botOff: false, pausedUntil: null, handoff: false };
  }
  const have = new Set(c.msgs.map((x) => x.id));
  for (const m of list) {
    if (!m.id || have.has(m.id)) continue;
    have.add(m.id);
    c.msgs.push({ id: m.id, dir: m.dir, by: m.by, type: m.type || 'text', text: String(m.text || '').slice(0, 4000), at: m.at, status: m.status || null });
    if (m.dir === 'in' && (!c.lastInAt || m.at > c.lastInAt)) c.lastInAt = m.at;
  }
  c.msgs.sort((a, b) => String(a.at).localeCompare(String(b.at)));
  if (c.msgs.length > MAX_MSGS) c.msgs = c.msgs.slice(-MAX_MSGS);
  const last = c.msgs[c.msgs.length - 1];
  if (last) { c.lastAt = last.at; c.lastText = String(last.text).slice(0, 140); c.lastDir = last.dir; }
  c.history = true;
  await saveChat(c);
}

export async function setStatus(waid, msgId, status) {
  const c = await getChat(waid); if (!c) return;
  const m = c.msgs.find((x) => x.id === msgId); if (!m) return;
  const rank = { sent: 1, delivered: 2, read: 3, failed: 4 };
  if ((rank[status] || 0) > (rank[m.status] || 0)) { m.status = status; await saveChat(c); }
}

// Teşhis kaydı: son 30 olay (asistan neden cevap vermedi?) panelde görünür.
export async function diag(step, info = '') {
  try {
    const st = waStore();
    const cur = (await st.get('diag', { type: 'json' })) || [];
    cur.push({ at: new Date().toISOString(), step, info: String(info).slice(0, 300) });
    await st.setJSON('diag', cur.slice(-30));
  } catch { /* teşhis yazılamazsa sessiz geç */ }
}

// ---- Gelen medya (fotoğraf, ekran görüntüsü, PDF): indirilip saklanır; asistan görseli okuyabilsin, panelde görünsün ----
export const mediaStore = () => getStore({ name: 'wa-media', consistency: 'strong' });
const MEDIA_MAX = 5 * 1024 * 1024; // Claude görsel/PDF sınırı için
export const MEDIA_OK = /^(image\/(jpeg|png|gif|webp)|application\/pdf)$/;
async function downloadMedia(mediaId) {
  if (via360()) {
    const h = { 'D360-API-KEY': process.env.WA_360_KEY };
    const r = await fetch(`${D360}/${encodeURIComponent(mediaId)}`, { headers: h });
    const d = await r.json().catch(() => ({}));
    if (!r.ok || !d.url) throw new Error('media url ' + r.status);
    const u = new URL(d.url); // 360dialog: Meta adresinin alan adı 360dialog'unkiyle değiştirilir
    const f = await fetch(`${D360}${u.pathname}${u.search}`, { headers: h });
    if (!f.ok) throw new Error('media dl ' + f.status);
    return { mime: (d.mime_type || f.headers.get('content-type') || '').split(';')[0], buf: Buffer.from(await f.arrayBuffer()) };
  }
  const h = { Authorization: `Bearer ${process.env.WA_TOKEN}` };
  const r = await fetch(`https://graph.facebook.com/${VER()}/${encodeURIComponent(mediaId)}`, { headers: h });
  const d = await r.json().catch(() => ({}));
  if (!r.ok || !d.url) throw new Error('media url ' + r.status);
  const f = await fetch(d.url, { headers: h });
  if (!f.ok) throw new Error('media dl ' + f.status);
  return { mime: (d.mime_type || f.headers.get('content-type') || '').split(';')[0], buf: Buffer.from(await f.arrayBuffer()) };
}
// Mesajdaki medyayı indirip saklar; başarılıysa { key, mime } döner (yoksa null).
export async function saveIncomingMedia(msgId, mediaId, hintMime = '') {
  if (!waReady() || !mediaId) return null;
  try {
    const { mime, buf } = await downloadMedia(mediaId);
    const type = mime || hintMime;
    if (!MEDIA_OK.test(type) || buf.length > MEDIA_MAX) { await diag('media', `atlandı: ${type} ${buf.length} bayt`); return { mime: type, skipped: true }; }
    const key = 'm' + crypto.createHash('sha256').update(String(msgId)).digest('hex').slice(0, 32);
    await mediaStore().set(key, buf, { metadata: { mime: type } });
    return { key, mime: type };
  } catch (e) { await diag('media', 'indirilemedi: ' + e.message); return null; }
}
export async function readMedia(key) {
  const r = await mediaStore().getWithMetadata(key, { type: 'arrayBuffer' });
  return r ? { mime: r.metadata?.mime || 'application/octet-stream', buf: Buffer.from(r.data) } : null;
}

async function graph(body, retry = true) {
  if (!waReady()) return { ok: false, error: 'not_configured' };
  const r = via360()
    ? await fetch(`${D360}/messages`, { method: 'POST', headers: { 'D360-API-KEY': process.env.WA_360_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ messaging_product: 'whatsapp', ...body }) })
    : await fetch(`https://graph.facebook.com/${VER()}/${process.env.WA_PHONE_ID}/messages`, {
      method: 'POST', headers: { Authorization: `Bearer ${process.env.WA_TOKEN}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ messaging_product: 'whatsapp', ...body }),
    });
  // Aynı numaraya kısa sürede art arda mesaj: WhatsApp birkaç saniye bekletir. Bir kez bekleyip yeniden dene.
  if (r.status === 429 && retry) { await new Promise((ok) => setTimeout(ok, 6500)); return graph(body, false); }
  const d = await r.json().catch(() => ({}));
  if (!r.ok) {
    const e = d.error || {};
    console.error('wa send failed', r.status, e.code, e.message);
    await diag('send_failed', `${r.status} ${e.code || ''} ${e.message || JSON.stringify(d).slice(0, 200)}`);
    // 131047: 24 saatlik pencere kapalı (yalnızca onaylı şablon gönderilebilir)
    return { ok: false, error: e.code === 131047 || e.error_subcode === 2018278 ? 'window_closed' : 'send_failed', detail: e.message || '' };
  }
  return { ok: true, id: d.messages?.[0]?.id };
}

export async function sendText(waid, text, by) {
  const r = await graph({ recipient_type: 'individual', ...to(waid), type: 'text', text: { body: String(text).slice(0, 4096), preview_url: true } });
  if (r.ok) await addMessage(waid, { id: r.id, dir: 'out', by, text, status: 'sent' });
  return r;
}

// Etkileşimli mesaj: link butonu (cta_url), hızlı yanıt butonları (button) ya da liste (list). preview: panelde görünen metin.
export async function sendInteractive(waid, interactive, preview, by = 'bot') {
  const r = await graph({ recipient_type: 'individual', ...to(waid), type: 'interactive', interactive });
  if (r.ok) await addMessage(waid, { id: r.id, dir: 'out', by, type: 'interactive', text: preview, status: 'sent' });
  return r;
}

// Onaylı şablon mesajı (bildirimler için). params: gövdedeki {{1}}, {{2}}... değerleri.
// urlParam: şablonun ilk butonu dinamik URL ise sonuna eklenecek değer (ör. ödeme anahtarı).
export async function sendTemplate(waid, name, lang, params = [], by = 'system', preview = '', urlParam = '') {
  const components = params.length ? [{ type: 'body', parameters: params.map((p) => ({ type: 'text', text: String(p).slice(0, 1000) })) }] : [];
  if (urlParam) components.push({ type: 'button', sub_type: 'url', index: '0', parameters: [{ type: 'text', text: String(urlParam) }] });
  const r = await graph({ ...to(waid), type: 'template', template: { name, language: { code: lang }, components } });
  if (r.ok) await addMessage(waid, { id: r.id, dir: 'out', by, type: 'template', text: preview || `[Şablon: ${name}]`, status: 'sent' });
  return r;
}

// Müşteriye "okundu" + "yazıyor..." göstergesi
export async function markRead(msgId, typing = false) {
  if (!msgId) return;
  await graph({ status: 'read', message_id: msgId, ...(typing ? { typing_indicator: { type: 'text' } } : {}) }).catch(() => {});
}

// 24 saatlik müşteri hizmeti penceresi açık mı? (müşterinin son mesajından itibaren)
export const windowOpen = (c) => !!(c?.lastInAt && Date.now() - Date.parse(c.lastInAt) < 24 * 3600 * 1000);

// 360dialog şablon yönetimi (yalnızca 360dialog anahtarı varsa)
export async function d360Templates() {
  if (!via360()) return { ok: false, error: 'not_360' };
  const r = await fetch(`${D360}/v1/configs/templates?limit=200`, { headers: { 'D360-API-KEY': process.env.WA_360_KEY } });
  const d = await r.json().catch(() => ({}));
  return r.ok ? { ok: true, list: (d.waba_templates || d.data || []).map((t) => ({ name: t.name, language: t.language, status: t.status, reason: t.rejected_reason || '' })) } : { ok: false, error: r.status, detail: JSON.stringify(d).slice(0, 300) };
}
export async function d360CreateTemplate(def) {
  const r = await fetch(`${D360}/v1/configs/templates`, { method: 'POST', headers: { 'D360-API-KEY': process.env.WA_360_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify(def) });
  const d = await r.json().catch(() => ({}));
  return { ok: r.ok, status: r.status, name: def.name, language: def.language, detail: r.ok ? (d.status || '') : JSON.stringify(d).slice(0, 300) };
}
