// Başvuru ve ödeme bildirimleri: Meta'da onaylanmış "utility" şablonlarıyla WhatsApp'tan gönderilir.
// Yalnızca başvuru formunda WhatsApp bildirim kutusunu işaretleyenlere gider; "DUR" yazanlara gitmez.
// Şablonlar 360dialog'da Türkçe "tr" ve İngilizce "en" dilinde aynı adla oluşturulur. Ad, Netlify'da değiştirilebilir:
//   basvuru_alindi    (WA_TPL_RECEIVED)  {{1}} ad, {{2}} program                 — başvuru alındı
//   basvuru_onaylandi (WA_TPL_APPROVED)  {{1}} ad, {{2}} program, {{3}} ödeme linki — başvuru onaylandı
//   basvuru_sonucu    (WA_TPL_REJECTED)  {{1}} ad, {{2}} program                 — başvuru olumsuz
//   odeme_alindi      (WA_TPL_PAID)      {{1}} ad, {{2}} program                 — ödeme alındı, kayıt tamam
// Şablon henüz onaylanmamışsa gönderim başarısız olur ve sessizce geçilir (e-posta yine gider).
import { waReady, waId, getChat, sendTemplate } from './wa.mjs';

const TPL = { shipped: ['WA_TPL_SHIPPED', 'kargo_gonderildi_v1'], code: ['WA_TPL_CODE', 'indirim_kodu_v1'], received: ['WA_TPL_RECEIVED', 'basvuru_alindi_v3'], approved: ['WA_TPL_APPROVED', 'basvuru_onaylandi_v4'], rejected: ['WA_TPL_REJECTED', 'basvuru_sonucu_v3'], paid: ['WA_TPL_PAID', 'odeme_alindi_v3'], transferred: ['WA_TPL_TRANSFERRED', 'kayit_aktarildi_v3'], reminder: ['WA_TPL_REMINDER', 'odeme_hatirlatma_v4'], expired: ['WA_TPL_EXPIRED', 'basvuru_iptal_v4'], opened: ['WA_TPL_OPENED', 'kayitlar_acildi_v1'] };
// v4: ödeme ve yeniden başvuru bağlantısı metinde değil, dokunulabilir butonda. Meta onaylayana kadar v3 (link metinde) kullanılır.
const PREV_V3 = { approved: 'basvuru_onaylandi_v3', reminder: 'odeme_hatirlatma_v3', expired: 'basvuru_iptal_v3' };
const BTN = {
  code: { tr: ['Ödemeyi tamamla', 'https://notiyatro.com/odeme/?b={{1}}'] },
  approved: { tr: ['Ödemeyi tamamla', 'https://notiyatro.com/odeme/?b={{1}}'], en: ['Complete payment', 'https://notiyatro.com/en/payment/?b={{1}}'] },
  reminder: { tr: ['Ödemeyi tamamla', 'https://notiyatro.com/odeme/?b={{1}}'], en: ['Complete payment', 'https://notiyatro.com/en/payment/?b={{1}}'] },
  expired: { tr: ['Yeniden başvur', 'https://notiyatro.com/basvuru/'], en: ['Apply again', 'https://notiyatro.com/en/apply/'] },
  // Haber listesi: kayıtlar açıldı ({{1}} = program id; buton program sayfasına gider)
  opened: { tr: ['Başvur', 'https://notiyatro.com/program/{{1}}'], en: ['Apply', 'https://notiyatro.com/en/program/{{1}}'] },
};
const tokenOf = (link) => { try { return new URL(link).searchParams.get('b') || ''; } catch { return ''; } };
// Yeni şablonlar Meta onayını beklerken eski onaylı şablonla gönderilir.
const LEGACY = { received: 'basvuru_alindi_v2', approved: 'basvuru_onaylandi_v2', rejected: 'basvuru_sonucu_v2', paid: 'odeme_alindi_v2', transferred: 'kayit_aktarildi', reminder: 'odeme_hatirlatma', expired: 'basvuru_iptal' };
const PREVIEW = {
  shipped: (p) => `Kargo bildirimi: ${p[1]} · ${p[2]}`,
  code: (p) => `İndirim kodu bildirimi: ${p[1]} · ${p[2]}`,
  received: (p) => `Başvuru alındı bildirimi: ${p[1]}`,
  approved: (p) => `Başvuru onay bildirimi: ${p[1]} · ${p[2]}`,
  rejected: (p) => `Başvuru sonuç bildirimi (olumsuz): ${p[1]}`,
  paid: (p) => `Ödeme onay bildirimi: ${p[1]}`,
  transferred: (p) => `Kayıt aktarım bildirimi: ${p[1]}`,
  reminder: (p) => `Ödeme hatırlatması: ${p[1]}`,
  expired: (p) => `Başvuru iptal bildirimi (ödeme süresi doldu): ${p[1]}`,
  opened: (p) => `Kayıtlar açıldı bildirimi (haber listesi): ${p[1]}`,
};

