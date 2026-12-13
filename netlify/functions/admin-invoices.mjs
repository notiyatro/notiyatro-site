// Panel: Faturalar. eLogo'da (ya da başka yerde) kesilen e-Arşiv / e-Fatura kayıtları burada tutulur ve
// ödemelerle eşleştirilir; eLogo API'si bağlanınca aynı kayıt yapısına otomatik yazılacak.
// Kişisel veri en azda tutulur: T.C. kimlik / vergi numarası saklanmaz, yalnızca son 4 hanesi (eşleştirme için).
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { adminGate, json, clean } from './lib/apps.mjs';
import { logEvidence } from './lib/evidence.mjs';

const store = () => getStore({ name: 'invoices', consistency: 'strong' });
const money = (v) => { const n = Number(String(v ?? '').replace(/\./g, '').replace(',', '.')); return Number.isFinite(n) ? Math.round(n * 100) / 100 : 0; };
const MAX_PDF = 3 * 1024 * 1024;

function shape(b, prev = {}) {
  const amount = b.amount !== undefined ? money(b.amount) : prev.amount || 0;
  const rate = b.vatRate !== undefined ? Number(b.vatRate) : prev.vatRate ?? 20;
  const vat = b.vat !== undefined && b.vat !== '' ? money(b.vat) : Math.round((amount - amount / (1 + rate / 100)) * 100) / 100;
  const ref = b.ref && typeof b.ref === 'object' ? { kind: ['order', 'manual'].includes(b.ref.kind) ? b.ref.kind : 'app', id: clean(b.ref.id, 40) } : prev.ref || null;
  return {
    ...prev,
    no: clean(b.no ?? prev.no, 40),
    ettn: clean(b.ettn ?? prev.ettn, 60),
    date: clean(b.date ?? prev.date, 10),
    type: ['e-Arşiv', 'e-Fatura', 'Kâğıt'].includes(b.type) ? b.type : prev.type || 'e-Arşiv',
    category: ['program', 'giftcard', 'membership', 'shop'].includes(b.category) ? b.category : prev.category || null,
    name: clean(b.name ?? prev.name, 120),
    email: clean(b.email ?? prev.email, 120),
    taxTail: clean(b.taxTail ?? prev.taxTail, 4).replace(/\D/g, ''),
    amount, vatRate: rate, vat,
    currency: ['TRY', 'EUR', 'USD', 'GBP'].includes(b.currency) ? b.currency : prev.currency || 'TRY',
    desc: clean(b.desc ?? prev.desc, 200),
    note: clean(b.note ?? prev.note, 300),
    ref: ref && ref.id ? ref : null,
    pay: b.pay && /^\d{4}-\d{2}-\d{2}$/.test(b.pay.date || '') ? { date: b.pay.date, method: ['bank', 'card', 'cash', 'gift'].includes(b.pay.method) ? b.pay.method : null } : prev.pay || null,
    prog: b.prog === null ? null : progOf(b.prog) || prev.prog || null,
  };
}
// Faturanın ait olduğu program (Giderler ekranında kârlılık için). "diger" = sitede olmayan / geçmiş program, adıyla.
function progOf(p) {
  if (!p || typeof p !== 'object') return null;
  const id = clean(p.id, 60); if (!id) return null;
  const label = id === 'diger' ? clean(p.label, 160) : '';
  if (id === 'diger' && !label) return null;
  return label ? { id, label } : { id };
}

export default async (req) => {
  const denied = await adminGate(req, { ownerOnly: req.method !== 'GET' }); if (denied) return denied;
  const u = new URL(req.url);
  if (req.method === 'GET' && u.searchParams.get('pdf')) {
    const id = clean(u.searchParams.get('pdf'), 40);
    const blob = await store().get(`pdf/${id}`, { type: 'arrayBuffer' }).catch(() => null);
    if (!blob) return new Response('Bulunamadı', { status: 404 });
    return new Response(blob, { headers: { 'Content-Type': 'application/pdf', 'Content-Disposition': `inline; filename="fatura-${id}.pdf"`, 'Cache-Control': 'no-store' } });
  }
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const now = new Date().toISOString();
    if (b.action === 'create' || b.action === 'update') {
      const id = b.action === 'create' ? `F${Date.now().toString(36).toUpperCase()}${crypto.randomBytes(2).toString('hex').toUpperCase()}` : clean(b.id, 40);
      const prev = b.action === 'update' ? await store().get(`i/${id}`, { type: 'json' }) : null;
      if (b.action === 'update' && !prev) return json(404, { error: 'not_found' });
      const inv = shape(b, prev || { id, createdAt: now });
      if (!inv.no || !inv.date || !inv.amount) return json(400, { error: 'Fatura no, tarih ve tutar zorunlu.' });
      inv.updatedAt = now;
      if (b.pdf) {
        const buf = Buffer.from(String(b.pdf).replace(/^data:application\/pdf;base64,/, ''), 'base64');
        if (buf.length > MAX_PDF || buf.subarray(0, 4).toString() !== '%PDF') return json(400, { error: 'PDF geçersiz ya da 3 MB üstü.' });
        await store().set(`pdf/${id}`, buf);
        inv.pdf = true; inv.pdfHash = crypto.createHash('sha256').update(buf).digest('hex');
      }
      await store().setJSON(`i/${id}`, inv);
      await logEvidence(b.action === 'create' ? 'invoice_create' : 'invoice_update', inv.ref ? inv.ref.id : id, { invoice: id, no: inv.no, amount: inv.amount, pdfHash: inv.pdfHash || null }, req).catch(() => {});
      return json(200, { ok: true, invoice: inv });
    }
    if (b.action === 'link') {
      // Birden çok faturayı bir programa bağla (prog: null → bağlantıyı kaldır).
      const ids = (Array.isArray(b.ids) ? b.ids : []).slice(0, 200).map((x) => clean(x, 40)).filter(Boolean);
      if (!ids.length) return json(400, { error: 'ids' });
      const prog = b.prog === null ? null : progOf(b.prog);
      if (b.prog !== null && !prog) return json(400, { error: 'prog' });
      let n = 0;
      for (const id of ids) {
        const inv = await store().get(`i/${id}`, { type: 'json' }).catch(() => null);
        if (!inv) continue;
        inv.prog = prog; inv.updatedAt = now;
        await store().setJSON(`i/${id}`, inv); n++;
      }
      await logEvidence('invoice_link', prog ? (prog.label || prog.id) : 'unlink', { invoices: ids, prog }, req).catch(() => {});
      return json(200, { ok: true, n });
    }
    if (b.action === 'delete') {
      if (b.confirm !== true) return json(400, { error: 'confirm' });
      const id = clean(b.id, 40);
      await store().delete(`i/${id}`); await store().delete(`pdf/${id}`).catch(() => {});
      await logEvidence('invoice_delete', id, { invoice: id }, req).catch(() => {});
      return json(200, { ok: true });
    }
    return json(400, { error: 'action' });
  }
  const { blobs } = await store().list({ prefix: 'i/' });
  const list = (await Promise.all(blobs.map((x) => store().get(x.key, { type: 'json' }).catch(() => null)))).filter(Boolean)
    .sort((a, b) => (a.date === b.date ? (a.createdAt < b.createdAt ? 1 : -1) : a.date < b.date ? 1 : -1));
  return json(200, { invoices: list });
};
export const config = { path: '/api/admin/invoices' };
