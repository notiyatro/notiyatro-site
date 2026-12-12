// Kişiye özel panel girişi.
// POST { action: 'start', email }                 → şifre belirleme / sıfırlama bağlantısı e-postayla gider
// POST { action: 'setpw', t, password }           → bağlantıdaki tek kullanımlık kodla şifre belirlenir
// POST { action: 'login', email, password, device } → güvenilen cihazsa oturum, değilse e-postaya 6 haneli kod
// POST { action: 'verify', cid, code, remember }  → kod doğruysa oturum (+ hatırlanan cihaz); giriş bildirimi gider
// POST { action: 'logoutAll', everyone }          → (oturum gerekir) oturumları kapatır
// GET                                             → (oturum gerekir) kim giriş yaptı
import { adminGate, json } from './lib/apps.mjs';
import { limit, adminLocked, adminFailed, tooMany, clientIp } from './lib/guard.mjs';
import { sendMail } from './lib/mail.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { authStore, users, userOf, getUser, putUser, hashPw, checkPw, pwOk, makeToken, makeDevice, parseDevice,
  sha, code6, rid, setLegacyOff, actorOf } from './lib/adminauth.mjs';

const SITE = 'https://notiyatro.com';
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const when = () => new Date().toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul', dateStyle: 'long', timeStyle: 'short' });
const device = (req) => { const ua = String(req.headers.get('user-agent') || ''); const os = /iPhone|iPad/.test(ua) ? 'iPhone/iPad' : /Android/.test(ua) ? 'Android' : /Mac OS X/.test(ua) ? 'Mac' : /Windows/.test(ua) ? 'Windows' : /Linux/.test(ua) ? 'Linux' : 'Bilinmeyen cihaz'; const br = /Edg\//.test(ua) ? 'Edge' : /Chrome\//.test(ua) ? 'Chrome' : /Firefox\//.test(ua) ? 'Firefox' : /Safari\//.test(ua) ? 'Safari' : 'tarayıcı'; return `${os} · ${br}`; };

function mail(title, bodyHtml, text) {
  const html = `<!doctype html><html><body style="margin:0;background:#F3EFD8;font-family:Arial,Helvetica,sans-serif;color:#000">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#F3EFD8;padding:28px 12px"><tr><td align="center">
<table width="520" cellpadding="0" cellspacing="0" style="max-width:520px;width:100%;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:18px 26px;color:#E0DBBA;font-weight:800;font-size:18px">NO Tiyatro · Yönetim paneli</td></tr>
<tr><td style="padding:26px"><p style="margin:0 0 6px;color:#E4452F;font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:.04em">Güvenlik</p>
<h1 style="margin:0 0 16px;font-size:22px;line-height:1.25">${title}</h1>${bodyHtml}</td></tr>
<tr><td style="padding:16px 26px;background:#F3EFD8;font-size:12px;color:#555">Bu e-posta notiyatro.com yönetim paneli tarafından otomatik gönderildi. Siz istemediyseniz bize hemen haber verin.</td></tr>
</table></td></tr></table></body></html>`;
  return { subject: title + ' · NO Tiyatro paneli', html, text };
}

export default async (req) => {
  if (req.method === 'GET') {
    const denied = await adminGate(req); if (denied) return denied;
    const a = actorOf(req);
    return json(200, { user: a, personal: !!(a && a.email) });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  const S = authStore();

  if (b.action === 'start') {
    const rl = await limit(req, 'auth-start', 5, 3600); if (rl) return rl;
    const u = userOf(b.email);
    if (u) {
      const t = rid();
      await S.setJSON('reset/' + sha(t), { email: u.email, exp: Date.now() + 30 * 60 * 1000 });
      const link = `${SITE}/yonetim/?sifre=${t}`;
      const m = mail('Panel şifreni belirle',
        `<p style="font-size:15px;line-height:1.55">Merhaba ${esc(u.name)}, yönetim paneli şifreni belirlemek ya da değiştirmek için aşağıdaki düğmeye bas. Bağlantı <b>30 dakika</b> geçerli ve tek kullanımlık.</p>
<p style="margin:22px 0"><a href="${link}" style="background:#E4452F;color:#fff;text-decoration:none;font-weight:800;padding:14px 22px;border-radius:999px;display:inline-block">Şifremi belirle</a></p>
<p style="font-size:13px;color:#555">İstek: ${esc(when())} · ${esc(device(req))}</p>`,
        `Merhaba ${u.name}, panel şifreni belirlemek için (30 dk geçerli): ${link}`);
      await sendMail(u.email, m);
      await logEvidence('admin_pw_link', 'adminauth', { email: u.email }, req);
    }
    return json(200, { ok: true }); // e-postanın kayıtlı olup olmadığını belli etmeyiz
  }

  if (b.action === 'setpw') {
    const rl = await limit(req, 'auth-setpw', 10, 3600); if (rl) return rl;
    const key = 'reset/' + sha(String(b.t || ''));
    const r = await S.get(key, { type: 'json' });
    if (!r || r.exp < Date.now()) return json(400, { error: 'link_expired' });
    if (!pwOk(b.password)) return json(400, { error: 'weak_password' });
    const old = (await getUser(r.email)) || {};
    const { salt, hash } = hashPw(b.password);
    await putUser(r.email, { ...old, salt, hash, sv: (old.sv || 0) + 1, setAt: new Date().toISOString() });
    await S.delete(key);
    await logEvidence('admin_pw_set', 'adminauth', { email: r.email }, req);
    const u = userOf(r.email);
    await sendMail(r.email, mail('Panel şifren değişti', `<p style="font-size:15px;line-height:1.55">Merhaba ${esc(u.name)}, yönetim paneli şifren ${esc(when())} tarihinde değiştirildi. Açık olan tüm oturumların kapatıldı.</p>`, `Panel şifren değiştirildi (${when()}).`));
    return json(200, { ok: true, email: r.email });
  }

  if (b.action === 'login') {
    if (await adminLocked(req)) return tooMany();
    const u = userOf(b.email);
    const rec = u && await getUser(u.email);
    const ekey = 'fail/' + sha(String(b.email || '').toLowerCase()) + '/' + Math.floor(Date.now() / 900000);
    const efails = Number(await S.get(ekey)) || 0;
    if (efails >= 8) return tooMany();
    if (!u || !rec || !checkPw(String(b.password || ''), rec)) {
      await adminFailed(req); await S.set(ekey, String(efails + 1));
      await new Promise((r) => setTimeout(r, 800));
      return json(401, { error: rec || !u ? 'bad_login' : 'no_password' });
    }
    // Hatırlanan cihaz: kod sorulmaz
    const d = parseDevice(b.device);
    if (d && d.email === u.email && d.sv === (rec.sv || 0)) {
      await putUser(u.email, { ...rec, lastLogin: new Date().toISOString() });
      await logEvidence('admin_login', 'adminauth', { email: u.email, via: 'trusted_device' }, req);
      return json(200, { ...makeToken(u.email, rec.sv || 0, true), remember: true, device: b.device, user: { name: u.name, role: u.role } });
    }
    const rl = await limit(req, 'auth-code', 6, 900); if (rl) return rl;
    const cid = rid(), code = code6();
    await S.setJSON('code/' + cid, { email: u.email, code: sha(cid + code), exp: Date.now() + 10 * 60 * 1000, tries: 0 });
    const m = mail('Giriş kodun: ' + code,
      `<p style="font-size:15px;line-height:1.55">Merhaba ${esc(u.name)}, yönetim paneline yeni bir cihazdan giriş yapılıyor. Giriş kodun:</p>
<p style="margin:18px 0;font-size:34px;font-weight:800;letter-spacing:8px;background:#F3EFD8;border-radius:12px;padding:14px 18px;text-align:center">${code}</p>
<p style="font-size:14px;line-height:1.5">Kod <b>10 dakika</b> geçerli. ${esc(when())} · ${esc(device(req))}</p>
<p style="font-size:14px;line-height:1.5;color:#9b2a18"><b>Giriş yapan sen değilsen</b> bu kodu kimseyle paylaşma ve şifreni hemen değiştir: şifren başkasının elinde olabilir.</p>`,
      `Panel giriş kodun: ${code} (10 dk geçerli). Sen değilsen şifreni hemen değiştir.`);
    const sent = await sendMail(u.email, m);
    if (!sent) return json(503, { error: 'mail_failed' });
    return json(200, { code: true, cid, to: u.email.replace(/^(.).*?(@.*)$/, '$1•••$2') });
  }

  if (b.action === 'verify') {
    if (await adminLocked(req)) return tooMany();
    const key = 'code/' + String(b.cid || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64);
    const c = await S.get(key, { type: 'json' });
    if (!c || c.exp < Date.now() || c.tries >= 5) { if (c) await S.delete(key); return json(400, { error: 'code_expired' }); }
    if (sha(String(b.cid) + String(b.code || '').replace(/\D/g, '')) !== c.code) {
      await S.setJSON(key, { ...c, tries: c.tries + 1 }); await adminFailed(req);
      return json(401, { error: 'bad_code', left: Math.max(0, 4 - c.tries) });
    }
    await S.delete(key);
    const u = userOf(c.email), rec = await getUser(c.email);
    if (!u || !rec) return json(401, { error: 'bad_login' });
    const remember = b.remember === true;
    await putUser(u.email, { ...rec, lastLogin: new Date().toISOString() });
    if (u.role === 'owner') await setLegacyOff(); // sahip kişisel hesabıyla girdi: eski ortak şifreler artık geçmez
    await logEvidence('admin_login', 'adminauth', { email: u.email, via: 'email_code', remember }, req);
    const dev = device(req);
    await sendMail(u.email, mail('Yeni cihazdan giriş yapıldı',
      `<p style="font-size:15px;line-height:1.55">Merhaba ${esc(u.name)}, hesabınla yönetim paneline yeni bir cihazdan giriş yapıldı.</p>
<p style="font-size:15px;line-height:1.6;background:#F3EFD8;border-radius:12px;padding:14px 18px">${esc(when())}<br>${esc(dev)}${remember ? '<br>Bu cihaz 30 gün hatırlanacak.' : ''}</p>
<p style="font-size:14px;line-height:1.5;color:#9b2a18"><b>Bu sen değilsen:</b> panelde <b>Hesap → Tüm oturumlarımı kapat</b>'a bas ve şifreni değiştir.</p>`,
      `Panelde yeni cihazdan giriş: ${when()} · ${dev}. Sen değilsen tüm oturumları kapat ve şifreni değiştir.`)).catch(() => {});
    return json(200, { ...makeToken(u.email, rec.sv || 0, remember), remember, device: remember ? makeDevice(u.email, rec.sv || 0) : null, user: { name: u.name, role: u.role } });
  }

  if (b.action === 'logoutAll') {
    const denied = await adminGate(req); if (denied) return denied;
    const a = actorOf(req);
    const targets = b.everyone === true && a.role === 'owner' ? Object.keys(users()) : a.email ? [a.email] : [];
    for (const e of targets) { const r = await getUser(e); if (r) await putUser(e, { ...r, sv: (r.sv || 0) + 1 }); }
    if (b.everyone === true && a.role === 'owner') await setLegacyOff();
    await logEvidence('admin_logout_all', 'adminauth', { by: a.name, targets }, req);
    return json(200, { ok: true, closed: targets.length });
  }

  if (b.action === 'status') {
    const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
    const list = [];
    for (const u of Object.values(users())) { const r = await getUser(u.email); list.push({ name: u.name, email: u.email, role: u.role, hasPassword: !!(r && r.hash), lastLogin: r?.lastLogin || null }); }
    return json(200, { users: list });
  }
  return json(400, { error: 'action' });
};
export const config = { path: '/api/admin/auth' };
