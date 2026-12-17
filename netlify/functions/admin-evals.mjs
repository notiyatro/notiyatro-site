// Panel: program değerlendirmeleri.
// GET → değerlendirmeler, program özetleri (sayı, ortalama puan, NPS) ve formun gönderilebileceği programlar (ödemesi tamam katılımcılar).
// POST {action:'send', programId} → o programın ödemesi tamam katılımcılarına değerlendirme formu e-postası (kişiye özel bağlantı; daha önce gönderilene tekrar gitmez). Yalnız sahip.
import { adminGate, json, apps, tokens, newToken, siteUrl } from './lib/apps.mjs';
import { sendMail } from './lib/mail.mjs';
import { evals } from './eval.mjs';

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const first = (n) => String(n || '').trim().split(/\s+/)[0];
const all = async (st) => { const { blobs } = await st.list(); return (await Promise.all(blobs.map(({ key }) => st.get(key, { type: 'json' })))).filter(Boolean); };
const PAID = ['paid'];

function mail(a, link) {
  const en = a.lang === 'en';
  const hi = a.minor && a.guardian && a.guardian.name ? first(a.guardian.name) : first(a.name);
  const T = en
    ? { s: `How was it? · ${a.program}`, p: [`Hello ${esc(hi)},`, `Thank you for being part of <b>${esc(a.program)}</b>${a.minor ? ` with ${esc(a.name)}` : ''}.`, 'We would love to hear how it went. Your answers directly shape our next programmes, and the form takes about 5 minutes.', 'If you wish, you can also allow us to share your comment on our website and social media; this is entirely your choice.'], b: 'Fill in the evaluation form', f: 'See you soon,<br><br>Lara Berktaş<br>Participant Relations' }
    : { s: `Nasıldı? · ${a.program}`, p: [`Merhaba ${esc(hi)},`, `<b>${esc(a.program)}</b> programına ${a.minor ? esc(a.name) + ' ile birlikte ' : ''}katıldığın için teşekkür ederiz.`, 'Deneyimini merak ediyoruz. Yanıtların sonraki programlarımıza doğrudan yön verecek; form yaklaşık 5 dakika sürüyor.', 'İstersen yorumunun sitemizde ve sosyal medyamızda paylaşılmasına da izin verebilirsin; bu tamamen senin tercihin.'], b: 'Değerlendirme formunu doldur', f: 'Görüşmek üzere,<br><br>Lara Berktaş<br>Participant Relations' };
  const html = `<!doctype html><html><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111"><table width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px"><tr><td align="center"><table width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><img src="https://notiyatro.com/img/mail-logo.png" width="170" alt="NO Tiyatro" style="display:block;border:0;width:170px;height:auto"></td></tr>
<tr><td style="background:#E4452F;color:#fff;padding:14px 28px;font-weight:700;font-size:14px;letter-spacing:.04em">${en ? 'PROGRAMME EVALUATION' : 'PROGRAM DEĞERLENDİRMESİ'}</td></tr>
<tr><td style="padding:28px;font-size:16px;line-height:1.6">${T.p.map((x) => `<p style="margin:0 0 14px">${x}</p>`).join('')}
<p style="margin:22px 0"><a href="${esc(link)}" style="display:inline-block;background:#000;color:#fff;text-decoration:none;font-weight:700;padding:14px 24px;border-radius:999px">${T.b}</a></p>
<p style="margin:0">${T.f}</p></td></tr>
<tr><td style="padding:18px 28px;border-top:1px solid #eee;font-size:13px;color:#666"><b style="color:#111">NO Tiyatro</b> · hello@notiyatro.com</td></tr></table></td></tr></table></body></html>`;
  return { subject: T.s, html, text: `${T.p.join('\n\n').replace(/<[^>]+>/g, '')}\n\n${T.b}: ${link}\n\n${T.f.replace(/<br>/g, '\n')}` };
}

export default async (req) => {
  if (req.method === 'POST') {
    const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    if (b.action !== 'send' || !b.programId) return json(400, { error: 'action' });
    const list = (await all(apps())).filter((a) => a.programId === b.programId && PAID.includes(a.status) && a.email);
    const base = siteUrl(req);
    let sent = 0, skipped = 0;
    for (const a0 of list) {
      const a = { ...a0 };
      if (a.evalSentAt && !b.resend) { skipped++; continue; }
      if (!a.token) { a.token = newToken(); await tokens().set(a.token, a.id); }
      const link = `${base}${a.lang === 'en' ? '/en/evaluation/' : '/degerlendirme/'}?b=${a.token}`;
      const ok = await sendMail(a.email, mail(a, link)).catch(() => false);
      if (ok) { a.evalSentAt = new Date().toISOString(); sent++; await apps().setJSON(a.id, a); }
    }
    return json(200, { sent, skipped, total: list.length });
  }
  const denied = await adminGate(req); if (denied) return denied;
  const ev = (await all(evals())).map(({ ip, ...r }) => r).sort((a, b) => String(b.at).localeCompare(String(a.at)));
  const ap = (await all(apps())).filter((a) => PAID.includes(a.status));
  const progs = {};
  for (const a of ap) { const p = progs[a.programId] ||= { programId: a.programId, program: a.program, paid: 0, sent: 0, answered: 0 }; p.paid++; if (a.evalSentAt) p.sent++; if (a.evalAt) p.answered++; }
  for (const e of ev) { const p = progs[e.programId] ||= { programId: e.programId, program: e.program, paid: 0, sent: 0, answered: 0 }; (p.ev ||= []).push(e); }
  const summary = Object.values(progs).map((p) => {
    const e = p.ev || [], k = e.length, avg = k ? Math.round((e.reduce((s, x) => s + (x.overall || 0), 0) / k) * 10) / 10 : null;
    const pro = e.filter((x) => x.nps >= 9).length, det = e.filter((x) => x.nps <= 6).length;
    return { programId: p.programId, program: p.program, paid: p.paid, sent: p.sent, count: k, avg, nps: k ? Math.round(((pro - det) / k) * 100) : null };
  }).sort((a, b) => String(a.program).localeCompare(String(b.program), 'tr'));
  return json(200, { summary, rows: ev });
};
export const config = { path: '/api/admin/evals' };
