// WhatsApp Cloud API webhook: Meta gelen mesajları ve durum bilgilerini buraya gönderir.
// GET: Meta'nın kurulum doğrulaması. POST: imza kontrolü, kayıt, gerekirse asistan cevabı.
import { json, validHook, firstTime, addMessage, addHistory, setContactName, getChat, saveChat, setStatus, getConfig, sendText, markRead, waStore, diag, userKey, saveIncomingMedia } from './lib/wa.mjs';
import { botReady, botReply, sendBotReply } from './lib/wabot.mjs';
import { sendMail } from './lib/mail.mjs';
import { startSubscribe } from './subscribe.mjs';
import { guessLang } from './lib/wabot.mjs';
import { newTicket, saveTicket, latestTicketOf, markChannelDone } from './lib/tickets.mjs';
import { sig as ticketSig } from './ticket-check-background.mjs';

const REFUND_TO = () => process.env.WA_REFUND_EMAIL || 'hello@notiyatro.com';
const CHAT_DAILY = 25;
const GLOBAL_DAILY = () => Number(process.env.WA_BOT_DAILY_MAX || 400);
const HUMAN_PAUSE_H = 1;
const esc = (s) => String(s || '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const day = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' });

function textOf(m) {
  switch (m.type) {
    case 'text': return m.text?.body || '';
    case 'interactive': return m.interactive?.button_reply?.title || (m.interactive?.list_reply ? [m.interactive.list_reply.title, m.interactive.list_reply.description].filter(Boolean).join(' — ') : '') || '[Seçim]';
    case 'button': return m.button?.text || '[Düğme]';
    case 'image': return '[Fotoğraf]' + (m.image?.caption ? ' ' + m.image.caption : '');
    case 'video': return '[Video]' + (m.video?.caption ? ' ' + m.video.caption : '');
    case 'document': return '[Belge] ' + (m.document?.filename || '') + (m.document?.caption ? ' ' + m.document.caption : '');
    case 'audio': return m.audio?.voice ? '[Sesli mesaj]' : '[Ses dosyası]';
    case 'sticker': return '[Çıkartma]';
    case 'location': return `[Konum] ${m.location?.name || ''} ${m.location?.address || ''}`.trim();
    case 'contacts': return '[Kişi kartı]';
    case 'reaction': return `[Tepki ${m.reaction?.emoji || ''}]`;
    default: return `[${m.type || 'mesaj'}]`;
  }
}

async function bumpGlobal() {
  const k = `count/${day()}`;
  const n = (Number(await waStore().get(k)) || 0) + 1;
  await waStore().set(k, String(n));
  return n;
}