export async function waNotify(app, kind, { program, link, hon } = {}) {
  try {
    const name = TPL[kind] && (process.env[TPL[kind][0]] || TPL[kind][1]);
    if (!name || !waReady() || !app || app.waOptIn !== true) return false;
    // Onaylı 'kayıt aktarıldı' şablonu tarih değişikliğini anlatıyor; ISC Winter'da eğitmen değişti, bu yüzden şablon gönderilmez.
    if (kind === 'transferred' && app.programId === 'isc-winter-2027') return false;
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
    let r;
    if (BTN[kind] && name.endsWith('_v4')) {
      // v4: link yerine buton. Gövdede yalnızca ad ve program var.
      const tok = BTN[kind][lang][1].includes('{{1}}') ? tokenOf(link) : '';
      if (!BTN[kind][lang][1].includes('{{1}}') || tok) r = await sendTemplate(to, name, lang, params.slice(0, 2), 'system', `${PREVIEW[kind](params)} · [Buton: ${BTN[kind][lang][0]}]`, tok);
      if (!r?.ok) r = await sendTemplate(to, PREV_V3[kind], lang, params, 'system', PREVIEW[kind](params));
    } else r = await sendTemplate(to, name, lang, params, 'system', PREVIEW[kind](params));
    if (!r.ok && LEGACY[kind] && LEGACY[kind] !== name) r = await sendTemplate(to, LEGACY[kind], lang, params, 'system', PREVIEW[kind](params));
    return r.ok;
  } catch (e) {
    console.error('wa notify', kind, e.message);
    return false;
  }
}

