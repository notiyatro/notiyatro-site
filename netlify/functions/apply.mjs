// Başvuru formu gönderimi
import { apps, program, json, clean, siteUrl } from './lib/apps.mjs';
import { computeStatus } from './lib/status.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';
import { appAdminMail } from './lib/appmail.mjs';
import { ageAt, readGuardian } from './lib/minor.mjs';
import { timeSpan } from './lib/tosla.mjs';
import { limit } from './lib/guard.mjs';
import { waNotify } from './lib/wanotify.mjs';
import { sweepPremium } from './lib/premium.mjs';
import { applyOverrides } from './lib/progcfg.mjs';
import { source, campaignOf } from './lib/source.mjs';
import { rawDay, trDay } from './lib/analytics.mjs';
import crypto from 'node:crypto';

// Başvurunun geldiği kaynak: ziyaretin ilk sayfasının referansı (sekme kapanınca silinen oturum kaydından),
// yoksa aynı gün aynı ziyaretçinin sayaç kaydı. Kişisel veri değil; yalnızca kanal adı tutulur.
async function attribution(req, b) {
  const ua = req.headers.get('user-agent') || '', host = new URL(req.url).hostname;
  const land = b.land && typeof b.land === 'object' ? b.land : null;
  let s = land ? source(clean(land.r, 300), clean(land.q, 200), ua, host) : '', how = land ? 'visit' : '';
  if (!s || s === 'internal') {
    try {
      const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
      const salt = process.env.ANALYTICS_SALT || process.env.ADMIN_PASSWORD || 'notiyatro';
      const day = trDay(), v = crypto.createHash('sha256').update(`${salt}|${day}|${ip}|${ua}`).digest('hex').slice(0, 8);
      const rows = (await rawDay(day)).filter((r) => r.v === v && !r.e && r.s && r.s !== 'internal').sort((x, y) => (x.t < y.t ? -1 : 1));
      if (rows.length) { s = rows[0].s; how = 'day'; }
    } catch {}
  }
  if (!s || s === 'internal') { s = 'direct'; how = how || 'none'; }
  return { s, campaign: land ? campaignOf(clean(land.q, 200)) : '', ref: clean(b.ref, 30), landing: land ? clean(land.p, 90) : '', how };
}

const LEVELS = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];