async function maybeReply(waid, msgId) {
  const cfg = await getConfig();
  if (!cfg.botEnabled || !botReady()) return diag('skip', !botReady() ? 'ANTHROPIC_API_KEY yok' : 'asistan kapalı');
  // Müşteri art arda birkaç mesaj yazarsa yalnızca sonuncusuna, hepsini görerek cevap ver.
  await new Promise((r) => setTimeout(r, 1500));
  let c = await getChat(waid);
  if (!c || c.botOff) return diag('skip', 'sohbette asistan kapalı');
  if (c.pausedUntil && Date.parse(c.pausedUntil) > Date.now()) return diag('skip', 'sohbet susturulmuş: ' + c.pausedUntil);
  const last = [...c.msgs].reverse().find((m) => m.dir === 'in');
  if (!last || last.id !== msgId) return diag('skip', 'daha yeni mesaj var');
  const tail = c.msgs[c.msgs.length - 1];
  if (tail.dir === 'out' && tail.by !== 'auto') return diag('skip', 'son mesaj bizden'); // bu arada ekipten biri cevap yazdıysa asistan karışmaz
  const d = day();
  const used = c.botDay === d ? c.botCount || 0 : 0;
  if (used >= CHAT_DAILY) return diag('skip', 'sohbet günlük sınırı');
  if ((await bumpGlobal()) > GLOBAL_DAILY()) return diag('skip', 'genel günlük sınır');
  await markRead(msgId, true);
  // E-bülten: davet yapıldıysa ve kişi e-posta adresini yazdıysa çift onaylı kayıt başlatılır (onay e-postası gider).
  const mail = c.newsAsked && !c.newsEmail && String(last.text || '').match(/[^\s@,;:<>()]+@[^\s@,;:<>()]+\.[a-z]{2,}/i);
  if (mail) {
    const email = mail[0].toLowerCase().replace(/[.]+$/, '');
    const askMsg = [...c.msgs].reverse().find((m) => m.dir === 'out' && m.newsAsk);
    const sub = await startSubscribe({ email, name: c.name || '', lang: guessLang(askMsg ? askMsg.text : last.text), src: 'whatsapp', ipHash: 'wa:' + waid.slice(-4),
      consentNote: `WhatsApp +${waid} · ${new Date().toISOString()} · davet: ${askMsg ? askMsg.text.slice(-300) : ''} · yanıt: ${String(last.text).slice(0, 200)}` }).catch((e) => ({ ok: false, error: e.message }));
    await diag('bulten', `+${waid} ${email} ${sub.ok ? (sub.already ? 'zaten kayıtlı' : 'onay e-postası gitti') : 'hata ' + sub.error}`);
    if (sub.ok) { c.newsEmail = email; await saveChat(c); }
  }
  const news = c.newsEmail ? 'subscribed' : c.newsAsked ? 'asked' : '';
  const r = await botReply(c.msgs.map((m) => ({ dir: m.dir, by: m.by, type: m.type, text: m.text, media: m.media })), { news });
  if (!r) {
    // Asistan susmasın: Claude'a ulaşılamazsa sabit bir karşılama gider (aynı sohbette 3 saatte en fazla bir kez).
    await diag('fallback', 'Claude cevap üretmedi');
    if (c.fallbackAt && Date.now() - Date.parse(c.fallbackAt) < 3 * 3600e3) return;
    const en = /^[\x00-\x7F\s]*$/.test(last.text || '') && !/\b(merhaba|selam|tesekkur|nasil|fiyat|kayit|atolye)\b/i.test(last.text || '');
    const fb = en ? 'Hi! Thanks for your message. Our team will get back to you shortly. You can also find all programmes at notiyatro.com or write to hello@notiyatro.com.'
      : 'Merhaba! Mesajını aldık, ekibimiz en kısa sürede sana dönecek. Tüm programlara notiyatro.com adresinden ulaşabilir, hello@notiyatro.com adresine de yazabilirsin.';
    const s2 = await sendText(waid, fb, 'bot');
    if (s2.ok) { const c2 = await getChat(waid); c2.fallbackAt = new Date().toISOString(); await saveChat(c2); }
    return;
  }
  const sent = await sendBotReply(waid, r);
  if (!sent.ok) return diag('send_failed', sent.error + ' ' + (sent.detail || ''));
  await diag('replied', '+' + waid);
  c = await getChat(waid);
  c.botDay = d; c.botCount = used + 1;
  // İade talebi: sohbet işaretlenir, asistan devam eder. Aynı sohbetten 6 saat içinde ikinci e-posta gitmez.
  const mailIt = r.handoff && !(c.handoffAt && Date.now() - Date.parse(c.handoffAt) < 6 * 3600e3);
  if (r.newsAsk) { c.newsAsked = new Date().toISOString(); const lm = [...c.msgs].reverse().find((m) => m.dir === 'out' && m.by === 'bot'); if (lm) lm.newsAsk = true; }
  if (r.handoff) { c.handoff = true; if (mailIt) c.handoffAt = new Date().toISOString(); }
  // Asistanın cevaplayamadığı soru: sohbet "Ekibe soru" olarak işaretlenir, hello@ adresine e-posta gider (aynı sohbetten 6 saatte bir).
  const teamMail = r.team && !r.handoff && !(c.teamAt && Date.now() - Date.parse(c.teamAt) < 6 * 3600e3);
  if (r.team && !r.handoff) { c.teamQ = true; if (teamMail) c.teamAt = new Date().toISOString(); }
  // Bilet paylaşımı: e-posta yok. Yeni paylaşım arka planda web'de doğrulanır ve kanala hazırlanır; "bitti" kanalda işaretlenir.
  if (r.ticket) { c.ticket = r.ticket; c.ticketAt = new Date().toISOString(); }
  await saveChat(c);
  if (r.ticket === 'new') {
    const recent = c.msgs.filter((m) => m.dir === 'in').slice(-4).map((m) => m.text).join('\n');
    const prev = await latestTicketOf(waid);
    const t = prev && ['unverified', 'review', 'checking'].includes(prev.status) ? { ...prev, raw: (prev.raw + '\n' + recent).slice(-2000), status: 'checking' } : newTicket(waid, c.name, recent);
    await saveTicket(t);
    const base = process.env.URL || 'https://notiyatro.com';
    await fetch(`${base}/.netlify/functions/ticket-check-background`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ id: t.id, sig: ticketSig(t.id) }) }).catch((e) => diag('ticket', 'tetiklenemedi ' + e.message));
  }
  if (r.ticket === 'done') {
    const t = await latestTicketOf(waid);
    if (t) { const m = await markChannelDone(t); t.status = 'done'; t.doneAt = new Date().toISOString(); t.doneMarked = !!m.ok; await saveTicket(t); }
  }
  if (teamMail) {
    const q = [...c.msgs].reverse().find((m) => m.dir === 'in');
    const lines = c.msgs.slice(-10).map((m) => `<p style="margin:4px 0"><b>${m.dir === 'in' ? esc(c.name || '+' + waid) : m.by === 'bot' ? 'Asistan' : 'NO Tiyatro'}:</b> ${esc(m.text)}</p>`).join('');
    await sendMail(REFUND_TO(), {
      subject: `Ekibe soru (WhatsApp): ${c.name || '+' + waid}`,
      html: `<p>WhatsApp asistanı bir soruyu cevaplayamadı ve müşteriye "sorunu ekibimize ilettim, en kısa sürede dönecekler" dedi. Müşteriye yönetim panelinin WhatsApp sekmesinden ya da WhatsApp Business uygulamasından dönebilirsin; cevap verince işaret kalkar.</p><p><b>Soru:</b> ${esc(q ? q.text : '')}</p><p>+${esc(waid)} · <a href="https://wa.me/${esc(waid)}">WhatsApp'ta aç</a></p>${lines}<p><a href="https://notiyatro.com/yonetim/">Yönetim paneli</a></p>`,
    }).catch(() => {});
  }
  if (mailIt) {
    const lines = c.msgs.slice(-8).map((m) => `<p style="margin:4px 0"><b>${m.dir === 'in' ? esc(c.name || '+' + waid) : 'NO Tiyatro'}:</b> ${esc(m.text)}</p>`).join('');
    await sendMail(REFUND_TO(), {
      subject: `İade talebi (WhatsApp): ${c.name || '+' + waid}`,
      html: `<p>WhatsApp'ta bir müşteri iadeyle ilgili yazdı. Asistan talebin ekibe iletildiğini söyledi; iade konusunda karar ya da şart bildirmedi. Müşteriye WhatsApp Business uygulamasından ya da yönetim panelinin WhatsApp sekmesinden dönebilirsin.</p><p>+${esc(waid)} · <a href="https://wa.me/${esc(waid)}">WhatsApp'ta aç</a></p>${lines}<p><a href="https://notiyatro.com/yonetim/">Yönetim paneli</a></p>`,
    }).catch(() => {});
  }
}

