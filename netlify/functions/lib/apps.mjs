// Başvurular: "applications" deposu (anahtar = başvuru no), "app-tokens" (ödeme linki jetonu -> başvuru no)
import crypto from 'node:crypto';
import { getStore } from '@netlify/blobs';
import { adminLocked, adminFailed, tooMany } from './guard.mjs';
import data from '../../../data/programs.json' with { type: 'json' };

export const apps = () => getStore({ name: 'applications', consistency: 'strong' });
export const tokens = () => getStore({ name: 'app-tokens', consistency: 'strong' });
export const program = (id) => data.programs.find((p) => p.id === id);
import { parseToken, userOf, getUser, legacyOff, setActor } from './adminauth.mjs';
export const newToken = () => crypto.randomBytes(18).toString('base64url');
export const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
export const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f<>]/g, '').trim().slice(0, max);

// İki yönetim şifresi: ADMIN_PASSWORD = sahip (her şey), ADMIN_PASSWORD_TEAM = ekip (WhatsApp hariç her şey).
// Döner: 'owner' | 'team' | false
const same = (want, got) => crypto.timingSafeEqual(crypto.createHash('sha256').update(want).digest(), crypto.createHash('sha256').update(got).digest());
export function adminRole(req) {
  const got = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '').trim();
  if (!got) return false;
  const owner = (process.env.ADMIN_PASSWORD || '').trim();
  const team = (process.env.ADMIN_PASSWORD_TEAM || '').trim();
  if (got.startsWith('nt2.')) { const t = parseToken(got); return t ? userOf(t.email).role : false; }
  if (got.startsWith('nt1.')) return sessionRole(got, owner, team);
  if (owner.length >= 10 && same(owner, got)) return 'owner';
  if (team.length >= 10 && team !== owner && same(team, got)) return 'team';
  return false;
}
// "Beni hatırla" oturumu: nt1.<rol>.<bitiş>.<imza>. İmza o rolün şifresiyle atılır; şifre değişince
// tüm kayıtlı oturumlar kendiliğinden geçersiz olur. Şifrenin kendisi tarayıcıda saklanmaz.
const SESSION_DAYS = 30;
const sign = (key, role, exp) => crypto.createHmac('sha256', 'no-session|' + key).update(`${role}.${exp}`).digest('base64url');
function sessionRole(tok, owner, team) {
  const [, role, exp, sig] = tok.split('.');
  const key = role === 'owner' ? owner : role === 'team' ? team : '';
  if (!key || key.length < 10 || !/^\d{10}$/.test(exp || '') || Number(exp) * 1000 < Date.now()) return false;
  return same(sign(key, role, exp), sig || '') ? role : false;
}
export function makeSession(role) {
  const key = role === 'owner' ? (process.env.ADMIN_PASSWORD || '').trim() : (process.env.ADMIN_PASSWORD_TEAM || '').trim();
  const exp = String(Math.floor(Date.now() / 1000) + SESSION_DAYS * 86400);
  return { token: `nt1.${role}.${exp}.${sign(key, role, exp)}`, exp: Number(exp) };
}
export const authorized = (req) => !!adminRole(req);

// Yönetim uçları için kapı: kilitliyse 429, şifre yanlışsa 401 (ve hatalı deneme sayılır), doğruysa null.
export async function adminGate(req, { ownerOnly = false } = {}) {
  if (await adminLocked(req)) return tooMany();
  let role = adminRole(req);
  if (role) {
    const got = (req.headers.get('authorization') || '').replace(/^Bearer\s+/i, '').trim();
    if (got.startsWith('nt2.')) {
      // Kişiye özel oturum: "tüm oturumları kapat" ile geçersiz kılınmış mı?
      const t = parseToken(got), rec = t && await getUser(t.email);
      if (!rec || !rec.hash || (rec.sv || 0) !== t.sv) return json(401, { error: 'session_revoked' });
      const u = userOf(t.email); setActor(req, { email: u.email, name: u.name, role: u.role });
    } else {
      // Eski ortak şifre / eski oturum: kişiye özel girişe geçildiyse artık kabul edilmez.
      if (await legacyOff()) { role = false; await adminFailed(req); return json(401, { error: 'legacy_off' }); }
      setActor(req, { email: null, name: role === 'owner' ? 'Sahip (ortak şifre)' : 'Ekip (ortak şifre)', role });
    }
  }
  if (role === 'owner' || (role === 'team' && !ownerOnly)) return null;
  if (role === 'team') return json(403, { error: 'owner_only' });
  await adminFailed(req);
  await new Promise((r) => setTimeout(r, 800));
  return json(401, { error: 'unauthorized' });
}

