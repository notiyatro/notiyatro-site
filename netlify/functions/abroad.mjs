// Yurt Dışı Eğitim — ücretsiz ön değerlendirme formu (/yurt-disi-egitim/ ve */study-abroad/).
// Talep "abroad" deposunda saklanır, ekibe (ADMIN_EMAIL ya da hello@) "Yanıtla" ile kişiye dönecek şekilde iletilir,
// kişiye de alındı e-postası gider. Bot tuzağı ve IP başına sınır var.
import { getStore } from '@netlify/blobs';
import crypto from 'node:crypto';
import { sendMail } from './lib/mail.mjs';
import { limit, clientIp } from './lib/guard.mjs';

const json = (s, b) => new Response(JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
const clean = (v, max) => String(v ?? '').replace(/[\u0000-\u0008\u000b-\u001f<>]/g, '').trim().slice(0, max);
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// Ekibe giden e-postada Türkçe etiketler
const L = {
  who: { s18: 'Öğrenci (18+)', s17: 'Öğrenci (18 yaş altı, veliyle)', parent: 'Veli', teacher: 'Öğretmen' },
  age: { a14: '14–15', a16: '16–17', a18: '18–20', a21: '21+' },
  goal: { ba: 'Lisans', ma: 'Yüksek lisans (MA/MFA)', short: 'Yaz okulu / kısa program', unsure: 'Henüz bilmiyor' },
  co: { uk: 'İngiltere', de: 'Almanya', fr: 'Fransa', undecided: 'Karar vermedi' },
  when: { y1: '1 yıl içinde', y2: '1–2 yıl içinde', y3: '2 yıldan sonra', unsure: 'Belli değil' },
  lvl: { l1: 'Başlangıç', l2: 'Orta', l3: 'İleri', l4: 'Akıcı' },
  stat: { hs: 'Lise', uni: 'Üniversite', cons: 'Konservatuvar', grad: 'Mezun / çalışıyor' },
  exp: { e0: 'Henüz yok', e1: 'Okul tiyatrosu', e2: 'Kurs / atölye', e3: 'Konservatuvar eğitimi', e4: 'Profesyonel sahne / kamera' },
  need: { school: 'Okul seçimi', audition: 'Seçme hazırlığı', statement: 'Niyet mektubu', lang: 'Dil / IELTS', portfolio: 'CV, fotoğraf, showreel', visa: 'Vize ve konaklama', funding: 'Burs' },
  bud: { b1: '25.000 TL’ye kadar', b2: '25.000–75.000 TL', b3: '75.000–150.000 TL', b4: '150.000 TL üzeri', b5: 'Belirtmek istemiyor' },
  pk: { discover: 'Keşif', prepare: 'Hazırlık', journey: 'Yolculuk', full: 'Tam süreç', unsure: 'Henüz bilmiyor' },
  ref: { ig: 'Instagram', google: 'Google', friend: 'Arkadaş / tavsiye', ws: 'Atölyelerimiz', other: 'Diğer' },
};
export const ABROAD_LABELS = L;
const pick = (k, v) => (L[k][v] ? v : '');

const MAIL = {
  tr: { s: 'Ön değerlendirme talebini aldık · Yurt dışında oyunculuk eğitimi', hi: (n) => `Merhaba ${n},`, p1: 'Yurt dışında oyunculuk eğitimi için ücretsiz ön değerlendirme talebini aldık, teşekkürler.', nx: 'Sonra ne olacak?',
    steps: ['Kısa süre içinde e-posta ya da WhatsApp üzerinden sana ulaşacağız.', '30–45 dakikalık ücretsiz bir görüşme yapacağız: hedefin, deneyimin, dil seviyen ve bütçen.', 'Görüşmeden sonra sana özel yol haritasını ve yazılı teklifi göndereceğiz.'],
    tip: 'Hazırladığın bir monolog ya da self-tape varsa görüşmeye getirebilirsin.', sum: 'Gönderdiğin bilgiler', btn: 'Yurt dışı eğitim sayfası', sign: 'Görüşmek üzere,<br><br>Lara Berktaş<br>Participant Relations',
    k: { pk: 'Paket', goal: 'Eğitim', co: 'Ülke', when: 'Başlangıç' } },
  en: { s: 'We received your request · Study acting abroad', hi: (n) => `Hello ${n},`, p1: 'Thank you, we have received your request for a free initial assessment about studying acting abroad.', nx: 'What happens next?',
    steps: ['We will contact you soon by email or WhatsApp.', 'We will have a free 30–45 minute meeting about your goal, experience, language level and budget.', 'After the meeting we will send your personal roadmap and a written quote.'],
    tip: 'If you have a monologue or self-tape ready, feel free to bring it along.', sum: 'What you sent us', btn: 'Study abroad page', sign: 'See you soon,<br><br>Lara Berktaş<br>Participant Relations',
    k: { pk: 'Package', goal: 'Programme', co: 'Country', when: 'Start' } },
};
const EN = { pk: { discover: 'Discover', prepare: 'Prepare', journey: 'Journey', full: 'Full process', unsure: 'Not sure yet' }, goal: { ba: 'BA', ma: 'MA / MFA', short: 'Summer school / short programme', unsure: 'Not sure yet' },
  co: { uk: 'UK', de: 'Germany', fr: 'France', undecided: 'Not decided' }, when: { y1: 'Within 1 year', y2: 'In 1–2 years', y3: 'In more than 2 years', unsure: 'Not sure' } };
function confirmHtml(f, origin) {
  const tr = f.lang === 'tr', T = tr ? MAIL.tr : MAIL.en, lab = (k, v) => (tr ? L[k][v] : EN[k][v]) || '';
  const rows = [['pk', lab('pk', f.pk)], ['goal', lab('goal', f.goal)], ['co', f.co.map((x) => lab('co', x)).join(', ')], ['when', lab('when', f.when)]].filter(([, v]) => v);
  const page = `${origin}${tr ? '/yurt-disi-egitim/' : `/${f.lang === 'tr' ? 'en' : f.lang}/study-abroad/`}`;
  const body = `<p style="margin:0 0 14px">${T.hi(esc(f.name.split(/\s+/)[0]))}</p><p style="margin:0 0 20px">${T.p1}</p>
<p style="margin:0 0 10px;font-weight:700;font-size:17px">${T.nx}</p>
<table cellpadding="0" cellspacing="0" style="margin:0 0 18px">${T.steps.map((x, i) => `<tr><td valign="top" style="padding:0 12px 10px 0"><span style="display:inline-block;width:26px;height:26px;line-height:26px;text-align:center;border-radius:50%;background:${i === 2 ? '#E4452F' : '#000'};color:#fff;font-weight:700;font-size:14px">${i + 1}</span></td><td style="padding:2px 0 10px">${x}</td></tr>`).join('')}</table>
<p style="margin:0 0 20px;background:#f4f2ea;border-radius:12px;padding:12px 14px;font-size:15px">${T.tip}</p>
${rows.length ? `<p style="margin:0 0 8px;font-weight:700;font-size:14px;color:#666;text-transform:uppercase;letter-spacing:.04em">${T.sum}</p><table cellpadding="0" cellspacing="0" style="margin:0 0 22px;font-size:15px">${rows.map(([k, v]) => `<tr><td style="padding:3px 16px 3px 0;color:#777">${T.k[k]}</td><td style="padding:3px 0"><b>${esc(v)}</b></td></tr>`).join('')}</table>` : ''}
<p style="margin:0 0 24px"><a href="${page}" style="display:inline-block;background:#000;color:#fff;text-decoration:none;font-weight:700;padding:13px 22px;border-radius:999px">${T.btn}</a></p>
<p style="margin:0">${T.sign}</p>`;
  const text = [T.hi(f.name.split(/\s+/)[0]), T.p1, T.nx, ...T.steps.map((x, i) => `${i + 1}. ${x}`), T.tip, page, T.sign.replace(/<br>/g, '\n')].join('\n\n');
  return { subject: T.s, html: wrap(tr ? 'tr' : 'en', body, origin), text };
}
const wrap = (lang, body, origin) => `<!doctype html><html lang="${lang}"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="${origin}/img/mail-logo.png" width="170" alt="NO Tiyatro" style="display:block;border:0;width:170px;height:auto"></td></tr>
<tr><td style="background:#E4452F;color:#fff;padding:14px 28px;font-weight:700;font-size:14px;letter-spacing:.04em">${lang === 'tr' ? 'YURT DIŞI EĞİTİM · ÜCRETSİZ ÖN DEĞERLENDİRME' : 'STUDY ABROAD · FREE INITIAL ASSESSMENT'}</td></tr>
<tr><td style="padding:28px;font-size:16px;line-height:1.6">${body}</td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #eee;font-size:13px;color:#666"><b style="color:#111">NO Tiyatro</b> · Özel Sanat Kulübü<br>hello@notiyatro.com · notiyatro.com<br>Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul</td></tr></table></td></tr></table></body></html>`;
export { confirmHtml };

export default async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.website) return json(200, { ok: true }); // bot
  const limited = await limit(req, 'abroad', 5, 3600); if (limited) return limited;
  const multi = (k) => (Array.isArray(b[k]) ? [...new Set(b[k].map((x) => pick(k, x)).filter(Boolean))] : []);
  const co = multi('co'), need = multi('need');
  const f = {
    pk: pick('pk', b.pk), who: pick('who', b.who), age: pick('age', b.age), stat: pick('stat', b.stat), exp: pick('exp', b.exp), goal: pick('goal', b.goal), co, need, when: pick('when', b.when), lvl: pick('lvl', b.lvl), bud: pick('bud', b.bud), ref: pick('ref', b.ref),
    school: clean(b.school, 300), city: clean(b.city, 60),
    name: clean(b.name, 100), email: clean(b.email, 120).toLowerCase(), phone: clean(b.phone, 25), msg: clean(b.msg, 2000),
    lang: ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'].includes(b.lang) ? b.lang : 'tr', consent: b.consent === true, contact: b.contact === true,
  };
  if (!f.who || !f.age || !f.goal || f.name.length < 2 || !f.consent || !f.contact || f.phone.replace(/\D/g, '').length < 7) return json(400, { error: 'fields' });
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email)) return json(400, { error: 'email' });
  const at = new Date().toISOString();
  const id = `Y${at.slice(2, 10).replace(/-/g, '')}${crypto.randomBytes(2).toString('hex').toUpperCase()}`;
  const rec = { id, at, ...f, status: 'yeni', consentText: 'KVKK Aydınlatma Metni okundu (ön değerlendirme amacıyla); ön değerlendirme için e-posta, telefon ve WhatsApp ile iletişim izni verildi', consentAt: at, ip: clientIp(req) };
  await getStore({ name: 'abroad', consistency: 'strong' }).setJSON(id, rec).catch(() => {});
  const origin = process.env.URL || new URL(req.url).origin;
  const rows = [['Telefon', f.phone], ['Paket', L.pk[f.pk] || '-'], ['Formu dolduran', L.who[f.who]], ['Yaş', L.age[f.age]], ['Durum', L.stat[f.stat] || '-'], ['Deneyim', L.exp[f.exp] || '-'], ['Eğitim', L.goal[f.goal]], ['Ülke', f.co.map((x) => L.co[x]).join(', ') || '-'], ['Başlangıç', L.when[f.when] || '-'], ['Dil seviyesi', L.lvl[f.lvl] || '-'], ['Destek', f.need.map((x) => L.need[x]).join(', ') || '-'], ['Bütçe', L.bud[f.bud] || '-'], ['İlgilendiği okullar', f.school || '-'], ['Şehir', f.city || '-'], ['Nereden duydu', L.ref[f.ref] || '-'], ['Sayfa dili', f.lang]];
  const to = [...new Set([process.env.ADMIN_EMAIL || 'hello@notiyatro.com', 'serkan@notiyatro.com'])].join(', ');
  const ok = await sendMail(to, {
    subject: `Yurt dışı ön değerlendirme · ${L.goal[f.goal]} · ${f.name}`,
    replyTo: f.email,
    text: `${f.name} <${f.email}>\n${rows.map((r) => r.join(': ')).join('\n')}\n\n${f.msg}\n\n${id} · ${at}`,
    html: `<p><b>${esc(f.name)}</b> &lt;${esc(f.email)}&gt;</p><table cellpadding="4" style="border-collapse:collapse">${rows.map(([k, v]) => `<tr><td style="color:#777">${k}</td><td><b>${esc(v)}</b></td></tr>`).join('')}</table>${f.msg ? `<p style="white-space:pre-wrap">${esc(f.msg)}</p>` : ''}<p style="color:#777;font-size:12px">${id} · ${at} · “Yanıtla” dediğinizde e-posta doğrudan kişiye gider. Kişiye alındı e-postası gönderildi. Tüm talepler: notiyatro.com/yonetim → İletişim → Yurt dışı talepleri.</p>`,
  }).catch(() => false);
  const cm = confirmHtml(f, origin);
  await sendMail(f.email, cm).catch(() => false);
  return ok ? json(200, { ok: true }) : json(502, { error: 'mail' });
};
export const config = { path: '/api/abroad' };
