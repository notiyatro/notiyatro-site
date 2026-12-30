// WhatsApp Cloud API webhook: Meta gelen mesajları ve durum bilgilerini buraya gönderir.
// GET: Meta'nın kurulum doğrulaması. POST: imza kontrolü, kayıt, gerekirse asistan cevabı.
import { json, validHook, firstTime, addMessage, addHistory, setContactName, getChat, saveChat, setStatus, getConfig, sendText, markRead, waStore, diag, userKey, saveIncomingMedia } from './lib/wa.mjs';
import { botReady, botReply, sendBotReply } from './lib/wabot.mjs';
import { sendMail } from './lib/mail.mjs';
import { startSubscribe } from './subscribe.mjs';
import { guessLang, teamAway, programListText, programMenu, programCard } from './lib/wabot.mjs';
import { sendInteractive } from './lib/wa.mjs';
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


// E-bülten butonu (Serkan, 27.12.2026): sohbetin ilk cevabından hemen sonra, sohbet başına bir kez.
// Buton yalnızca sitedeki bülten formuna gider (açık onay kutusu + onay e-postası); WhatsApp'tan kimse listeye eklenmez.
const NEWS_BTN = {
  tr: ['Yeni atölye ve kamplarımızdan, erken kayıt fırsatlarından ilk sen haberdar olmak ister misin? E-bültenimize katıl. ✨', 'E-bültene katıl'],
  en: ['Want to be the first to hear about new workshops, camps and early registration? Join our newsletter. ✨', 'Join newsletter'],
  de: ['Möchtest du als Erste:r von neuen Workshops, Camps und Frühbucherangeboten erfahren? Abonniere unseren Newsletter. ✨', 'Newsletter abonnieren'],
  ru: ['Хотите первыми узнавать о новых мастер-классах, лагерях и ранней регистрации? Подпишитесь на нашу рассылку. ✨', 'Подписаться'],
  fr: ['Tu veux être le premier informé des nouveaux ateliers, stages et inscriptions anticipées ? Abonne-toi à notre newsletter. ✨', "S'abonner"],
  es: ['¿Quieres ser el primero en enterarte de nuevos talleres, campamentos e inscripciones anticipadas? Suscríbete a nuestro boletín. ✨', 'Suscribirme'],
  it: ['Vuoi essere il primo a sapere di nuovi workshop, campus e iscrizioni anticipate? Iscriviti alla nostra newsletter. ✨', 'Iscriviti'],
  el: ['Θέλεις να μαθαίνεις πρώτος για νέα εργαστήρια, κατασκηνώσεις και πρώιμες εγγραφές; Γράψου στο newsletter μας. ✨', 'Εγγραφή'],
};
async function newsButton(waid, text) {
  const c = await getChat(waid);
  if (!c || c.newsBtnAt || c.newsEmail) return;
  const lang = NEWS_BTN[guessLang(text)] ? guessLang(text) : 'tr';
  const [body, label] = NEWS_BTN[lang];
  const url = `https://notiyatro.com${lang === 'tr' ? '/' : '/' + lang + '/'}?utm_source=whatsapp&utm_medium=bot#bulten`;
  const r = await sendInteractive(waid, { type: 'cta_url', body: { text: body }, action: { name: 'cta_url', parameters: { display_text: label, url } } }, `${body}\n\n[Buton: ${url}]`, 'bot');
  const c2 = await getChat(waid); c2.newsBtnAt = new Date().toISOString(); if (!r.ok) c2.newsBtnErr = String(r.error || 'send'); await saveChat(c2);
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
  // Aynı mesaja iki kez cevap verme: WhatsApp yavaş cevapta mesajı yeniden gönderir (30.12.2026).
  if (c.botLock && c.botLock.id === msgId && Date.now() - Date.parse(c.botLock.at) < 120e3) return diag('skip', 'bu mesaja zaten cevap hazırlanıyor');
  c.botLock = { id: msgId, at: new Date().toISOString() }; await saveChat(c);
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
  const r = await botReply(c.msgs.map((m) => ({ dir: m.dir, by: m.by, type: m.type, text: m.text, media: m.media })), { news, waid, contactName: c.name || '' });
  {
    const cx = await getChat(waid); const li = cx.msgs.map((m) => m.id).lastIndexOf(msgId);
    if (li >= 0 && cx.msgs.slice(li + 1).some((m) => m.dir === 'out')) return diag('skip', 'bu arada cevap verilmiş');
  }
  if (!r) {
    // Asistan susmasın: Claude'a ulaşılamazsa butonlu program listesi gider.
    await diag('fallback', 'Claude cevap üretmedi');
    const en = last.type === 'text' && /^[\x00-\x7F\s]*$/.test(last.text || '') && !/\b(merhaba|selam|tesekkur|nasil|fiyat|kayit|atolye|taksit|iade|fatura)\b/i.test(last.text || '');
    const lang = en ? 'en' : 'tr';
    const sign = en ? '\n\nWith love,\nNO Tiyatro' : '\n\nSevgiyle,\nNO Tiyatro';
    // 1) Listeden program seçtiyse: o programın kartı + "Detaylar ve başvuru" butonu (bekleme süresi yok)
    if (last.pick) {
      const card = programCard(last.pick, lang);
      if (card) {
        const s1 = await sendInteractive(waid, { type: 'cta_url', body: { text: card.text }, action: { name: 'cta_url', parameters: { display_text: en ? 'Details & apply' : 'Detaylar ve başvuru', url: card.url } } }, `${card.text}\n\n[Buton: ${card.url}]`, 'bot');
        if (!s1.ok) await sendText(waid, card.text + '\n\n' + card.url, 'bot');
        return;
      }
    }
    // 2) E-posta yazdıysa (bülten kaydı yukarıda başladı): teşekkür
    if (mail) {
      await sendText(waid, (en ? 'Thank you! We sent you a confirmation e-mail; tap the button in it to join our newsletter. 🤍' : 'Teşekkürler! Sana bir onay e-postası gönderdik; e-postadaki düğmeye basınca e-bültenimize katılmış olacaksın. 🤍') + sign, 'bot');
      return;
    }
    // 3) İade / fatura: 4 Ocak notu
    if (teamAway() && /iade|geri ödeme|fatura|refund|invoice/i.test(last.text || '')) {
      if (c.fallbackFinAt && Date.now() - Date.parse(c.fallbackFinAt) < 3 * 3600e3) return;
      const s3 = await sendText(waid, (en ? 'Thanks for your message. Our refund and invoice team is on New Year break until 4 January; we have noted your request and will get back to you here on or after 4 January. 🤍' : "Mesajın için teşekkür ederiz. İade ve fatura işlemlerimiz yılbaşı tatili nedeniyle 4 Ocak'a kadar ara veriyor; talebini not aldık, 4 Ocak ve sonrasında buradan sana dönüş yapacağız. 🤍") + sign, 'bot');
      if (s3.ok) { const c3 = await getChat(waid); c3.fallbackFinAt = new Date().toISOString(); c3.teamQ = true; await saveChat(c3); }
      return;
    }
    // 4) Karşılama: butonlu program listesi + e-posta daveti (aynı sohbette 3 saatte en fazla bir kez)
    if (c.fallbackAt && Date.now() - Date.parse(c.fallbackAt) < 3 * 3600e3) return;
    const body = (en
      ? "Hi! Thanks for your message. ✨\n\nTap *See programmes* below to browse our current workshops and camps; pick one to see its dates and application link.\n\nIf you'd like to hear about new programmes first, just type your e-mail address here and we'll add you to our newsletter."
      : 'Merhaba! Yazdığın için teşekkür ederiz. ✨\n\nGüncel atölye ve kamplarımızı görmek için aşağıdaki *Programları gör* butonuna dokun; bir programı seçince tarihini ve başvuru bağlantısını görebilirsin.\n\nYeni programlardan ilk sen haberdar olmak istersen e-posta adresini buraya yazman yeterli, seni e-bültenimize ekleyelim.') + sign;
    const sections = await programMenu(lang).catch(() => []);
    let s2 = { ok: false };
    if (sections.length) s2 = await sendInteractive(waid, { type: 'list', body: { text: body }, action: { button: en ? 'See programmes' : 'Programları gör', sections } }, body + '\n\n[Liste: Programları gör]', 'bot');
    if (!s2.ok) s2 = await sendText(waid, body.replace(/\n\n(Sevgiyle|With love)[\s\S]*$/, '') + '\n\n' + programListText(en) + sign, 'bot');
    if (s2.ok) { const c2 = await getChat(waid); c2.fallbackAt = new Date().toISOString(); if (!c2.newsEmail) { c2.newsAsked = c2.fallbackAt; const lm = [...c2.msgs].reverse().find((m) => m.dir === 'out' && m.by === 'bot'); if (lm) lm.newsAsk = true; } await saveChat(c2); }
    if (s2.ok) await newsButton(waid, last.text).catch((e) => diag('bulten', 'buton ' + e.message));
    return;
  }
  const sent = await sendBotReply(waid, r);
  if (!sent.ok) return diag('send_failed', sent.error + ' ' + (sent.detail || ''));
  await diag('replied', '+' + waid);
  await newsButton(waid, last.text).catch((e) => diag('bulten', 'buton ' + e.message));
  c = await getChat(waid);
  c.botDay = d; c.botCount = used + 1;
  // İade talebi: sohbet işaretlenir, asistan devam eder. Aynı sohbetten 6 saat içinde ikinci e-posta gitmez.
  const mailIt = r.handoff && !(c.handoffAt && Date.now() - Date.parse(c.handoffAt) < 6 * 3600e3);
  if (r.newsAsk) { c.newsAsked = new Date().toISOString(); const lm = [...c.msgs].reverse().find((m) => m.dir === 'out' && m.by === 'bot'); if (lm) lm.newsAsk = true; }
  // İade talebi: yalnızca panelde "İade talebi" etiketi; e-posta gönderilmez (Serkan, 22.12.2026).
  if (r.handoff) { c.handoff = true; if (mailIt) c.handoffAt = new Date().toISOString(); }
  // Asistanın cevaplayamadığı soru: sohbet panelde yalnızca "Ekibe soru" olarak işaretlenir. E-posta gönderilmez (Serkan, 22.12.2026: e-postalar birikiyordu).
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
          const pick = m.interactive?.list_reply?.id || m.interactive?.button_reply?.id || '';
          const c = await addMessage(waid, { id: m.id, dir: 'in', by: 'customer', type: m.type, text, at, ...(media ? { media } : {}), ...(pick ? { pick } : {}) }, { ...(names[waid] ? { name: names[waid] } : {}), ...(stop ? { optOut: true } : {}) });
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
