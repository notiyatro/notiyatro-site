// Başvuru ve ödeme bildirimleri: Meta'da onaylanmış "utility" şablonlarıyla WhatsApp'tan gönderilir.
// Yalnızca başvuru formunda WhatsApp bildirim kutusunu işaretleyenlere gider; "DUR" yazanlara gitmez.
// Şablonlar 360dialog'da Türkçe "tr" ve İngilizce "en" dilinde aynı adla oluşturulur. Ad, Netlify'da değiştirilebilir:
//   basvuru_alindi    (WA_TPL_RECEIVED)  {{1}} ad, {{2}} program                 — başvuru alındı
//   basvuru_onaylandi (WA_TPL_APPROVED)  {{1}} ad, {{2}} program, {{3}} ödeme linki — başvuru onaylandı
//   basvuru_sonucu    (WA_TPL_REJECTED)  {{1}} ad, {{2}} program                 — başvuru olumsuz
//   odeme_alindi      (WA_TPL_PAID)      {{1}} ad, {{2}} program                 — ödeme alındı, kayıt tamam
// Şablon henüz onaylanmamışsa gönderim başarısız olur ve sessizce geçilir (e-posta yine gider).
import { waReady, waId, getChat, sendTemplate } from './wa.mjs';

const TPL = { received: ['WA_TPL_RECEIVED', 'basvuru_alindi_v2'], approved: ['WA_TPL_APPROVED', 'basvuru_onaylandi_v2'], rejected: ['WA_TPL_REJECTED', 'basvuru_sonucu_v2'], paid: ['WA_TPL_PAID', 'odeme_alindi_v2'], transferred: ['WA_TPL_TRANSFERRED', 'kayit_aktarildi'], reminder: ['WA_TPL_REMINDER', 'odeme_hatirlatma'], expired: ['WA_TPL_EXPIRED', 'basvuru_iptal'] };
// Yeni şablonlar Meta onayını beklerken eski onaylı şablonla gönderilir.
const LEGACY = { received: 'basvuru_alindi', approved: 'basvuru_onaylandi', rejected: 'basvuru_sonucu', paid: 'odeme_alindi', transferred: 'odeme_alindi_v2' };
const PREVIEW = {
  received: (p) => `Başvuru alındı bildirimi: ${p[1]}`,
  approved: (p) => `Başvuru onay bildirimi: ${p[1]} · ${p[2]}`,
  rejected: (p) => `Başvuru sonuç bildirimi (olumsuz): ${p[1]}`,
  paid: (p) => `Ödeme onay bildirimi: ${p[1]}`,
  transferred: (p) => `Kayıt aktarım bildirimi: ${p[1]}`,
  reminder: (p) => `Ödeme hatırlatması: ${p[1]}`,
  expired: (p) => `Başvuru iptal bildirimi (ödeme süresi doldu): ${p[1]}`,
};

