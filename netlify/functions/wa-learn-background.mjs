// Arka planda (15 dk'ya kadar) WhatsApp yanıt rehberini yeniden üretir. Panelden ya da günlük zamanlayıcıdan imzalı istekle tetiklenir.
import { learnNow, learnSig } from './lib/walearn.mjs';

export default async (req) => {
  let b = {}; try { b = await req.json(); } catch { /* boş */ }
  if (!b.k || b.sig !== learnSig(b.k) || Date.now() - Number(b.k) > 10 * 60e3) return new Response('forbidden', { status: 403 });
  const r = await learnNow(b.by || 'otomatik').catch((e) => ({ ok: false, error: e.message }));
  return new Response(JSON.stringify(r), { status: 200 });
};