// Şablon metinleri (Meta onayı için). Değişken metnin başında ya da sonunda olamaz.
const EX = { tr: ['Ayşe Hanım', 'Prague Film School — Acting for Film', 'https://notiyatro.com/odeme/?b=ornek'], en: ['Ayşe', 'Prague Film School — Acting for Film', 'https://notiyatro.com/en/payment/?b=sample'] };
const EXK = { shipped: { tr: ['Ayşe', 'Aras Kargo', '6096570000000'] }, code: { tr: ['Ayşe Hanım', 'GITIS — Stanislavski Technique', 'ORNEK10'] } };
export const TEMPLATE_TEXT = {
  shipped: {
    tr: "Merhaba {{1}},\n\nNO Tiyatro gönderin *{{2}}* ile kargoya verildi.\n\nTakip numaran: *{{3}}*\n\nTakip bağlantısını e-posta adresine de gönderdik.\n\nSevgiyle,\n*NO Tiyatro*",
  },
  code: {
    tr: "Merhaba {{1}},\n\n*{{2}}* için sana özel indirim kodun hazır: *{{3}}*\n\nÖdeme sayfasında \"İndirim kodun ya da hediye çekin var mı?\" alanına yazman yeterli. Ayrıntıları e-posta adresine de gönderdik.\n\nSevgiyle,\n*NO Tiyatro*",
  },
  received: {
    tr: "Merhaba {{1}},\n\n*{{2}}* başvurun bize ulaştı, teşekkür ederiz.\n\nEkibimiz başvurunu özenle inceliyor. Sonucu *birkaç gün içinde* e-posta ve WhatsApp üzerinden bildireceğiz.\n\nSevgiyle,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nThank you, your application for *{{2}}* has reached us.\n\nOur team is reviewing it with care. We will share the outcome *within a few days* by email and WhatsApp.\n\nWarm regards,\n*NO Tiyatro*",
  },
  approved: {
    tr: "Merhaba {{1}},\n\nGüzel bir haberimiz var: *{{2}}* başvurun *onaylandı.*\n\nYerini kesinleştirmek için ödemeni aşağıdaki *Ödemeyi tamamla* butonundan sitemizde yapabilirsin. Kontenjan *ödeme sırasına göre* doluyor.\n\nTüm ayrıntılar e-posta adresinde.\n\nSahnede görüşmek üzere,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nGood news: your application for *{{2}}* has been *approved.*\n\nTo secure your place, please complete your payment on our website with the *Complete payment* button below. Places are confirmed *in order of payment.*\n\nAll the details are in your inbox.\n\nSee you on stage,\n*NO Tiyatro*",
  },
  rejected: {
    tr: "Merhaba {{1}},\n\n*{{2}}* için başvurduğun ve bu yolculuğu bizimle paylaşmak istediğin için teşekkür ederiz.\n\nKontenjan sınırlı olduğundan bu dönem başvurunu olumlu değerlendiremedik. *Yeni atölye ve kamplarımızda* seni aramızda görmeyi çok isteriz.\n\nSevgiyle,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nThank you for applying to *{{2}}* and for wanting to share this journey with us.\n\nAs places are limited, we are unable to offer you a place this time. We would love to welcome you to one of our *upcoming workshops or camps.*\n\nWarm regards,\n*NO Tiyatro*",
  },
  reminder: {
    tr: "Merhaba {{1}},\n\n*{{2}}* başvurunuz onaylanmıştı; ödemenin henüz tamamlanmadığını gördük. Gözden kaçmış olabilir diye kısa bir hatırlatma yapmak istedik. Ödemenizi aşağıdaki *Ödemeyi tamamla* butonundan sitemizde yapabilirsiniz.\n\nKontenjan sınırlı olduğu için yerinizi *48 saat* daha ayırabiliyoruz. Planlarınız değiştiyse bu mesajı yanıtlamanız yeterli.\n\nSevgiyle,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nYour application for *{{2}}* was approved, but the payment has not been completed yet, so here is a short reminder in case it slipped through. You can complete it on our website with the *Complete payment* button below.\n\nAs places are limited, we can hold your place for *48 more hours.* If your plans have changed, simply reply to this message.\n\nWarm regards,\n*NO Tiyatro*",
  },
  transferred: {
    tr: "Merhaba {{1}},\n\nÖnceki kaydın ve ödemen *{{2}}* programının yeni tarihlerine aktarıldı. Kaydın *onaylandı.*\n\nEk bir ödeme yapmana gerek yok; saat, mekân ve eğitmenlerde değişiklik yok. Ayrıntılar e-posta adresinde.\n\nSahnede görüşmek üzere,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nYour earlier registration and payment have been moved to the new dates of *{{2}}*, and your place is *confirmed.*\n\nThere is nothing more to pay; the hours, venue and tutors stay the same. The details are in your inbox.\n\nSee you on stage,\n*NO Tiyatro*",
  },
  expired: {
    tr: "Merhaba {{1}},\n\n*{{2}}* başvurunuz onaylanmıştı; ancak ödeme *72 saat* içinde tamamlanmadığı için başvurunuzu iptal ettik ve yerinizi bekleyenlere açtık.\n\nHâlâ katılmak isterseniz *kontenjan elverdiği sürece* aşağıdaki butondan yeniden başvurabilirsiniz. Ödemeyi zaten yaptıysanız bu mesajı yanıtlamanız yeterli.\n\nSevgiyle,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nYour application for *{{2}}* had been approved, but as the payment was not completed within *72 hours,* we have cancelled it and released the place.\n\nIf you would still like to join, you are welcome to apply again with the button below, *subject to availability.* If you have already paid, simply reply to this message.\n\nWarm regards,\n*NO Tiyatro*",
  },
  opened: {
    tr: "Merhaba {{1}},\n\nBeklediğin haber geldi: *{{2}}* için kayıtlar *şimdi açıldı!*\n\nHaber listesine katıldığın için ilk sen öğreniyorsun. Kontenjan sınırlı; başvurunu aşağıdaki *Başvur* butonundan yapabilirsin.\n\nSevgiyle,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nThe news you were waiting for: registration for *{{2}}* is *now open!*\n\nYou are hearing it first because you joined the notification list. Places are limited; you can apply with the *Apply* button below.\n\nWarm regards,\n*NO Tiyatro*",
  },
  paid: {
    tr: "Merhaba {{1}},\n\nÖdemen bize ulaştı; *{{2}}* kaydın *kesinleşti.*\n\nProgram bilgilerini e-posta adresine gönderdik. Tarih yaklaştığında saat, mekân ve hazırlık notlarını ayrıca paylaşacağız.\n\nSahnede görüşmek üzere,\n*NO Tiyatro*",
    en: "Hello {{1}},\n\nWe have received your payment; your place on *{{2}}* is *confirmed.*\n\nThe programme details are in your inbox. Closer to the date, we will share the schedule, venue and preparation notes.\n\nSee you on stage,\n*NO Tiyatro*",
  },
};
export const templateName = (kind) => process.env[TPL[kind][0]] || TPL[kind][1];
export function templateDefs() {
  const out = [];
  for (const [kind, langs] of Object.entries(TEMPLATE_TEXT)) {
    for (const [lang, text] of Object.entries(langs)) {
      const n = (text.match(/\{\{\d\}\}/g) || []).length;
      const ex = EXK[kind]?.[lang] || EX[lang];
      const components = [{ type: 'BODY', text, example: { body_text: [ex.slice(0, n)] } }];
      const b = BTN[kind]?.[lang];
      if (b) components.push({ type: 'BUTTONS', buttons: [{ type: 'URL', text: b[0], url: b[1], ...(b[1].includes('{{1}}') ? { example: [b[1].replace('{{1}}', kind === 'opened' ? 'gitis-2027-02/' : lang === 'en' ? 'sample' : 'ornek')] } : {}) }] });
      out.push({ name: templateName(kind), category: kind === 'opened' || kind === 'code' ? 'MARKETING' : 'UTILITY', language: lang, components });
    }
  }
  return out;
}

// Haber listesindekilere "kayıtlar açıldı" WhatsApp mesajı (Meta onaylı pazarlama şablonu, buton program sayfasına gider).
export async function waOpened(r, program) {
  try {
    if (!waReady() || !r || !r.phone || r.waOptIn !== true) return false;
    const to = waId(r.phone); if (!to) return false;
    const chat = await getChat(to); if (chat?.optOut) return false;
    const w = String(r.name || '').trim().split(/\s+/)[0].replace(/[^\p{L}'’-]/gu, '');
    const first = w ? w.charAt(0).toLocaleUpperCase('tr') + w.slice(1).toLocaleLowerCase('tr') : '';
    const lang = r.lang === 'tr' ? 'tr' : 'en';
    const params = [first, program.title.en];
    const res = await sendTemplate(to, templateName('opened'), lang, params, 'system', `${PREVIEW.opened(params)} · [Buton: ${BTN.opened[lang][0]}]`, program.id + '/');
    return !!res.ok;
  } catch (e) { console.error('wa opened', e.message); return false; }
}
