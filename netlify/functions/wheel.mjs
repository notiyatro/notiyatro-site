// Hediye çarkı (/api/wheel): sitede herkese açık, ücretsiz, "boş yok" çark.
// Ödüller (24.12.2026'dan beri): %5–%30 atölye-kamp indirimi, üst sınırsız; %15/%20/%25/%30 sınırlı adet. 24.12 öncesi: çanta ve bilet de vardı.
// Hukuki çerçeve: Milli Piyango İdaresi Karşılığı Nakit Olmayan Piyangolar ve Çekilişler Hakkında Yönetmelik m.2/1-(f):
// bir kişinin kazanabileceği ikramiyenin rayiç bedeli VİVK m.4/(e) istisna tutarının %2'sinin altında kalan düzenlemeler
// yönetmelik kapsamı dışındadır. 2026 için istisna 66.935 TL → %2'si 1.338,70 TL. Bu yüzden:
//  - kişi başına tek hak (e-posta ile; ayrıca IP başına sınır) ve tek ödül,
//  - her ödülün rayiç bedeli LIMIT'in altında (indirim en fazla CAP; çanta + kargo ve 2 bilet de CAP'i aşmaz),
//  - sonuç sunucuda belirlenir; tarayıcıdan gelen hiçbir değere güvenilmez.
// İstisna tutarı her yıl değişir: yeni yılın tutarı açıklanınca LIMIT güncellenmeli (CAP < LIMIT kalmalı).
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { codes, nameKey } from './lib/codes.mjs';
import { json, clean } from './lib/apps.mjs';
import { limit } from './lib/guard.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';
import { octopusSubscribe } from './lib/octopus.mjs';

const LIMIT = 1338.7;          // 2026: 66.935 TL × %2
const CAP = 1300;              // ödül başına en fazla rayiç bedel (TL, KDV dahil)
const DAYS = 30;               // indirim kodu geçerlilik süresi
const ITEM_DAYS = 60;          // eşya ödülünün teslim/kullanım süresi
// 24.12.2026 (Serkan, 2. karar): her ödülün adedi sınırlı; toplam 185 hak. Sayım 24.12.2026'dan itibaren ('counts-v2').
// Olasılık, kalan adetle orantılıdır (ödüller birlikte azalır). Hepsi dolunca çark kapanır.
const PRIZES = [
  { id: 'p5', kind: 'pct', pct: 5, cap: 50 },
  { id: 'p10', kind: 'pct', pct: 10, cap: 50 },
  { id: 'p15', kind: 'pct', pct: 15, cap: 40 },
  { id: 'p20', kind: 'pct', pct: 20, cap: 30 },
  { id: 'p25', kind: 'pct', pct: 25, cap: 10 },
  { id: 'p30', kind: 'pct', pct: 30, cap: 5 },
];
const TERMS_VER = '2026-12-30';
// 15.12.2026: Serkan'ın kararıyla indirim üst sınırı kaldırıldı; indirimler kazanılan oranın tamamı kadar uygulanır.

const store = () => getStore({ name: 'wheel', consistency: 'strong' });
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];
const emailOk = (e) => /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]{2,}$/.test(e) && e.length <= 120;
const hash = (e) => crypto.createHash('sha256').update('wheel|' + e).digest('hex').slice(0, 32);

async function wheelCfg() {
  const c = (await store().get('cfg', { type: 'json' }).catch(() => null)) || {};
  return { active: c.active !== false, until: c.until || null, stock: c.stock || {} };
}
const isOpen = (c) => c.active && (!c.until || Date.now() <= new Date(c.until + 'T23:59:59+03:00').getTime());

async function bump(id) {
  const s = store();
  for (let i = 0; i < 6; i++) {
    const r = await s.getWithMetadata('counts', { type: 'json' });
    const cur = (r && r.data) || {};
    const next = { ...cur, [id]: (cur[id] || 0) + 1 };
    const w = await s.setJSON('counts', next, r && r.etag ? { onlyIfMatch: r.etag } : { onlyIfNew: true });
    if (!w || w.modified !== false) return;
    await new Promise((res) => setTimeout(res, 30 + Math.random() * 90));
  }
}

