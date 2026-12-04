// Kayan sahne haberleri şeridi için başlıklar. Veri 6 saatten eskiyse yeniler.
import { read, refresh } from './lib/news.mjs';

export default async () => {
  let d = await read();
  if (!d || Date.now() - Date.parse(d.updated) > 6 * 3600e3) {
    try { d = await refresh(); } catch (e) { console.error('news refresh', e.message); }
  }
  const body = JSON.stringify({ updated: d?.updated || null, items: d?.items || [] });
  return new Response(body, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'public, max-age=900' } });
};
export const config = { path: '/api/news' };
