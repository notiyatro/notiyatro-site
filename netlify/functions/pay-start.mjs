// Ödeme başlatma: fiyatı sunucudaki katalogdan alır, Tosla'da 3D oturumu açar,
// tarayıcıya ThreeDSessionId döner. Kart bilgisi bu fonksiyona hiç gelmez;
// tarayıcı kart formunu doğrudan Tosla'ya gönderir.
import { config as tosla, post, signed, CURRENCY, timeSpan } from './lib/tosla.mjs';
import { findProgram, pairOf, readPartner, PAIR_LABEL } from './lib/catalog.mjs';
import { orders } from './lib/store.mjs';
import { byToken, resolvePair, splitShare } from './lib/apps.mjs';
import { readGuardian, consentRecord } from './lib/minor.mjs';
import { evaluate, holdGift, releaseGift, ensureAnkaraCodes } from './lib/codes.mjs';
import { MEMBERSHIP } from './lib/contracts.mjs';
import { afterPaid } from './lib/paid.mjs';
import { limit } from './lib/guard.mjs';
import { readInvoice } from './lib/invoice.mjs';
import { legalBundle, logEvidence } from './lib/evidence.mjs';
import { applyOverrides } from './lib/progcfg.mjs';
import { planFor, isOpen, bounds, r2 as pr2 } from './lib/plan.mjs';

const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);

