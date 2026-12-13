// Panel: "Fatura kes" — ödemeye ait e-Arşiv faturasını eLogo üzerinden keser.
// Fatura YALNIZCA panelde önizleme görülüp onaylanınca kesilir (otomatik kesim yok) ve yalnızca sahip rolü kesebilir.
// Alıcı bilgileri ödemeyi yapanın sitede doldurduğu fatura bilgilerinden gelir; panelde düzeltilebilir.
// Yasal süre: hizmet tamamlandıktan sonra en geç 7 gün (VUK 231/5) — etkinlik bitiş tarihi + 7 gün panelde gösterilir.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { adminGate, json, clean, apps, program } from './lib/apps.mjs';
import { orders } from './lib/store.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { tcOk, vknOk } from './lib/invoice.mjs';
import { elogoReady, withSession, sendEArchive, status, pdf, isEInvoiceUser, designFrom } from './lib/elogo.mjs';
// Görsel tasarım kaynağı: portalda kesilmiş, görünümü onaylı bir e-Arşiv faturası (NOA2026000000005).
const DESIGN_ETTN = process.env.ELOGO_DESIGN_ETTN || '4BB7C93B-129C-4B96-91E1-8B7105298F0A';
async function design(sid) {
  let d = await inv().get('cfg/design', { type: 'json' }).catch(() => null);
  if (d && d.b64) return d;
  d = await designFrom(sid, DESIGN_ETTN);
  if (!d) throw new Error('Görsel tasarım eLogo\'dan alınamadı.');
  await inv().setJSON('cfg/design', { ...d, from: DESIGN_ETTN, at: new Date().toISOString() });
  return d;
}
import { buildEArchive, SUPPLIER } from './lib/ubl.mjs';
import { sendMail } from './lib/mail.mjs';
import { codes } from './lib/codes.mjs';
import { invoiceMail } from './lib/invoicemail.mjs';
import data from '../../data/programs.json' with { type: 'json' };
import { applyOverrides } from './lib/progcfg.mjs';

const inv = () => getStore({ name: 'invoices', consistency: 'strong' });
const MONTHS = ['ocak', 'şubat', 'mart', 'nisan', 'mayıs', 'haziran', 'temmuz', 'ağustos', 'eylül', 'ekim', 'kasım', 'aralık'];
const iso = (y, m, d) => `${y}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
const addDays = (s, n) => { const d = new Date(s + 'T12:00:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const trNow = () => { const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Istanbul', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map((x) => [x.type, x.value])); return { date: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}:${p.second}` }; };

// "22–24 Ocak 2027 · Yer" / "30 Ocak–1 Şubat 2027" / "8 Mayıs 2027" → bitiş günü
export function eventEnd(p) {
  const txt = String((p && p.date && (p.date.tr || p.date)) || '').split('·')[0].toLocaleLowerCase('tr');
  const year = (txt.match(/(20\d\d)/) || [])[1];
  const hits = [...txt.matchAll(/(?<!\d)(\d{1,2})(?!\d)\s*(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)?/g)].filter((m) => !/20\d\d/.test(m[0]) && Number(m[1]) <= 31);
  if (!year || !hits.length) return p && p.start ? p.start : null;
  const last = hits[hits.length - 1];
  const mon = last[2] || (txt.match(/(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)/) || [])[1];
  if (!mon) return p.start || null;
  return iso(year, MONTHS.indexOf(mon) + 1, Number(last[1]));
}
const dateText = (p) => String((p && p.date && p.date.tr) || '').split('·')[0].trim();
const CATEGORY = { atolye: 'program', kamp: 'program', uyelik: 'membership', shop: 'shop', gift: 'giftcard' };
const SERVICE = { gift: 'Hediye Çeki Bedeli', atolye: 'Kısa Süreli Eğitim ve Organizasyon Hizmet Bedeli', kamp: 'Kamp Eğitim ve Organizasyon Hizmet Bedeli', uyelik: 'Sanat Kulübü Üyelik Bedeli' };

async function source(ref) {
  if (ref.kind === 'order') {
    const o = await orders().get(ref.id, { type: 'json' }); if (!o || o.status !== 'paid' || o.type === 'gift') return null;
    // Hediye çeki satışı avanstır, faturası kesilmez; çek kullanıldığında atölye/kampın tamamı katılımcı adına faturalanır.
    if (o.giftUsed === undefined && o.code && o.discount > 0) { const c = await codes().get(o.code, { type: 'json' }).catch(() => null); o.giftUsed = c && c.type === 'gift' ? o.discount : 0; }
    return { o };
  }
  const a = await apps().get(ref.id, { type: 'json' }); return a && a.status === 'paid' ? { a } : null;
}

