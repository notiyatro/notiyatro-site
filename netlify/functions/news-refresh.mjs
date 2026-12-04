// Her 3 saatte bir sahne haberlerini yeniler (Netlify zamanlanmış fonksiyon).
import { refresh } from './lib/news.mjs';

export default async () => {
  try { const d = await refresh(); console.log('news ok', d.items.length); }
  catch (e) { console.error('news refresh', e.message); }
};
export const config = { schedule: '17 */3 * * *' };
