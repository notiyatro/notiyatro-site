// Panel: Katılımcı listeleri (atölye / kamp). Her program için kişi listesi, gün gün yoklama ve sertifika durumu.
// Liste anahtarı Giderler'deki program anahtarıyla aynıdır: site programı id'si ya da "diger:<program adı>".
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { adminGate, json, clean } from './lib/apps.mjs';
import { logEvidence } from './lib/evidence.mjs';

const store = () => getStore({ name: 'roster', consistency: 'strong' });
const keyOf = (k) => 'l/' + crypto.createHash('sha1').update(String(k)).digest('hex').slice(0, 20);
const MAXP = 400;
const CERT = ['yes', 'no', 'pending'];

function person(b, prev = {}, days = 2) {
  const d = Array.isArray(b.days) ? b.days : prev.days || [];
  return {
    name: clean(b.name ?? prev.name, 120),
    email: clean(b.email ?? prev.email, 160),
    phone: clean(b.phone ?? prev.phone, 40),
    days: Array.from({ length: days }, (_, i) => d[i] === true ? true : d[i] === false ? false : null),
    cert: CERT.includes(b.cert) ? b.cert : prev.cert || 'pending',
    certCode: clean(b.certCode ?? prev.certCode, 40),
    note: clean(b.note ?? prev.note, 300),
  };
}

export default async (req) => {
  if (req.method === 'GET') {
    const denied = await adminGate(req); if (denied) return denied;
    const { blobs } = await store().list({ prefix: 'l/' });
    const lists = (await Promise.all(blobs.map((x) => store().get(x.key, { type: 'json' }).catch(() => null)))).filter(Boolean);
    return json(200, { lists });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
  const key = clean(b.key, 200); if (!key) return json(400, { error: 'Program seçilmedi.' });
  const now = new Date().toISOString();
  const bk = keyOf(key);
  const list = (await store().get(bk, { type: 'json' })) || { key, label: '', days: 2, people: [], createdAt: now };
  if (b.label !== undefined) list.label = clean(b.label, 160) || list.label;
  if (b.setDays !== undefined) {
    const n = Math.max(1, Math.min(14, Number.parseInt(b.setDays, 10) || 1)); list.days = n;
    list.people = list.people.map((p) => ({ ...p, days: Array.from({ length: n }, (_, i) => (p.days || [])[i] ?? null) }));
  }
  let what = 'list', detail = {};
  if (b.action === 'add') {
    const items = Array.isArray(b.people) ? b.people : [b];
    if (list.people.length + items.length > MAXP) return json(400, { error: 'Liste çok uzun.' });
    const added = [];
    for (const it of items) {
      const p = { id: 'K' + Date.now().toString(36).toUpperCase() + crypto.randomBytes(2).toString('hex').toUpperCase(), ...person(it, {}, list.days), createdAt: now };
      if (!p.name) return json(400, { error: 'Ad soyad eksik.' });
      list.people.push(p); added.push(p.name);
    }
    what = 'add'; detail = { names: added };
  } else if (b.action === 'update') {
    const i = list.people.findIndex((p) => p.id === clean(b.id, 40)); if (i < 0) return json(404, { error: 'not_found' });
    const before = list.people[i];
    list.people[i] = { ...before, ...person(b, before, list.days), updatedAt: now };
    if (!list.people[i].name) return json(400, { error: 'Ad soyad eksik.' });
    what = 'update'; detail = { id: before.id, name: list.people[i].name, days: list.people[i].days, cert: list.people[i].cert };
  } else if (b.action === 'delete') {
    if (b.confirm !== true) return json(400, { error: 'confirm' });
    const i = list.people.findIndex((p) => p.id === clean(b.id, 40)); if (i < 0) return json(404, { error: 'not_found' });
    detail = { before: list.people[i] }; list.people.splice(i, 1); what = 'delete';
  } else if (b.action === 'evidence') {
    // Kişiye ait delil notu (ör. panel dışından gönderilen bir e-postanın kaydı). Liste değişmez, yalnızca silinemeyen delil arşivine yazılır.
    const p = list.people.find((x) => x.id === clean(b.id, 40)); if (!p) return json(404, { error: 'not_found' });
    const text = String(b.text ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').trim().slice(0, 8000);
    if (!text) return json(400, { error: 'Not boş.' });
    await logEvidence('roster_evidence_note', key, { id: p.id, name: p.name, email: p.email || null, text }, req);
    return json(200, { ok: true, list });
  } else if (b.action !== 'save') return json(400, { error: 'action' });
  list.updatedAt = now;
  await store().setJSON(bk, list);
  await logEvidence('roster_' + what, key, detail, req).catch(() => {});
  return json(200, { list });
};
export const config = { path: '/api/admin/roster' };
