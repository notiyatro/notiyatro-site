// Her gece WhatsApp asistanı, ekibin o güne kadar verdiği yanıtlardan rehberini günceller.
import { learnSig } from './lib/walearn.mjs';
import { getConfig } from './lib/wa.mjs';

export default async () => {
  const cfg = await getConfig();
  if (cfg.learnAuto === false) return new Response('off');
  const k = String(Date.now());
  const base = process.env.URL || 'https://notiyatro.com';
  await fetch(`${base}/.netlify/functions/wa-learn-background`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k, sig: learnSig(k), by: 'otomatik' }) }).catch(() => {});
  return new Response('ok');
};

export const config = { schedule: '23 1 * * *' };
