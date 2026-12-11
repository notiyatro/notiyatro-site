// Panel: WhatsApp bilet paylaşımları (doğrulama durumu, kanal metni, bitti işareti)
import { adminGate, json, clean } from './lib/apps.mjs';
import { listTickets, getTicket, saveTicket, postText } from './lib/tickets.mjs';
import { waStore } from './lib/wa.mjs';

export default async (req) => {
  const denied = await adminGate(req); if (denied) return denied;
  if (req.method === 'POST') {
    let b; try { b = await req.json(); } catch { return json(400, { error: 'bad_json' }); }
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
