// Fatura e-postası (TR / EN) — NO Tiyatro markası: krem zemin, siyah başlık, kırmızı vurgu. PDF ekte gider.
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const first = (n) => String(n || '').trim().split(/\s+/)[0];
const money = (n, cur) => `${Number(n || 0).toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur === 'TRY' || !cur ? 'TL' : cur}`;
const day = (d) => (d ? d.split('-').reverse().join('.') : '');
const LOOKUP = 'https://faturasorgulama.elogo.com.tr';

// Konu: kısa, bize özgü, içeriği net. Türüne ve zamanına göre değişir.
function subjectFor(rec, en) {
  const today = new Date().toISOString().slice(0, 10), ended = rec.event && rec.event.end && rec.event.end < today;
  if (rec.kind === 'shop') return rec.delivery === 'pickup' ? (en ? 'Your gift is ready, invoice attached' : 'Hediyen hazır, faturan ekte') : (en ? 'Your gift is on its way, invoice attached' : 'Hediyen yolda, faturan ekte');
  if (rec.kind === 'gift') return en ? 'A gift of theatre: your invoice is attached' : 'Sahne hediyen hazır, faturan ekte';
  if (rec.kind === 'uyelik') return en ? 'Welcome to the club, invoice attached' : 'Kulübe hoş geldin, faturan ekte';
  if (ended) return en ? 'The curtain has fallen, your invoice is attached' : 'Perde kapandı, faturan ekte';
  return en ? 'The stage awaits, your invoice is attached' : 'Sahne seni bekliyor, faturan ekte';
}
export function invoiceMail(rec) {
  const en = rec.lang === 'en';
  const L = en
    ? { subject: `${subjectFor(rec, true)} · NO Tiyatro`, pre: 'Your e-invoice is attached.', kicker: 'INVOICE', hi: `Hi ${first(rec.name)},`, intro: 'Thank you for being with us. Your e-Archive invoice is attached to this email as a PDF.', no: 'Invoice no', date: 'Invoice date', item: 'Service', when: 'Programme dates', total: 'Total (VAT incl.)', ettn: 'ETTN', btn: 'View invoice online', help: `You can also view and download your invoice at ${LOOKUP} with the ETTN above.`, sign: 'See you on stage,', q: 'Questions about your invoice? Just reply to this email.' }
    : { subject: `${subjectFor(rec, false)} · NO Tiyatro`, pre: 'e-Arşiv faturanız ektedir.', kicker: 'FATURA', hi: `Merhaba ${first(rec.name)},`, intro: 'Bizimle olduğun için teşekkürler. e-Arşiv faturan bu e-postanın ekinde PDF olarak yer alıyor.', no: 'Fatura no', date: 'Fatura tarihi', item: 'Hizmet', when: 'Program tarihleri', total: 'Toplam (KDV dahil)', ettn: 'ETTN', btn: 'Faturayı çevrimiçi görüntüle', help: `Faturanı ${LOOKUP} adresinden yukarıdaki ETTN ile de görüntüleyip indirebilirsin.`, sign: 'Sahnede görüşmek üzere,', q: 'Faturanla ilgili bir sorun varsa bu e-postayı yanıtlaman yeterli.' };
  const rows = [[L.no, `<b>${esc(rec.no)}</b>`], [L.date, esc(day(rec.date))], [L.item, esc(rec.kind === 'shop' ? String(rec.desc).replace(/^NO Tiyatro Hediyeler:\s*/, '') : rec.desc)], ...(rec.event && rec.event.text ? [[L.when, esc(rec.event.text)]] : []), [L.ettn, `<span style="font-family:Menlo,Consolas,monospace;font-size:12px;color:#555">${esc(rec.ettn)}</span>`]];
  const html = `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(L.subject)}</title></head>
<body style="margin:0;background:#E0DBBA;font-family:Helvetica,Arial,sans-serif;color:#111">
<div style="display:none;max-height:0;overflow:hidden">${esc(L.pre)}</div>
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" style="background:#E0DBBA;padding:32px 12px"><tr><td align="center">
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" style="max-width:580px;background:#F3EFD8;border-radius:20px;overflow:hidden">
<tr><td style="background:#000;padding:24px 30px"><table width="100%" cellpadding="0" cellspacing="0" role="presentation"><tr><td><img src="https://notiyatro.com/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td><td align="right" style="color:#E4452F;font-size:12px;font-weight:700;letter-spacing:3px">${L.kicker}</td></tr></table></td></tr>
<tr><td style="padding:34px 30px 10px">
<p style="margin:0 0 6px;font-size:28px;line-height:1.15;font-weight:800;letter-spacing:-.5px">${esc(L.hi)}</p>
<p style="margin:0 0 24px;font-size:16px;line-height:1.6;color:#333">${esc(L.intro)}</p>
<table width="100%" cellpadding="0" cellspacing="0" role="presentation" style="background:#fff;border-radius:16px;border:1px solid #E0DBBA">
${rows.map(([k, v], i) => `<tr><td style="padding:13px 18px;font-size:13px;color:#777;width:38%;${i ? 'border-top:1px solid #F0EBD3;' : ''}">${k}</td><td style="padding:13px 18px;font-size:15px;color:#111;${i ? 'border-top:1px solid #F0EBD3;' : ''}">${v}</td></tr>`).join('')}
<tr><td style="padding:16px 18px;background:#000;border-radius:0 0 0 15px;color:#F3EFD8;font-size:13px">${L.total}</td><td style="padding:16px 18px;background:#000;border-radius:0 0 15px 0;color:#fff;font-size:22px;font-weight:800">${esc(money(rec.amount, rec.currency))}</td></tr>
</table>
<p style="margin:26px 0 8px"><a href="${LOOKUP}" style="display:inline-block;background:#E4452F;color:#fff;text-decoration:none;font-weight:700;font-size:15px;padding:14px 26px;border-radius:999px">${esc(L.btn)} →</a></p>
<p style="margin:0 0 22px;font-size:13px;line-height:1.55;color:#666">${esc(L.help)}</p>
<p style="margin:0 0 4px;font-size:15px;color:#333">${esc(L.q)}</p>
<p style="margin:18px 0 28px;font-size:16px">${esc(L.sign)}<br><b>NO Tiyatro</b></p>
</td></tr>
<tr><td style="padding:18px 30px 24px;border-top:1px solid #E0DBBA;font-size:12px;line-height:1.6;color:#6b6752">
<b style="color:#111">NO Yapım ve Organizasyon Ltd. Şti.</b><br>Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul<br>Beyoğlu V.D. · VKN 6311925259 · <a href="https://notiyatro.com" style="color:#E4452F;text-decoration:none">notiyatro.com</a> · hello@notiyatro.com</td></tr>
</table></td></tr></table></body></html>`;
  const text = `${L.hi}\n\n${L.intro}\n\n${rows.map(([k, v]) => `${k}: ${v.replace(/<[^>]+>/g, '')}`).join('\n')}\n${L.total}: ${money(rec.amount, rec.currency)}\n\n${L.help}\n\n${L.q}\n\n${L.sign}\nNO Tiyatro\n\nNO Yapım ve Organizasyon Ltd. Şti. · notiyatro.com · hello@notiyatro.com`;
  return { subject: L.subject, html, text };
}
