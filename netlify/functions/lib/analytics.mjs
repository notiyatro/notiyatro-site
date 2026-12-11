// Ziyaretçi sayacı ortak yardımcıları (hit.mjs ve admin-analytics.mjs)
import { getStore } from '@netlify/blobs';
export const store = () => getStore({ name: 'analytics', consistency: 'eventual' });
// İstanbul saatine göre gün (YYYY-MM-DD)
export const trDay = (d = new Date()) => new Date(d.getTime() + 3 * 3600e3).toISOString().slice(0, 10);
