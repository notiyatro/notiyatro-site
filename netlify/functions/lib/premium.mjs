// Premium Pass sahiplerinin atölye başvuruları (31.12.2026, Serkan'ın kararı):
// Premium Pass, 31 Ağustos 2027'ye kadar bütün atölyeleri kapsar. Kart sahibi bir atölyeye başvurduğunda
// ayrıca onay ve ödeme beklenmez: başvuru doğrudan "ödendi · Premium Pass · 0 TL" olur.
// Ödeme linki, hatırlatma ya da iptal mesajı gitmez. Üyelik onaylıysa kişiye tek bir onay e-postası gider.
// Kamplar burada otomatik işlenmez (Premium Pass'te yalnızca bir kamp ücretsiz; seçim elle yapılır).
import { apps, tokens, program, newToken } from './apps.mjs';
import { orders } from './store.mjs';
import { sendMail } from './mail.mjs';
import { T } from './templates.mjs';
import { logEvidence } from './evidence.mjs';

// Serkan'ın sohbette onayladığı üyelikler (panelde üyelik onay düğmesi gelene kadar).
const APPROVED_IN_CHAT = { NO261231030934NP0M: '2026-12-31T06:05:00.000Z' };

const SEASON_END = '2027-08-31';
const norm = (e) => String(e || '').trim().toLocaleLowerCase('tr');

// Ödenmiş Premium Pass siparişlerinin e-posta listesi
export async function premiumMembers() {
  const s = orders();
  const { blobs } = await s.list();
  const out = new Map();
  for (const b of blobs) {
    const o = await s.get(b.key, { type: 'json' }).catch(() => null);
    if (!o || o.programId !== 'pass-premium' || o.status !== 'paid' || !o.email) continue;
    if (!o.memberApproved && APPROVED_IN_CHAT[o.orderId]) {
      o.memberApproved = { at: APPROVED_IN_CHAT[o.orderId], by: 'Serkan' };
      await s.setJSON(b.key, o);
    }
    out.set(norm(o.email), o);
  }
  return out;
}

const covered = (a) => {
  const p = program(a.programId);
  if (!p || (p.type && p.type !== 'atolye')) return false;
  return !p.start || String(p.start) <= SEASON_END;
};

// Bekleyen ya da onaylanmış (ödenmemiş) başvuruları Premium Pass ile 0 TL ödendi yapar.
// onlyEmail verilirse yalnızca o kişinin başvurularına bakar.
export async function sweepPremium({ onlyEmail = null, dry = false } = {}) {
  const members = await premiumMembers();
  if (!members.size) return [];
  const store = apps();
  const { blobs } = await store.list();
  const done = [];
  for (const b of blobs) {
    const a = await store.get(b.key, { type: 'json' }).catch(() => null);
    if (!a || !['pending', 'approved'].includes(a.status)) continue;
    const e = norm(a.email);
    if (onlyEmail && e !== norm(onlyEmail)) continue;
    if (!members.has(e) || !covered(a)) continue;
    done.push({ id: a.id, program: a.program, name: a.name });
    if (dry) continue;
    const now = new Date().toISOString();
    let token = a.token;
    if (!token) { token = newToken(); await tokens().set(token, a.id); }
    await store.setJSON(a.id, {
      ...a, token, status: 'paid', approvedAt: a.approvedAt || now, paidAt: now, paidBy: 'pass', amountDue: 0,
      passOrder: members.get(e).orderId, paymentNote: 'Premium Pass üyesi · ücretsiz katılım (0 TL)',
      history: [...(a.history || []), { at: now, status: 'paid', by: 'Sistem · Premium Pass (0 TL)' }],
    });
  }
  if (!dry) await mailMembers(members).catch((e) => console.error('premium mail', e.message));
  return done;
}

const base = () => process.env.URL || 'https://notiyatro.com';
const consentUrl = (a) => `${base()}${a.lang === 'en' ? '/en/consent/' : '/onay/'}?b=${a.token}`;

// Onaylı üyeye tek e-posta: üyelik onayı + Premium Pass ile işlenen atölyeler. Atölye sözleşmesi istenmez:
// Premium Pass sahibinin katılımı Üyelik Sözleşmesi'ne tabidir, ödeme/iade yoktur (Serkan, 31.12.2026).
// Her başvuru yalnızca bir kez bildirilir (passMailedAt).
async function mailMembers(members) {
  const store = apps();
  const { blobs } = await store.list();
  const all = (await Promise.all(blobs.map((b) => store.get(b.key, { type: 'json' }).catch(() => null)))).filter(Boolean);
  for (const [e, o] of members) {
    if (!o.memberApproved) continue;
    const list = all.filter((a) => norm(a.email) === e && a.paidBy === 'pass' && a.passOrder === o.orderId && a.status === 'paid' && !a.passMailedAt && a.token)
      .sort((x, y) => String(program(x.programId)?.start || '').localeCompare(String(program(y.programId)?.start || '')));
    if (!list.length) continue;
    const first = String(o.name || list[0].name || '').trim().split(/\s+/)[0] || '';
    const when = (a) => { const p = program(a.programId); const d = p && p.date && (p.date.tr || p.date); return typeof d === 'string' ? ` · ${d}` : ''; };
    const paras = [
      `Merhaba ${first},`,
      `ISL Community'ye hoş geldin! <b>Premium Pass üyeliğin onaylandı</b> ve 31 Ağustos 2027'ye kadar aktif.`,
      `Premium Pass üyemiz olduğun için başvurduğun atölyelerdeki <b>yerin ayrıldı</b>; herhangi bir ödeme ya da ek onay gerekmiyor:`,
      list.map((a) => `<b>${a.program}</b>${when(a)}`).join('<br>'),
      `Premium Pass ile atölyelere dilediğin gibi katılabilirsin; katılım koşulların, kabul ettiğin ISL Community Üyelik Sözleşmesi'ndeki gibidir. Atölye tarihleri yaklaştığında saat, mekân ve hazırlık bilgilerini ayrıca paylaşacağız.`,
      `ISL Community Kit'in hazırlanıyor; teslimatı için seninle iletişime geçeceğiz.`,
      `Görüşmek üzere,<br><br>Lara Berktaş<br>Participant Relations`,
    ];
    const ok = await sendMail(o.email, T.custom('tr', 'Premium Pass: üyeliğin ve atölye kayıtların onaylandı · NO Tiyatro', paras, { href: `${base()}/uyelik/`, label: 'ISL Community' })).catch(() => false);
    await logEvidence('admin_mail', `premium-${o.orderId}`, { to: o.email, subject: 'Premium Pass üyelik ve atölye onayı', apps: list.map((a) => a.id), ok }, null).catch(() => {});
    if (!ok) continue;
    const now = new Date().toISOString();
    for (const a of list) await store.setJSON(a.id, { ...a, passMailedAt: now, history: [...(a.history || []), { at: now, status: 'paid', by: 'Sistem · Premium Pass onay e-postası gönderildi' }] });
    const s = orders(); const cur = await s.get(o.orderId, { type: 'json' }).catch(() => null);
    if (cur) await s.setJSON(o.orderId, { ...cur, memberMailedAt: now });
  }
}