export async function byToken(t) {
  if (!t || t.length < 16) return null;
  const id = await tokens().get(String(t).slice(0, 64));
  return id ? apps().get(id, { type: 'json' }) : null;
}

export const siteUrl = (req) => process.env.URL || new URL(req.url).origin;
export const payLink = (req, a) => `${siteUrl(req)}${a.lang === 'en' ? '/en/payment/' : '/odeme/'}?b=${a.token}`;


// Birlikte Gel (başvurulu programlar): ikinci kişinin de aynı programa başvurmuş ve onay almış olması gerekir.
// Döner: { app } ya da { error: 'p_noapp' | 'p_pending' | 'p_paid' | 'p_same' }
export async function findPartnerApp(programId, email, selfId) {
  const e = String(email || '').trim().toLowerCase();
  const store = apps();
  const { blobs } = await store.list();
  const list = (await Promise.all(blobs.map((b) => store.get(b.key, { type: 'json' })))).filter((a) => a && a.programId === programId && String(a.email || '').toLowerCase() === e);
  if (list.some((a) => a.id === selfId)) return { error: 'p_same' };
  const ok = list.find((a) => a.status === 'approved' && !a.pairWith);
  if (ok) return { app: ok };
  if (list.some((a) => ['paid', 'payment_reported'].includes(a.status) || a.pairWith)) return { error: 'p_paid' };
  if (list.some((a) => a.status === 'pending')) return { error: 'p_pending' };
  return { error: 'p_noapp' };
}
// Birlikte Gel eşini bulur. split: herkes kendi payını öder (Birlikte Gel fiyatının yarısı).
// Arkadaşı kendi payını önceden ödediyse (app.pairSplitWith) bu kişi de yalnızca kendi payını öder.
// Döner: { app, split, second } ya da { error }
export async function resolvePair(self, partnerEmail, wantSplit) {
  if (self.pairSplitWith) {
    const p = await apps().get(self.pairSplitWith, { type: 'json' });
    if (!p) return { error: 'p_noapp' };
    return { app: p, split: true, second: true };
  }
  const pe = String(partnerEmail || '').trim().toLowerCase();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(pe)) return { error: 'p_email' };
  if (pe === String(self.email || '').toLowerCase()) return { error: 'p_same' };
  const f = await findPartnerApp(self.programId, pe, self.id);
  if (f.error) return f;
  return { app: f.app, split: wantSplit === true, second: false };
}
const r2 = (n) => Math.round(n * 100) / 100;
export const splitShare = (pairPrice) => r2(pairPrice / 2);
// Kendi payını ödeyen kişiden sonra eşin kaydına not düşülür ve eşe "senin payın" e-postası gider.
// second: eş zaten kendi payını ödemişti; iki kayıt birbirine bağlanır, kimseye ek e-posta gitmez.
export async function linkSplitPartner(req, payer, partnerAppId, second, { sendMail, label }) {
  if (!partnerAppId) return null;
  const by = `Birlikte Gel · ${payer.name} kendi payını ödedi`;
  if (second) return syncPartnerApp(partnerAppId, { pairWith: payer.id, pairSplitDone: true }, by);
  const p = await syncPartnerApp(partnerAppId, { pair: true, pairSplitWith: payer.id, pairSplitShare: payer.pairSplitShare || null, program: label }, by);
  if (p && p.token && sendMail) {
    const link = `${siteUrl(req)}${p.lang === 'en' ? '/en/payment/' : '/odeme/'}?b=${p.token}`;
    const en = p.lang === 'en';
    const nm = String(p.guardian && p.guardian.name ? p.guardian.name : p.name).split(' ')[0];
    const esc = (s) => String(s || '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    // Parçalı ödeme: ödeyen kişi kendi payının yalnızca ilk taksitini ödedi; eşe kendi seçenekleri anlatılır.
    if (payer.plan) {
      const ph = en
        ? `<p>Hi ${esc(nm)},</p><p>${esc(payer.name)} has registered for <b>${esc(label)}</b> with Come Together, paying their own share in instalments. ${p.guardian ? esc(p.name) + '’s' : 'Your'} share is <b>${esc(payer.pairSplitShareText || '')}</b>.</p><p>You can pay it in full, or in instalments: 7,000 TL at registration and the rest in amounts of your choice by 25 January 2027. Complete it on our website: <a href="${link}">${link}</a></p><p>NO Tiyatro</p>`
        : `<p>Merhaba ${esc(nm)},</p><p>${esc(payer.name)}, <b>${esc(label)}</b> için Birlikte Gel ile kaydını yaptı ve kendi payını parçalı ödüyor. ${p.guardian ? esc(p.name) + ' için pay' : 'Senin payın'} <b>${esc(payer.pairSplitShareText || '')}</b>.</p><p>Payını tek seferde ya da parçalı ödeyebilirsin: kayıtta 7.000 TL, kalanı 25 Ocak 2027'ye kadar dilediğin tutarlarda. Ödemeyi sitemizden tamamlayabilirsin: <a href="${link}">${link}</a></p><p>NO Tiyatro</p>`;
      await sendMail(p.email, { subject: en ? 'Your Come Together share · NO Tiyatro' : 'Birlikte Gel payın · NO Tiyatro', html: ph }).catch(() => {});
      return p;
    }
    const html = en
      ? `<p>Hi ${esc(nm)},</p><p>${esc(payer.name)} has paid their own share for <b>${esc(label)}</b> with Come Together. ${p.guardian ? esc(p.name) + '’s' : 'Your'} share is <b>${esc(payer.pairSplitShareText || '')}</b>.</p><p>You can complete it on our website: <a href="${link}">${link}</a></p><p>NO Tiyatro</p>`
      : `<p>Merhaba ${esc(nm)},</p><p>${esc(payer.name)}, <b>${esc(label)}</b> için Birlikte Gel ile kendi payını ödedi. ${p.guardian ? esc(p.name) + ' için kalan pay' : 'Senin payın'} <b>${esc(payer.pairSplitShareText || '')}</b>.</p><p>Ödemeyi sitemizden tamamlayabilirsin: <a href="${link}">${link}</a></p><p>NO Tiyatro</p>`;
    await sendMail(p.email, { subject: en ? 'Your Come Together share · NO Tiyatro' : 'Birlikte Gel payın · NO Tiyatro', html }).catch(() => {});
  }
  return p;
}
// Eşlenen başvuruyu da aynı duruma getirir (ödendi / ödeme bildirildi / onaylandı'ya geri).
export async function syncPartnerApp(partnerAppId, patch, by) {
  if (!partnerAppId) return null;
  const p = await apps().get(partnerAppId, { type: 'json' });
  if (!p) return null;
  const now = new Date().toISOString();
  const next = { ...p, ...patch, history: [...(p.history || []), { at: now, status: patch.status || p.status, by }] };
  await apps().setJSON(p.id, next);
  return next;
}

// Başvuru bağlantısı (?b=) olmadan genel ödeme sayfasından ödenen siparişi, aynı programdaki onaylı başvuruyla eşleştirir.
export async function findAppForOrder(order) {
  if (!order?.programId) return null;
  const e = String(order.email || '').trim().toLowerCase();
  const ph = String(order.phone || '').replace(/\D/g, '').slice(-10);
  const store = apps();
  const { blobs } = await store.list();
  const list = (await Promise.all(blobs.map((b) => store.get(b.key, { type: 'json' })))).filter((a) => a && a.programId === order.programId && a.status === 'approved' && !a.pairWith);
  const hit = (a) => (e && String(a.email || '').toLowerCase() === e) || (ph.length >= 10 && String(a.phone || '').replace(/\D/g, '').slice(-10) === ph);
  const m = list.filter(hit);
  return m.length === 1 ? m[0] : null;
}

// Birlikte Gel: ücreti arkadaşı ödeyen katılımcıya kendi sözleşme onayı için bağlantı gönderilir.
export const consentLink = (req, a) => `${siteUrl(req)}${a.lang === 'en' ? '/en/consent/' : '/onay/'}?b=${a.token}`;
export async function requestPartnerConsent(req, a, payerName, sendMail, T) {
  if (!a || (a.consent && a.consent.at)) return false;
  if (!a.token) { a.token = newToken(); await tokens().set(a.token, a.id); }
  const ok = await sendMail(a.email, T.pairConsent(a, consentLink(req, a), payerName)).catch(() => false);
  const now = new Date().toISOString();
  a.consentRequests = [...(a.consentRequests || []), { at: now, mail: !!ok }];
  if (ok) a.mails = [...(a.mails || []), { at: now, type: 'pair_consent' }];
  await apps().setJSON(a.id, a);
  return !!ok;
}
