// Yönetim paneli: başvuruları listele, onayla/reddet/ödendi işaretle
import { apps, tokens, newToken, adminGate, json, payLink, clean, syncPartnerApp, requestPartnerConsent, consentLink, splitShare } from './lib/apps.mjs';
import { findProgram, pairOf } from './lib/catalog.mjs';
import { sendMail, mailReady } from './lib/mail.mjs';
import { T as M } from './lib/templates.mjs';
import { removeApp } from './lib/remove.mjs';
import { waNotify } from './lib/wanotify.mjs';
import { logEvidence } from './lib/evidence.mjs';
import { actorLabel } from './lib/adminauth.mjs';
import { addIscPerk } from './lib/codes.mjs';
const iscPerk = (a) => (a && a.programId === 'isc-winter-2027' && a.status === 'paid' ? addIscPerk(a, { email: a.participantEmail, phone: a.participantPhone }, a.partner).catch((e) => console.error('isc perk', e)) : null);


export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  const P = actorLabel(req);
  const store = apps();
  if (req.method === 'GET') {
    const { blobs } = await store.list();
    const list = (await Promise.all(blobs.map((x) => store.get(x.key, { type: 'json' })))).filter(Boolean);
    list.sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
    return json(200, { applications: list.map((a) => ({ ...a, payLink: a.token ? payLink(req, a) : null })), mail: mailReady() });
  }
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    if (b.action === 'presetPayment') {
      const { settings } = await import('./lib/status.mjs');
      const all = (await settings().get('preset-payments', { type: 'json' })) || [];
      all.push({ programId: clean(b.programId, 60), name: clean(b.name, 100), amount: Math.max(0, Number(b.amount) || 0), paidBy: 'bank', partnerName: clean(b.partnerName || '', 100) || null, note: clean(b.note || '', 200) || null, at: new Date().toISOString() });
      await settings().setJSON('preset-payments', all);
      return json(200, { ok: true, presets: all });
    }
    if (b.action === 'delete') {
      if (b.confirm !== true) return json(400, { error: 'confirm' });
      const r = await removeApp(clean(b.id, 40));
      return json(r.ok ? 200 : 404, r);
    }
    const a = await store.get(clean(b.id, 40), { type: 'json' });
    if (!a) return json(404, { error: 'not_found' });
    const action = b.action, now = new Date().toISOString();
    if (['transfer', 'setPayment', 'paid', 'pairPaid', 'consentRequest', 'approve', 'reject', 'waTransferred'].includes(action)) await logEvidence('admin_' + action, a.id, { action, by: P, body: { ...b, id: undefined }, before: { status: a.status, paidBy: a.paidBy || null, amountDue: a.amountDue || null } }, req);
    // E-posta düzeltme (ör. yazım hatası yüzünden geri dönen e-posta). Veli varsa velinin e-postası da düzelir.
    // resend: onaylı ve ödeme bekleyen başvuruda onay e-postası (ödeme bağlantısıyla) yeni adrese tekrar gider; WhatsApp tekrar gitmez.
    if (action === 'setEmail') {
      const email = clean(b.email, 120).toLowerCase();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) return json(400, { error: 'bad_email' });
      const old = a.email;
      a.email = email;
      if (a.guardian && (!a.guardian.email || a.guardian.email === old)) a.guardian.email = email;
      a.history = [...(a.history || []), { at: now, status: a.status, by: `${P} · e-posta düzeltildi (${old || '-'} → ${email})` }];
      let mailed = false;
      if (b.resend && a.status === 'approved' && a.token) {
        mailed = await sendMail(a.email, M.approved(a, payLink(req, a))).catch(() => false);
        if (mailed) a.mails = [...(a.mails || []), { at: now, type: 'approve' }];
      }
      await logEvidence('admin_setEmail', a.id, { by: P, from: old || null, to: email, resent: !!mailed }, req).catch(() => {});
      await store.setJSON(a.id, a);
      return json(200, { ok: true, email, mailed: !!mailed });
    }
    // Bu başvuruya özel son ödeme tarihi (72 saat kuralının yerine geçer). until: ISO tarih-saat ya da boş (kaldır).
    if (action === 'payUntil') {
      const t = b.until ? Date.parse(b.until) : 0;
      if (b.until && !t) return json(400, { error: 'bad_date' });
      a.payUntil = t ? new Date(t).toISOString() : null;
      a.history = [...(a.history || []), { at: now, status: a.status, by: `${P} · ${t ? 'özel son ödeme tarihi ' + new Date(t).toISOString() : 'özel son ödeme tarihi kaldırıldı'}` }];
      await logEvidence('admin_payUntil', a.id, { by: P, until: a.payUntil }, req).catch(() => {});
      await store.setJSON(a.id, a);
      return json(200, { ok: true, payUntil: a.payUntil });
    }
    // Önceki kayıttan aktarım: ödeme daha önce yapılmış; kayıt "ödendi" olur, onay e-postası (gerekirse sözleşme bağlantısıyla) gider.
    if (action === 'transfer') {
      if (a.status === 'paid') return json(409, { error: 'already_paid' });
      const now = new Date().toISOString();
      if (!a.token) { a.token = newToken(); await tokens().set(a.token, a.id); }
      Object.assign(a, { status: 'paid', paidAt: now, paidBy: 'transfer', transferNote: clean(b.note || '', 200) || null });
      a.history = [...(a.history || []), { at: now, status: 'paid', by: `${P} · önceki kayıttan aktarıldı` }];
      const needConsent = !(a.consent && a.consent.at);
      const ok = b.notify === false ? false : await sendMail(a.email, M.transferred(a, needConsent ? consentLink(req, a) : null)).catch(() => false);
      if (ok) { a.mails = [...(a.mails || []), { at: now, type: 'transfer' }]; if (needConsent) a.consentRequests = [...(a.consentRequests || []), { at: now, mail: true }]; }
      const wa = b.notify === false ? false : await waNotify(a, 'transferred').catch(() => false);
      if (wa) a.waSent = [...(a.waSent || []), { at: now, type: 'transferred' }];
      await iscPerk(a);
      await store.setJSON(a.id, a);
      return json(200, { application: { ...a, payLink: payLink(req, a) }, mailed: ok, consentAsked: ok && needConsent, wa });
    }
    // Panelden ödeme kaydı düzeltme (ör. Birlikte Gel'de her biri havaleyle kendi payını ödedi): yöntem + tutar + partner bağı.
    if (action === 'setPayment') {
      const now = new Date().toISOString();
      const by = ['bank', 'card', 'transfer', 'gift', 'pair', 'pass'].includes(b.paidBy) ? b.paidBy : 'bank';
      const amt = Math.max(0, Math.round(Number(b.amount) * 100) / 100 || 0);
      // 'pass': üyelik kartı (ör. Premium Pass) kapsamında ücretsiz katılım, tutar 0 TL (30.12.2026)
      Object.assign(a, { status: 'paid', paidAt: a.paidAt || now, paidBy: by, amountDue: by === 'pass' ? 0 : (amt || a.amountDue || null), paymentNote: clean(b.note || '', 200) || a.paymentNote || null });
      if (b.partnerName) Object.assign(a, { pair: true, partner: { ...(a.partner || {}), name: clean(b.partnerName, 100) } });
      a.history = [...(a.history || []), { at: now, status: 'paid', by: `${P} · ödeme kaydı: ${by === 'bank' ? 'havale' : by === 'pass' ? 'üyelik kartı (0 TL)' : by}${amt ? ' ' + amt + ' TL' : ''}` }];
      await iscPerk(a);
      await store.setJSON(a.id, a);
      return json(200, { application: { ...a, payLink: a.token ? payLink(req, a) : null } });
    }
    // Birlikte Gel'de payını panel dışında ödemiş kişiyi (ör. havale + çek) eşine bağlar: eşin ödeme sayfası
    // "herkes kendi payını öder" olarak açılır ve yalnızca kendi payını öder. Kimseye bildirim gitmez (29.12.2026).
    if (action === 'linkSplit') {
      const partner = b.partnerId ? await store.get(String(b.partnerId), { type: 'json' }) : null;
      if (!partner || partner.programId !== a.programId || partner.id === a.id) return json(400, { error: 'partner' });
      if (a.status !== 'paid') return json(409, { error: 'payer_unpaid' });
      if (partner.status === 'paid') return json(409, { error: 'already_paid' });
      const pp = pairOf(findProgram(a.programId));
      if (!pp) return json(400, { error: 'pair' });
      const share = splitShare(pp.price), now = new Date().toISOString();
      Object.assign(a, { pair: true, pairSplit: true, pairSplitShare: a.pairSplitShare || share, partnerAppId: partner.id, partner: { name: partner.name, email: partner.email, phone: partner.phone, appId: partner.id } });
      a.history = [...(a.history || []), { at: now, status: a.status, by: `${P} · Birlikte Gel eşi bağlandı: ${partner.name}` }];
      await store.setJSON(a.id, a);
      const p2 = await syncPartnerApp(partner.id, { pair: true, pairSplitWith: a.id, pairSplitShare: share }, `${P} · Birlikte Gel · ${a.name} kendi payını ödedi`);
      return json(200, { application: a, partner: p2 });
    }
    if (action === 'mailTransferred') {
      const now = new Date().toISOString();
      const ok = await sendMail(a.email, M.transferred(a, null)).catch(() => false);
      if (ok) { a.mails = [...(a.mails || []), { at: now, type: 'transfer' }]; await store.setJSON(a.id, a); }
      return json(ok ? 200 : 502, { mailed: ok });
    }
    if (action === 'waTransferred') {
      const now = new Date().toISOString();
      const wa = await waNotify({ ...a, waOptIn: a.waOptIn === true || b.force === true }, 'transferred').catch(() => false);
      if (wa) { a.waSent = [...(a.waSent || []), { at: now, type: 'transferred' }]; await store.setJSON(a.id, a); }
      return json(wa ? 200 : 502, { wa });
    }
    if (action === 'consentRequest') {
      if (a.consent && a.consent.at) return json(409, { error: 'already' });
      const payer = a.pairWith ? await store.get(a.pairWith, { type: 'json' }) : null;
      // Havale / panelden işlenen ödeme: kayıt onayı + sözleşme onay bağlantısı (29.12.2026)
      if (!payer && a.paidBy !== 'transfer' && a.status === 'paid') {
        if (!a.token) { a.token = newToken(); await tokens().set(a.token, a.id); }
        if (!a.paidBy) a.paidBy = 'bank';
        const r = await sendMail(a.email, M.bankConsent(a, consentLink(req, a))).catch(() => false);
        a.consentRequests = [...(a.consentRequests || []), { at: new Date().toISOString(), mail: !!r }]; await store.setJSON(a.id, a);
        return json(r ? 200 : 502, { application: { ...a, payLink: payLink(req, a), consentLink: consentLink(req, a) }, mailed: r });
      }
      const ok = a.paidBy === 'transfer' ? await (async () => { const r = await sendMail(a.email, M.transferred(a, consentLink(req, a))).catch(() => false); a.consentRequests = [...(a.consentRequests || []), { at: new Date().toISOString(), mail: !!r }]; await store.setJSON(a.id, a); return r; })() : await requestPartnerConsent(req, a, payer ? payer.name : '', sendMail, M);
      return json(ok ? 200 : 502, { application: { ...a, payLink: a.token ? payLink(req, a) : null }, mailed: ok });
    }
    // Birlikte Gel: bu başvurunun ücretini, aynı programda ödemiş olan arkadaşı ikisi adına ödedi.
    if (action === 'pairPaid') {
      const payer = await store.get(clean(b.payerId, 40), { type: 'json' });
      if (!payer || payer.id === a.id) return json(404, { error: 'payer' });
      if (payer.programId !== a.programId) return json(409, { error: 'program' });
      if (payer.status !== 'paid') return json(409, { error: 'payer_unpaid' });
      if (payer.partnerAppId && payer.partnerAppId !== a.id) return json(409, { error: 'payer_has_partner' });
      if (a.status === 'paid') return json(409, { error: 'already_paid' });
      const notify = b.notify !== false;
      payer.pair = true; payer.partnerAppId = a.id; payer.seats = 1;
      payer.partner = { name: a.name, email: a.email, phone: a.phone, appId: a.id };
      payer.history = [...(payer.history || []), { at: now, status: 'paid', by: `${P} · Birlikte Gel ${a.name} bağlandı` }];
      await store.setJSON(payer.id, payer);
      Object.assign(a, { status: 'paid', paidAt: now, paidBy: 'pair', pair: true, pairWith: payer.id, program: payer.program || a.program });
      a.history = [...(a.history || []), { at: now, status: 'paid', by: `${P} · Birlikte Gel · ${payer.name} ödedi` }];
      let mailed = false, waSent = false;
      if (notify) { mailed = await sendMail(a.email, M.paid(a)).catch(() => false); if ((waSent = await waNotify(a, 'paid'))) a.waSent = [...(a.waSent || []), { at: now, type: 'paid' }]; }
      if (mailed) a.mails = [...(a.mails || []), { at: now, type: 'paid' }];
      await store.setJSON(a.id, a);
      const consentAsked = notify ? await requestPartnerConsent(req, a, payer.name, sendMail, M).catch(() => false) : false;
      return json(200, { application: { ...a, payLink: a.token ? payLink(req, a) : null }, payer, mailed, wa: waSent, consentAsked });
    }
    if (action === 'remind') {
      if (a.status !== 'approved' || !a.token) return json(409, { error: 'not_waiting' });
      // Hitap: başvuruda seçilen (veli varsa velinin); eski başvurularda panelden gelen seçim.
      const saved = a.guardian && a.guardian.name ? a.guardian.hon : a.hon;
      const hon = ['Bey', 'Hanım'].includes(saved) ? saved : (b.hon === 'Bey' || b.hon === 'Hanım' ? b.hon : '');
      const link = payLink(req, a);
      const mailed = await sendMail(a.email, M.reminder(a, link, hon)).catch(() => false);
      const wa = await waNotify(a, 'reminder', { link, hon });
      a.reminders = [...(a.reminders || []), { at: now, mail: !!mailed, wa: !!wa, hon }];
      if (mailed) a.mails = [...(a.mails || []), { at: now, type: 'reminder' }];
      if (wa) a.waSent = [...(a.waSent || []), { at: now, type: 'reminder' }];
      await store.setJSON(a.id, a);
      return json(200, { application: { ...a, payLink: link }, mailed: !!mailed, wa: !!wa });
    }
    const map = { approve: 'approved', reject: 'rejected', paid: 'paid', pending: 'pending' };
    if (!map[action]) return json(400, { error: 'action' });
    a.status = map[action];
    if (typeof b.note === 'string') a.note = clean(b.note, 500);
    a.history = [...(a.history || []), { at: now, status: a.status, by: P }];
    let mailed = false, waSent = false;
    const notify = b.notify !== false;
    if (action === 'approve') {
      if (!a.token) { a.token = newToken(); await tokens().set(a.token, a.id); }
      a.approvedAt = now;
      if (notify) { mailed = await sendMail(a.email, M.approved(a, payLink(req, a))); if ((waSent = await waNotify(a, 'approved', { link: payLink(req, a) }))) a.waSent = [...(a.waSent || []), { at: now, type: 'approved' }]; }
    }
    if (action === 'reject' && notify) { mailed = await sendMail(a.email, M.rejected(a)); if ((waSent = await waNotify(a, 'rejected'))) a.waSent = [...(a.waSent || []), { at: now, type: 'rejected' }]; }
    if (action === 'paid') {
      a.paidAt = now; if (!a.paidBy) a.paidBy = 'bank';
      // Sözleşmeyi henüz onaylamamışsa (ör. sitede "ödemeyi yaptım" demeden havale yaptı) kayıt onayıyla birlikte onay bağlantısı gider.
      const noConsent = !(a.consent && a.consent.at);
      if (noConsent && !a.token) { a.token = newToken(); await tokens().set(a.token, a.id); }
      if (notify) { mailed = await sendMail(a.email, noConsent ? M.bankConsent(a, consentLink(req, a)) : M.paid(a)); if (noConsent && mailed) a.consentRequests = [...(a.consentRequests || []), { at: now, mail: true }]; if ((waSent = await waNotify(a, 'paid'))) a.waSent = [...(a.waSent || []), { at: now, type: 'paid' }]; }
      if (a.partnerAppId && !a.pairSplit) { const p = await syncPartnerApp(a.partnerAppId, { status: 'paid', paidAt: now, paidBy: 'pair', pair: true, pairWith: a.id, program: a.program }, `${P} · Birlikte Gel`); if (p && notify) { await sendMail(p.email, M.paid(p)).catch(() => {}); await requestPartnerConsent(req, p, a.name, sendMail, M).catch(() => {}); } }
    }
    if (action === 'paid') await iscPerk(a);
    if (mailed) a.mails = [...(a.mails || []), { at: now, type: action }];
    await store.setJSON(a.id, a);
    return json(200, { application: { ...a, payLink: a.token ? payLink(req, a) : null }, mailed, wa: waSent });
  }
  return json(405, { error: 'method' });
};
export const config = { path: '/api/admin/applications' };
