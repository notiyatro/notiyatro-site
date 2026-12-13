// Haftalık yedek: başvurular, siparişler, silinemeyen delil arşivi, kodlar, ayarlar ve ziyaretçi özetleri sıkıştırılmış JSON olarak
// e-postayla gönderilir (BACKUP_EMAIL, yoksa ADMIN_EMAIL, yoksa hello@). Her pazartesi 06:10 (TSİ).
import zlib from 'node:zlib';
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { sendMail } from './lib/mail.mjs';
import { summaries } from './lib/analytics.mjs';

const dump = async (name) => {
  const st = getStore({ name, consistency: 'strong' });
  const out = {}; let cursor;
  const { blobs } = await st.list();
  for (const b of blobs) { try { out[b.key] = await st.get(b.key, { type: 'json' }); } catch { out[b.key] = null; } }
  return out;
};

export default async () => {
  const at = new Date().toISOString();
  const data = { at, site: 'notiyatro.com' };
  for (const n of ['applications', 'orders', 'evidence', 'discount-codes', 'settings', 'subscribers', 'refunds', 'roster']) data[n] = await dump(n).catch((e) => ({ error: e.message }));
  data.analytics = await summaries(8).catch((e) => ({ error: e.message })); // ziyaretçi sayacı: günlük özetler (kişisel veri yok)
  const json = JSON.stringify(data);
  const gz = zlib.gzipSync(Buffer.from(json));
  const sha = crypto.createHash('sha256').update(gz).digest('hex');
  const counts = Object.fromEntries(Object.entries(data).filter(([, v]) => v && typeof v === 'object').map(([k, v]) => [k, Object.keys(v).length]));
  const to = process.env.BACKUP_EMAIL || process.env.ADMIN_EMAIL || 'hello@notiyatro.com';
  const day = at.slice(0, 10);
  const ok = await sendMail(to, {
    subject: `notiyatro.com haftalık yedek · ${day}`,
    text: `Ekteki dosya sitedeki kayıtların ${day} tarihli yedeğidir.\nKayıt sayıları: ${JSON.stringify(counts)}\nDosya SHA-256: ${sha}\n\nBu e-postayı silmeyin; sözleşme onaylarının ve ödemelerin delil yedeğidir. Kişisel veri içerir, kimseyle paylaşmayın.`,
    attachments: [{ filename: `notiyatro-yedek-${day}.json.gz`, content: gz, contentType: 'application/gzip' }],
  });
  console.log('backup', day, ok, counts, sha);
  return new Response(ok ? 'ok' : 'mail failed', { status: ok ? 200 : 500 });
};
export const config = { schedule: '10 3 * * 1' };
