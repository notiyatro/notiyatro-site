// Program değerlendirme formu (/degerlendirme/, /en/evaluation/).
// GET ?b=<başvuru anahtarı> → program ve kişi bilgisi (formu önceden doldurmak için); GET ?p=<programId> → program adı.
// POST → "evals" deposu; paylaşım izni varsa yorum metni "reviews" deposuna onay bekleyen yorum olarak düşer.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { byToken, apps } from './lib/apps.mjs';
import { limit, clientIp } from './lib/guard.mjs';
import { reviews } from './review.mjs';
import data from '../../data/programs.json' with { type: 'json' };

export const evals = () => getStore({ name: 'evals', consistency: 'strong' });
const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f<>]/g, '').trim().slice(0, max);
const one = (v, ok) => (ok.includes(v) ? v : '');
const many = (v, ok) => (Array.isArray(v) ? [...new Set(v.filter((x) => ok.includes(x)))] : []);
const n = (v, lo, hi) => { const x = Number(v); return Number.isInteger(x) && x >= lo && x <= hi ? x : null; };
const grid = (v, keys) => Object.fromEntries(keys.map((k) => [k, n((v || {})[k], 1, 5)]).filter(([, x]) => x !== null));
export const Q = {
  heard: ['ig', 'wa', 'friend', 'school', 'prev', 'other'],
  agree: ['content', 'level', 'duration', 'use', 'safe'],
  teach: ['mastery', 'attention', 'feedback', 'language'],
  org: ['reg', 'comm', 'team', 'venue', 'access', 'flow'],
  inst: ['globe', 'lamda', 'central', 'bovts', 'rsc', 'nt', 'frantic', 'gecko', 'lecoq'],
  area: ['shakespeare', 'camera', 'physical', 'voice', 'musical', 'directing', 'writing', 'audition', 'abroad'],
  format: ['weekend', 'camp', 'term', 'online'],
};
async function titleOf(pid) {
  const p = data.programs.find((x) => x.id === pid);
  if (p) return { tr: p.title.tr, en: p.title.en || p.title.tr };
  const { blobs } = await apps().list();
  for (const { key } of blobs.slice(0, 400)) { const a = await apps().get(key, { type: 'json' }); if (a && a.programId === pid && a.program) return { tr: a.program, en: a.program }; }
  return null;
}

export default async (req) => {
  const u = new URL(req.url);
  if (req.method === 'GET') {
    const b = clean(u.searchParams.get('b'), 64), pid = clean(u.searchParams.get('p'), 60);
    if (b) {
      const a = await byToken(b);
      if (!a) return json(404, { error: 'not_found' });
      const t = await titleOf(a.programId);
      return json(200, { programId: a.programId, title: t || { tr: a.program, en: a.program }, name: a.minor ? '' : a.name, participant: a.name, email: a.email || '', minor: !!a.minor });
    }
    if (pid) { const t = await titleOf(pid); return t ? json(200, { programId: pid, title: t }) : json(404, { error: 'not_found' }); }
    return json(400, { error: 'param' });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.website) return json(200, { ok: true });
  const limited = await limit(req, 'eval', 6, 3600); if (limited) return limited;
  let app = null; if (b.b) app = await byToken(clean(b.b, 64));
  const programId = app ? app.programId : clean(b.programId, 60);
  const t = programId ? await titleOf(programId) : null;
  if (!t) return json(400, { error: 'program' });
  const f = {
    name: clean(b.name, 100), email: clean(b.email, 120).toLowerCase(), who: one(b.who, ['self', 'guardian', 'both']), before: one(b.before, ['yes', 'no']), heard: many(b.heard, Q.heard),
    overall: n(b.overall, 1, 5), expect: one(b.expect, ['below', 'partly', 'met', 'above']), agree: grid(b.agree, Q.agree), nps: n(b.nps, 0, 10),
    tutor: n(b.tutor, 1, 5), teach: grid(b.teach, Q.teach), best: clean(b.best, 1500), change: clean(b.change, 1500),
    org: grid(b.org, Q.org), value: n(b.value, 1, 5), orgnote: clean(b.orgnote, 1500),
    inst: many(b.inst, Q.inst), area: many(b.area, Q.area), format: many(b.format, Q.format), abroad: one(b.abroad, ['soon', 'maybe', 'no']),
    testimonial: clean(b.testimonial, 1500), share: one(b.share, ['name', 'anon', 'no']), news: b.news === true, kvkk: b.kvkk === true, lang: b.lang === 'en' ? 'en' : 'tr',
  };
  if (f.name.length < 3 || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email) || !f.who || !f.before || !f.overall || !f.expect || f.nps === null || !f.tutor || !f.share || !f.kvkk) return json(400, { error: 'fields' });
  const at = new Date().toISOString();
  const id = `D${at.slice(2, 10).replace(/-/g, '')}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
  await evals().setJSON(id, { id, at, programId, program: t.tr, appId: app ? app.id : null, ...f, ip: clientIp(req) });
  if (f.share !== 'no' && f.testimonial.length >= 20) {
    const rid = `R${at.slice(2, 10).replace(/-/g, '')}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
    await reviews().setJSON(rid, { id: rid, at, name: f.name, email: f.email, program: t.tr, programId, text: f.testimonial, original: f.testimonial, lang: f.lang, consent: true, publish: true, anon: f.share === 'anon', status: 'bekliyor', source: 'değerlendirme ' + id,
      consentText: f.share === 'anon' ? 'Değerlendirme formunda yorumunun isimsiz paylaşılmasına izin verdi.' : 'Değerlendirme formunda yorumunun adı (ad ve soyadın baş harfi) ve programla birlikte site ve sosyal medyada paylaşılmasına izin verdi.' });
  }
  if (app) { const a = await apps().get(app.id, { type: 'json' }); if (a) await apps().setJSON(a.id, { ...a, evalAt: at, evalId: id }); }
  return json(200, { ok: true });
};
export const config = { path: '/api/eval' };
