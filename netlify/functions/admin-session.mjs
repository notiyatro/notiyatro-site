// Panel oturum yenileme. Kişiye özel oturum (nt2) aynı "beni hatırla" süresiyle yenilenir;
// eski ortak şifre oturumu (nt1) yalnızca kişiye özel girişe geçilene kadar çalışır.
import { adminGate, adminRole, makeSession, json } from './lib/apps.mjs';
import { parseToken, makeToken } from './lib/adminauth.mjs';

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const denied = await adminGate(req); if (denied) return denied;
  const got = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '').trim();
  const t = parseToken(got);
  if (t) return json(200, makeToken(t.email, t.sv, t.remember));
  return json(200, makeSession(adminRole(req)));
};
export const config = { path: '/api/admin/session' };
