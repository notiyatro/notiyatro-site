// Onaylanan başvurunun ödeme sayfası için bilgi + "ödemeyi yaptım" bildirimi
import { readInvoice } from './lib/invoice.mjs';
import { byToken, apps, program, json, siteUrl, syncPartnerApp, resolvePair, splitShare, linkSplitPartner } from './lib/apps.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';
import { evaluate, markUsed } from './lib/codes.mjs';
import { findProgram, pairOf, readPartner, PAIR_LABEL } from './lib/catalog.mjs';
import { limit } from './lib/guard.mjs';
import { consentRecord, REL_TR } from './lib/minor.mjs';
import { legalBundle, logEvidence } from './lib/evidence.mjs';
import { applyOverrides } from './lib/progcfg.mjs';
import { planFor, isOpen, bounds } from './lib/plan.mjs';

export default async (req) => {
  await applyOverrides();
  const url = new URL(req.url);
  if (req.method === 'GET') {
    const a = await byToken(url.searchParams.get('b'));
    if (!a || !['approved', 'payment_reported', 'paid'].includes(a.status)) return json(404, { error: 'not_found' });
    const p = program(a.programId) || {};
    const tosla = !!(process.env.TOSLA_CLIENT_ID && process.env.TOSLA_API_USER && process.env.TOSLA_API_PASS);
    return json(200, {
      id: a.id, name: a.name, status: a.status, programId: a.programId, consentDone: !!(a.consent && a.consent.at),
      minor: !!a.minor, guardianName: a.guardian ? a.guardian.name : null, guardianRelation: a.guardian ? (REL_TR[a.guardian.relation] || null) : null,
      title: p.title || { tr: a.program, en: a.program }, date: p.date || null, priceText: p.priceText || null,
      price: typeof p.price === 'number' ? p.price : null, pair: typeof p.pair === 'number' ? p.pair : null, pairNet: p.pairNet ?? null, net: p.net ?? null, vat: p.vat ?? null, currency: p.currency || 'TRY',
      // Banka bilgileri: Netlify ortam değişkeniyle değiştirilebilir, yoksa aşağıdaki şirket hesabı kullanılır.
      iban: process.env.IBAN || 'TR32 0004 6001 9888 8000 1427 30', ibanName: process.env.IBAN_NAME || 'NO YAPIM VE ORGANİZASYON LTD. ŞTİ.', bank: process.env.IBAN_BANK || 'Akbank',
      desc: process.env.IBAN_DESC || 'Atölye Eğitim ve Organizasyon Hizmet Bedeli',
      card: tosla && typeof p.price === 'number' && p.price > 0,
      // Birlikte Gel: arkadaşı kendi payını ödediyse bu kişi yalnızca kendi payını öder (ödeme sayfası kilitli açılır).
      // Parçalı ödeme: seçenek (onaylı başvuru) ya da açık plan (ilk ödeme yapılmış) bilgisi.
      plan: (() => { const c = planFor(a.programId); if (!c) return null; const o = { first: c.first, min: c.min, due: c.due, feePct: c.feePct, open: isOpen(c) };
        if (a.plan && a.plan.kind === 'parcali') { const bd = bounds(a.plan, c); return { ...o, active: true, total: a.plan.total, paid: a.plan.paid, remaining: bd.rem, nextMin: bd.min, done: !!a.plan.done, payments: (a.plan.payments || []).map((x) => ({ amount: x.amount, at: x.at })) }; }
        return a.status === 'approved' ? o : null; })(),
      pairSplit: a.pairSplitWith && typeof p.pair === 'number' ? { partner: ((await apps().get(a.pairSplitWith, { type: 'json' }).catch(() => null)) || {}).name || '', share: splitShare(p.pair) } : null,
    });
  }
  if (req.method === 'POST') {
    const limited = await limit(req, 'report', 10, 3600); if (limited) return limited;
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const a = await byToken(b.b);
    // Havale: sözleşme, banka bilgileri gösterilmeden önce onaylanır ve kayda geçer (29.12.2026). Durum değişmez.
    if (b.action === 'consent') {
      if (!a) return json(404, { error: 'not_found' });
      if (a.consent && a.consent.at) return json(200, { ok: true, already: true });
      if (!['approved', 'payment_reported', 'paid'].includes(a.status)) return json(409, { error: 'status' });
      if (b.consent !== true) return json(400, { error: 'consent' });
      const gn = String(b.guardianName || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 100);
      if (a.minor && (b.guardianConsent !== true || gn.length < 3)) return json(400, { error: 'g_consent' });
      a.consent = consentRecord(req, a.minor ? 'guardian' : 'participant', a.minor ? gn : a.name);
      a.consent.via = 'bank_page';
      a.consent.texts = legalBundle(/^isc-/.test(a.programId || '') ? 'kamp' : 'atolye', a.lang === 'en' ? 'en' : 'tr');
      a.consent.ua = String(req.headers.get('user-agent') || '').slice(0, 300);
      a.consent.media = b.media === true; a.media = b.media === true;
      a.history = [...(a.history || []), { at: a.consent.at, status: a.status, by: 'Sözleşme onaylandı (havale bilgileri öncesi)' }];
      await logEvidence('consent_bank_page', a.id, { programId: a.programId, program: a.program, name: a.name, minor: !!a.minor, consent: a.consent }, req);
      await apps().setJSON(a.id, a);
      return json(200, { ok: true });
    }
    if (!a || a.status !== 'approved') return json(a ? 200 : 404, { status: a?.status || 'not_found' });
    if (b.consent !== true) return json(400, { error: 'consent' });
    const ri = readInvoice(b.inv, a.name); if (ri.error) return json(400, { error: ri.error });
    if (ri.inv) a.invoice = ri.inv;
    // 18 yaş altı: sözleşmeyi veli onaylar; onaylayanın adı kayda geçer.
    const gname = String(b.guardianName || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 100);
    if (a.minor && (b.guardianConsent !== true || gname.length < 3)) return json(400, { error: 'g_consent' });
    a.consent = consentRecord(req, a.minor ? 'guardian' : 'participant', a.minor ? gname : a.name);
    a.consent.texts = legalBundle(/^isc-/.test(a.programId || '') ? 'kamp' : 'atolye', a.lang === 'en' ? 'en' : 'tr');
    a.consent.ua = String(req.headers.get('user-agent') || '').slice(0, 300);
    a.consent.media = b.media === true; a.media = b.media === true;
    await logEvidence('consent_bank', a.id, { programId: a.programId, program: a.program, name: a.name, email: a.email, phone: a.phone, minor: !!a.minor, guardian: a.guardian || null, consent: a.consent, pair: b.pair === true }, req);
    // Havale + indirim kodu: kod yeniden doğrulanır, indirimli tutar başvuruya yazılır.
    const single = findProgram(a.programId);
    const progB = b.pair === true ? pairOf(single) : single;
    let split = false, second = false;
    if (a.pairSplitWith && b.pair !== true) return json(400, { error: 'pair_split' });
    if (b.pair === true) {
      if (!progB) return json(400, { error: 'pair' });
      const f = await resolvePair(a, b.partner && b.partner.email, b.split === true); if (f.error) return json(400, { error: f.error });
      split = f.split; second = f.second;
      // Kendi payını ödeyende yalnızca hediye/kredi çeki geçer (aşağıda kontrol edilir ve paydan düşülür).
      a.pair = true; a.partner = { name: f.app.name, email: f.app.email, phone: f.app.phone, appId: f.app.id }; a.partnerAppId = f.app.id; a.seats = 1; a.program = `${(single.title && single.title.tr) || a.program} · ${PAIR_LABEL.tr}`;
      if (split) { a.pairSplit = true; a.pairSplitShare = splitShare(progB.price); if (second) { a.pairWith = f.app.id; a.pairSplitDone = true; } }
    }
    if (progB) { a.amountDue = Math.round((split ? a.pairSplitShare : progB.price) * 0.95 * 100) / 100; a.bankDiscount = 5; }
    if (b.code) {
      const prog = progB;
      let r = prog ? await evaluate(b.code, prog, a.email, a.phone, a.name) : { ok: false, reason: 'program' };
      if (!r.ok) return json(400, { error: 'code', reason: r.reason });
      if (b.pair === true && !r.gift) return json(400, { error: 'code', reason: 'pair' });
      if (split && r.gift) { const use = Math.min(r.discount, a.pairSplitShare); r = { ...r, discount: use, total: Math.round((a.pairSplitShare - use) * 100) / 100 }; }
      // Net fiyatlı kampanya kodlarında (noBank) havale indirimi eklenmez (Serkan, 28.12.2026).
      a.code = r.code; a.discount = r.discount; a.amountDue = Math.round(r.total * (r.noBank ? 1 : 0.95) * 100) / 100; if (r.noBank) a.bankDiscount = 0;
      await markUsed(r.code, a.email, r.discount);
    }
    a.status = 'payment_reported'; a.reportedAt = new Date().toISOString();
    a.history = [...(a.history || []), { at: a.reportedAt, status: 'payment_reported' }];
    await apps().setJSON(a.id, a);
    if (a.partnerAppId && split) await linkSplitPartner(req, { id: a.id, name: a.name, pairSplitShare: a.pairSplitShare, pairSplitShareText: Number(a.pairSplitShare).toLocaleString('tr-TR', { maximumFractionDigits: 2 }) + ' TL' }, a.partnerAppId, second, { sendMail, label: a.program }).catch((e) => console.error('split partner', e));
    else if (a.partnerAppId) await syncPartnerApp(a.partnerAppId, { status: 'payment_reported', reportedAt: a.reportedAt, pair: true, pairWith: a.id, program: a.program }, `Birlikte Gel · ${a.name} ödedi`);
    await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', T.adminReported(a, siteUrl(req)));
    return json(200, { status: a.status });
  }
  return json(405, { error: 'method' });
};
export const config = { path: '/api/application' };
