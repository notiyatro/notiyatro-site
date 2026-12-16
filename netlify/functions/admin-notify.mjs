// Panel: "kayıtlar açılınca haber ver" listesi.
import { adminGate, json } from './lib/apps.mjs';
import { notifyStore, confirmMail } from './notify.mjs';
import data from '../../data/programs.json' with { type: 'json' };
export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'POST') {
    // Onay e-postası gitmemiş olanlara gönder (tek sefer)
    let sent = 0;
    const { blobs } = await notifyStore().list();
    for (const { key } of blobs) {
      const r = await notifyStore().get(key, { type: 'json' });
      if (!r || r.confMailAt) continue;
      const p = data.programs.find((x) => x.id === r.program); if (!p) continue;
      if (await confirmMail(r, p, process.env.URL || new URL(req.url).origin)) { await notifyStore().setJSON(key, { ...r, confMailAt: new Date().toISOString() }); sent++; }
    }
    return json(200, { sent });
  }
  const program = new URL(req.url).searchParams.get('p') || '';
  const { blobs } = await notifyStore().list({ prefix: program ? `${program}/` : '' });
  const rows = (await Promise.all(blobs.map(({ key }) => notifyStore().get(key, { type: 'json' })))).filter(Boolean).sort((a, b) => String(b.at).localeCompare(String(a.at)));
  return json(200, { count: rows.length, rows: rows.map(({ ip, ...r }) => r) });
};
export const config = { path: '/api/admin/notify' };
