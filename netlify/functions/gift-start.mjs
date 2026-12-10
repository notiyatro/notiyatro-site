// "Bir atölye hediye et": hediye çeki satın alma. Tutar sunucuda doğrulanır, Tosla 3D oturumu açılır
// (kart formu tarayıcıdan doğrudan Tosla'ya gider). Kod, ödeme onaylanınca pay-callback içinde üretilir.
import { config as tosla, post, signed, CURRENCY, timeSpan } from './lib/tosla.mjs';
import { orders } from './lib/store.mjs';
import { limit } from './lib/guard.mjs';
import { legalVersion, logEvidence } from './lib/evidence.mjs';

const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const MIN = 1000, MAX = 150000;

export default async (req) => {
  const limited = await limit(req, 'gift', 10, 3600); if (limited) return limited;
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const amount = Math.round(Number(b.amount));
  if (!(amount >= MIN && amount <= MAX)) return json(400, { error: 'amount' });
  const name = clean(b.name, 100), email = clean(b.email, 120).toLowerCase(), phone = clean(b.phone, 25);
  if (name.length < 3) return json(400, { error: 'name' });
  if (!EMAIL.test(email)) return json(400, { error: 'email' });
  if (phone.replace(/\D/g, '').length < 7) return json(400, { error: 'phone' });
  const to = clean(b.to, 100), toEmail = clean(b.toEmail, 120).toLowerCase(), from = clean(b.from, 100) || name, message = clean(b.message, 400);
  if (b.send === 'recipient' && !EMAIL.test(toEmail)) return json(400, { error: 'toEmail' });
  if (b.consent !== true) return json(400, { error: 'consent' });
  const lang = b.lang === 'en' ? 'en' : 'tr';

  let c; try { c = tosla(); } catch { return json(503, { error: 'not_configured' }); }
  const orderId = `GF${timeSpan().slice(2)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
  const origin = process.env.URL || new URL(req.url).origin;
  const res = await post(c, 'threeDPayment', signed(c, { callbackUrl: `${origin}/api/pay-callback?o=${encodeURIComponent(orderId)}`, orderId, amount: amount * 100, currency: CURRENCY.TRY, installmentCount: 0 })).catch((e) => ({ Code: -1, Message: String(e) }));
  if (res.Code !== 0 || !res.ThreeDSessionId) { console.error('gift threeDPayment failed', orderId, res.Code, res.Message); return json(502, { error: 'gateway' }); }
  const acceptance = { at: new Date().toISOString(), ip: req.headers.get('x-nf-client-connection-ip') || null, ua: clean(req.headers.get('user-agent'), 300), doc: 'hediye-ceki', lang, texts: [legalVersion('hediye-ceki', lang), legalVersion('kvkk', lang)].filter(Boolean) };
  await logEvidence('order_acceptance', orderId, { type: 'gift', amount, name, email, phone, acceptance }, req);
  await orders().setJSON(orderId, {
    orderId, type: 'gift', program: `Hediye çeki · ${amount.toLocaleString('tr-TR')} TL`, amount, listPrice: amount, currency: 'TRY', installment: 1, name, email, phone, lang,
    gift: { to, toEmail: b.send === 'recipient' ? toEmail : '', from, message }, marketing: b.marketing === true, status: 'pending', env: c.env, createdAt: new Date().toISOString(),
    acceptance,
  });
  return json(200, { orderId, sessionId: res.ThreeDSessionId, gateway: `${c.base}/ProcessCardForm` });
};
export const config = { path: '/api/gift-start' };
