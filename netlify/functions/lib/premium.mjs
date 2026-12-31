// Premium Pass sahiplerinin atölye başvuruları (31.12.2026, Serkan'ın kararı):
// Premium Pass, 31 Ağustos 2027'ye kadar bütün atölyeleri kapsar. Kart sahibi bir atölyeye başvurduğunda
// ayrıca onay ve ödeme beklenmez: başvuru doğrudan "ödendi · Premium Pass · 0 TL" olur.
// Bu işlem kişiye mesaj göndermez (ödeme linki, hatırlatma, iptal mesajı gitmez); sözleşme onayı ayrıca istenir.
// Kamplar burada otomatik işlenmez (Premium Pass'te yalnızca bir kamp ücretsiz; seçim elle yapılır).
import { apps, tokens, program, newToken } from './apps.mjs';
import { orders } from './store.mjs';

const SEASON_END = '2027-08-31';
const norm = (e) => String(e || '').trim().toLocaleLowerCase('tr');

// Ödenmiş Premium Pass siparişlerinin e-posta listesi
export async function premiumMembers() {
  const s = orders();
  const { blobs } = await s.list();
  const out = new Map();
  for (const b of blobs) {
    const o = await s.get(b.key, { type: 'json' }).catch(() => null);
    if (o && o.programId === 'pass-premium' && o.status === 'paid' && o.email) out.set(norm(o.email), o.orderId);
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
      passOrder: members.get(e), paymentNote: 'Premium Pass üyesi · ücretsiz katılım (0 TL)',
      history: [...(a.history || []), { at: now, status: 'paid', by: 'Sistem · Premium Pass (0 TL)' }],
    });
  }
  return done;
}
