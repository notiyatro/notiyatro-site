// Delil arşivi: sözleşme onayları, ödemeler ve önemli adımlar silinemeyen ayrı bir depoya yazılır.
// Başvuru ya da sipariş panelden silinse bile bu kayıtlar kalır. Her kayıt kendi SHA-256 özetini taşır.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { actorOf } from './adminauth.mjs';
import versions from '../../../data/legal-versions.json' with { type: 'json' };

export const evidence = () => getStore({ name: 'evidence', consistency: 'strong' });
const sha = (s) => crypto.createHash('sha256').update(s).digest('hex');

// Onaylanan yasal metnin sürümü: { doc, lang, hash, path, at }. Ödeme/başvuru sayfaları TR/EN; diğer diller EN'e düşmez, kendi dilinde aranır.
export function legalVersion(doc, lang) {
  const d = versions[doc] || {};
  const l = d[lang] ? lang : d.tr ? 'tr' : null;
  if (!l) return null;
  return { doc, lang: l, hash: d[l].hash, path: d[l].path, at: d[l].at };
}
// Atölye/kamp sözleşmesi + Ön Bilgilendirme Formu + KVKK birlikte onaylanır.
export function legalBundle(kind, lang) {
  const main = kind === 'kamp' ? 'kamp-sozlesmesi' : kind === 'uyelik' ? 'uyelik-sozlesmesi' : 'atolye-sozlesmesi';
  return [legalVersion(main, lang), legalVersion('on-bilgilendirme', lang), legalVersion('kvkk', lang)].filter(Boolean);
}

// kind: 'consent' | 'order' | 'payment' | 'transfer' | 'mail' ...; ref: başvuru ya da sipariş no.
export async function logEvidence(kind, ref, data, req) {
  try {
    const at = new Date().toISOString();
    const who = actorOf(req);
    const rec = { kind, ref: ref || null, at, data, ...(who ? { actor: who.name } : {}),
      ip: req ? (req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || null) : null,
      ua: req ? String(req.headers.get('user-agent') || '').slice(0, 300) : null };
    rec.sha256 = sha(JSON.stringify(rec));
    const key = `${String(ref || 'misc').replace(/[^A-Za-z0-9_-]/g, '')}/${at.replace(/[:.]/g, '-')}-${crypto.randomBytes(3).toString('hex')}`;
    await evidence().setJSON(key, rec);
    return key;
  } catch (e) { console.error('evidence', kind, ref, e.message); return null; }
}
export async function evidenceFor(refs) {
  const out = [];
  for (const r of [...new Set(refs.filter(Boolean))]) {
    const { blobs } = await evidence().list({ prefix: `${String(r).replace(/[^A-Za-z0-9_-]/g, '')}/` });
    for (const b of blobs) { const v = await evidence().get(b.key, { type: 'json' }); if (v) out.push({ key: b.key, ...v }); }
  }
  return out.sort((a, b) => a.at.localeCompare(b.at));
}
