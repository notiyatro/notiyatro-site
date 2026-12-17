// Panel: sitede yapılan tüm güncellemeler (tarih, saat, açıklama). Kaynak: git geçmişi (yayın sırasında tools/changelog.mjs ile üretilir).
import { adminGate, json } from './lib/apps.mjs';
import log from './data/changelog.json' with { type: 'json' };
export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  return json(200, log);
};
export const config = { path: '/api/admin/changelog' };