// Ödeme kaydından fatura taslağı (önizleme) — alıcı, ödemeyi yapanın girdiği fatura bilgileridir.
function prepare({ o, a }) {
  const r = o || a, p = program(r.programId), type = (o && o.type) || (p && p.type) || 'atolye';
  const fi = r.invoice || null, guardian = r.guardian && r.guardian.name ? r.guardian : null;
  const participant = [r.name, r.partner && r.partner.name].filter(Boolean).join(', ');
  const paidAt = (o ? o.updatedAt || o.createdAt : a.paidAt || a.createdAt || '').slice(0, 10);
  const end = type === 'atolye' || type === 'kamp' ? eventEnd(p) : null;
  const base = end || paidAt;
  const buyer = fi ? (fi.type === 'corp'
    ? { kind: 'corp', id: fi.vkn, name: fi.title, office: fi.office }
    : { kind: 'ind', id: fi.foreign ? '11111111111' : fi.tckn, name: fi.name, foreign: !!fi.foreign })
    : { kind: 'ind', id: '', name: guardian ? guardian.name : r.name };
  Object.assign(buyer, { street: fi ? fi.address : (o && o.address) || '', district: fi ? fi.district : '', city: fi ? fi.city : (o && o.city) || r.city || '', country: fi ? fi.country : 'Türkiye', countryCode: fi ? fi.countryCode : 'TR', email: (guardian && guardian.email) || r.email || '', phone: (guardian && guardian.phone) || r.phone || '' });
  const giftPart = (o && o.giftUsed) || 0;
  const amount = Math.round(((Number(o ? o.amount : a.amountDue) || 0) + giftPart) * 100) / 100;
  const title = type === 'shop' ? 'NO Tiyatro Hediyeler' : type === 'gift' ? 'NO Tiyatro' : (p && p.title && p.title.tr) || String(r.program || '').split(' · ')[0];
  const lines = type === 'shop' && Array.isArray(o.items)
    ? [{ name: `NO Tiyatro Hediyeler: ${o.items.map((i) => `${i.qty || 1} x ${i.name || i.title || i.id}`).join(', ')}`, total: amount, vatRate: 20 }]
    : [{ name: `${title} ${SERVICE[type] || SERVICE.atolye}`, total: amount, vatRate: (p && p.vat) || 20 }];
  const label = type === 'kamp' ? 'Kamp' : type === 'uyelik' ? 'Üyelik' : 'Atölye';
  const money = (n) => Number(n).toLocaleString('tr-TR', { minimumFractionDigits: 2 }) + ' TL';
  const gift = giftPart > 0 ? [`Bu tutarın ${money(giftPart)} kısmı NO Tiyatro hediye çeki ile ödenmiştir.`] : [];
  const notes = type === 'shop' || type === 'gift' ? [`Sipariş No: ${o.orderId}`, ...gift] : [`${label} Adı: ${title}`, ...(dateText(p) && type !== 'uyelik' ? [`${label} Tarihleri: ${dateText(p)}`] : []), `${label} Katılımcısı: ${participant}`, ...gift];
  return {
    ref: o ? { kind: 'order', id: o.orderId } : { kind: 'app', id: a.id },
    type, title, giftUsed: (o && o.giftUsed) || 0, delivery: o && o.delivery || null, buyer, lines, notes, lang: r.lang === 'en' ? 'en' : 'tr', currency: r.currency || (p && p.currency) || 'TRY', missing: !fi,
    payment: { method: o ? (o.paidBy === 'gift' ? 'gift' : giftPart > 0 ? 'card+gift' : 'card') : a.paidBy === 'card' ? 'card' : 'bank', date: paidAt },
    event: { start: p && p.start, end, text: dateText(p) }, deadline: addDays(base, 7),
  };
}

