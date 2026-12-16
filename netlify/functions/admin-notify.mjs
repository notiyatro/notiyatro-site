// Panel: "kayıtlar açılınca haber ver" listesi.
import { adminGate, json } from './lib/apps.mjs';
import { notifyStore } from './notify.mjs';
export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const program = new URL(req.url).searchParams.get('p') || '';
  const { blobs } = await notifyStore().list({ prefix: program ? `${program}/` : '' });
  const rows = (await Promise.all(blobs.map(({ key }) => notifyStore().get(key, { type: 'json' })))).filter(Boolean).sort((a, b) => String(b.at).localeCompare(String(a.at)));
  return json(200, { count: rows.length, rows: rows.map(({ ip, ...r }) => r) });
};
export const config = { path: '/api/admin/notify' };