// Sınırlı ödül için yer ayırır (etag ile, eşzamanlı çevirmelerde adet aşılmaz).
async function reserve(p) {
  const s = store();
  for (let i = 0; i < 8; i++) {
    const r = await s.getWithMetadata('counts-v2', { type: 'json' });
    const cur = (r && r.data) || {};
    if ((cur[p.id] || 0) >= p.cap) return false;
    const w = await s.setJSON('counts-v2', { ...cur, [p.id]: (cur[p.id] || 0) + 1 }, r && r.etag ? { onlyIfMatch: r.etag } : { onlyIfNew: true });
    if (!w || w.modified !== false) return true;
    await new Promise((res) => setTimeout(res, 30 + Math.random() * 90));
  }
  return false;
}

const left = (c2) => PRIZES.map((p) => [p, Math.max(0, p.cap - (c2[p.id] || 0))]);
async function counts2() { return (await store().get('counts-v2', { type: 'json' }).catch(() => null)) || {}; }

// 30.12.2026 (Serkan): bugün çarkta yalnızca %5 çıkar. Bu günlerde %5 adedi dolmuş olsa da %5 verilir.
const ONLY_P5_DAYS = ['2026-12-30'];
const onlyP5 = () => ONLY_P5_DAYS.includes(new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' }));
async function pick() {
  if (onlyP5()) {
    const p5 = PRIZES.find((p) => p.id === 'p5');
    const s = store(); const r = await s.get('counts-v2', { type: 'json' }).catch(() => null) || {};
    await s.setJSON('counts-v2', { ...r, p5: (r.p5 || 0) + 1 }).catch(() => {});
    return p5;
  }
  for (let t = 0; t < 8; t++) {
    const rest = left(await counts2()).filter(([, n]) => n > 0);
    const total = rest.reduce((a, [, n]) => a + n, 0);
    if (!total) return null;
    let r = crypto.randomInt(0, total), got = rest[0][0];
    for (const [p, n] of rest) { if (r < n) { got = p; break; } r -= n; }
    if (await reserve(got)) return got;
  }
  return null;
}

async function newCode() {
  const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  for (let i = 0; i < 10; i++) {
    const c = 'CARK-' + [...crypto.randomBytes(6)].map((x) => A[x % A.length]).join('');
    if (!(await codes().get(c))) return c;
  }
  throw new Error('code');
}

const fmt = (d, lang) => new Date(d + 'T12:00:00+03:00').toLocaleDateString(lang === 'tr' ? 'tr-TR' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
const MAIL = {
  tr: {
    pct: (n, p, code, until) => ({ s: `Yeni Perde Çarkı: %${p.pct} indirimin hazır · NO Tiyatro`, p: [`Merhaba ${n},`, `Yeni Perde Çarkı’ndan %${p.pct} indirim kazandın.`, `İndirim kodun: ${code}`, `Kodu ${until} tarihine kadar, notiyatro.com'daki atölye ve kamp ödemelerinde, ödeme sayfasındaki "İndirim kodun ya da hediye çekin var mı?" alanına yazarak kullanabilirsin. Kod yalnızca senin adına ve bu e-posta adresine tanımlıdır, bir kez kullanılabilir.`, 'Sevgiyle,\nNO Tiyatro'], b: 'Atölyeleri gör', u: 'https://notiyatro.com/atolyeler/' }),
    bag: (n, p, code, until) => ({ s: 'Yeni Perde Çarkı: NO Tiyatro çantası kazandın!', p: [`Merhaba ${n},`, 'Yeni Perde Çarkı’ndan NO Tiyatro’nun kendi tasarımı bir hediye çantası kazandın.', `Ödül numaran: ${code}`, `Çantanı bir atölyemizde elden teslim alabilir ya da kargoyla isteyebilirsin; kargo ücreti bizden. 3 iş günü içinde bu e-posta adresinden sana yazacağız. Ödül ${until} tarihine kadar geçerli.`, 'Sevgiyle,\nNO Tiyatro'], b: 'Hediyelere göz at', u: 'https://notiyatro.com/#hediyeler' }),
    ticket: (n, p, code, until) => ({ s: 'Yeni Perde Çarkı: 2 kişilik tiyatro bileti kazandın!', p: [`Merhaba ${n},`, 'Yeni Perde Çarkı’ndan seçili oyunlarda geçerli 2 kişilik tiyatro bileti kazandın.', `Ödül numaran: ${code}`, `3 iş günü içinde bu e-posta adresinden sana yazıp o dönem için seçebileceğin oyunları ve tarihleri ileteceğiz. Biletler, seçtiğin oyun ve tarihte yer olmasına bağlıdır. Ödül ${until} tarihine kadar geçerli.`, 'Sevgiyle,\nNO Tiyatro'], b: 'NO Tiyatro', u: 'https://notiyatro.com/' }),
  },
  en: {
    pct: (n, p, code, until) => ({ s: `New Curtain Wheel: your ${p.pct}% discount is ready · NO Theatre`, p: [`Hi ${n},`, `You won a ${p.pct}% discount on the New Curtain Wheel.`, `Your discount code: ${code}`, `Use it by ${until} on any workshop or camp payment on notiyatro.com: enter it in the "Have a discount code or gift voucher?" field on the payment page. The code is linked to your name and this email address and can be used once.`, 'Warm wishes,\nNO Theatre'], b: 'See the workshops', u: 'https://notiyatro.com/en/workshops/' }),
    bag: (n, p, code, until) => ({ s: 'New Curtain Wheel: you won a NO Theatre tote bag!', p: [`Hi ${n},`, 'You won a NO Theatre tote bag with one of our own designs on the New Curtain Wheel.', `Your prize number: ${code}`, `You can collect it at one of our workshops or have it shipped — shipping is on us. We will email you from this address within 3 working days. The prize is valid until ${until}.`, 'Warm wishes,\nNO Theatre'], b: 'See our gifts', u: 'https://notiyatro.com/en/#hediyeler' }),
    ticket: (n, p, code, until) => ({ s: 'New Curtain Wheel: you won two theatre tickets!', p: [`Hi ${n},`, 'You won two theatre tickets for selected plays on the New Curtain Wheel.', `Your prize number: ${code}`, `Within 3 working days we will email you from this address with the plays and dates you can choose from. Tickets are subject to availability for the play and date you choose. The prize is valid until ${until}.`, 'Warm wishes,\nNO Theatre'], b: 'NO Theatre', u: 'https://notiyatro.com/en/' }),
  },
};

const out = (e, again) => ({ ok: true, again: !!again, prize: e.prize || ('p' + (e.pct || 5)), pct: e.pct || null, code: e.code, until: e.until, cap: null });

export default async (req) => {
  if (req.method === 'GET') {
    const c = await wheelCfg();
    const full = !left(await counts2()).some(([, n]) => n > 0);
    return json(200, { open: isOpen(c) && !full, cap: null }, { 'Cache-Control': 'no-store' });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  const limited = await limit(req, 'wheel', 6, 3600); if (limited) return limited;
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (clean(b.website, 100)) return json(200, { ok: false, error: 'closed' }); // bal küpü (bot)
  const cfg = await wheelCfg();
  if (!isOpen(cfg)) return json(200, { ok: false, error: 'closed' });
  const name = clean(b.name, 100).replace(/\s+/g, ' ').trim();
  const email = clean(b.email, 120).toLowerCase();
  const lang = LANGS.includes(b.lang) ? b.lang : 'tr';
  if (nameKey(name).split(' ').filter(Boolean).length < 2) return json(400, { ok: false, error: 'name' });
  if (!emailOk(email)) return json(400, { ok: false, error: 'email' });
  if (b.terms !== true) return json(400, { ok: false, error: 'terms' });

  const key = 'e/' + hash(email);
  const prev = await store().get(key, { type: 'json' });
  if (prev) return json(200, out(prev, true));

  const p = await pick();
  if (!p) return json(200, { ok: false, error: 'closed' });
  const code = await newCode();
  const until = new Date(Date.now() + (p.kind === 'pct' ? DAYS : ITEM_DAYS) * 864e5).toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' });
  const now = new Date().toISOString();
  const entry = { prize: p.id, pct: p.pct || null, code, until, at: now, lang, name, email, news: b.news === true, status: p.kind === 'item' ? 'bekliyor' : null };
  // Yarış durumu: aynı e-postayla eşzamanlı iki istekte yalnızca ilki yazılır.
  const w = await store().setJSON(key, entry, { onlyIfNew: true });
  if (w && w.modified === false) return json(200, out(await store().get(key, { type: 'json' }), true));
  await bump(p.id);
  if (p.kind === 'pct') {
    await codes().setJSON(code, {
      code, type: 'percent', value: p.pct, cap: null, active: true, from: null, until, maxUses: 1, onePerPerson: true,
      programs: [], types: ['atolye', 'kamp'], allow: [email, 'n:' + nameKey(name)], uses: 0, usedBy: [],
      note: `Hediye çarkı · ${name} · %${p.pct}`, wheel: true, createdAt: now,
    });
  }
  await logEvidence('wheel_spin', code, { name, email, prize: p.id, pct: p.pct || null, cap: null, until, lang, news: entry.news, terms: { accepted: true, version: TERMS_VER } }, req);
  // İsteğe bağlı e-bülten kutusu işaretlendiyse: işaretleme açık rızadır (ayrı onay e-postası gönderilmez).
  // Onay kaydı (zaman, metin sürümü, dil, kaynak, IP özeti) İYS bildirimi ve KVKK ispatı için saklanır.
  if (entry.news) {
    try {
      const subs = getStore({ name: 'subscribers', consistency: 'strong' });
      const old = await subs.get(email, { type: 'json' });
      if (!old || old.status !== 'confirmed') {
        const token = old?.token || crypto.randomBytes(18).toString('base64url');
        const ipHash = crypto.createHash('sha256').update(String(req.headers.get('x-nf-client-connection-ip') || '')).digest('hex').slice(0, 24);
        const sync = await octopusSubscribe(email, name, lang, 'yeni perde carki').catch(() => null);
        await subs.setJSON(email, { ...(old || {}), email, name, lang, src: 'yeni-perde-carki', status: 'confirmed', token,
          consentAt: now, consentVersion: 'carki-' + TERMS_VER, consentMethod: 'çark formu onay kutusu', consentIp: ipHash, confirmedAt: now, confirmIp: ipHash,
          createdAt: old?.createdAt || now, octopus: sync });
        await getStore({ name: 'sub-tokens', consistency: 'strong' }).set(token, email);
      }
    } catch (e) { console.error('wheel newsletter', e.message); }
  }
  const L = MAIL[lang === 'tr' ? 'tr' : 'en'];
  const m = L[p.kind === 'pct' ? 'pct' : p.id](name.split(' ')[0], p, code, fmt(until, lang));
  await sendMail(email, T.custom(lang === 'tr' ? 'tr' : 'en', m.s, m.p, { href: m.u, label: m.b })).catch(() => {});
  if (p.kind === 'item' && process.env.ADMIN_EMAIL) {
    const what = p.id === 'bag' ? 'NO Tiyatro hediye çantası' : '2 kişilik tiyatro bileti (seçili oyunlar)';
    await sendMail(process.env.ADMIN_EMAIL, T.custom('tr', `Yeni Perde Çarkı: ${what} · ${name}`, [`${name} Yeni Perde Çarkı’ndan ${what} kazandı.`, `E-posta: ${email}`, `Ödül no: ${code} · son gün: ${fmt(until, 'tr')}`, 'Kişiye 3 iş günü içinde yazacağımızı söyledik. Teslim edince panelde İndirim kodları > Yeni Perde Çarkı kartından "Teslim edildi" olarak işaretle.'], null)).catch(() => {});
  }
  return json(200, out(entry, false));
};
export const config = { path: '/api/wheel' };
