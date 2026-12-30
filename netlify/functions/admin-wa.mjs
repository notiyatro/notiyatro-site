// Yönetim paneli: WhatsApp gelen kutusu. ADMIN_PASSWORD ile korunur.
import { adminGate } from './lib/apps.mjs';
import { json, waStore, waReady, via360, setup360Webhook, getChat, saveChat, getConfig, setConfig, sendText, windowOpen, userKey, readIndex, touchIndex, d360Templates, d360CreateTemplate, readMedia, sendTemplate } from './lib/wa.mjs';
import { templateDefs, templateName } from './lib/wanotify.mjs';
const PREVIEW_TPL = { shipped: (p) => `Kargo bildirimi: ${p[1]} · ${p[2]}`, code: (p) => `İndirim kodu bildirimi: ${p[1]} · ${p[2]}` };
import { botReady, teachText, programMenu, programCard, botReply } from './lib/wabot.mjs';
import { sendInteractive } from './lib/wa.mjs';
import { actorLabel } from './lib/adminauth.mjs';
import { learnSig } from './lib/walearn.mjs';

const cleanId = (v) => userKey(v);
const summary = (c) => ({ waid: c.waid, name: c.name || '', lastAt: c.lastAt, lastText: c.lastText, lastDir: c.lastDir, unread: c.unread || 0,
  botOff: !!c.botOff, paused: !!(c.pausedUntil && Date.parse(c.pausedUntil) > Date.now()), pausedUntil: c.pausedUntil || null, handoff: !!c.handoff, teamQ: !!c.teamQ, ticket: c.ticket || null, optOut: !!c.optOut, window: windowOpen(c) });

