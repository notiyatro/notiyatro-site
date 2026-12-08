// Başvuru ve ödeme bildirimleri: Meta'da onaylanmış "utility" şablonlarıyla WhatsApp'tan gönderilir.
// Yalnızca başvuru formunda WhatsApp bildirim kutusunu işaretleyenlere gider; "DUR" yazanlara gitmez.
// Şablonlar 360dialog'da Türkçe "tr" ve İngilizce "en" dilinde aynı adla oluşturulur. Ad, Netlify'da değiştirilebilir:
//   basvuru_alindi    (WA_TPL_RECEIVED)  {{1}} ad, {{2}} program                 — başvuru alındı
//   basvuru_onaylandi (WA_TPL_APPROVED)  {{1}} ad, {{2}} program, {{3}} ödeme linki — başvuru onaylandı
//   basvuru_sonucu    (WA_TPL_REJECTED)  {{1}} ad, {{2}} program                 — başvuru olumsuz
//   odeme_alindi      (WA_TPL_PAID)      {{1}} ad, {{2}} program                 — ödeme alındı, kayıt tamam
// Şablon henüz onaylanmamışsa gönderim başarısız olur ve sessizce geçilir (e-posta yine gider).
import { waReady, waId, getChat, sendTemplate } from './wa.mjs';

const TPL = { received: ['WA_TPL_RECEIVED', 'basvuru_alindi'], approved: ['WA_TPL_APPROVED', 'basvuru_onaylandi'], rejected: ['WA_TPL_REJECTED', 'basvuru_sonucu'], paid: ['WA_TPL_PAID', 'odeme_alindi'], reminder: ['WA_TPL_REMINDER', 'odeme_hatirlatma'] };
const PREVIEW = {
  received: (p) => `Başvuru alındı bildirimi: ${p[1]}`,
  approved: (p) => `Başvuru onay bildirimi: ${p[1]} · ${p[2]}`,
  rejected: (p) => `Başvuru sonuç bildirimi (olumsuz): ${p[1]}`,
  paid: (p) => `Ödeme onay bildirimi: ${p[1]}`,
  reminder: (p) => `Ödeme hatırlatması: ${p[1]}`,
};

export async function waNotify(app, kind, { program, link, hon } = {}) {
  try {
    const name = TPL[kind] && (process.env[TPL[kind][0]] || TPL[kind][1]);
    if (!name || !waReady() || !app || app.waOptIn !== true) return false;
    const to = waId(app.phone);
    if (!to) return false;
    const chat = await getChat(to);
    if (chat?.optOut) return false;
    const first = String((app.guardian?.name && app.minor ? app.guardian.name : app.name) || '').trim().split(/\s+/)[0] || '';
    const lang = app.lang === 'en' ? 'en' : 'tr';
    const params = [kind === 'reminder' && lang === 'tr' && hon ? `${first} ${hon}` : first, program || app.program || ''];
    if (kind === 'approved' || kind === 'reminder') params.push(link || '');
    const r = await sendTemplate(to, name, lang, params, 'system', PREVIEW[kind](params));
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
    tr: 'Merhaba {{1}}, NO Tiyatro’ya {{2}} için yaptığın başvuru bize ulaştı. Ekibimiz başvurunu değerlendirip sana e-posta ve WhatsApp üzerinden dönüş yapacak. Teşekkürler!',
    en: 'Hi {{1}}, we have received your application for {{2}} at NO Tiyatro. Our team will review it and get back to you by email and WhatsApp. Thank you!',
  },
  approved: {
    tr: 'Merhaba {{1}}, {{2}} başvurun onaylandı! Kaydını tamamlamak için ödemeni şu bağlantıdan yapabilirsin: {{3}} Ayrıntılar e-posta adresine de gönderildi.',
    en: 'Hi {{1}}, your application for {{2}} has been approved! To complete your registration, you can pay here: {{3}} The details have also been sent to your email.',
  },
  rejected: {
    tr: 'Merhaba {{1}}, {{2}} başvurun için teşekkür ederiz. Programın sınırlı kontenjanı nedeniyle bu dönem başvurunu olumlu değerlendiremedik. Ayrıntıları e-posta adresine gönderdik.',
    en: 'Hi {{1}}, thank you for applying to {{2}}. Due to the limited number of places, we are unable to offer you a place this time. We have sent the details to your email.',
  },
  reminder: {
    tr: 'Merhaba *{{1}}*,\n\n*{{2}}* başvurunuzu onaylamaktan mutluluk duyduk. Ödemenin henüz tamamlanmadığını gördük; gözden kaçmış olabilir diye küçük bir hatırlatma yapmak istedik.\n\n💳 *Ödeme bağlantınız*\n{{3}}\n\nPlanlarınız değiştiyse hiç sorun değil, bu mesajı yanıtlamanız yeterli.\n\nSevgiyle,\n*NO Tiyatro*',
    en: 'Hello *{{1}}*,\n\nWe were delighted to approve your application for *{{2}}*. We noticed the payment has not been completed yet, so here is a gentle reminder in case it slipped through.\n\n💳 *Your payment link*\n{{3}}\n\nIf your plans have changed, no problem at all, just reply to this message.\n\nWarm regards,\n*NO Tiyatro*',
  },
  paid: {
    tr: 'Merhaba {{1}}, {{2}} ödemen alındı ve kaydın tamamlandı. Program bilgileri e-posta adresine gönderildi. Görüşmek üzere!',
    en: 'Hi {{1}}, we have received your payment for {{2}} and your registration is complete. The programme details have been sent to your email. See you soon!',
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
