// Panel: hediye çarkı — durum (açık/kapalı, bitiş tarihi, eşya stokları), katılımcı listesi, eşya ödüllerinin teslimi.
// Okuma tüm panel hesaplarına açık; her değişiklik yalnızca sahip hesabıyla ve delil kaydına yazılır.
import { getStore } from '@netlify/blobs';
import { adminGate, json, clean } from './lib/apps.mjs';
import { codes } from './lib/codes.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { sendMail } from './lib/mail.mjs';
import { T } from './lib/templates.mjs';

// 15.12.2026: 1.300 TL sınırı kaldırıldı. İndirim kodunu henüz kullanmamış, süresi dolmamış %-ödül sahiplerine bir kez bilgi e-postası.
const today = () => new Date().toLocaleDateString('sv-SE', { timeZone: 'Europe/Istanbul' });
// Sınır 15.12.2026 14:15 TSİ'de kaldırıldı; sonra çevirenler zaten sınırsız kazanç e-postası aldı.
const NOCAP_CUTOFF = '2026-12-15T11:15:00.000Z';
const NOCAP = {
  tr: (n, pct, code, until) => ['Yeni Perde Çarkı: indiriminin üst sınırı kaldırıldı', [
    n ? `Merhaba ${n},` : 'Merhaba,',
    `Yeni Perde Çarkı’ndan kazandığın %${pct} indirimle ilgili güzel bir haberimiz var: indirimlerdeki 1.300 TL üst sınırını kaldırdık.`,
    `Artık indirimin, seçtiğin atölye ya da kampın ücretine kazandığın oranın tamamı kadar uygulanıyor. Örneğin 26.400 TL’lik bir programda %10 indirim 2.640 TL olarak düşülür.`,
    `İndirim kodun: ${code}\nSon kullanma tarihi: ${until}`,
    `Kodu notiyatro.com’daki atölye ve kamp ödemelerinde, ödeme sayfasındaki "İndirim kodun ya da hediye çekin var mı?" alanına yazarak kullanabilirsin. Kod yalnızca senin adına tanımlı ve bir kez kullanılabilir.`,
    'Sevgiyle,\nNO Tiyatro'], { href: 'https://notiyatro.com/atolyeler/', label: 'Atölyeleri gör' }],
  en: (n, pct, code, until) => ['New Curtain Wheel: your discount is no longer capped', [
    n ? `Hi ${n},` : 'Hello,',
    `Good news about the ${pct}% discount you won on the New Curtain Wheel: we have removed the 1,300 TL cap on discounts.`,
    `Your discount now applies in full to the fee of the workshop or camp you choose. For example, 10% off a 26,400 TL programme now takes 2,640 TL off.`,
    `Your discount code: ${code}\nValid until: ${until}`,
    `Enter it in the "Have a discount code or gift voucher?" field on the payment page when you pay for a workshop or camp on notiyatro.com. The code is linked to your name and can be used once.`,
    'Warm wishes,\nNO Theatre'], { href: 'https://notiyatro.com/en/workshops/', label: 'See the workshops' }],
};

const store = () => getStore({ name: 'wheel', consistency: 'strong' });
const num = (v) => (v === '' || v == null ? null : Math.max(0, Math.min(100000, Number.parseInt(v, 10) || 0)));

