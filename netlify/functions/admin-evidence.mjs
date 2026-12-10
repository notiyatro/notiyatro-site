// Panel: kişi başına "delil dosyası" — sözleşme onayları, onaylanan metinlerin sürüm parmak izleri ve arşiv kopyaları,
// ödeme kayıtları, silinemeyen delil arşivindeki girdiler ve yazışma geçmişi. Tarayıcıdan PDF olarak kaydedilir.
import crypto from 'node:crypto';
import { adminGate, apps, clean, siteUrl } from './lib/apps.mjs';
import { orders } from './lib/store.mjs';
import { evidenceFor, legalBundle, logEvidence, evidence } from './lib/evidence.mjs';
import { REL_TR } from './lib/minor.mjs';
import history from '../../data/legal-history.json' with { type: 'json' };

// Parmak izi kaydından önceki onaylar: onay anında yürürlükte olan sürüm git geçmişinden bulunur.
const inForce = (doc, lang, at) => { const seq = (history[doc] || {})[lang] || (history[doc] || {}).tr || []; let v = null; for (const x of seq) { if (new Date(x.from) <= new Date(at)) v = x; } return v ? { doc, lang: (history[doc] || {})[lang] ? lang : 'tr', ...v } : null; };

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const dt = (s) => { if (!s) return '-'; const d = new Date(s); return Number.isNaN(d.getTime()) ? esc(s) : d.toLocaleString('tr-TR', { timeZone: 'Europe/Istanbul' }) + ' (TSİ) · ' + d.toISOString(); };
const DOC = { 'atolye-sozlesmesi': 'Atölye Katılım Sözleşmesi', 'kamp-sozlesmesi': 'Kamp Katılım Sözleşmesi', 'uyelik-sozlesmesi': 'ISL Community Üyelik Sözleşmesi', 'on-bilgilendirme': 'Ön Bilgilendirme Formu', kvkk: 'KVKK Aydınlatma Metni', 'mesafeli-satis-sozlesmesi': 'Mesafeli Satış Sözleşmesi', 'hediye-ceki': 'Hediye Çeki Satış ve Kullanım Koşulları' };

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const url = new URL(req.url), base = siteUrl(req);
  // Tek seferlik: mevcut onay ve ödeme kayıtlarının anlık kopyası silinemeyen arşive alınır.
  if (req.method === 'POST') {
    const { blobs: eb } = await evidence().list();
    const have = new Set(eb.map((x) => x.key.split('/')[0]));
    const { blobs: ab } = await apps().list();
    const { blobs: ob } = await orders().list();
    let n = 0;
    for (const x of ab) { const a = await apps().get(x.key, { type: 'json' }); if (a && !have.has(a.id)) { await logEvidence('backfill_application', a.id, a); n++; } }
    for (const x of ob) { const o = await orders().get(x.key, { type: 'json' }); if (o && !have.has(o.orderId)) { await logEvidence('backfill_order', o.orderId, o); n++; } }
    return new Response(JSON.stringify({ ok: true, added: n }), { headers: { 'Content-Type': 'application/json' } });
  }
  const id = clean(url.searchParams.get('id'), 40), oid = clean(url.searchParams.get('order'), 40);
  const a = id ? await apps().get(id, { type: 'json' }) : null;
  const { blobs } = await orders().list();
  const all = (await Promise.all(blobs.map((b) => orders().get(b.key, { type: 'json' })))).filter(Boolean);
  const ords = all.filter((o) => (a && o.appId === a.id) || (oid && o.orderId === oid));
  if (!a && !ords.length) return new Response('Kayıt bulunamadı', { status: 404 });
  const ev = await evidenceFor([a && a.id, ...ords.map((o) => o.orderId)]);
  const kind = /^isc-/.test((a && a.programId) || (ords[0] && ords[0].programId) || '') ? 'kamp' : 'atolye';
  const texts = (c) => {
    const t = (c && c.texts && c.texts.length) ? c.texts : null;
    if (!t && c && c.at) {
      const main = (c.doc) || (kind === 'kamp' ? 'kamp-sozlesmesi' : 'atolye-sozlesmesi');
      const r = [inForce(main, c.lang || 'tr', c.at), inForce('on-bilgilendirme', c.lang || 'tr', c.at), inForce('kvkk', c.lang || 'tr', c.at)].filter(Boolean);
      if (r.length) return `<p class="m">Bu onay, parmak izinin onayla birlikte kaydedilmeye başlamasından önce alındı. Onay anında sitede yayında olan sürümler, sitenin sürüm geçmişinden (git) belirlendi:</p><table><tr><th>Metin</th><th>Dil</th><th>SHA-256 parmak izi</th><th>Yayın zamanı</th><th>Arşiv kopyası</th></tr>${r.map((x) => `<tr><td>${esc(DOC[x.doc] || x.doc)}</td><td>${esc(x.lang)}</td><td><code>${esc(x.hash)}</code></td><td>${dt(x.from)} · git ${esc(x.commit)}</td><td><a href="${base}${esc(x.path)}">${base}${esc(x.path)}</a></td></tr>`).join('')}</table>`;
    }
    if (!t) return `<p class="w">Bu onay, sürüm parmak izi kaydı başlamadan önce (10 Aralık 2026 öncesi) alındı. Onay tarihinde yürürlükte olan metin, sitenin sürüm geçmişinden (git) belirlenebilir. Bugünkü sürümler: ${legalBundle(kind, 'tr').map((x) => `${esc(DOC[x.doc] || x.doc)} <code>${x.hash.slice(0, 16)}…</code>`).join(', ')}</p>`;
    return `<table><tr><th>Metin</th><th>Dil</th><th>SHA-256 parmak izi</th><th>Arşiv kopyası</th></tr>${t.map((x) => `<tr><td>${esc(DOC[x.doc] || x.doc)}</td><td>${esc(x.lang)}</td><td><code>${esc(x.hash)}</code></td><td><a href="${base}${esc(x.path)}">${base}${esc(x.path)}</a></td></tr>`).join('')}</table>`;
  };
  const cons = (c, title) => !c || !c.at ? '' : `<h3>${esc(title)}</h3><table>
    <tr><th>Onaylayan</th><td>${esc(c.name || '-')} · ${c.by === 'guardian' ? 'veli / yasal temsilci' : 'katılımcının kendisi'}</td></tr>
    <tr><th>Tarih ve saat</th><td>${dt(c.at)}</td></tr><tr><th>IP adresi</th><td>${esc(c.ip || '-')}</td></tr>
    ${c.ua ? `<tr><th>Cihaz / tarayıcı</th><td>${esc(c.ua)}</td></tr>` : ''}${c.via ? `<tr><th>Onay yolu</th><td>${esc({ open_link: 'Açık sözleşme onay bağlantısı', pair_link: 'Birlikte Gel onay bağlantısı (e-postayla gönderildi)', transfer_link: 'Aktarım onay bağlantısı (e-postayla gönderildi)' }[c.via] || c.via)}</td></tr>` : ''}
    </table>${texts(c)}`;
  const accept = (o) => !o.acceptance ? '' : `<h3>Ödeme sayfasında elektronik onay · sipariş ${esc(o.orderId)}</h3><table>
    <tr><th>Sözleşme</th><td>${esc(DOC[o.acceptance.doc] || o.acceptance.doc)} (${esc(o.acceptance.lang || '')})</td></tr><tr><th>Tarih ve saat</th><td>${dt(o.acceptance.at)}</td></tr>
    <tr><th>IP adresi</th><td>${esc(o.acceptance.ip || '-')}</td></tr><tr><th>Cihaz / tarayıcı</th><td>${esc(o.acceptance.ua || '-')}</td></tr>
    ${o.consent && o.consent.by === 'guardian' ? `<tr><th>Veli onayı</th><td>${esc(o.consent.name)}</td></tr>` : ''}</table>${texts(o.acceptance)}`;
  const pay = (o) => `<tr><td>${esc(o.orderId)}</td><td>${dt(o.createdAt)}</td><td>${esc(o.status)}${o.paidManually ? ' (panelden işaretlendi ' + dt(o.paidManually) + ')' : ''}</td><td>${esc(o.amount)} ${esc(o.currency || 'TL')}</td><td>${esc(o.installment || 1)} taksit</td><td>${esc(o.bankCode ?? '-')} ${esc(o.bankMessage || '')}</td><td>${esc(o.code || '-')}</td></tr>`;
  const g = a && a.guardian;
  const body = `<h1>Delil dosyası</h1>
<p class="m">NO Yapım ve Organizasyon Limited Şirketi · MERSİS 0631192525900001 · Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul<br>Oluşturulma: ${dt(new Date().toISOString())}</p>
${a ? `<h2>Kayıt</h2><table>
<tr><th>Başvuru no</th><td>${esc(a.id)}</td></tr><tr><th>Program</th><td>${esc(a.program)} (${esc(a.programId)})</td></tr>
<tr><th>Katılımcı</th><td>${esc(a.name)}${a.birth ? ' · doğum tarihi ' + esc(a.birth) : ''}${a.minor ? ' · 18 yaş altı' : ''}</td></tr>
${g ? `<tr><th>Veli / yasal temsilci</th><td>${esc(g.name)} · ${esc(REL_TR[g.relation] || g.relation || '')} · ${esc(g.phone)} · ${esc(g.email)}</td></tr>` : ''}
<tr><th>E-posta / telefon</th><td>${esc(a.email)} · ${esc(a.phone)}</td></tr>
<tr><th>Başvuru tarihi</th><td>${dt(a.createdAt)}</td></tr><tr><th>Durum</th><td>${esc(a.status)}${a.paidBy ? ' · ödeme: ' + esc({ card: 'kart', bank: 'havale', pair: 'Birlikte Gel (arkadaşı ödedi)', gift: 'hediye çeki', transfer: 'önceki kayıttan aktarım' }[a.paidBy] || a.paidBy) : ''}${a.amountDue ? ' · ' + esc(a.amountDue) + ' TL' : ''}</td></tr>
${a.pair || a.partner ? `<tr><th>Birlikte Gel</th><td>${esc((a.partner && a.partner.name) || '')}</td></tr>` : ''}
</table>` : ''}
<h2>Sözleşme onayları</h2>${a ? cons(a.consent, 'Başvuru kaydındaki onay') : ''}${ords.map(accept).join('')}${(!a || !(a.consent && a.consent.at)) && !ords.some((o) => o.acceptance) ? '<p class="w">Bu kayıt için sözleşme onayı bulunamadı.</p>' : ''}
${ords.length ? `<h2>Ödeme kayıtları</h2><table><tr><th>Sipariş</th><th>Tarih</th><th>Durum</th><th>Tutar</th><th>Taksit</th><th>Banka yanıtı</th><th>Kod</th></tr>${ords.map(pay).join('')}</table><p class="m">Kart ödemeleri ayrıca Tosla İşim (AKÖde Elektronik Para ve Ödeme Hizmetleri A.Ş.) kayıtlarında bulunur; sipariş numarasıyla döküm istenebilir.</p>` : ''}
${a && (a.history || []).length ? `<h2>Kayıt geçmişi</h2><table><tr><th>Tarih</th><th>Durum</th><th>İşlem</th></tr>${a.history.map((h) => `<tr><td>${dt(h.at)}</td><td>${esc(h.status)}</td><td>${esc(h.by || '-')}</td></tr>`).join('')}</table>` : ''}
${a && ((a.mails || []).length || (a.waSent || []).length) ? `<h2>Gönderilen bildirimler</h2><table><tr><th>Tarih</th><th>Kanal</th><th>Tür</th></tr>${[...(a.mails || []).map((m) => ({ ...m, ch: 'E-posta' })), ...(a.waSent || []).map((m) => ({ ...m, ch: 'WhatsApp' }))].sort((x, y) => String(x.at).localeCompare(String(y.at))).map((m) => `<tr><td>${dt(m.at)}</td><td>${m.ch}</td><td>${esc(m.type)}</td></tr>`).join('')}</table>` : ''}
<h2>Silinemeyen delil arşivi</h2>${ev.length ? `<p class="m">Bu girdiler ayrı bir depoda tutulur; başvuru ya da sipariş silinse bile kalır. Her girdi kendi SHA-256 özetini taşır.</p><table><tr><th>Tarih</th><th>Tür</th><th>Kaynak IP</th><th>SHA-256</th></tr>${ev.map((e) => `<tr><td>${dt(e.at)}</td><td>${esc(e.kind)}</td><td>${esc(e.ip || '-')}</td><td><code>${esc(e.sha256)}</code></td></tr>`).join('')}</table><details><summary>Ham kayıtlar (JSON)</summary><pre>${esc(JSON.stringify(ev, null, 2))}</pre></details>` : '<p class="w">Delil arşivine yazılmış girdi yok (arşiv 10 Aralık 2026’da başladı).</p>'}`;
  const hash = crypto.createHash('sha256').update(body).digest('hex');
  const html = `<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Delil dosyası · ${esc(a ? a.name : oid)}</title><style>
body{font:13px/1.5 Arial,sans-serif;color:#111;max-width:980px;margin:24px auto;padding:0 20px}h1{font-size:26px;margin:0 0 4px}h2{font-size:17px;margin:26px 0 8px;border-bottom:2px solid #E4452F;padding-bottom:4px}h3{font-size:14px;margin:16px 0 6px}
table{border-collapse:collapse;width:100%;margin:6px 0}th,td{border:1px solid #ccc;padding:5px 7px;text-align:left;vertical-align:top}th{background:#F3EFD8;width:180px}code{font-size:11px;word-break:break-all}.m{color:#555}.w{background:#FFF4E5;border:1px solid #E4452F;padding:8px 10px}
pre{white-space:pre-wrap;font-size:10px;background:#f6f6f6;padding:10px}.bar{position:sticky;top:0;background:#fff;padding:8px 0;margin-bottom:8px}@media print{.bar{display:none}details{display:block}details>*{display:block}}</style></head><body>
<div class="bar"><button onclick="print()">PDF olarak kaydet / yazdır</button></div>${body}
<p class="m" style="margin-top:28px">Belge özeti (SHA-256): <code>${hash}</code></p></body></html>`;
  return new Response(html, { status: 200, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex' } });
};
export const config = { path: '/api/admin/evidence' };
