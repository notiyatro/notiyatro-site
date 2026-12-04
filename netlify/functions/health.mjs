// Kurulum kontrolü: hiçbir gizli değeri göstermez. Ayrıntılar yalnızca yönetici şifresiyle görünür.
import { authorized } from './lib/apps.mjs';
export default async (req) => {
  const pw = process.env.ADMIN_PASSWORD;
  const body = authorized(req) ? {
    functions: 'ok',
    admin_password: !pw ? 'missing' : pw.length < 10 ? 'too_short' : pw.trim() !== pw ? 'has_spaces' : 'ok',
    mail: process.env.SMTP_PASS ? 'set' : 'not_set',
    tosla: process.env.TOSLA_CLIENT_ID ? 'set' : 'not_set',
    emailoctopus: process.env.EMAILOCTOPUS_API_KEY && process.env.EMAILOCTOPUS_LIST_ID ? 'set' : 'not_set',
    time: new Date().toISOString(),
  } : { functions: 'ok' };
  return new Response(JSON.stringify(body), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
};
export const config = { path: '/api/health' };
