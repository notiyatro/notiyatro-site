// Ziyaret kaynağı sınıflandırma (hit.mjs ve başvuru kaynağı için ortak)
const cut = (v, n) => String(v ?? '').replace(/[\u0000-\u001f~|]/g, '').trim().slice(0, n);
export function source(ref, q, ua, host) {
  const p = new URLSearchParams(q || '');
  const utm = cut(p.get('utm_source') || (p.get('gclid') ? 'google-ads' : p.get('fbclid') ? 'instagram' : ''), 30).toLowerCase();
  if (utm) return utm.includes('insta') || utm === 'ig' ? 'instagram' : utm;
  if (/Instagram/i.test(ua)) return 'instagram';
  if (/FBAN|FBAV|FB_IAB/i.test(ua)) return 'facebook';
  let h = ''; try { h = new URL(ref).hostname.replace(/^www\.|^m\.|^l\./, ''); } catch { return 'direct'; }
  if (!h || h === host || h.endsWith('notiyatro.com')) return 'internal';
  if (/^google\./.test(h) || h.startsWith('google.')) return 'google';
  if (/instagram/.test(h)) return 'instagram';
  if (/facebook|fb\.com/.test(h)) return 'facebook';
  if (/whatsapp|wa\.me/.test(h)) return 'whatsapp';
  if (/t\.co$|twitter|x\.com/.test(h)) return 'x';
  if (/youtube|youtu\.be/.test(h)) return 'youtube';
  if (/linkedin|lnkd/.test(h)) return 'linkedin';
  if (/bing\./.test(h)) return 'bing';
  if (/yandex/.test(h)) return 'yandex';
  if (/tiktok/.test(h)) return 'tiktok';
  return cut(h, 40);
}
export const campaignOf = (q) => { try { return cut(new URLSearchParams(q || '').get('utm_campaign') || '', 60); } catch { return ''; } };
