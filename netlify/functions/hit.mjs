// Ziyaretçi sayacı (/api/hit): çerezsiz, kişiyi tanımayan sayfa görüntüleme kaydı.
// IP adresi saklanmaz. Ziyaretçi kimliği, günlük değişen gizli tuzla (IP + tarayıcı) karmasından üretilen
// 8 haneli koddur; ertesi gün aynı kişi farklı kod alır, geriye doğru kimseye bağlanamaz.
// Her görüntüleme "analytics" deposunda tek bir anahtar olarak yazılır; veri anahtarın içindedir
// (değer boş). Böylece eşzamanlı yazmalar çakışmaz, panel günün anahtarlarını listeleyerek sayar.
import { store, trDay } from './lib/analytics.mjs';
import crypto from 'node:crypto';

const BOT = /bot|crawl|spider|slurp|facebookexternalhit|meta-externalagent|headless|lighthouse|pagespeed|preview|python|curl|wget|axios|node-fetch|go-http|java\/|httpclient|monitor|uptime|pingdom|semrush|ahrefs|mj12|dotbot|petal|yandex(?!browser)|bingpreview|whatsapp|telegram|discord|slack|skype|vkshare|embedly|quora|pinterest|redditbot|applebot|google-inspection|chrome-lighthouse/i;
const ok = () => new Response(null, { status: 204, headers: { 'Cache-Control': 'no-store' } });
const cut = (v, n) => String(v ?? '').replace(/[\u0000-\u001f~|]/g, '').trim().slice(0, n);

// İstanbul saatine göre saat
const trClock = (d) => new Date(d.getTime() + 3 * 3600e3).toISOString().slice(11, 19).replace(/:/g, '');

function source(ref, q, ua, host) {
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
const device = (ua, w) => (/iPad|Tablet/i.test(ua) ? 't' : /Mobi|Android|iPhone/i.test(ua) || (w && w < 760) ? 'm' : 'd');

export default async (req, context) => {
  if (req.method !== 'POST') return ok();
  const ua = req.headers.get('user-agent') || '';
  if (!ua || BOT.test(ua)) return ok();
  let b; try { b = JSON.parse((await req.text()).slice(0, 2000)); } catch { return ok(); }
  const path = cut(b.p, 90).split('?')[0];
  if (!path.startsWith('/') || path.startsWith('/yonetim') || path.startsWith('/api')) return ok();
  const now = new Date(), day = trDay(now);
  const ip = req.headers.get('x-nf-client-connection-ip') || req.headers.get('x-forwarded-for') || '';
  const salt = process.env.ANALYTICS_SALT || process.env.ADMIN_PASSWORD || 'notiyatro';
  const v = crypto.createHash('sha256').update(`${salt}|${day}|${ip}|${ua}`).digest('hex').slice(0, 8);
  const geo = (context && context.geo) || {};
  const host = new URL(req.url).hostname;
  const rec = {
    v, p: path, s: source(cut(b.r, 300), cut(b.q, 200), ua, host), d: device(ua, Number(b.w) || 0),
    c: cut(geo.country && geo.country.code, 2), ci: cut(geo.city, 24), l: cut(b.l, 2),
  };
  if (b.t === 'ev') rec.e = cut(b.e, 20);
  const key = `h/${day}/${trClock(now)}${crypto.randomBytes(2).toString('hex')}~${Buffer.from(JSON.stringify(rec)).toString('base64url')}`;
  if (key.length > 560) return ok();
  await store().set(key, '1').catch(() => {});
  return ok();
};
export const config = { path: '/api/hit' };