export async function waNotify(app, kind, { program, link, hon } = {}) {
  try {
    const name = TPL[kind] && (process.env[TPL[kind][0]] || TPL[kind][1]);
    if (!name || !waReady() || !app || app.waOptIn !== true) return false;
    const to = waId(app.phone);
    if (!to) return false;
    const chat = await getChat(to);
    if (chat?.optOut) return false;
    const raw = String((app.guardian?.name && app.minor ? app.guardian.name : app.name) || '').trim().split(/\s+/)[0] || '';
    const w = raw.replace(/[^\p{L}'’-]/gu, '');
    const first = w ? w.charAt(0).toLocaleUpperCase('tr') + w.slice(1).toLocaleLowerCase('tr') : '';
    const lang = app.lang === 'en' ? 'en' : 'tr';
    const params = [(kind === 'reminder' || kind === 'expired') && lang === 'tr' && hon ? `${first} ${hon}` : first, program || app.program || ''];
    if (kind === 'approved' || kind === 'reminder') params.push(link || '');
    let r = await sendTemplate(to, name, lang, params, 'system', PREVIEW[kind](params));
    if (!r.ok && LEGACY[kind] && LEGACY[kind] !== name) r = await sendTemplate(to, LEGACY[kind], lang, params, 'system', PREVIEW[kind](params));
    return r.ok;
  } catch (e) {
    console.error('wa notify', kind, e.message);
    return false;
  }
}

// Şablon metinleri (Meta onayı için). Değişken metnin başında ya da sonunda olamaz.
const EX = { tr: ['Ayşe Hanım', 'Prague Film School — Acting for Film', 'https://notiyatro.com/odeme/?b=ornek'], en: ['Ayşe', 'Prague Film School — Acting for Film', 'https://notiyatro.com/en/payment/?b=sample'] };
export const TEMPLATE_TEXT = {
  received: {
    tr: 'Merhaba *{{1}}*,\n\n*{{2}}* başvurun bize ulaştı, teşekkürler!\n\nEkibimiz başvurunu özenle inceliyor. Sonucu birkaç gün içinde e-posta ve WhatsApp üzerinden sana bildireceğiz.\n\nSevgiyle,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nYour application for *{{2}}* has reached us, thank you!\n\nOur team is reviewing it with care. We will let you know the outcome by email and WhatsApp within a few days.\n\nWarm regards,\n*NO Tiyatro*',
  },
  approved: {
    tr: 'Merhaba *{{1}}*,\n\nGüzel bir haberimiz var: *{{2}}* başvurun onaylandı!\n\nYerini kesinleştirmek için ödemeni aşağıdaki bağlantıdan tamamlayabilirsin. Kontenjan ödeme sırasına göre doluyor.\n\n💳 *Ödeme bağlantın*\n{{3}}\n\nTüm ayrıntıları e-posta adresine de gönderdik.\n\nSahnede görüşmek üzere,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nGood news: your application for *{{2}}* has been approved!\n\nTo secure your place, please complete your payment using the link below. Places are confirmed in order of payment.\n\n💳 *Your payment link*\n{{3}}\n\nWe have also sent all the details to your email.\n\nSee you on stage,\n*NO Tiyatro*',
  },
  rejected: {
    tr: 'Merhaba *{{1}}*,\n\n*{{2}}* için başvurduğun ve bu yolculuğu bizimle paylaşmak istediğin için teşekkür ederiz.\n\nProgramın kontenjanı sınırlı olduğundan bu dönem başvurunu olumlu değerlendiremedik. Yeni atölye ve kamplarımızda seni aramızda görmeyi çok isteriz.\n\nAyrıntıları e-posta adresine gönderdik.\n\nSevgiyle,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nThank you for applying to *{{2}}* and for wanting to share this journey with us.\n\nAs places are limited, we are unable to offer you a place this time. We would love to welcome you to one of our upcoming workshops or camps.\n\nWe have sent the details to your email.\n\nWarm regards,\n*NO Tiyatro*',
  },
  reminder: {
    tr: 'Merhaba *{{1}}*,\n\n*{{2}}* başvurunuzu onaylamaktan mutluluk duyduk. Ödemenin henüz tamamlanmadığını gördük; gözden kaçmış olabilir diye küçük bir hatırlatma yapmak istedik.\n\n💳 *Ödeme bağlantınız*\n{{3}}\n\nPlanlarınız değiştiyse hiç sorun değil, bu mesajı yanıtlamanız yeterli.\n\nSevgiyle,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nWe were delighted to approve your application for *{{2}}*. We noticed the payment has not been completed yet, so here is a gentle reminder in case it slipped through.\n\n💳 *Your payment link*\n{{3}}\n\nIf your plans have changed, no problem at all, just reply to this message.\n\nWarm regards,\n*NO Tiyatro*',
  },
  transferred: {
    tr: 'Merhaba *{{1}}*,\n\nÖnceki kaydın ve ödemen *{{2}}* programının yeni tarihlerine aktarıldı; kaydın onaylandı. ✓\n\nEk bir ödeme yapmana gerek yok. Saat, mekân ve eğitmenlerde değişiklik yok. Ayrıntıları e-posta adresine de gönderdik.\n\nSahnede görüşmek üzere,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nYour earlier registration and payment have been moved to the new dates of *{{2}}*, and your place is confirmed. ✓\n\nThere is nothing more to pay. The hours, venue and tutors stay the same. We have also sent the details to your email.\n\nSee you on stage,\n*NO Tiyatro*',
  },
  expired: {
    tr: 'Merhaba *{{1}}*,\n\n*{{2}}* başvurunuz onaylanmıştı; ancak ödeme 72 saat içinde tamamlanmadığı için başvurunuzu iptal ettik ve yerinizi bekleyenlere açtık.\n\nHâlâ katılmak isterseniz kontenjan elverdiği sürece notiyatro.com üzerinden yeniden başvurabilirsiniz. Ödemeyi zaten yaptıysanız bu mesajı yanıtlamanız yeterli.\n\nSevgiyle,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nYour application for *{{2}}* had been approved, but as the payment was not completed within 72 hours, we have cancelled it and released the place.\n\nIf you would still like to join, you are welcome to apply again on notiyatro.com, subject to availability. If you have already paid, just reply to this message.\n\nWarm regards,\n*NO Tiyatro*',
  },
  paid: {
    tr: 'Merhaba *{{1}}*,\n\nÖdemen bize ulaştı, *{{2}}* kaydın kesinleşti. ✓\n\nProgram bilgilerini e-posta adresine gönderdik. Tarih yaklaştığında saat, mekân ve hazırlık notlarını ayrıca paylaşacağız.\n\nSahnede görüşmek üzere,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nWe have received your payment, and your place on *{{2}}* is confirmed. ✓\n\nWe have sent the programme details to your email. Closer to the date, we will share the schedule, venue and preparation notes.\n\nSee you on stage,\n*NO Tiyatro*',
  },
};
export const templateName = (kind) => process.env[TPL[kind][0]] || TPL[kind][1];
export function templateDefs() {
  const out = [];
  for (const [kind, langs] of Object.entries(TEMPLATE_TEXT)) {
    for (const [lang, text] of Object.entries(langs)) {
      const n = (text.match(/\{\{\d\}\}/g) || []).length;
      out.push({ name: templateName(kind), category: 'UTILITY', language: lang, components: [{ type: 'BODY', text, example: { body_text: [EX[lang].slice(0, n)] } }] });
    }
  }
  return out;
}