// Sitede kaydı olmayan ödeme için fatura taslağı. Alıcı bilgileri formdan gelir.
function prepareManual(m) {
  const type = m.type === 'kamp' ? 'kamp' : 'atolye';
  const title = clean(m.title, 200);
  const date = /^\d{4}-\d{2}-\d{2}$/.test(String(m.payDate || '')) ? m.payDate : '';
  const amount = Math.round(Number(m.amount) * 100) / 100;
  const end = /^\d{4}-\d{2}-\d{2}$/.test(String(m.eventEnd || '')) ? m.eventEnd : null;
  if (!title) return { error: 'Program adı eksik.' };
  if (!date || date > trNow().date) return { error: 'Ödeme tarihi geçersiz.' };
  if (!(amount > 0)) return { error: 'Tutar geçersiz.' };
  const label = type === 'kamp' ? 'Kamp' : 'Atölye', text = clean(m.eventText, 80), part = clean(m.participant, 200);
  return {
    ref: null, type, title, giftUsed: 0, delivery: null, buyer: { country: 'Türkiye', countryCode: 'TR' },
    lines: [{ name: `${title} ${SERVICE[type]}`, total: amount, vatRate: 20 }],
    notes: [`${label} Adı: ${title}`, ...(text ? [`${label} Tarihleri: ${text}`] : []), ...(part ? [`${label} Katılımcısı: ${part}`] : [])],
    lang: 'tr', currency: 'TRY', missing: true, payment: { method: m.method === 'card' ? 'card' : 'bank', date },
    event: { start: null, end, text }, deadline: addDays(end || date, 7),
  };
}

function validate(f) {
  const b = f.buyer || {}, id = String(b.id || '').replace(/\D/g, '');
  if (b.kind === 'corp') { if (!(vknOk(id) || tcOk(id))) return 'Vergi numarası geçersiz.'; if (!b.office || b.office.length < 2) return 'Vergi dairesi eksik.'; }
  else if (!(id === '11111111111' || tcOk(id))) return 'T.C. kimlik numarası geçersiz.';
  if (!b.name || b.name.length < 3) return 'Alıcı adı eksik.';
  if (!b.street || b.street.length < 5) return 'Adres eksik.';
  if (!b.city || b.city.length < 2) return 'İl eksik.';
  if (!Array.isArray(f.lines) || !f.lines.length || f.lines.some((l) => !(l.total > 0) || !l.name)) return 'Fatura satırı eksik.';
  if ((f.currency || 'TRY') !== 'TRY' && !(f.fx > 0)) return 'Döviz kuru eksik.';
  return null;
}

async function pull(rec) {
  return withSession(async (sid) => {
    const st = await status(sid, rec.ettn);
    if (st.done) {
      rec.status = 'issued'; if (st.no && st.no.length === 16) rec.no = st.no;
      if (!rec.pdfHash) { const buf = await pdf(sid, rec.ettn); if (buf) { await inv().set(`pdf/${rec.id}`, buf); rec.pdf = true; rec.pdfHash = crypto.createHash('sha256').update(buf).digest('hex'); rec.pdfAt = new Date().toISOString(); rec._pdf = buf; } }
    } else if (st.failed) { rec.status = 'failed'; rec.error = st.message || 'eLogo belgeyi reddetti.'; }
    else rec.status = rec.draft ? 'draft' : 'sending';
    rec.eStatus = st.status; rec.eMessage = st.message; rec.updatedAt = new Date().toISOString();
    return rec;
  });
}

async function mailBuyer(rec, buf) {
  if (!rec.email || !buf || rec.mailedAt) return rec;
  const m = invoiceMail(rec);
  await sendMail(rec.email, { subject: m.subject, html: m.html, text: m.text, attachments: [{ filename: `${rec.no || 'fatura'}.pdf`, content: buf, contentType: 'application/pdf' }] });
  rec.mailedAt = new Date().toISOString();
  return rec;
}

