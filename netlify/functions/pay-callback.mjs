// Tosla 3D doğrulamasından sonra tarayıcıyı buraya POST eder.
// Hash doğrulanır, sipariş durumu güncellenir, kullanıcı sonuç sayfasına yönlendirilir.
import { config as tosla, verifyCallbackHash } from './lib/tosla.mjs';
import { orders } from './lib/store.mjs';
import { afterPaid } from './lib/paid.mjs';
import { releaseGift } from './lib/codes.mjs';

async function readBody(req) {
  const type = req.headers.get('content-type') || '';
  if (type.includes('application/json')) return req.json();
  const text = await req.text();
  return Object.fromEntries(new URLSearchParams(text));
}

export default async (req) => {
  const origin = process.env.URL || new URL(req.url).origin;
  const go = (lang, status, orderId, programId) => {
    const path = lang === 'en' ? '/en/payment/result/' : '/odeme/sonuc/';
    const q = new URLSearchParams({ status, ...(orderId ? { order: orderId } : {}), ...(programId ? { p: programId } : {}) });
    return Response.redirect(`${origin}${path}?${q}`, 303);
  };

  if (req.method !== 'POST') return go('tr', 'error');
  let d;
  try { d = await readBody(req); } catch { return go('tr', 'error'); }

  const orderId = String(d.OrderId || '').slice(0, 40);
  const store = orders();
  const order = orderId ? await store.get(orderId, { type: 'json' }) : null;
  const lang = order?.lang || 'tr';
  if (!order) { console.error('callback for unknown order', orderId); return go(lang, 'error'); }

  let c;
  try { c = tosla(); } catch { return go(lang, 'error', orderId); }

  const hashOk = verifyCallbackHash(c, d);
  const paid = hashOk && String(d.MdStatus) === '1' && String(d.BankResponseCode) === '00' && String(d.RequestStatus) === '1';

  // Bir kez "paid" olan sipariş tekrar eden/sahte bir callback ile geri alınmaz.
  if (order.status !== 'paid') {
    await store.setJSON(orderId, {
      ...order,
      status: paid ? 'paid' : hashOk ? 'failed' : 'hash_error',
      bankCode: d.BankResponseCode || null,
      bankMessage: String(d.BankResponseMessage || '').slice(0, 200) || null,
      mdStatus: d.MdStatus ?? null,
      updatedAt: new Date().toISOString(),
    });
  }
  // Başarısız ödemede hediye çeki için ayrılan bakiye serbest bırakılır.
  if (!paid && order.status !== 'paid' && order.code) await releaseGift(order.code, orderId).catch(() => {});
  if (paid && order.status !== 'paid') await afterPaid({ ...order, status: 'paid' }).catch((e) => console.error('afterPaid', orderId, e));
  if (!hashOk) console.error('callback hash mismatch', orderId);
  return go(lang, paid || order.status === 'paid' ? 'ok' : 'fail', orderId, order.programId);
};

export const config = { path: '/api/pay-callback' };
