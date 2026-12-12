// Kişiye özel panel hesapları: e-posta + şifre + yeni cihazda e-postaya 6 haneli kod.
// Şifreler scrypt ile özetlenip "adminauth" deposunda tutulur; düz şifre hiçbir yerde saklanmaz.
// Oturum jetonu: nt2.<uid>.<sv>.<exp>.<r>.<imza>  (sv: kullanıcının oturum sürümü; "tüm oturumları kapat" sv'yi artırır)
// Güvenilen cihaz jetonu: nd1.<uid>.<sv>.<exp>.<imza>  (30 gün boyunca o cihazda kod sorulmaz)
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';

export const authStore = () => getStore({ name: 'adminauth', consistency: 'strong' });

// Panel kullanıcıları. ADMIN_USERS ile değiştirilebilir: "eposta:rol:Ad,eposta:rol:Ad" (rol: owner | team)
const DEFAULT_USERS = 'serkan@notiyatro.com:owner:Serkan,karen@vajratheatre.com:team:Karen';
export function users() {
  const raw = (process.env.ADMIN_USERS || DEFAULT_USERS).split(',');
  const out = {};
  for (const r of raw) {
    const [email, role, ...name] = r.split(':').map((x) => x.trim());
    if (!email || !/@/.test(email)) continue;
    out[email.toLowerCase()] = { email: email.toLowerCase(), role: role === 'owner' ? 'owner' : 'team', name: name.join(':') || email };
  }
  return out;
}
export const userOf = (email) => users()[String(email || '').trim().toLowerCase()] || null;

const SECRET = () => crypto.createHash('sha256').update('nt2|' + (process.env.ADMIN_SESSION_SECRET || process.env.ADMIN_PASSWORD || '')).digest();
const b64 = (s) => Buffer.from(s).toString('base64url');
const unb64 = (s) => { try { return Buffer.from(String(s), 'base64url').toString(); } catch { return ''; } };
const hmac = (s) => crypto.createHmac('sha256', SECRET()).update(s).digest('base64url');
const eq = (a, b) => { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && crypto.timingSafeEqual(x, y); };

export const SESSION_SHORT = 12 * 3600;      // "beni hatırla" işaretli değilse: 12 saat
export const SESSION_LONG = 30 * 86400;      // işaretliyse: 30 gün
export function makeToken(email, sv, remember) {
  const exp = Math.floor(Date.now() / 1000) + (remember ? SESSION_LONG : SESSION_SHORT);
  const body = `nt2.${b64(email)}.${sv}.${exp}.${remember ? 1 : 0}`;
  return { token: `${body}.${hmac(body)}`, exp };
}
export function makeDevice(email, sv) {
  const exp = Math.floor(Date.now() / 1000) + SESSION_LONG;
  const body = `nd1.${b64(email)}.${sv}.${exp}`;
  return `${body}.${hmac(body)}`;
}
// İmza ve süre kontrolü (senkron). Döner: { email, sv, remember } | null
export function parseToken(tok) {
  const p = String(tok || '').split('.');
  if (p[0] !== 'nt2' || p.length !== 6) return null;
  const body = p.slice(0, 5).join('.');
  if (!eq(hmac(body), p[5])) return null;
  if (!/^\d{10}$/.test(p[3]) || Number(p[3]) * 1000 < Date.now()) return null;
  const email = unb64(p[1]);
  if (!userOf(email)) return null;
  return { email, sv: Number(p[2]) || 0, remember: p[4] === '1' };
}
export function parseDevice(tok) {
  const p = String(tok || '').split('.');
  if (p[0] !== 'nd1' || p.length !== 5) return null;
  const body = p.slice(0, 4).join('.');
  if (!eq(hmac(body), p[4])) return null;
  if (!/^\d{10}$/.test(p[3]) || Number(p[3]) * 1000 < Date.now()) return null;
  return { email: unb64(p[1]), sv: Number(p[2]) || 0 };
}

// Kullanıcı kaydı: { hash, salt, sv, setAt, lastLogin }
export const getUser = async (email) => (await authStore().get('user/' + email, { type: 'json' })) || null;
export const putUser = (email, rec) => authStore().setJSON('user/' + email, rec);

export function hashPw(pw, salt = crypto.randomBytes(16).toString('base64url')) {
  return { salt, hash: crypto.scryptSync(String(pw), salt, 64, { N: 16384, r: 8, p: 1 }).toString('base64url') };
}
export const checkPw = (pw, rec) => !!(rec && rec.hash && rec.salt) && eq(hashPw(pw, rec.salt).hash, rec.hash);

// Şifre kuralı: en az 10 karakter; harf ve rakam içermeli.
export const pwOk = (pw) => typeof pw === 'string' && pw.length >= 10 && pw.length <= 200 && /[A-Za-zÇĞİÖŞÜçğıöşü]/.test(pw) && /\d/.test(pw);

export const sha = (s) => crypto.createHash('sha256').update(String(s)).digest('hex');
export const code6 = () => String(crypto.randomInt(0, 1000000)).padStart(6, '0');
export const rid = () => crypto.randomBytes(24).toString('base64url');

// Kişiye özel girişe geçildi mi? Sahip yeni sistemle ilk kez girdiğinde eski ortak şifreler kapanır.
export async function legacyOff() { try { return !!(await authStore().get('legacy-off')); } catch { return false; } }
export async function setLegacyOff() { await authStore().set('legacy-off', new Date().toISOString()); }

// İşlemi kimin yaptığı (adminGate tarafından doldurulur)
const ACTOR = new WeakMap();
export const setActor = (req, a) => { try { ACTOR.set(req, a); } catch {} };
export const actorOf = (req) => (req && ACTOR.get(req)) || null;
export const actorLabel = (req) => { const a = actorOf(req); return a ? `${a.name} · panel` : 'panel'; };
