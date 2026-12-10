// Birlikte Gel: ücreti arkadaşı ödeyen katılımcının kendi sözleşme onayı (/onay/?b=… ve /en/consent/?b=…).
import { byToken, apps, json, clean } from './lib/apps.mjs';
import { consentRecord } from './lib/minor.mjs';

export default async (req) => {
  const url = new URL(req.url);
  if (req.method === 'GET') {
    const a = await byToken(clean(url.searchParams.get('b'), 60));
    if (!a) return json(404, { error: 'not_found' });
    return json(200, { name: a.name, program: a.program, kind: /^isc-/.test(a.programId || '') ? 'kamp' : 'atolye', lang: a.lang === 'en' ? 'en' : 'tr',
      minor: !!a.minor, guardian: a.minor && a.guardian ? a.guardian.name : null, done: !!(a.consent && a.consent.at), doneAt: a.consent ? a.consent.at : null });
  }
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    const a = await byToken(clean(b.b, 60));
    if (!a) return json(404, { error: 'not_found' });
    if (b.consent !== true) return json(400, { error: 'consent' });
    if (a.consent && a.consent.at) return json(200, { ok: true, already: true });
    let rec;
    if (a.minor) { const g = clean(b.guardianName, 100); if (g.length < 3) return json(400, { error: 'g_name' }); rec = consentRecord(req, 'guardian', g); }
    else rec = consentRecord(req, 'participant', a.name);
    rec.via = 'pair_link';
    a.consent = rec;
    a.history = [...(a.history || []), { at: rec.at, status: a.status, by: 'Sözleşme onaylandı (Birlikte Gel bağlantısı)' }];
    await apps().setJSON(a.id, a);
    return json(200, { ok: true });
  }
  return json(405, { error: 'method' });
};
export const config = { path: '/api/consent' };
