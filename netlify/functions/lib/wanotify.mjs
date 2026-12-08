// Başvuru ve ödeme bildirimleri: Meta'da onaylanmış "utility" şablonlarıyla WhatsApp'tan gönderilir.
// Yalnızca başvuru formunda WhatsApp bildirim kutusunu işaretleyenlere gider; "DUR" yazanlara gitmez.
// Şablon adları Netlify'da tanımlanır (Türkçe "tr" ve İngilizce "en" dilinde aynı adla oluşturulmalı):
//   WA_TPL_RECEIVED  {{1}} ad, {{2}} program                 — başvuru alındı
//   WA_TPL_APPROVED  {{1}} ad, {{2}} program, {{3}} ödeme linki — başvuru onaylandı
//   WA_TPL_PAID      {{1}} ad, {{2}} program                 — ödeme alındı, kayıt tamam
// Şablon adı tanımlı değilse o bildirim gönderilmez.
import { waReady, waId, getChat, sendTemplate } from './wa.mjs';

const TPL = { received: 'WA_TPL_RECEIVED', approved: 'WA_TPL_APPROVED', paid: 'WA_TPL_PAID' };
const PREVIEW = {
  received: (p) => `Başvuru alındı bildirimi: ${p[1]}`,
  approved: (p) => `Başvuru onay bildirimi: ${p[1]} · ${p[2]}`,
  paid: (p) => `Ödeme onay bildirimi: ${p[1]}`,
};

export async function waNotify(app, kind, { program, link } = {}) {
  try {
    const name = process.env[TPL[kind]];
    if (!name || !waReady() || !app || app.waOptIn !== true) return false;
    const to = waId(app.phone);
    if (!to) return false;
    const chat = await getChat(to);
    if (chat?.optOut) return false;
    const first = String((app.guardian?.name && app.minor ? app.guardian.name : app.name) || '').trim().split(/\s+/)[0] || '';
    const params = [first, program || app.program || ''];
    if (kind === 'approved') params.push(link || '');
    const r = await sendTemplate(to, name, app.lang === 'en' ? 'en' : 'tr', params, 'system', PREVIEW[kind](params));
    return r.ok;
  } catch (e) {
    console.error('wa notify', kind, e.message);
    return false;
  }
}
