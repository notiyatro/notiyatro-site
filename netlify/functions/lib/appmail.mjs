// Yönetime giden "yeni başvuru" e-postası: kim, hangi programa, profil ve sonraki adım tek bakışta.
const SITE = 'https://notiyatro.com';
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const waLink = (p) => {
  let d = String(p || '').replace(/\D/g, '');
  if (d.startsWith('00')) d = d.slice(2);
  if (d.startsWith('0')) d = '90' + d.slice(1);
  if (d.length === 10 && d.startsWith('5')) d = '90' + d;
  return d.length >= 10 ? `https://wa.me/${d}` : '';
};
const age = (b) => {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(b || ''); if (!m) return null;
  const now = new Date(); let a = now.getFullYear() - +m[1];
  if (now.getMonth() + 1 < +m[2] || (now.getMonth() + 1 === +m[2] && now.getDate() < +m[3])) a--;
  return a;
};
const trDate = (b) => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(b || ''); return m ? `${m[3]}.${m[2]}.${m[1]}` : ''; };
const TYPE = { atolye: 'ATÖLYE', kamp: 'KAMP', uyelik: 'ÜYELİK' };
const REL = { anne: 'Anne', baba: 'Baba', vasi: 'Yasal vasi', diger: 'Diğer yasal temsilci' };
const LEVEL = { A1: 'A1 · Başlangıç', A2: 'A2 · Temel', B1: 'B1 · Orta', B2: 'B2 · Orta üstü', C1: 'C1 · İleri', C2: 'C2 · Ana dile yakın' };