export default async (req) => {
  const denied = await adminGate(req, { ownerOnly: req.method !== 'GET' }); if (denied) return denied;
  const cfg = (await store().get('cfg', { type: 'json' }).catch(() => null)) || {};
  if (req.method === 'GET') {
    const { blobs } = await store().list({ prefix: 'e/' });
    const items = (await Promise.all(blobs.map(async (x) => { const e = await store().get(x.key, { type: 'json' }).catch(() => null); return e ? { ...e, key: x.key } : null; }))).filter(Boolean);
    const used = new Set();
    await Promise.all(items.filter((e) => e.pct).map(async (e) => { const c = await codes().get(e.code, { type: 'json' }).catch(() => null); if (c && c.uses > 0) used.add(e.code); }));
    const counts = (await store().get('counts', { type: 'json' }).catch(() => null)) || {};
    const counts2 = (await store().get('counts-v2', { type: 'json' }).catch(() => null)) || {};
    const nocapPending = items.filter((e) => e.pct && String(e.at) < NOCAP_CUTOFF && !used.has(e.code) && !e.nocapMailAt && (!e.until || e.until >= today())).length;
    const nocapSent = items.filter((e) => e.nocapMailAt).length;
    items.sort((a, b) => String(b.at).localeCompare(String(a.at)));
    return json(200, { active: cfg.active !== false, until: cfg.until || null, stock: cfg.stock || {}, counts, counts2, caps: { p30: 5, p25: 10, p20: 30, p15: 40, p10: 50, p5: 50 }, nocapPending, nocapSent,
      items: items.map((e) => ({ key: e.key, at: e.at, name: e.name || '', email: e.email || '', prize: e.prize || (e.pct === 10 ? 'p10' : 'p5'), code: e.code, until: e.until, news: !!e.news, status: e.status || null, used: used.has(e.code), lang: e.lang, delivery: e.delivery || null, updatedAt: e.updatedAt || null })) });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.action === 'nocap') {
    const t0 = Date.now(); const { blobs } = await store().list({ prefix: 'e/' }); let sent = 0, failed = 0, left = 0;
    for (const x of blobs) {
      const e = await store().get(x.key, { type: 'json' }).catch(() => null);
      if (!e || !e.pct || !(String(e.at) < NOCAP_CUTOFF) || e.nocapMailAt || (e.until && e.until < today()) || !e.email) continue;
      const c = await codes().get(e.code, { type: 'json' }).catch(() => null);
      if (!c || c.uses > 0) continue;
      if (Date.now() - t0 > 7000) { left++; continue; }
      const lang = e.lang === 'tr' ? 'tr' : 'en';
      const first = String(e.name || '').trim().split(/\s+/)[0] || '';
      const [subject, paras, button] = NOCAP[lang](first, e.pct, e.code, e.until);
      const ok = await sendMail(e.email, T.custom(lang, subject, paras, button)).catch(() => false);
      if (ok) { sent++; await store().setJSON(x.key, { ...e, nocapMailAt: new Date().toISOString() }); } else failed++;
      await logEvidence('wheel_nocap_mail', e.code, { to: e.email, pct: e.pct, lang, ok }, req);
    }
    return json(200, { sent, failed, left });
  }
  if (b.action === 'status') {
    const key = clean(b.key, 60); if (!/^e\/[a-f0-9]{32}$/.test(key)) return json(400, { error: 'key' });
    const e = await store().get(key, { type: 'json' }); if (!e) return json(404, { error: 'not_found' });
    const status = ['bekliyor', 'teslim edildi', 'iptal'].includes(b.status) ? b.status : 'bekliyor';
    await store().setJSON(key, { ...e, status, statusAt: new Date().toISOString(), statusNote: clean(b.note, 200) || e.statusNote || '' });
    await logEvidence('wheel_status', e.code, { prize: e.prize, before: e.status, after: status, note: clean(b.note, 200) }, req);
    return json(200, { ok: true });
  }
  const next = { active: b.active !== false, until: /^\d{4}-\d{2}-\d{2}$/.test(clean(b.until, 10)) ? clean(b.until, 10) : null,
    stock: { bag: num(b.stock && b.stock.bag), ticket: num(b.stock && b.stock.ticket) }, updatedAt: new Date().toISOString() };
  await store().setJSON('cfg', next);
  await logEvidence('wheel_cfg', 'wheel', { before: cfg, after: next }, req);
  return json(200, next);
};
export const config = { path: '/api/admin/wheel' };