export default async (req) => {
  await applyOverrides();
  const limited = await limit(req, 'pay', 20, 3600); if (limited) return limited;
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b;
  try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }

  // Onaylı başvurudan gelen ödeme: kişi bilgileri başvurudan alınır
  const app = b.b ? await byToken(String(b.b)) : null;
  // Parçalı ödemenin ara/son ödemesi: sözleşme ilk ödemede onaylandı; kişi ve fatura bilgileri başvurudan alınır.
  if (b.planPay === true) {
    const cfg = app && planFor(app.programId);
    if (!app || !cfg || app.status !== 'paid' || !app.plan || app.plan.kind !== 'parcali') return json(403, { error: 'application' });
    if (app.plan.done) return json(400, { error: 'plan_done' });
    if (!isOpen(cfg)) return json(400, { error: 'plan_closed' });
    const { min, max } = bounds(app.plan, cfg);
    const amt = pr2(Number(String(b.amount ?? '').replace(',', '.')));
    if (!(amt >= min && amt <= max)) return json(400, { error: 'plan_amount', min, max });
    const prog = findProgram(app.programId); if (!prog) return json(400, { error: 'program' });
    let c; try { c = tosla(); } catch { return json(503, { error: 'not_configured' }); }
    const orderId = `NO${timeSpan().slice(2)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
    const origin = process.env.URL || new URL(req.url).origin;
    const res = await post(c, 'threeDPayment', signed(c, { callbackUrl: `${origin}/api/pay-callback?o=${encodeURIComponent(orderId)}`, orderId, amount: Math.round(amt * 100), currency: CURRENCY[prog.currency] || CURRENCY.TRY, installmentCount: 0 })).catch((e) => ({ Code: -1, Message: String(e) }));
    if (res.Code !== 0 || !res.ThreeDSessionId) { console.error('threeDPayment failed (plan)', orderId, res.Code, res.Message); return json(502, { error: 'gateway', message: res.Message || '' }); }
    const lang = b.lang === 'en' ? 'en' : (app.lang === 'en' ? 'en' : 'tr');
    await orders().setJSON(orderId, { orderId, programId: prog.id, program: `${prog.title.tr} · Parçalı ödeme`, amount: amt, listPrice: prog.price, instRate: 0, installment: 1, currency: prog.currency, type: prog.type || 'kamp', plan: 'part', planTotal: app.plan.total, invoice: app.plan.invoice || app.invoice || null, name: app.name, email: app.email, phone: app.phone, minor: !!app.minor, guardian: app.guardian || null, lang, appId: app.id, status: 'pending', env: c.env, createdAt: new Date().toISOString() });
    await logEvidence('order_plan_part', orderId, { appId: app.id, programId: prog.id, name: app.name, email: app.email, amount: amt, paidSoFar: app.plan.paid, total: app.plan.total }, req);
    return json(200, { orderId, sessionId: res.ThreeDSessionId, gateway: `${c.base}/ProcessCardForm` });
  }
  if (b.b && (!app || app.status !== 'approved')) return json(403, { error: 'application' });
  const single = findProgram(app ? app.programId : clean(b.program, 60));
  // Birlikte Gel: iki kişilik fiyat ve ikinci katılımcı
  const wantPair = b.pair === true;
  const program = wantPair ? pairOf(single) : single;
  if (wantPair && single && !program) return json(400, { error: 'pair' });
  const name = app ? app.name : clean(b.name, 100);
  const email = app ? app.email : clean(b.email, 120).toLowerCase();
  const ri = readInvoice(b.inv, name); if (ri.error) return json(400, { error: ri.error });
  const invoice = ri.inv;
  const phone = app ? app.phone : clean(b.phone, 25);
  const lang = b.lang === 'en' ? 'en' : 'tr';
  // Atölye/kamp/üyelik kartı: 12 taksite kadar (1 tek çekim, 2-3: %3, 4-6: %5, 7: %8, 8-9: %10, 10-12: %14).
  const maxInst = 12;
  const installment = Math.max(1, Math.min(Number.parseInt(b.installment, 10) || 1, maxInst));
  const RATES = [0, 0, 3, 3, 5, 5, 5, 8, 10, 10, 14, 14, 14];
  const rate = RATES[installment] || 0;

  if (!program) return json(400, { error: 'program' });
  // Kayıtları henüz açılmamış program (opensAt): ödeme alınmaz.
  if (program.opensAt && Date.now() < Date.parse(program.opensAt)) return json(400, { error: 'program', reason: 'not_open' });
  if (name.length < 3) return json(400, { error: 'name' });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json(400, { error: 'email' });
  if (phone.replace(/\D/g, '').length < 7) return json(400, { error: 'phone' });
  if (b.consent !== true) return json(400, { error: 'consent' });
  // 18 yaş altı katılımcı: sözleşmeyi veli / yasal temsilci onaylar.
  let minor = false, guardian = null, consent = null;
  if (app && app.minor) {
    const gname = clean(b.guardianName, 100);
    if (b.guardianConsent !== true || gname.length < 3) return json(400, { error: 'g_consent' });
    minor = true; guardian = app.guardian || null; consent = consentRecord(req, 'guardian', gname);
  } else if (!app && b.minor === true && program && program.type !== 'uyelik') {
    const g = readGuardian(b.guardian, { needEmail: false }); if (g.error) return json(400, { error: g.error });
    if (b.guardianConsent !== true) return json(400, { error: 'g_consent' });
    minor = true; guardian = g.guardian; consent = consentRecord(req, 'guardian', guardian.name);
  } else consent = consentRecord(req, 'participant', name);
  let partner = null;
  let partnerApp = null;
  let split = false, splitSecond = false;
  // Arkadaşı Birlikte Gel ile kendi payını ödediyse bu kişi yalnızca kendi payını ödeyebilir.
  if (app && app.pairSplitWith && !wantPair) return json(400, { error: 'pair_split' });
  if (wantPair && app) {
    // Başvurulu program: arkadaşın da başvurmuş ve onay almış olmalı; bilgileri onun başvurusundan alınır.
    const f = await resolvePair(app, b.partner && b.partner.email, b.split === true);
    if (f.error) return json(400, { error: f.error });
    partnerApp = f.app; split = f.split; splitSecond = f.second; partner = { name: f.app.name, email: f.app.email, phone: f.app.phone, appId: f.app.id };
  } else if (wantPair) { const r = readPartner(b.partner, email); if (r.error) return json(400, { error: r.error }); partner = r.partner; }

  // Üyelik kartı: sözleşmeye yazılacak kimlik/adres bilgileri zorunlu.
  let member = null;
  if (program.type === 'uyelik') {
    const m = b.member || {};
    const idno = clean(m.idno, 20).replace(/\s+/g, '').toUpperCase();
    const tcOk = (v) => { if (!/^[1-9][0-9]{10}$/.test(v)) return false; const d = [...v].map(Number); return ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10 === d[9] && d.slice(0, 10).reduce((a, x) => a + x, 0) % 10 === d[10]; };
    if (!(/^[0-9]{11}$/.test(idno) ? tcOk(idno) : /^[A-Z0-9]{6,20}$/.test(idno))) return json(400, { error: 'idno' });
    const address = clean(m.address, 300);
    if (address.length < 10) return json(400, { error: 'address' });
    const minor = m.minor === true;
    const guardian = minor ? clean(m.guardian, 100) : '';
    if (minor && guardian.length < 3) return json(400, { error: 'guardian' });
    member = { idno, address, minor, guardian };
  }
  // Elektronik onay kaydı (sözleşme kabulünün delili)
  const acceptance = {
    at: new Date().toISOString(),
    ip: req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || null,
    ua: clean(req.headers.get('user-agent'), 300),
    doc: program.type === 'uyelik' ? 'uyelik-sozlesmesi' : program.type === 'kamp' ? 'kamp-sozlesmesi' : 'atolye-sozlesmesi',
    version: program.type === 'uyelik' ? MEMBERSHIP.version : null, lang,
    texts: legalBundle(program.type || 'atolye', lang),
  };
  acceptance.media = b.media === true; // tanıtım amaçlı görüntü kullanımı için ayrı, isteğe bağlı açık rıza
  if (consent) { consent.texts = acceptance.texts; consent.media = acceptance.media; }

  // İndirim kodu: sunucuda yeniden doğrulanır; geçersizse ödeme başlamaz, kullanıcı uyarılır.
  let disc = null;
  if (b.code) {
    if (/^ANKARA-/i.test(String(b.code))) await ensureAnkaraCodes().catch(() => {});
    disc = await evaluate(b.code, program, email, phone, name);
    if (!disc.ok) return json(400, { error: 'code', reason: disc.reason });
    // Birlikte Gel zaten indirimli: yalnızca hediye çeki birlikte kullanılabilir.
    if (wantPair && !disc.gift) return json(400, { error: 'code', reason: 'pair' });
  }
  // Herkes kendi payını öderse: Birlikte Gel fiyatının yarısı. İndirim kodu bu seçenekle birleşmez; hediye/kredi çeki ise
  // kişinin kendi payından düşülür (Serkan, 29.12.2026).
  if (split && b.code && !(disc && disc.gift)) return json(400, { error: 'code', reason: 'pair' });
  const share = split ? splitShare(program.price) : null;
  if (split && disc && disc.gift) { const use = Math.min(disc.discount, share); disc = { ...disc, discount: use, total: Math.round((share - use) * 100) / 100 }; }
  // Parçalı ödeme (yalnızca ISC Winter, kartla, onaylı başvuru): kayıtta sabit ilk ödeme; indirim, Birlikte Gel ve taksit yok.
  const planCfg = b.plan === 'parcali' ? planFor(program.id) : null;
  if (b.plan === 'parcali') {
    // Birlikte Gel yalnızca "herkes kendi payını öder" seçeneğiyle: kişi başı pay üzerinden parçalı ödeme.
    if (!planCfg || !app || (wantPair && !split)) return json(400, { error: 'plan' });
    // Parçalı ödemede indirim kodu geçmez; hediye/kredi çeki ise plan toplamından düşülür (Serkan, 29.12.2026).
    if (b.code && !(disc && disc.gift)) return json(400, { error: 'code', reason: 'plan' });
    if (!isOpen(planCfg)) return json(400, { error: 'plan_closed' });
  }
  const base = planCfg ? planCfg.first : disc ? disc.total : split ? share : program.price;
  const total = planCfg ? planCfg.first : Math.round(base * (1 + rate / 100) * 100) / 100;

  const record = (orderId, extra) => ({
    orderId, programId: program.id, program: wantPair ? `${program.title.tr} · ${PAIR_LABEL.tr}` : program.title.tr, split, splitSecond, splitShare: share, minor, guardian, consent, pair: wantPair, partner, partnerAppId: partnerApp ? partnerApp.id : null, seats: wantPair && !partnerApp ? 2 : 1, amount: total, listPrice: program.price, instRate: rate, code: disc ? disc.code : null, discount: disc ? disc.discount : 0, giftUsed: disc && disc.gift ? disc.discount : 0, currency: program.currency,
    type: program.type || 'atolye', member, invoice, acceptance, installment: planCfg ? 1 : installment, ...(planCfg ? { plan: 'first', planTotal: (disc && disc.gift) ? disc.total : (split ? share : program.price), instRate: 0 } : {}), name, email, phone, lang, appId: app ? app.id : null, marketing: b.marketing === true, createdAt: new Date().toISOString(), ...extra,
  });

  // Hediye çeki fiyatın tamamını karşılıyorsa kart gerekmez: kayıt doğrudan "ödendi" olur.
  if (total === 0 && disc && (disc.gift || disc.pass)) {
    const orderId = `NG${timeSpan().slice(2)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
    if (disc.gift && !(await holdGift(disc.code, orderId, disc.discount))) return json(400, { error: 'code', reason: 'used_up' });
    const o = record(orderId, { installment: 1, instRate: 0, status: 'paid', paidBy: disc.pass ? 'pass' : 'gift', updatedAt: new Date().toISOString() });
    await orders().setJSON(orderId, o);
    await logEvidence('order_acceptance', orderId, { appId: o.appId, programId: o.programId, program: o.program, name, email, phone, minor, guardian, consent, acceptance, amount: 0, paidBy: o.paidBy, pair: wantPair, partner }, req);
    await afterPaid(o).catch((e) => console.error('afterPaid free', orderId, e));
    const path = lang === 'en' ? '/en/payment/result/' : '/odeme/sonuc/';
    return json(200, { orderId, free: true, redirect: `${path}?${new URLSearchParams({ status: 'ok', order: orderId, p: program.id })}` });
  }

  let c;
  try { c = tosla(); } catch { return json(503, { error: 'not_configured' }); }

  const orderId = `NO${timeSpan().slice(2)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
  // Hediye çeki kısmi kullanımda: bakiye bu ödeme için ayrılır (aynı çek aynı anda başka ödemede harcanamaz).
  if (disc && disc.gift && !(await holdGift(disc.code, orderId, disc.discount))) return json(400, { error: 'code', reason: 'used_up' });
  const origin = process.env.URL || new URL(req.url).origin;
  const res = await post(c, 'threeDPayment', signed(c, {
    callbackUrl: `${origin}/api/pay-callback?o=${encodeURIComponent(orderId)}`,
    orderId,
    amount: Math.round(total * 100),
    currency: CURRENCY[program.currency] || CURRENCY.TRY,
    installmentCount: planCfg ? 0 : installment > 1 ? installment : 0,
  })).catch((e) => ({ Code: -1, Message: String(e) }));

  if (res.Code !== 0 || !res.ThreeDSessionId) {
    if (disc && disc.gift) await releaseGift(disc.code, orderId).catch(() => {});
    console.error('threeDPayment failed', orderId, res.Code, res.Message);
    return json(502, { error: 'gateway', message: res.Message || '' });
  }

  await orders().setJSON(orderId, record(orderId, { status: 'pending', env: c.env }));
  await logEvidence('order_acceptance', orderId, { appId: app ? app.id : null, programId: program.id, program: program.title.tr, name, email, phone, minor, guardian, consent, acceptance, amount: total, installment, pair: wantPair, partner }, req);

  return json(200, { orderId, sessionId: res.ThreeDSessionId, gateway: `${c.base}/ProcessCardForm` });
};

export const config = { path: '/api/pay-start' };