export default async (req) => {
  const denied = await adminGate(req, { ownerOnly: true }); if (denied) return denied;
  const url = new URL(req.url);
  if (req.method === 'GET') {
    const mk = url.searchParams.get('media');
    if (mk) {
      const f = await readMedia(String(mk).replace(/[^\w.=:-]/g, '').slice(0, 200)).catch(() => null);
      if (!f) return json(404, { error: 'not_found' });
      return new Response(f.buf, { status: 200, headers: { 'Content-Type': f.mime, 'Cache-Control': 'private, max-age=3600' } });
    }
    const id = cleanId(url.searchParams.get('id'));
    if (id) {
      const c = await getChat(id); if (!c) return json(404, { error: 'not_found' });
      if (c.unread) { c.unread = 0; await saveChat(c); }
      return json(200, { chat: { ...summary(c), msgs: c.msgs } });
    }
    const list = (await readIndex()).map(summary);
    list.sort((a, b) => String(b.lastAt).localeCompare(String(a.lastAt)));
    return json(200, { chats: list.slice(0, 300), config: await getConfig(), teach: await teachText(), diag: ((await waStore().get('diag', { type: 'json' })) || []).filter((x) => ['claude_failed', 'claude_error', 'send_failed', 'error', 'fallback', 'replied'].includes(x.step) && Date.now() - Date.parse(x.at) < 30 * 60e3).slice(-10), ready: { wa: waReady(), bot: botReady(), via360: via360() } });
  }
  if (req.method !== 'POST') return json(405, { error: 'method' });
  let b = {}; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
  if (b.action === 'config') return json(200, { config: await setConfig({ botEnabled: b.botEnabled !== false }) });
  if (b.action === 'templates') {
    const have = await d360Templates();
    if (!have.ok) return json(502, have);
    if (b.create !== true) return json(200, { list: have.list });
    const exists = new Set(have.list.map((t) => `${t.name}/${t.language}`));
    const made = [];
    for (const def of templateDefs()) { if (!exists.has(`${def.name}/${def.language}`)) made.push(await d360CreateTemplate(def)); }
    return json(200, { made, list: (await d360Templates()).list || [] });
  }
  if (b.action === 'learn') {
    const k = String(Date.now());
    const base = process.env.URL || new URL(req.url).origin;
    const r = await fetch(`${base}/.netlify/functions/wa-learn-background`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ k, sig: learnSig(k), by: actorLabel(req) }) }).catch(() => null);
    return json(r && r.status < 300 ? 200 : 502, { ok: !!(r && r.status < 300) });
  }
  if (b.action === 'learned') { await setConfig({ learned: String(b.learned ?? '').replace(/\r/g, '').slice(0, 6000), learnBy: actorLabel(req) + ' (düzenleme)' }); return json(200, { ok: true }); }
  if (b.action === 'learnAuto') { await setConfig({ learnAuto: b.on !== false }); return json(200, { ok: true }); }
  if (b.action === 'teach') { await setConfig({ teach: String(b.teach ?? '').replace(/\r/g, '').slice(0, 8000) }); return json(200, { ok: true, teach: await teachText() }); }
  if (b.action === 'setup') {
    if (!via360()) return json(400, { error: 'not_360' });
    const url = `${process.env.URL || new URL(req.url).origin}/api/wa/webhook`;
    const r = await setup360Webhook(url);
    if (r.ok) await setConfig({ webhookAt: new Date().toISOString(), webhookUrl: url });
    // Eksik bildirim şablonlarını da Meta onayına gönder (ör. butonlu v4 şablonlar).
    let templates = [];
    try {
      const have = await d360Templates();
      if (have.ok) { const exists = new Set(have.list.map((t) => `${t.name}/${t.language}`)); for (const def of templateDefs()) if (!exists.has(`${def.name}/${def.language}`)) templates.push(await d360CreateTemplate(def)); }
    } catch (e) { console.error('templates', e.message); }
    return json(r.ok ? 200 : 502, r.ok ? { ok: true, url, templates } : { error: 'setup_failed', detail: r.detail, templates });
  }
  if (b.action === 'sendtpl') {
    const kind = String(b.kind || ''); if (!['shipped', 'code'].includes(kind)) return json(400, { error: 'kind' });
    const params = (Array.isArray(b.params) ? b.params : []).map((x) => String(x ?? '').slice(0, 200)).slice(0, 5);
    const tid = cleanId(b.id); if (!tid) return json(400, { error: 'id' });
    const r = await sendTemplate(tid, templateName(kind), 'tr', params, actorLabel(req), PREVIEW_TPL[kind](params), String(b.urlParam || ''));
    if (!r.ok) return json(502, { error: r.error, detail: r.detail });
    return json(200, { ok: true });
  }
  const id = cleanId(b.id);
  const c = id && await getChat(id); if (!c) return json(404, { error: 'not_found' });
  // Asistanı denemek: kimseye mesaj gitmez, yalnızca cevap taslağı döner (30.12.2026)
  if (b.action === 'testbot') {
    const msgs = (Array.isArray(b.messages) ? b.messages : [b.text]).map((t) => ({ dir: 'in', type: 'text', text: String(t || '').slice(0, 1000), at: new Date().toISOString() })).filter((m) => m.text);
    if (!msgs.length) return json(400, { error: 'text' });
    const r = await botReply(msgs, { contactName: String(b.name || 'Test'), waid: '' }).catch((e) => ({ error: String(e) }));
    return json(200, { reply: r });
  }
  // Panelden butonlu mesaj: program listesi ([Programları gör]) ya da tek program kartı ([Detaylar ve başvuru]) (30.12.2026)
  if (b.action === 'sendmenu' || b.action === 'sendcard') {
    if (!windowOpen(c)) return json(409, { error: 'window_closed' });
    const lang = /^[a-z]{2}$/.test(b.lang || '') ? b.lang : 'tr';
    const text = String(b.text || '').trim().slice(0, 1000);
    let r;
    if (b.action === 'sendmenu') {
      const sections = await programMenu(lang); if (!sections.length || !text) return json(400, { error: 'menu' });
      const btn = lang === 'en' ? 'See programmes' : 'Programları gör';
      r = await sendInteractive(id, { type: 'list', body: { text }, action: { button: btn, sections } }, `${text}\n\n[Liste: ${btn}]`, actorLabel(req));
    } else {
      const card = programCard(String(b.program || ''), lang); if (!card) return json(400, { error: 'program' });
      const body = text || card.text; const label = lang === 'en' ? 'Details & apply' : 'Detaylar ve başvuru';
      r = await sendInteractive(id, { type: 'cta_url', body: { text: body }, action: { name: 'cta_url', parameters: { display_text: label, url: card.url } } }, `${body}\n\n[Buton: ${card.url}]`, actorLabel(req));
    }
    if (!r.ok) return json(502, { error: r.error, detail: r.detail });
    const n = await getChat(id); n.pausedUntil = new Date(Date.now() + 1 * 3600e3).toISOString(); n.unread = 0; n.teamQ = false; await saveChat(n);
    return json(200, { ok: true });
  }
  if (b.action === 'send') {
    const text = String(b.text || '').trim().slice(0, 4000);
    if (!text) return json(400, { error: 'text' });
    if (!windowOpen(c)) return json(409, { error: 'window_closed' });
    const r = await sendText(id, text, actorLabel(req));
    if (!r.ok) return json(502, { error: r.error, detail: r.detail });
    const n = await getChat(id);
    n.pausedUntil = new Date(Date.now() + 1 * 3600e3).toISOString(); n.unread = 0; n.teamQ = false; // ekip cevap verdi
    await saveChat(n);
    return json(200, { ok: true });
  }
  if (b.action === 'bot') { c.botOff = b.off === true; if (!c.botOff) { c.pausedUntil = null; c.handoff = false; } await saveChat(c); return json(200, { ok: true }); }
  if (b.action === 'team') { c.teamQ = false; await saveChat(c); return json(200, { ok: true }); }
  if (b.action === 'ticket') { c.ticket = null; await saveChat(c); return json(200, { ok: true }); }
  if (b.action === 'resume') { c.pausedUntil = null; c.handoff = false; await saveChat(c); return json(200, { ok: true }); }
  if (b.action === 'delete' && b.confirm === true) { await waStore().delete(`chat/${id}`); await touchIndex(id, null); return json(200, { ok: true }); }
  return json(400, { error: 'action' });
};

export const config = { path: '/api/admin/wa' };