export default async (req) => {
  await applyOverrides();
  const u = new URL(req.url);
  if (req.method === 'GET') {
    const denied = await adminGate(req); if (denied) return denied;
    const p = u.searchParams.get('prep');
    if (p) { const [kind, id] = p.split(':'); const s = await source({ kind: kind === 'order' ? 'order' : 'app', id: clean(id, 40) }); return s ? json(200, prepare(s)) : json(404, { error: 'not_paid' }); }
    const programs = Object.fromEntries(data.programs.map((x) => [x.id, { title: (x.title && x.title.tr) || x.id, start: x.start || null, vat: x.vat ?? 20, type: x.type, end: x.type === 'atolye' || x.type === 'kamp' ? eventEnd(x) : null, text: dateText(x) }]));
    return json(200, { ready: elogoReady(), draft: process.env.ELOGO_DRAFT === '1', programs });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (!elogoReady()) return json(503, { error: 'eLogo bağlantısı kurulmadı (ELOGO_USER / ELOGO_PASS).' });

  if (b.action === 'ping') { try { const d = await withSession((sid) => design(sid)); return json(200, { ok: true, design: d.filename, size: d.b64.length }); } catch (e) { return json(502, { error: e.message }); } }
  // Görsel tasarımın (XSLT) fatura satırı tablosunda hangi UBL alanlarını gösterdiğini okumak için (salt okunur).
  if (b.action === 'design-lines') {
    try {
      const d = await withSession((sid) => design(sid)); const x = Buffer.from(d.b64, 'base64').toString('utf8').replace(/base64,[A-Za-z0-9+/=]{200,}/g, 'base64,…');
      const hits = []; const re = /(cac:Item|InvoiceLine\/cbc:Note|cbc:Note|SellersItemIdentification|cbc:Description|Açıklama|Malzeme)/g; let m;
      while ((m = re.exec(x)) && hits.length < 60) { hits.push(x.slice(Math.max(0, m.index - 160), m.index + 220)); re.lastIndex = m.index + 220; }
      return json(200, { filename: d.filename, hits });
    } catch (e) { return json(502, { error: e.message }); }
  }
  if (b.action === 'refresh') {
    const id = clean(b.id, 40); const rec = await inv().get(`i/${id}`, { type: 'json' }); if (!rec || !rec.ettn) return json(404, { error: 'not_found' });
    try { await pull(rec); } catch (e) { return json(502, { error: e.message }); }
    const buf = rec._pdf; delete rec._pdf;
    if (rec.status === 'issued' && rec.mailBuyer && buf) await mailBuyer(rec, buf).catch((e) => { rec.mailError = String(e.message || e).slice(0, 200); });
    await inv().setJSON(`i/${id}`, rec);
    return json(200, { invoice: rec });
  }

  if (b.action !== 'issue') return json(400, { error: 'action' });
  if (b.confirm !== true) return json(400, { error: 'confirm' });
  // "manual": sitede kaydı olmayan ödeme (ör. siteden önce havaleyle alınmış). Ödeme bilgisi panelde girilir.
  const manual = b.ref && b.ref.kind === 'manual';
  let ref = manual ? null : { kind: b.ref && b.ref.kind === 'order' ? 'order' : 'app', id: clean(b.ref && b.ref.id, 40) };
  let base;
  if (manual) { base = prepareManual(b.manual || {}); if (base.error) return json(400, { error: base.error }); }
  else { const src = await source(ref); if (!src) return json(404, { error: 'Ödeme bulunamadı ya da ödenmiş görünmüyor.' }); base = prepare(src); }

  const f = b.form || {};
  const buyer = { ...base.buyer, ...Object.fromEntries(Object.entries(f.buyer || {}).map(([k, v]) => [k, typeof v === 'string' ? clean(v, 300) : v])) };
  buyer.id = String(buyer.id || '').replace(/\D/g, '');
  const form = { buyer, lines: (f.lines || base.lines).map((l) => ({ name: clean(l.name, 250), total: Math.round(Number(l.total) * 100) / 100, vatRate: [0, 1, 10, 20].includes(Number(l.vatRate)) ? Number(l.vatRate) : 20 })), notes: (f.notes || base.notes).map((n) => clean(n, 250)).filter(Boolean).slice(0, 8), currency: base.currency, fx: Number(f.fx) || null };
  const bad = validate(form); if (bad) return json(400, { error: bad });
  if (manual) { ref = { kind: 'manual', id: 'M' + crypto.createHash('sha256').update([buyer.id, base.payment.date, base.lines[0].total, base.title].join('|')).digest('hex').slice(0, 12).toUpperCase() }; base.ref = ref; }

  // Aynı ödemeye ikinci fatura kesilmesin.
  const { blobs } = await inv().list({ prefix: 'i/' });
  const all = (await Promise.all(blobs.map((x) => inv().get(x.key, { type: 'json' }).catch(() => null)))).filter(Boolean);
  const dup = all.find((i) => i.ref && i.ref.kind === ref.kind && i.ref.id === ref.id && i.status !== 'failed');
  if (dup) return json(409, { error: `Bu ödemenin faturası zaten var (${dup.no || dup.status}).` });

  // Site faturaları kendi serisinden gider (varsayılan NOW = notiyatro web): portalda elle kesilen NOA serisiyle asla çakışmaz.
  // Sıra, bu seride gönderilmiş (reddedilmemiş) son numaranın bir fazlası; eLogo'ya ulaşmayan deneme numara harcamaz.
  const prefix = (process.env.ELOGO_PREFIX || 'NOW').toUpperCase().slice(0, 3);
  const now0 = trNow(), serie = prefix + now0.date.slice(0, 4);
  const last = all.filter((i) => typeof i.no === 'string' && i.no.startsWith(serie) && i.status !== 'failed').reduce((m, i) => Math.max(m, Number(i.no.slice(7)) || 0), 0);
  const docNo = serie + String(last + 1).padStart(9, '0');
  const now = now0, uuid = crypto.randomUUID().toUpperCase(), id = `F${Date.now().toString(36).toUpperCase()}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
  const ublArgs = { no: docNo, uuid, date: now.date, time: now.time, buyer, lines: form.lines, notes: form.notes, currency: form.currency, fx: form.fx, pay: { code: { bank: '42', gift: '1' }[base.payment.method] || '48', date: base.payment.date, note: { bank: 'Havale/EFT', gift: 'NO Tiyatro hediye çeki', 'card+gift': 'Kredi kartı (notiyatro.com, Akbank Tosla) ve NO Tiyatro hediye çeki' }[base.payment.method] || 'Kredi kartı (notiyatro.com, Akbank Tosla)' } };
  let ubl = buildEArchive(ublArgs);
  const total = form.lines.reduce((s, l) => s + l.total, 0), vat = form.lines.reduce((s, l) => s + (l.total - Math.round(l.total / (1 + l.vatRate / 100) * 100) / 100), 0);
  const rec = { id, no: docNo, ettn: uuid, date: now.date, type: 'e-Arşiv', source: 'elogo-api', status: 'sending', name: buyer.name, email: buyer.email, taxTail: buyer.id === '11111111111' ? '' : buyer.id.slice(-4), amount: Math.round(total * 100) / 100, vat: Math.round(vat * 100) / 100, vatRate: form.lines[0].vatRate, currency: form.currency, desc: form.lines.map((l) => l.name).join(' + '), note: form.notes.join(' · '), ref, title: base.title, kind: base.type, category: CATEGORY[base.type] || 'program', delivery: base.delivery, lang: base.lang, event: base.event, deadline: base.deadline, mailBuyer: b.mail !== false, ublHash: crypto.createHash('sha256').update(ubl).digest('hex'), createdAt: new Date().toISOString() };

  try {
    await withSession(async (sid) => {
      if (buyer.kind === 'corp' && buyer.id.length === 10 && await isEInvoiceUser(sid, buyer.id)) throw Object.assign(new Error('Bu şirket e-Fatura mükellefi: e-Arşiv değil e-Fatura kesilmeli. Bu faturayı eLogo portalından e-Fatura olarak kes, sonra "Fatura ekle" ile panele işle.'), { code: 409 });
      const dsg = await design(sid);
      ubl = buildEArchive({ ...ublArgs, design: dsg });
      rec.ublHash = crypto.createHash('sha256').update(ubl).digest('hex');
      const sent = await sendEArchive(sid, uuid, ubl);
      rec.refId = sent.refId; rec.draft = sent.draft; rec.status = sent.draft ? 'draft' : 'sending';
    });
  } catch (e) {
    await logEvidence('invoice_issue_failed', ref.id, { ref, error: String(e.message).slice(0, 300) }, req).catch(() => {});
    return json(e.code || 502, { error: e.message });
  }
  await inv().setJSON(`i/${id}`, rec);
  await inv().set(`ubl/${id}`, ubl);
  await logEvidence('invoice_issue', ref.id, { invoice: id, ettn: uuid, amount: rec.amount, draft: !!rec.draft, ublHash: rec.ublHash, supplier: SUPPLIER.vkn }, req).catch(() => {});
  if (!rec.draft) { try { await new Promise((r) => setTimeout(r, 2500)); await pull(rec); const buf = rec._pdf; delete rec._pdf; if (rec.status === 'issued' && rec.mailBuyer && buf) await mailBuyer(rec, buf).catch(() => {}); await inv().setJSON(`i/${id}`, rec); } catch { /* panel "Yenile" ile tamamlanır */ } }
  return json(200, { invoice: rec });
};
export const config = { path: '/api/admin/einvoice' };
