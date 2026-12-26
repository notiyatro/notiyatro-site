// Panel: WhatsApp bilet paylaşımları (doğrulama durumu, kanal metni, bitti işareti)
import { adminGate, json, clean } from './lib/apps.mjs';
import { listTickets, getTicket, saveTicket, postText, newTicket } from './lib/tickets.mjs';
import { waStore } from './lib/wa.mjs';

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
    if (b.action === 'create') {
      // Asistanın kaydetmediği bir paylaşımı panelden elle ekleme (yalnızca sahip)
      const own = await adminGate(req, { ownerOnly: true }); if (own) return own;
      const f = b.fields || {};
      const nt = newTicket(clean(b.waid, 30), clean(b.name, 80), clean(b.raw, 2000));
      nt.fields = { event: clean(f.event, 160), when: clean(f.when, 120), venue: clean(f.venue, 200), count: clean(f.count, 40), how: clean(f.how, 200), note: clean(f.note, 200) };
      nt.source = clean(b.source, 300); nt.manual = true; nt.post = postText(nt); nt.status = 'ready';
      await saveTicket(nt);
      const list = await listTickets();
      return json(200, { ok: true, id: nt.id, tickets: list.map((t) => ({ ...t, post: t.post || (t.fields ? postText(t) : '') })) });
    }
    const t = await getTicket(clean(b.id, 40)); if (!t) return json(404, { error: 'not_found' });
    const now = new Date().toISOString();
    if (b.action === 'posted') { t.status = 'posted'; t.postedAt = now; }
    else if (b.action === 'done') { t.status = 'done'; t.doneAt = now; }
    else if (b.action === 'approve') { t.post = t.post || postText(t); t.status = 'ready'; }
    else if (b.action === 'reject') { t.status = 'rejected'; }
    else if (b.action === 'delete' && b.confirm === true) { await waStore().delete(`ticket/${t.id}`); return json(200, { ok: true }); }
    else return json(400, { error: 'action' });
    await saveTicket(t);
  }
  const list = await listTickets();
  return json(200, { tickets: list.map((t) => ({ ...t, post: t.post || (t.fields ? postText(t) : '') })) });
};
export const config = { path: '/api/admin/tickets' };
