// Zamanlanmış: kayıt açılış saati gelen programlarda "haber ver" listesine e-posta gönderir (her kişiye bir kez).
import { notifyStore } from './notify.mjs';
import { sendMail } from './lib/mail.mjs';
import { waOpened } from './lib/wanotify.mjs';
import data from '../../data/programs.json' with { type: 'json' };

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const PATH = { tr: '', en: 'en/', de: 'de/', ru: 'ru/', fr: 'fr/', es: 'es/', it: 'it/', el: 'el/' };
const TX = {
  tr: (n, t, d) => ({ s: `Kayıtlar açıldı · ${t}`, h: `Merhaba ${n},`, p: [`Beklediğin an geldi: <b>${t}</b> (${d}) için kayıtlar şimdi açıldı.`, 'Kontenjan sınırlı ve yerler ödeme sırasına göre doluyor. Daha önce NO Tiyatro atölyelerine katılmış olanlar başvuru listesinde önceliklendirilir.'], b: 'Hemen başvur', f: 'Görüşmek üzere,<br>NO Tiyatro' }),
  en: (n, t, d) => ({ s: `Registration is open · ${t}`, h: `Hello ${n},`, p: [`The moment you were waiting for: registration for <b>${t}</b> (${d}) is now open.`, 'Places are limited and are confirmed in order of payment. Applicants who have attended a previous NO Tiyatro workshop are given priority.'], b: 'Apply now', f: 'See you soon,<br>NO Tiyatro' }),
};

export default async () => {
  const now = Date.now(), origin = process.env.URL || 'https://notiyatro.com';
  for (const p of data.programs.filter((x) => x.opensAt && Date.parse(x.opensAt) <= now && now - Date.parse(x.opensAt) < 7 * 864e5)) {
    const { blobs } = await notifyStore().list({ prefix: `${p.id}/` });
    let sent = 0;
    for (const { key } of blobs) {
      if (sent >= 60) break;
      const r = await notifyStore().get(key, { type: 'json' });
      if (!r) continue;
      if (r.phone && r.waOptIn && !r.waSentAt) { const w = await waOpened(r, p); if (w) await notifyStore().setJSON(key, { ...r, waSentAt: new Date().toISOString() }); }
      if (r.sentAt) continue;
      const tr = r.lang === 'tr', T = (tr ? TX.tr : TX.en)(esc(r.name.split(/\s+/)[0]), esc(p.title.en), esc(tr ? p.date.tr : p.date.en));
      const link = `${origin}/${tr ? 'basvuru/' : (PATH[r.lang] || 'en/') + 'apply/'}?p=${p.id}`;
      const html = `<!doctype html><html lang="${r.lang}"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="${origin}/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td></tr>
<tr><td style="padding:30px 28px;font-size:16px;line-height:1.6"><p style="margin:0 0 14px">${T.h}</p>${T.p.map((x) => `<p style="margin:0 0 14px">${x}</p>`).join('')}
<p style="margin:10px 0 24px"><a href="${link}" style="display:inline-block;background:#E4452F;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:999px">${T.b}</a></p><p style="margin:0">${T.f}</p></td></tr></table></td></tr></table></body></html>`;
      const ok = await sendMail(r.email, { subject: T.s, html, text: `${T.h}\n\n${T.p.join('\n\n').replace(/<[^>]+>/g, '')}\n\n${link}` }).catch(() => false);
      if (ok) { const cur = (await notifyStore().get(key, { type: 'json' })) || r; await notifyStore().setJSON(key, { ...cur, sentAt: new Date().toISOString() }); sent++; }
    }
  }
};
export const config = { schedule: '*/5 * * * *' };
