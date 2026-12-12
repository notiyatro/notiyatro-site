// Panel: Giderler ve program kârlılığı.
// Her kayıt bir programa (ya da "genel"e) bağlı gider veya site dışı gelir. Döviz tutarlar girilen kurla TL'ye çevrilir.
// Belge (fatura / dekont / makbuz) PDF, JPG ya da PNG olarak saklanır; silme yalnızca yönetici hesabıyla ve onayla.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { adminGate, json, clean } from './lib/apps.mjs';
import { logEvidence } from './lib/evidence.mjs';

const store = () => getStore({ name: 'expenses', consistency: 'strong' });
const num = (v) => { const n = Number(String(v ?? '').replace(/\s/g, '').replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.')); return Number.isFinite(n) ? Math.round(n * 100) / 100 : 0; };
const CATS = ['egitmen', 'konaklama', 'mekan', 'ulasim', 'yemek', 'tanitim', 'malzeme', 'tercume', 'personel', 'komisyon', 'diger'];
const MAX = 4 * 1024 * 1024;
const MIME = { pdf: 'application/pdf', jpg: 'image/jpeg', png: 'image/png' };

function shape(b, prev = {}) {
  const currency = ['TRY', 'EUR', 'GBP', 'USD'].includes(b.currency) ? b.currency : prev.currency || 'TRY';
  const amount = b.amount !== undefined ? num(b.amount) : prev.amount || 0;
  const fx = currency === 'TRY' ? 1 : (b.fx !== undefined ? num(b.fx) : prev.fx || 0);
  const vatRate = [0, 1, 10, 20].includes(Number(b.vatRate)) ? Number(b.vatRate) : prev.vatRate ?? 0;
  const tl = Math.round(amount * fx * 100) / 100;
  return {
    kind: b.kind === 'income' ? 'income' : b.kind === 'expense' ? 'expense' : prev.kind || 'expense',
    date: clean(b.date ?? prev.date, 10),
    programId: clean(b.programId ?? prev.programId, 60) || 'genel',
    programLabel: clean(b.programLabel ?? prev.programLabel, 120),
    category: CATS.includes(b.category) ? b.category : prev.category || 'diger',
    desc: clean(b.desc ?? prev.desc, 200),
    vendor: clean(b.vendor ?? prev.vendor, 120),
    payer: ['no', 'vajra', 'diger'].includes(b.payer) ? b.payer : prev.payer || 'no',
    amount, currency, fx, tl, vatRate,
    net: Math.round((tl / (1 + vatRate / 100)) * 100) / 100,
    note: clean(b.note ?? prev.note, 300),
  };
}

export default async (req) => {
  const u = new URL(req.url);
  if (req.method === 'GET') {
    const denied = await adminGate(req); if (denied) return denied;
    const doc = u.searchParams.get('doc');
    if (doc) {
      const id = clean(doc, 40); const rec = await store().get(`e/${id}`, { type: 'json' }); const blob = await store().get(`doc/${id}`, { type: 'arrayBuffer' }).catch(() => null);
      if (!rec || !blob) return new Response('Bulunamadı', { status: 404 });
      return new Response(blob, { headers: { 'Content-Type': MIME[rec.docType] || 'application/octet-stream', 'Content-Disposition': `inline; filename="belge-${id}.${rec.docType || 'bin'}"`, 'Cache-Control': 'no-store' } });
    }
    const { blobs } = await store().list({ prefix: 'e/' });
    const list = (await Promise.all(blobs.map((x) => store().get(x.key, { type: 'json' }).catch(() => null)))).filter(Boolean).sort((a, b) => (a.date < b.date ? 1 : -1));
    return json(200, { items: list });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const denied = await adminGate(req, { ownerOnly: b.action === 'delete' }); if (denied) return denied;
  const now = new Date().toISOString();

  if (b.action === 'create' || b.action === 'update') {
    const id = b.action === 'create' ? `G${Date.now().toString(36).toUpperCase()}${crypto.randomBytes(2).toString('hex').toUpperCase()}` : clean(b.id, 40);
    const prev = b.action === 'update' ? await store().get(`e/${id}`, { type: 'json' }) : null;
    if (b.action === 'update' && !prev) return json(404, { error: 'not_found' });
    const rec = { ...(prev || {}), id, ...shape(b, prev || {}), updatedAt: now, ...(prev ? {} : { createdAt: now }) };
    if (!/^\d{4}-\d{2}-\d{2}$/.test(rec.date)) return json(400, { error: 'Tarih eksik.' });
    if (!(rec.amount > 0)) return json(400, { error: 'Tutar eksik.' });
    if (rec.currency !== 'TRY' && !(rec.fx > 0)) return json(400, { error: 'Döviz kuru eksik.' });
    if (b.doc) {
      const m = String(b.doc).match(/^data:(application\/pdf|image\/jpeg|image\/png);base64,(.+)$/);
      if (!m) return json(400, { error: 'Belge PDF, JPG ya da PNG olmalı.' });
      const buf = Buffer.from(m[2], 'base64'); if (buf.length > MAX) return json(400, { error: 'Belge 4 MB\'tan büyük.' });
      await store().set(`doc/${id}`, buf);
      rec.docType = { 'application/pdf': 'pdf', 'image/jpeg': 'jpg', 'image/png': 'png' }[m[1]]; rec.docHash = crypto.createHash('sha256').update(buf).digest('hex');
    }
    await store().setJSON(`e/${id}`, rec);
    await logEvidence(b.action === 'create' ? 'expense_create' : 'expense_update', id, { kind: rec.kind, programId: rec.programId, amount: rec.amount, currency: rec.currency, tl: rec.tl, docHash: rec.docHash || null }, req).catch(() => {});
    return json(200, { item: rec });
  }
  if (b.action === 'delete') {
    if (b.confirm !== true) return json(400, { error: 'confirm' });
    const id = clean(b.id, 40); const rec = await store().get(`e/${id}`, { type: 'json' }); if (!rec) return json(404, { error: 'not_found' });
    await logEvidence('expense_delete', id, { before: rec }, req).catch(() => {});
    await store().delete(`e/${id}`); await store().delete(`doc/${id}`).catch(() => {});
    return json(200, { ok: true });
  }
  return json(400, { error: 'action' });
};
export const config = { path: '/api/admin/expenses' };
