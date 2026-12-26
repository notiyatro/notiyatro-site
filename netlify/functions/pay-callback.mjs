// Tosla 3D doğrulamasından sonra tarayıcıyı buraya POST eder.
// Hash doğrulanır, sipariş durumu güncellenir, kullanıcı sonuç sayfasına yönlendirilir.
import { config as tosla, verifyCallbackHash } from './lib/tosla.mjs';
import { orders } from './lib/store.mjs';
import { afterPaid } from './lib/paid.mjs';
import { releaseGift } from './lib/codes.mjs';
import { sendMail } from './lib/mail.mjs';

async function readBody(req) {
  if (req.method !== 'POST') return {};
  const type = req.headers.get('content-type') || '';
  if (type.includes('application/json')) return req.json();
  const text = await req.text();
  return Object.fromEntries(new URLSearchParams(text));
}

// Tosla alan adlarını büyük/küçük harf farkıyla gönderebilir; beklenen adlara çevrilir.
const NAMES = ['OrderId', 'MdStatus', 'BankResponseCode', 'BankResponseMessage', 'RequestStatus', 'Hash', 'HashParameters', 'ClientId', 'ApiUser'];
function normalize(obj) {
  const out = { ...obj };
  const lower = Object.fromEntries(Object.keys(obj).map((k) => [k.toLowerCase(), k]));
  for (const n of NAMES) if (out[n] === undefined && lower[n.toLowerCase()] !== undefined) out[n] = obj[lower[n.toLowerCase()]];
  return out;
}

export default async (req) => {
  const origin = process.env.URL || new URL(req.url).origin;
  let planFlag = false; // parçalı ödeme: sonuç sayfası kalan tutar ve ödeme bağlantısını anlatır
  const go = (lang, status, orderId, programId) => {
    const path = lang === 'en' ? '/en/payment/result/' : '/odeme/sonuc/';
    const q = new URLSearchParams({ status, ...(orderId ? { order: orderId } : {}), ...(programId ? { p: programId } : {}), ...(planFlag ? { pl: '1' } : {}) });
    return Response.redirect(`${origin}${path}?${q}`, 303);
  };

  const url = new URL(req.url);
  const fromUrl = String(url.searchParams.get('o') || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 40);
  let body = {};
  try { body = await readBody(req); } catch { body = {}; }
  // GET ile dönülürse (ör. yönlendirme) alanlar adres satırında olabilir
  const query = Object.fromEntries([...url.searchParams].filter(([k]) => k !== 'o'));
  const d = normalize({ ...query, ...body });

  const orderId = String(d.OrderId || fromUrl || '').slice(0, 40);
  const store = orders();
  const order = orderId ? await store.get(orderId, { type: 'json' }) : null;
  const lang = order?.lang || 'tr';
  planFlag = !!(order && order.plan);
  if (!order) { console.error('callback for unknown order', orderId, req.method, Object.keys(d).join(',')); return go(lang, 'error', orderId || undefined); }

  // Banka sonucu hiç gelmediyse siparişi "başarısız" saymayız: kontrol edilmesi için işaretlenir, yönetime haber verilir.
  if (!d.Hash && !d.MdStatus && !d.BankResponseCode) {
    if (order.status === 'paid') return go(lang, 'ok', orderId, order.programId);
    console.error('callback without bank result', orderId, req.method, Object.keys(d).join(','));
    if (!order.needsCheck) {
      await store.setJSON(orderId, { ...order, needsCheck: true, checkReason: `Bankadan sonuç gelmedi (${req.method})`, updatedAt: new Date().toISOString() });
      await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', {
        subject: `Kontrol et: ödeme sonucu gelmedi · ${order.name || ''} · ${orderId}`,
        html: `<p>Bu siparişte bankadan ödeme sonucu dönmedi. Tosla İşim panelinden <b>${orderId}</b> numaralı işlemi kontrol et: çekim başarılıysa müşteriye dönüş yap.</p><p>${order.name || ''} · ${order.email || ''} · ${order.phone || ''}<br>${order.program || ''} · ${order.amount} TL</p>`,
      }).catch(() => {});
    }
    return go(lang, 'error', orderId, order.programId);
  }

  let c;
  try { c = tosla(); } catch { return go(lang, 'error', orderId); }

  const hashOk = verifyCallbackHash(c, d);
  // Hash'in hangi alanları kapsadığını gönderen belirler (HashParameters). Sahte bir "başarılı" sonucu engellemek için
  // ödeme kararını veren alanların ve sipariş numarasının imzaya dahil olması, sipariş numarasının da eşleşmesi şart.
  const signed = new Set(String(d.HashParameters || '').split(',').map((k) => k.trim().toLowerCase()));
  const covers = ['orderid', 'mdstatus', 'bankresponsecode', 'requeststatus'].every((k) => signed.has(k)) && String(d.OrderId || '') === orderId;
  const looksPaid = String(d.MdStatus) === '1' && String(d.BankResponseCode) === '00' && String(d.RequestStatus) === '1';
  const paid = hashOk && covers && looksPaid;
  // İmza geçerli ama kapsam eksikse siparişi başarısız saymayız: elle kontrol için işaretlenir ve yönetime haber verilir.
  if (hashOk && !covers && looksPaid && order.status !== 'paid') {
    console.error('callback hash does not cover result fields', orderId, d.HashParameters);
    await store.setJSON(orderId, { ...order, needsCheck: true, checkReason: 'Banka imzası sonucu kapsamıyor', updatedAt: new Date().toISOString() });
    await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', {
      subject: `Kontrol et: ödeme doğrulanamadı · ${order.name || ''} · ${orderId}`,
      html: `<p>Bu siparişte banka "başarılı" sonucu gönderdi ama imza sonucu kapsamıyor. Tosla İşim panelinden <b>${orderId}</b> numaralı işlemi kontrol et; çekim varsa panelden "Ödendi yap" ile onayla.</p>`,
    }).catch(() => {});
    return go(lang, 'error', orderId, order.programId);
  }

  // Bir kez "paid" olan sipariş tekrar eden/sahte bir callback ile geri alınmaz.
  if (order.status !== 'paid') {
    await store.setJSON(orderId, {
      ...order,
      status: paid ? 'paid' : hashOk ? 'failed' : 'hash_error',
      bankCode: d.BankResponseCode || null,
      bankMessage: String(d.BankResponseMessage || '').slice(0, 200) || null,
      mdStatus: d.MdStatus ?? null,
      needsCheck: false,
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
