// Birlikte Gel: ücreti arkadaşı ödeyen katılımcının kendi sözleşme onayı (/onay/?b=… ve /en/consent/?b=…).
import { byToken, apps, json, clean, program } from './lib/apps.mjs';
import { consentRecord, ageAt, readGuardian } from './lib/minor.mjs';
import { limit } from './lib/guard.mjs';
import { timeSpan } from './lib/tosla.mjs';
import { sendMail } from './lib/mail.mjs';
import { settings } from './lib/status.mjs';
import { legalBundle, logEvidence } from './lib/evidence.mjs';
import { T } from './lib/templates.mjs';
import { waNotify } from './lib/wanotify.mjs';
import { applyOverrides } from './lib/progcfg.mjs';

// Panelden önceden girilen ödeme (ör. havaleyle ödedi, onay formunu birazdan dolduracak): ad eşleşince kayda işlenir.
async function applyPreset(a) {
  const all = (await settings().get('preset-payments', { type: 'json' })) || [];
  const nm = (x) => String(x || '').toLocaleLowerCase('tr').replace(/[^a-zçğıöşü ]/g, '').replace(/\s+/g, ' ').trim();
  const i = all.findIndex((x) => x.programId === a.programId && nm(x.name) === nm(a.name));
  if (i < 0) return false;
  const x = all[i];
  Object.assign(a, { status: 'paid', paidAt: x.at, paidBy: x.paidBy || 'bank', amountDue: x.amount || null, paymentNote: x.note || null });
  if (x.partnerName) Object.assign(a, { pair: true, partner: { ...(a.partner || {}), name: x.partnerName } });
  a.history = [...(a.history || []), { at: new Date().toISOString(), status: 'paid', by: `panel · önceden girilen ödeme: havale ${x.amount || ''} TL` }];
  all.splice(i, 1); await settings().setJSON('preset-payments', all);
  return true;
}
// Önceden girilen ödeme işlendiyse kişiye kayıt onayı (e-posta + izin verdiyse WhatsApp) gider.
// Onay bağlantısının gerekçesi: aktarım, Birlikte Gel (ücreti eşi ödedi) ya da havale/panelden işlenen ödeme (29.12.2026).
const why = (a) => a.paidBy === 'transfer' ? 'transfer' : a.paidBy === 'pass' ? 'pass' : (a.pairWith || a.paidBy === 'pair') ? 'pair' : 'bank';
async function notifyPreset(a) {
  const now = new Date().toISOString();
  const ok = await sendMail(a.email, T.transferred(a, null)).catch(() => false);
  if (ok) a.mails = [...(a.mails || []), { at: now, type: 'transfer' }];
  const wa = await waNotify(a, 'transferred').catch(() => false);
  if (wa) a.waSent = [...(a.waSent || []), { at: now, type: 'transferred' }];
}

