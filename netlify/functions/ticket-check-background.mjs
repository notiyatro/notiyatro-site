// Arka plan (15 dk'ya kadar): bilet paylaşımını web'de doğrular, kanal metnini hazırlar, kanal bağlıysa paylaşır
// ve paylaşan kişiye WhatsApp'tan sonucu yazar. wa-webhook.mjs tetikler; dışarıdan çağrılamaz (imzalı).
import crypto from 'node:crypto';
import { getChat, sendText, diag } from './lib/wa.mjs';
import { getTicket, saveTicket, verifyTicket, postText, channelReady, postToChannel } from './lib/tickets.mjs';

export const sig = (id) => crypto.createHmac('sha256', (process.env.WA_360_KEY || process.env.ADMIN_PASSWORD || 'x') + '|ticket').update(id).digest('hex');

export default async (req) => {
  let b; try { b = await req.json(); } catch { return new Response('bad', { status: 400 }); }
  if (!b.id || b.sig !== sig(b.id)) return new Response('forbidden', { status: 403 });
  const t = await getTicket(b.id); if (!t) return new Response('none');
  const v = await verifyTicket(t.raw);
  if (!v.ok) { t.status = 'review'; t.reason = v.reason; await saveTicket(t); await diag('ticket', `${t.id} doğrulanamadı: ${v.reason}`); return new Response('review'); }
  t.fields = v.fields; t.source = v.source; t.reason = v.reason;
  const c = await getChat(t.waid);
  const en = c && /^[\x00-\x7F\s]*$/.test(t.raw) && !/(etkinlik|bilet|tarih|saat|mekan|mekân)/i.test(t.raw);
  if (!v.found) {
    t.status = 'unverified';
    await saveTicket(t);
    await sendText(t.waid, en
      ? `Thank you! We could not confirm *${t.fields.event || 'this event'}* on the ticketing sites yet.\n\nCould you send us the event link from *Biletix, Passo* or the venue's own page? We will share it in the channel as soon as we confirm it.`
      : `Teşekkürler! *${t.fields.event || 'Etkinliği'}* bilet sitelerinde henüz doğrulayamadık.\n\nEtkinliğin *Biletix, Passo* ya da mekânın kendi sayfasındaki bağlantısını gönderebilir misiniz? Doğruladığımız anda kanalda paylaşıyoruz.`, 'bot');
    return new Response('unverified');
  }
  t.post = postText(t);
  if (channelReady()) {
    const p = await postToChannel(t.post);
    t.status = p.ok ? 'posted' : 'ready'; t.channelMsgId = p.id || null; if (p.ok) t.postedAt = new Date().toISOString();
  } else t.status = 'ready';
  await saveTicket(t);
  await sendText(t.waid, en
    ? `We have confirmed the event, thank you! 🎟️ Your share for *${t.fields.event}* ${t.status === 'posted' ? 'is now live in the NO Tiyatro channel.' : 'is on its way to the NO Tiyatro channel.'}\n\nWhen all the tickets are gone, just write *bitti* here and we will mark it in the channel.`
    : `Etkinliği doğruladık, teşekkürler! 🎟️ *${t.fields.event}* paylaşımınız ${t.status === 'posted' ? 'NO Tiyatro kanalında yayında.' : 'NO Tiyatro kanalına alınıyor.'}\n\nBiletler bittiğinde buraya *bitti* yazmanız yeterli; kanalda hemen işaretleriz.`, 'bot');
  return new Response('ok');
};
