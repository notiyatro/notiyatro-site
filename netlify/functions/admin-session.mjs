// Panel "beni hatırla": doğru şifre (ya da geçerli oturum) ile 30 günlük imzalı oturum jetonu verir.
// Panel her açılışta jetonu yeniler; 30 gün hiç girilmezse oturum düşer, şifre değişirse hepsi geçersiz olur.
import { adminGate, adminRole, makeSession, json } from './lib/apps.mjs';

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const denied = await adminGate(req); if (denied) return denied;
  return json(200, makeSession(adminRole(req)));
};
export const config = { path: '/api/admin/session' };