// Açık bağlantı (/onay/royal-central/): önceki kayıtlı katılımcılar, başvuru formu doldurmadan güncel sözleşmeyi onaylar.
async function openConsent(req, b) {
  const limited = await limit(req, 'consent-open', 12, 3600); if (limited) return limited;
  const p = program(clean(b.p, 60));
  if (!p || !p.consentLink) return json(404, { error: 'not_found' });
  const err = (k) => json(400, { error: k });
  const f = { name: clean(b.name, 100), birth: clean(b.birth, 10), email: clean(b.email, 120).toLowerCase(), phone: clean(b.phone, 25) };
  if (f.name.length < 3) return err('name');
  const yrs = ageAt(f.birth, p.start);
  if (yrs === null || yrs < 5 || yrs > 100) return err('birth');
  const minor = yrs < 18;
  let guardian = null;
  if (minor) { const g = readGuardian(b.guardian); if (g.error) return err(g.error); guardian = g.guardian; }
  else {
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return err('email');
    if (f.phone.replace(/\D/g, '').length < 7) return err('phone');
  }
  if (b.consent !== true) return err('consent');
  const rec = minor ? consentRecord(req, 'guardian', guardian.name) : consentRecord(req, 'participant', f.name);
  rec.via = 'open_link';
  rec.media = b.media === true;
  rec.texts = legalBundle(p.type === 'kamp' ? 'kamp' : 'atolye', b.lang === 'en' ? 'en' : 'tr');
  rec.ua = String(req.headers.get('user-agent') || '').slice(0, 300);
  const email = minor ? guardian.email : f.email, phone = minor ? guardian.phone : f.phone;
  const d10 = (x) => String(x || '').replace(/\D/g, '').slice(-10);
  const store = apps();
  const { blobs } = await store.list();
  const list = (await Promise.all(blobs.map((x) => store.get(x.key, { type: 'json' })))).filter((a) => a && a.programId === p.id && a.status !== 'rejected');
  const nm = (x) => String(x || '').toLocaleLowerCase('tr').replace(/[^a-zçğıöşü ]/g, '').trim();
  const match = list.find((a) => nm(a.name) === nm(f.name) && (a.email === email || (d10(a.phone) && d10(a.phone) === d10(phone))));
  const now = rec.at;
  if (match) {
    if (!(match.consent && match.consent.at)) match.consent = rec;
    if (b.waOptIn === true) match.waOptIn = true;
    match.media = b.media === true;
    if (match.status !== 'paid' && await applyPreset(match)) await notifyPreset(match);
    match.history = [...(match.history || []), { at: now, status: match.status, by: 'Sözleşme onaylandı (açık onay bağlantısı)' }];
    await store.setJSON(match.id, match);
    await logEvidence('consent_open_link', match.id, { programId: p.id, program: p.title.tr, form: { ...f, guardian }, consent: rec }, req);
    return json(200, { ok: true });
  }
  const id = `B${timeSpan().slice(2, 8)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
  const contact = minor ? { email: guardian.email, phone: guardian.phone, participantEmail: f.email || null, participantPhone: f.phone || null } : { email: f.email, phone: f.phone };
  const fresh = { id, programId: p.id, program: p.title.tr, lang: b.lang === 'en' ? 'en' : 'tr', name: f.name, birth: f.birth, ...contact, minor, age: yrs, guardian, filledBy: minor ? 'guardian' : 'self', consent: rec, source: 'consent_link', transferClaim: true, waOptIn: b.waOptIn === true, media: b.media === true, createdAt: now, status: 'pending', history: [{ at: now, status: 'pending', by: 'Açık sözleşme onay bağlantısı · önceki kayıt (aktarım bekliyor)' }]  };
  if (await applyPreset(fresh)) await notifyPreset(fresh);
  await store.setJSON(id, fresh);
  await logEvidence('consent_open_link', id, { programId: p.id, program: p.title.tr, form: { ...f, guardian }, consent: rec }, req);
  await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', { subject: `Sözleşme onayı (önceki kayıt) · ${f.name} · ${p.title.tr}`, html: `<p><b>${f.name}</b> ${p.title.tr} için güncel sözleşmeyi onay bağlantısından onayladı${minor ? ` (veli: ${guardian.name})` : ''}. Panelde Başvurular'da bekliyor; önceki kaydı doğruysa "Önceki kayıttan aktar (ödenmiş)" düğmesine basın.</p>`, text: `${f.name} sözleşmeyi onayladı. Panelde Başvurular'da bekliyor.` }).catch(() => {});
  return json(200, { ok: true });
}

export default async (req) => {
  await applyOverrides();
  const url = new URL(req.url);
  if (req.method === 'GET') {
    if (url.searchParams.get('p')) { const p = program(clean(url.searchParams.get('p'), 60)); if (!p || !p.consentLink) return json(404, { error: 'not_found' }); return json(200, { program: p.title.tr, programEn: p.title.en, kind: p.type === 'kamp' ? 'kamp' : 'atolye', start: p.start }); }
    const a = await byToken(clean(url.searchParams.get('b'), 60));
    if (!a) return json(404, { error: 'not_found' });
    return json(200, { name: a.name, program: a.program, kind: /^isc-/.test(a.programId || '') ? 'kamp' : 'atolye', lang: a.lang === 'en' ? 'en' : 'tr',
      reason: why(a), minor: !!a.minor, guardian: a.minor && a.guardian ? a.guardian.name : null, done: !!(a.consent && a.consent.at), doneAt: a.consent ? a.consent.at : null });
  }
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    if (b.p && !b.b) return openConsent(req, b);
    const a = await byToken(clean(b.b, 60));
    if (!a) return json(404, { error: 'not_found' });
    if (b.consent !== true) return json(400, { error: 'consent' });
    if (a.consent && a.consent.at) return json(200, { ok: true, already: true });
    let rec;
    if (a.minor) { const g = clean(b.guardianName, 100); if (g.length < 3) return json(400, { error: 'g_name' }); rec = consentRecord(req, 'guardian', g); }
    else rec = consentRecord(req, 'participant', a.name);
    rec.via = why(a) + '_link';
    rec.texts = legalBundle(/^isc-/.test(a.programId || '') ? 'kamp' : 'atolye', a.lang === 'en' ? 'en' : 'tr');
    rec.ua = String(req.headers.get('user-agent') || '').slice(0, 300);
    rec.media = b.media === true; a.media = b.media === true;
    a.consent = rec;
    await logEvidence('consent_' + rec.via, a.id, { programId: a.programId, program: a.program, name: a.name, email: a.email, minor: !!a.minor, consent: rec }, req);
    a.history = [...(a.history || []), { at: rec.at, status: a.status, by: why(a) === 'transfer' ? 'Sözleşme onaylandı (aktarım bağlantısı)' : why(a) === 'bank' ?'Sözleşme onaylandı (havale ödemesi onay bağlantısı)' : 'Sözleşme onaylandı (Birlikte Gel bağlantısı)' }];
    await apps().setJSON(a.id, a);
    return json(200, { ok: true });
  }
  return json(405, { error: 'method' });
};
export const config = { path: '/api/consent' };
