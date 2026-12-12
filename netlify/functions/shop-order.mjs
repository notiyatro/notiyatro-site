// Hediye siparişi: fiyatlar sunucudaki katalogdan hesaplanır.
// Tosla yapılandırılmışsa 3D oturumu açılır (kart formu doğrudan Tosla'ya gider);
// değilse sipariş "ödeme bekliyor" olarak kaydedilir ve ekibe e-posta gider.
import { config as tosla, post, signed, CURRENCY, timeSpan } from './lib/tosla.mjs';
import { orders } from './lib/store.mjs';
import { sendMail } from './lib/mail.mjs';
import { customerMail, adminMail } from './lib/shopmail.mjs';
import data from '../../data/products.json' with { type: 'json' };
import { limit } from './lib/guard.mjs';
import { legalVersion, logEvidence } from './lib/evidence.mjs';
import { readInvoice } from './lib/invoice.mjs';

const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tl = (n) => `${n.toLocaleString('tr-TR')} TL`;

export default async (req) => {
  const limited = await limit(req, 'shop', 10, 3600); if (limited) return limited;
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const cat = Object.fromEntries(data.products.filter((p) => p.active).map((p) => [p.id, p]));
  const items = [];
  for (const it of Array.isArray(b.items) ? b.items.slice(0, 20) : []) {
    const p = cat[clean(it.id, 40)]; const qty = Math.max(1, Math.min(10, parseInt(it.qty, 10) || 1));
    if (!p) return json(400, { error: 'item' });
    const size = p.sizes.length ? clean(it.size, 5) : '';
    if (p.sizes.length && !p.sizes.includes(size)) return json(400, { error: 'size' });
    items.push({ id: p.id, name: p.name, size, qty, price: p.price, line: p.price * qty });
  }
  if (!items.length) return json(400, { error: 'empty' });
  const name = clean(b.name, 100), email = clean(b.email, 120).toLowerCase(), phone = clean(b.phone, 25);
  const delivery = ['ist', 'out', 'pickup'].includes(b.delivery) ? b.delivery : 'out';
  const address = clean(b.address, 300), city = clean(b.city, 80);
  const lang = /^(tr|en|de|ru|fr|es|it|el)$/.test(b.lang) ? b.lang : 'tr';
  if (name.length < 3 || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || phone.replace(/\D/g, '').length < 7) return json(400, { error: 'fields' });
  if (delivery !== 'pickup' && (address.length < 8 || city.length < 2)) return json(400, { error: 'fields' });
  if (b.consent !== true) return json(400, { error: 'consent' });
  // Fatura bilgileri zorunlu (yasal e-Arşiv için): bireysel T.C. kimlik / kurumsal unvan + VKN + vergi dairesi + fatura adresi.
  const ri = readInvoice(b.inv || {}, name); if (ri.error) return json(400, { error: ri.error });
  const invoice = ri.inv;
  const subtotal = items.reduce((s, i) => s + i.line, 0);
  const freeOver = data.shipping?.free_over ?? Infinity;
  const shipFee = delivery === 'pickup' || subtotal >= freeOver ? 0 : (data.shipping?.[delivery] ?? 0);
  const total = subtotal + shipFee;
  const orderId = `SH${timeSpan().slice(2)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
  const summary = items.map((i) => `${i.qty}× ${i.name}${i.size ? ' (' + i.size + ')' : ''}`).join(', ');
  const base = { orderId, type: 'shop', program: `Hediyeler: ${summary} · ${delivery === 'pickup' ? 'Elden teslim' : (delivery === 'ist' ? 'Kargo İstanbul içi: ' : 'Kargo şehir dışı: ') + address + ', ' + city}`, items, invoice, subtotal, shipping: shipFee, amount: total, currency: 'TRY', installment: 1, name, email, phone, delivery, address, city, lang, createdAt: new Date().toISOString(),
    // Elektronik onay kaydı: Mesafeli Satış Sözleşmesi + Ürün Ön Bilgilendirme Formu (sürüm ve parmak iziyle)
    acceptance: { at: new Date().toISOString(), ip: req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || null, ua: String(req.headers.get('user-agent') || '').slice(0, 300), doc: 'mesafeli-satis-sozlesmesi', lang,
      texts: [legalVersion('mesafeli-satis-sozlesmesi', lang), legalVersion('urun-on-bilgilendirme', lang), legalVersion('kvkk', lang)].filter(Boolean) } };
  await logEvidence('order_acceptance', orderId, { type: 'shop', items, amount: total, name, email, phone, delivery, address, city, acceptance: base.acceptance }, req);

  let c = null; try { c = tosla(); } catch { c = null; }
  if (c && b.card !== true) return json(409, { error: 'card_required' });
  if (c && b.card === true) {
    const origin = process.env.URL || new URL(req.url).origin;
    const res = await post(c, 'threeDPayment', signed(c, { callbackUrl: `${origin}/api/pay-callback?o=${encodeURIComponent(orderId)}`, orderId, amount: Math.round(total * 100), currency: CURRENCY.TRY, installmentCount: 0 })).catch((e) => ({ Code: -1, Message: String(e) }));
    if (res.Code !== 0 || !res.ThreeDSessionId) { console.error('shop threeDPayment failed', orderId, res.Code, res.Message); return json(502, { error: 'gateway' }); }
    await orders().setJSON(orderId, { ...base, status: 'pending', env: c.env });
    return json(200, { orderId, sessionId: res.ThreeDSessionId, gateway: `${c.base}/ProcessCardForm` });
  }
  await orders().setJSON(orderId, { ...base, status: 'awaiting_payment' });
  await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', adminMail('received', base)).catch(() => {});
  await sendMail(email, customerMail('received', { ...base, status: 'awaiting_payment' })).catch(() => {});
  return json(200, { orderId, mode: 'manual' });
};
export const config = { path: '/api/shop-order' };
