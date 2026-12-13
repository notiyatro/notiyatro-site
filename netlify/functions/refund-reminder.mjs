// İade hatırlatması (her sabah 09:07, İstanbul): son günü geçmiş ya da 2 gün içinde dolacak açık iadeleri
// hello@notiyatro.com'a (ADMIN_EMAIL) tek e-postada bildirir. Açık iade yoksa e-posta gitmez.
import { getStore } from '@netlify/blobs';
import { sendMail } from './lib/mail.mjs';

const refunds = () => getStore({ name: 'refunds', consistency: 'strong' });
const today = () => new Date().toLocaleDateString('en-CA', { timeZone: 'Europe/Istanbul' });
const days = (a, b) => Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 864e5);
const trDate = (d) => new Date(d + 'T12:00:00Z').toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', weekday: 'long' });
const tl = (n) => Number(n).toLocaleString('tr-TR') + ' TL';

export async function dueRefunds(now = today()) {
  const st = refunds(); const { blobs } = await st.list();
  const list = (await Promise.all(blobs.map((b) => st.get(b.key, { type: 'json' }).catch(() => null)))).filter((r) => r && r.status === 'open');
  return list.map((r) => ({ ...r, left: days(now, r.dueAt) })).filter((r) => r.left <= 2).sort((a, b) => a.left - b.left);
}

export default async () => {
  const due = await dueRefunds();
  if (!due.length) return new Response('none');
  const line = (r) => `• ${r.name} · ${tl(r.amount)}${r.program ? ' · ' + r.program : ''} — son gün ${trDate(r.dueAt)} (${r.left < 0 ? `${-r.left} gün geçti` : r.left === 0 ? 'BUGÜN' : r.left === 1 ? 'yarın' : `${r.left} gün kaldı`})`;
  const late = due.filter((r) => r.left < 0).length;
  const base = process.env.URL || 'https://notiyatro.com';
  await sendMail(process.env.ADMIN_EMAIL || 'hello@notiyatro.com', {
    subject: `İade hatırlatması · ${due.length} iade${late ? ` (${late} tanesinin son günü geçti)` : ''}`,
    text: `Son günü yaklaşan ya da geçen iadeler:\n\n${due.map(line).join('\n')}\n\nİadeyi yaptıktan sonra panelde "İadeler" bölümünden "İade yapıldı" olarak işaretle; istersen kişiye "iadeniz gönderildi" e-postası da gider.\n${base}/yonetim/`,
  }).catch(() => {});
  return new Response('ok');
};
export const config = { schedule: '7 6 * * *' };