// a: başvuru bilgileri (form alanları + suspect), items: [{ id, program, p (programs.json kaydı), st (kontenjan durumu) }]
export function appAdminMail(a, items) {
  const first = String(a.name || '').trim().split(/\s+/)[0] || '';
  const yrs = typeof a.age === 'number' ? a.age : age(a.birth);
  const g = a.guardian || null;
  const minor = a.minor === true || (yrs !== null && yrs < 18);
  const cName = g ? String(g.name).split(/\s+/)[0] : first;
  const cPhone = g ? g.phone : a.phone, cEmail = g ? g.email : a.email;
  const when = new Date().toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });
  const names = items.map((x) => x.program);
  const wa = waLink(cPhone);
  const waMsg = encodeURIComponent(g ? `Merhaba ${cName}, NO Tiyatro'dan yazıyoruz. ${a.name} adına yaptığınız ${names.join(', ')} başvurusu bize ulaştı.` : `Merhaba ${first}, NO Tiyatro'dan yazıyoruz. ${names.join(', ')} başvurun bize ulaştı.`);
  const ig = String(a.instagram || '').replace(/^@/, '').replace(/^https?:\/\/(www\.)?instagram\.com\//, '').replace(/[/?#].*$/, '');
  const sec = (t) => `<p style="margin:28px 0 10px;font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#E4452F">${t}</p>`;
  const btn = (href, label, bg, fg) => `<a href="${href}" style="display:inline-block;background:${bg};color:${fg};text-decoration:none;font-weight:700;font-size:14px;padding:11px 18px;border-radius:999px;margin:0 6px 8px 0">${label}</a>`;
  const row = (l, r) => r ? `<tr><td valign="top" style="padding:9px 14px 9px 0;border-bottom:1px solid #eee;color:#777;font-size:13px;white-space:nowrap">${l}</td><td style="padding:9px 0;border-bottom:1px solid #eee">${r}</td></tr>` : '';
  const progCards = items.map((x) => {
    const p = x.p || {};
    const st = x.st || {};
    const cap = typeof p.capacity === 'number' ? `${(st.paid || 0) + (st.held || 0)} / ${p.capacity} dolu` : '';
    return `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;margin:0 0 10px"><tr><td style="padding:16px 18px;color:#111">
<span style="display:inline-block;background:#000;color:#D9D4B3;font-size:11px;font-weight:800;letter-spacing:.1em;padding:3px 10px;border-radius:999px">${TYPE[p.type] || 'PROGRAM'}</span>
<p style="margin:8px 0 4px;font-size:20px;line-height:1.25;font-weight:800">${esc(x.program)}</p>
<p style="margin:0;font-size:14px;color:#555">${esc((p.date && p.date.tr) || '')}${p.priceText ? ` · ${esc(p.priceText.tr)}` : ''}${cap ? ` · ${cap}` : ''}</p>
<p style="margin:6px 0 0;font-size:12px;color:#888">Başvuru no ${esc(x.id)}</p>
</td></tr></table>`;
  }).join('');
  const html = `<!doctype html><html lang="tr"><body style="margin:0;background:#f4f2ea;font-family:Helvetica,Arial,sans-serif;color:#111">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f2ea;padding:28px 12px"><tr><td align="center">
<table width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#fff;border-radius:16px;overflow:hidden">
<tr><td style="background:#000;padding:22px 28px"><table width="100%" cellpadding="0" cellspacing="0"><tr><td><img src="${SITE}/img/mail-logo.png" width="150" alt="NO Tiyatro" style="display:block;border:0;width:150px;height:auto"></td><td align="right" style="color:#D9D4B3;font-size:12px;font-weight:700;letter-spacing:.12em">YENİ BAŞVURU</td></tr></table></td></tr>
${a.suspect ? `<tr><td style="background:#FFF3C4;padding:12px 28px;font-size:14px;color:#5c4a00"><b>Kontrol et:</b> Bu başvuru otomatik bot kontrolüne takıldı (gizli alan dolu ya da form çok hızlı gönderildi). Gerçek biri olabilir; başvurana otomatik onay e-postası gitmedi.</td></tr>` : ''}
<tr><td style="background:#E4452F;padding:28px 28px 20px;color:#fff">
<p style="margin:0;font-size:15px;opacity:.9">${esc(when)}</p>
<p style="margin:4px 0 16px;font-size:34px;line-height:1.15;font-weight:800">${esc(a.name)}${yrs !== null ? ` <span style="font-size:20px;font-weight:700;opacity:.85">· ${yrs} yaş</span>` : ''}</p>
${progCards}
</td></tr>
<tr><td style="padding:8px 28px 28px;font-size:15px;line-height:1.55">
${minor ? `<p style="margin:20px 0 0;padding:12px 14px;background:#FDECEA;border-radius:10px;font-size:14px;color:#8a1c12"><b>18 yaşından küçük.</b> Formu ${a.filledBy === 'guardian' ? 'velisi' : 'katılımcının kendisi'} doldurdu. Yazışmalar ve ödeme linki veliye gider; katılım sözleşmesini ödeme sayfasında veli onaylar.</p>` : ''}
${g ? `${sec('Veli / yasal temsilci')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FDECEA;border-radius:12px"><tr><td style="padding:16px 18px;font-size:15px;line-height:1.75">
<b style="font-size:17px">${esc(g.name)}</b> · ${esc(REL[g.relation] || g.relation)}<br>
<a href="mailto:${esc(g.email)}" style="color:#111">${esc(g.email)}</a><br>
<a href="tel:${esc(String(g.phone || '').replace(/[^\d+]/g, ''))}" style="color:#111">${esc(g.phone)}</a>
</td></tr></table>` : ''}
${sec(g ? 'Katılımcının iletişim bilgileri' : 'İletişim')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f2ea;border-radius:12px"><tr><td style="padding:16px 18px;font-size:15px;line-height:1.75">
${a.email ? `<a href="mailto:${esc(a.email)}" style="color:#111">${esc(a.email)}</a><br>` : ''}${a.phone ? `<a href="tel:${esc(String(a.phone || '').replace(/[^\d+]/g, ''))}" style="color:#111">${esc(a.phone)}</a>` : (g ? '<span style="color:#777">Kendi telefonu/e-postası yazılmadı</span>' : '')}${a.city ? ` · ${esc(a.city)}` : ''}${ig ? `<br><a href="https://instagram.com/${esc(ig)}" style="color:#111">@${esc(ig)}</a>` : ''}
</td></tr></table>
<p style="margin:14px 0 0">${wa ? btn(`${wa}?text=${waMsg}`, g ? 'Veliye WhatsApp’tan yaz' : 'WhatsApp’tan yaz', '#25D366', '#fff') : ''}${btn(`mailto:${esc(cEmail)}?subject=${encodeURIComponent('NO Tiyatro · ' + names.join(', '))}`, 'E-posta gönder', '#000', '#fff')}</p>
${sec('Profil')}
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-size:15px">
${row('Doğum tarihi', a.birth ? `${trDate(a.birth)}${yrs !== null ? ` (${yrs} yaş)` : ''}` : '')}
${row('İngilizce', esc(LEVEL[a.english] || a.english))}
${row('Öğrenci', a.student === 'yes' ? 'Evet · öğrenci belgesi istenecek' : a.student === 'no' ? 'Hayır' : '')}
${row('Okul / bölüm', esc(a.school))}
${row('Son katıldığı eğitim', esc(a.last))}
${row('CV', a.cv ? `Yüklendi${a.cvName ? ` · ${esc(a.cvName)}` : ''} (panelden indirilebilir)` : 'Yok')}
${row('Bilgilendirme izni', a.marketing ? 'Evet' : 'Hayır')}
${row('Site dili', a.lang && a.lang !== 'tr' ? esc(a.lang.toUpperCase()) : '')}
</table>
${sec('Neden katılmak istiyor?')}
<p style="margin:0;padding:14px 16px;border-left:4px solid #E4452F;background:#faf9f4;border-radius:0 10px 10px 0;white-space:pre-line">${esc(a.why)}</p>
${sec('Sıradaki adım')}
<p style="margin:0">Panelde <b>Başvurular</b> sekmesinden onayla ya da reddet. Onayladığında ${g ? 'veliye' : 'başvurana'} ödeme bağlantısı otomatik e-postayla gider.</p>
<p style="margin:18px 0 0">${btn(`${SITE}/yonetim/`, 'Yönetim panelini aç →', '#D9D4B3', '#000')}</p>
</td></tr>
<tr><td style="padding:16px 28px;border-top:1px solid #eee;font-size:12px;color:#888">Bu e-posta notiyatro.com’daki başvuru formundan otomatik gönderildi.${a.suspect ? '' : ' Başvurana “başvurun alındı” e-postası gitti.'} Yanıtla dersen doğrudan başvurana yazarsın.</td></tr>
</table></td></tr></table></body></html>`;
  const text = [`${a.suspect ? '[ŞÜPHELİ — kontrol et] ' : ''}YENİ BAŞVURU · ${when}`, '',
    ...items.map((x) => `${x.program} — ${(x.p && x.p.date && x.p.date.tr) || ''} (Başvuru no ${x.id})`), '',
    `${a.name}${yrs !== null ? ` · ${yrs} yaş` : ''}${minor ? ' · 18 YAŞINDAN KÜÇÜK (veli onayı)' : ''}`,
    g ? `Veli: ${g.name} (${REL[g.relation] || g.relation}) · ${g.email} · ${g.phone}` : '', `${a.email || ''} · ${a.phone || ''}${a.city ? ' · ' + a.city : ''}${ig ? ' · @' + ig : ''}`, '',
    `İngilizce: ${LEVEL[a.english] || a.english}`, `Öğrenci: ${a.student === 'yes' ? 'Evet' : 'Hayır'}`, `Okul / bölüm: ${a.school}`,
    a.last ? `Son katıldığı eğitim: ${a.last}` : '', `CV: ${a.cv ? 'Yüklendi' : 'Yok'}`, '', 'Neden katılmak istiyor?', a.why, '',
    `Panel: ${SITE}/yonetim/`].filter((l) => l !== null).join('\n');
  const progShort = names.length > 1 ? `${names[0]} +${names.length - 1}` : names[0];
  return { subject: `${a.suspect ? '[Şüpheli] ' : ''}📝 Yeni başvuru · ${progShort} · ${a.name}`, html, text, replyTo: cEmail };
}