export default async (req) => {
  await applyOverrides();
  const limited = await limit(req, 'apply', 10, 3600); if (limited) return limited;
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  // Bot tuzağı: gizli alan doluysa başvuru yine kaydedilir ama "şüpheli" işaretlenir (tarayıcı otomatik doldurması gerçek başvuruları düşürmesin).
  const suspect = !!clean(b.website, 50) || (typeof b.t === 'number' && b.t < 2500);
  const ids = [...new Set((Array.isArray(b.programs) ? b.programs : [b.program]).map((x) => clean(x, 60)).filter(Boolean))].slice(0, 10);
  const progs = ids.map(program);
  // Kamp atölyesi seçimi (ör. ISC Winter: oyunculuk / yönetmenlik / yazarlık); seçenekli programlarda zorunlu
  const trackOf = (p) => { if (!p || !Array.isArray(p.tracks) || !p.tracks.length) return null; const v = clean((b.tracks || {})[p.id], 30); return p.tracks.find((t) => t.id === v) || false; };
  const f = {
    name: clean(b.name, 100), birth: clean(b.birth, 10), email: clean(b.email, 120).toLowerCase(), phone: clean(b.phone, 25),
    instagram: clean(b.instagram, 60), city: clean(b.city, 60), english: clean(b.english, 2), student: b.student === 'yes' ? 'yes' : b.student === 'no' ? 'no' : '',
    school: clean(b.school, 200), last: clean(b.last, 1000), why: clean(b.why, 2000),
    hon: ['Bey', 'Hanım'].includes(b.hon) ? b.hon : '', // hitap: Bey / Hanım / boş = yalnızca adıyla
    cv: /^\d{4}-\d{2}-\d{2}\/[a-f0-9]{24}\.(pdf|docx|doc)$/.test(String(b.cv || '')) ? String(b.cv) : '', cvName: clean(b.cvName, 80),
  };
  const lang = b.lang === 'en' ? 'en' : 'tr';
  const err = (k) => json(400, { error: k });
  // Üyelik kartları başvuru gerektirmez (doğrudan ödeme sayfasından alınır)
  if (!progs.length || progs.some((p) => !p || p.open === false || p.type === 'uyelik')) return err('program');
  // Kayıtların açılış saati (ör. GITIS: 17 Aralık 2026 16:00 TSİ) gelmeden başvuru alınmaz.
  if (progs.some((p) => p.opensAt && Date.now() < Date.parse(p.opensAt))) return err('program');
  const st = await computeStatus().catch(() => ({}));
  if (progs.some((p) => ['full', 'closed'].includes(st[p.id]?.state))) return err('full');
  if (f.name.length < 3) return err('name');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(f.birth)) return err('birth');
  // 18 yaş altı: yaş, seçilen programların en erkeninin başlangıç gününe göre hesaplanır.
  const start = progs.map((p) => p.start).filter(Boolean).sort()[0] || null;
  const yrs = ageAt(f.birth, start);
  if (yrs === null || yrs < 5 || yrs > 100) return err('birth');
  const minor = yrs < 18;
  const filledBy = b.filledBy === 'guardian' ? 'guardian' : 'self';
  let guardian = null;
  if (minor) {
    const g = readGuardian(b.guardian); if (g.error) return err(g.error);
    guardian = g.guardian;
    // Katılımcının kendi e-postası/telefonu isteğe bağlı; yazıldıysa geçerli olmalı.
    if (f.email && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return err('email');
    if (f.phone && f.phone.replace(/\D/g, '').length < 7) return err('phone');
  } else {
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return err('email');
    if (f.phone.replace(/\D/g, '').length < 7) return err('phone');
  }
  // Veli varsa tüm yazışmalar (onay, ödeme linki) veliye gider; katılımcının kendi iletişimi ayrıca saklanır.
  const contact = minor ? { email: guardian.email, phone: guardian.phone, participantEmail: f.email || null, participantPhone: f.phone || null } : {};
  if (f.city.length < 2) return err('city');
  if (!LEVELS.includes(f.english)) return err('english');
  if (!f.student) return err('student');
  if (f.school.length < 2) return err('school');
  if (f.why.length < 10) return err('why');
  if (b.kvkk !== true) return err('kvkk');
  if (progs.some((p) => trackOf(p) === false)) return err('track');

  const src = await attribution(req, b);
  const store = apps();
  const { blobs } = await store.list();
  const existing = (await Promise.all(blobs.map((x) => store.get(x.key, { type: 'json' })))).filter(Boolean);
  const out = [];
  for (const p of progs) {
    // aynı kişi aynı programa ikinci kez başvurmasın
    const myEmail = minor ? guardian.email : f.email;
    const dup = existing.find((a) => a.email === myEmail && a.programId === p.id && a.status !== 'rejected' && String(a.name).toLocaleLowerCase('tr') === f.name.toLocaleLowerCase('tr'));
    if (dup) { out.push({ id: dup.id, program: p.title[lang], duplicate: true }); continue; }
    const id = `B${timeSpan().slice(2, 8)}${Math.random().toString(36).slice(2, 6).toUpperCase()}`;
    const now = new Date().toISOString();
    const tr = trackOf(p) || null;
    await store.setJSON(id, { id, programId: p.id, program: p.title.tr, track: tr ? tr.id : '', trackLabel: tr ? tr.tr : '', lang, ...f, ...contact, minor, age: yrs, guardian, filledBy, marketing: b.marketing === true, ...(b.cash === true ? { payCash: true, siteLang: 'ru' } : {}), waOptIn: b.waOptIn === true, suspect, src, status: 'pending', history: [{ at: now, status: 'pending' }], createdAt: now });
    out.push({ id, program: p.title[lang] + (tr ? ' · ' + (tr[lang] || tr.tr) : ''), programId: p.id, track: tr ? tr.tr : '' });
  }
  const fresh = out.filter((x) => !x.duplicate);
  if (fresh.length) {
    const a = { name: f.name, email: minor ? guardian.email : f.email, phone: minor ? guardian.phone : f.phone, lang, guardian, filledBy };
    await Promise.all([suspect ? null : sendMail(f.email, T.received(a, fresh)), sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', appAdminMail({ ...f, lang, suspect, marketing: b.marketing === true, minor, age: yrs, guardian, filledBy }, fresh.map((x) => ({ id: x.id, program: (program(x.programId)?.title?.tr || x.program) + (x.track ? ' · Atölye: ' + x.track : ''), p: program(x.programId), st: st[x.programId] }))))]);
  }
  if (fresh.length && !suspect && b.waOptIn === true) {
    await waNotify({ name: f.name, phone: minor ? guardian.phone : f.phone, lang, minor, guardian, waOptIn: true }, 'received', { program: fresh.map((x) => x.program).join(', ') });
  }
  // Premium Pass sahibiyse atölye başvuruları hemen 0 TL "ödendi" olur (mesaj göndermez).
  if (fresh.length) await sweepPremium({ onlyEmail: minor ? guardian.email : f.email }).catch((e) => console.error('premium', e.message));
  return json(200, { applications: out, id: out[0].id });
};
export const config = { path: '/api/apply' };
