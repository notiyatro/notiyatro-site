// Ödeme sayfasında "Uygula" butonu: kodu doğrular, indirimli toplamı döner.
import { evaluate, ensureAnkaraCodes } from './lib/codes.mjs';
import { findProgram, pairOf } from './lib/catalog.mjs';
import { byToken, json, clean } from './lib/apps.mjs';
import { limit } from './lib/guard.mjs';
import { applyOverrides } from './lib/progcfg.mjs';

export default async (req) => {
  await applyOverrides();
  const limited = await limit(req, 'code', 30, 600); if (limited) return limited;
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const app = b.b ? await byToken(String(b.b)) : null;
  if (b.b && !app) return json(404, { ok: false, reason: 'invalid' });
  const single = findProgram(app ? app.programId : clean(b.program, 60));
  const program = b.pair === true ? pairOf(single) : single;
  if (!program) return json(400, { ok: false, reason: 'program' });
  const email = app ? app.email : clean(b.email, 120).toLowerCase();
  const phone = app ? app.phone : clean(b.phone, 25);
  const name = app ? app.name : clean(b.name, 100);
  if (/^ANKARA-/i.test(String(b.code || ''))) await ensureAnkaraCodes().catch(() => {});
  let r = await evaluate(b.code, program, email || null, phone || null, name || null);
  if (r.ok && program.isPair && !r.gift) r = { ok: false, reason: 'pair' };
  // Birlikte Gel'de herkes kendi payını öderse çek, kişinin payından düşülür.
  if (r.ok && program.isPair && r.gift && b.split === true) { const share = Math.round(program.price / 2 * 100) / 100; const use = Math.min(r.discount, share); r = { ...r, discount: use, total: Math.round((share - use) * 100) / 100 }; }
  if (!r.ok) await new Promise((res) => setTimeout(res, 600)); // kod tahminini yavaşlat
  return json(200, r.ok ? { ok: true, code: r.code, discount: r.discount, total: r.total, label: r.label, noBank: !!r.noBank, gift: !!r.gift, price: program.price } : r);
};
export const config = { path: '/api/discount' };