export default async (req, context) => {
  const url = new URL(req.url);
  if (req.method === 'GET') {
    const want = process.env.WA_VERIFY_TOKEN || '';
    if (want && url.searchParams.get('hub.mode') === 'subscribe' && url.searchParams.get('hub.verify_token') === want)
      return new Response(url.searchParams.get('hub.challenge') || '', { status: 200, headers: { 'Content-Type': 'text/plain' } });
    return new Response('forbidden', { status: 403 });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const raw = await req.text();
  if (!validHook(req, raw)) return json(401, { error: 'signature' });
  let body; try { body = JSON.parse(raw); } catch { return json(400, { error: 'bad_json' }); }
  // Hızlı 200 dönülür (360dialog kısa sürede cevap bekler); işleme arka planda devam eder.
  const work = handle(body).catch((e) => { console.error('wa webhook', e); return diag('error', e && (e.stack || e.message) || String(e)); });
  if (context && typeof context.waitUntil === 'function') context.waitUntil(work); else await work;
  return json(200, { ok: true });
};

async function handle(body) {
  // 360dialog bazı hesaplarda Meta biçimini sarmadan gönderebilir: { messages, contacts, statuses }
  if (!body.entry && (body.messages || body.statuses)) body = { entry: [{ changes: [{ field: 'messages', value: body }] }] };

  const jobs = [];
  for (const entry of body.entry || []) {
    for (const ch of entry.changes || []) {
      const v = ch.value || {};
      if (ch.field === 'messages') {
        const names = {}; for (const x of v.contacts || []) { const nm = x.profile?.name || x.username || ''; for (const k of [x.wa_id, x.user_id]) if (k) names[userKey(k)] = nm; }
        for (const m of v.messages || []) {
          if (!(await firstTime(m.id))) continue;
          const waid = userKey(m.from) || userKey(m.from_user_id) || userKey(m.user_id) || userKey(v.contacts?.[0]?.wa_id) || userKey(v.contacts?.[0]?.user_id);
          if (!waid) { await diag('error', 'kimliksiz mesaj: ' + JSON.stringify(m).slice(0, 250)); continue; }
          const at = new Date(Number(m.timestamp) * 1000 || Date.now()).toISOString();
          const text = textOf(m);
          const stop = m.type === 'text' && /^\s*(dur|stop|iptal|abonelik iptal)\s*$/i.test(text);
          // Fotoğraf, ekran görüntüsü ya da PDF: indirilir, asistan içeriğini okur, panelde görünür.
          const mo = m.type === 'image' ? m.image : m.type === 'document' ? m.document : null;
          const media = mo?.id ? await saveIncomingMedia(m.id, mo.id, mo.mime_type || '') : null;
          const c = await addMessage(waid, { id: m.id, dir: 'in', by: 'customer', type: m.type, text, at, ...(media ? { media } : {}) }, { ...(names[waid] ? { name: names[waid] } : {}), ...(stop ? { optOut: true } : {}) });
          if (m.type !== 'reaction' && !c.botOff) jobs.push(maybeReply(waid, m.id));
        }
        for (const s of v.statuses || []) await setStatus(userKey(s.recipient_id) || userKey(s.recipient_user_id), s.id, s.status);
      }
      // Coexistence: bağlantıdan sonraki ilk 24 saatte bir kez gelen eski sohbetler (son 180 gün). Asistan bunlara cevap vermez.
      if (ch.field === 'history') {
        const biz = v.metadata?.display_phone_number ? String(v.metadata.display_phone_number).replace(/\D/g, '') : '';
        for (const h of v.history || []) {
          for (const th of h.threads || []) {
            const waid = String(th.id || '').replace(/\D/g, '');
            if (!waid) continue;
            const list = (th.messages || []).map((m) => {
              const mine = (m.from && m.from !== waid) || (biz && m.from === biz);
              return { id: m.id, dir: mine ? 'out' : 'in', by: mine ? 'phone' : 'customer', type: m.type, text: textOf(m), at: new Date(Number(m.timestamp) * 1000 || Date.now()).toISOString(), status: mine ? 'sent' : null };
            });
            if (list.length) await addHistory(waid, list);
          }
        }
      }
      // Coexistence: telefondaki rehberden kişi adları
      if (ch.field === 'smb_app_state_sync') {
        for (const x of v.state_sync || []) {
          const c = x.contact || {}; const waid = String(c.phone_number || '').replace(/\D/g, '');
          if (x.type === 'contact' && waid && c.full_name && x.action !== 'remove') await setContactName(waid, c.full_name);
        }
      }
      // Telefondaki WhatsApp Business uygulamasından yazılan mesajlar (coexistence): kaydet ve asistanı bir süre sustur.
      if (ch.field === 'smb_message_echoes') {
        for (const m of v.message_echoes || []) {
          if (!(await firstTime(m.id))) continue;
          const waid = userKey(m.to) || userKey(m.recipient_id) || userKey(m.recipient_user_id);
          if (!waid) continue;
          // WhatsApp Business uygulamasının otomatik karşılama/uzakta mesajları müşterinin mesajından hemen sonra gider.
          // Bunlar insan cevabı sayılmaz: müşterinin son mesajından 20 sn içinde gelen yankı asistanı susturmaz.
          const prev = await getChat(waid);
          const lastIn = prev && [...(prev.msgs || [])].reverse().find((x) => x.dir === 'in');
          const auto = lastIn && Date.now() - Date.parse(lastIn.at) < 20000;
          await addMessage(waid, { id: m.id, dir: 'out', by: auto ? 'auto' : 'phone', type: m.type, text: textOf(m), at: new Date(Number(m.timestamp) * 1000 || Date.now()).toISOString(), status: 'sent' },
            auto ? {} : { pausedUntil: new Date(Date.now() + HUMAN_PAUSE_H * 3600e3).toISOString(), unread: 0, teamQ: false });
          if (!auto) await diag('paused', `+${waid} telefondan yazıldı`);
        }
      }
    }
  }
  if (jobs.length) {
    const r = await Promise.allSettled(jobs);
    r.forEach((x) => x.status === 'rejected' && console.error('wa reply', x.reason));
  }
}

export const config = { path: '/api/wa/webhook' };
