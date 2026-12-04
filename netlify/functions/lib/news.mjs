// Sahne haberleri: The Stage'in haber site haritasından son başlıkları alır, DeepL ile 8 dile çevirir,
// Netlify Blobs'ta saklar. Yalnızca başlık, tarih ve bağlantı tutulur; haber metni alınmaz.
import { getStore } from '@netlify/blobs';

const SRC = 'https://www.thestage.co.uk/TheStageNewsSitemap.xml';
const LANGS = { tr: 'TR', de: 'DE', ru: 'RU', fr: 'FR', es: 'ES', it: 'IT', el: 'EL' };
const MAX = 12;
const store = () => getStore({ name: 'news', consistency: 'strong' });

const unx = (s) => s.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#039;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').trim();

function parse(xml) {
  const out = [];
  for (const m of xml.matchAll(/<url>([\s\S]*?)<\/url>/g)) {
    const b = m[1];
    const url = unx((b.match(/<loc>([\s\S]*?)<\/loc>/) || [])[1] || '');
    const title = unx((b.match(/<news:title>([\s\S]*?)<\/news:title>/) || [])[1] || '');
    const date = unx((b.match(/<news:publication_date>([\s\S]*?)<\/news:publication_date>/) || [])[1] || '');
    if (!url.startsWith('https://www.thestage.co.uk/') || !title) continue;
    if (/\/(reviews|opinion|advice|features|long-reads|big-interviews)\//.test(url)) continue; // yalnızca haberler
    out.push({ url, date, en: title });
  }
  return out.sort((a, b) => (b.date || '').localeCompare(a.date || '')).slice(0, MAX);
}

async function translate(texts, lang) {
  const key = process.env.DEEPL_API_KEY;
  if (!key || !texts.length) return null;
  const host = key.trim().endsWith(':fx') ? 'https://api-free.deepl.com' : 'https://api.deepl.com';
  const r = await fetch(`${host}/v2/translate`, {
    method: 'POST',
    headers: { 'Authorization': `DeepL-Auth-Key ${key.trim()}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: texts, source_lang: 'EN', target_lang: lang }),
  });
  if (!r.ok) throw new Error(`deepl ${r.status}`);
  const d = await r.json();
  return d.translations.map((t) => t.text);
}

export async function refresh() {
  const r = await fetch(SRC, { headers: { 'User-Agent': 'notiyatro.com news ticker' } });
  if (!r.ok) throw new Error(`source ${r.status}`);
  const items = parse(await r.text());
  const s = store();
  const prev = (await s.get('stage', { type: 'json' })) || { items: [] };
  const cache = Object.fromEntries((prev.items || []).map((i) => [i.url, i]));
  for (const it of items) Object.assign(it, Object.fromEntries(Object.keys(LANGS).map((l) => [l, cache[it.url]?.[l] || ''])));
  for (const [l, code] of Object.entries(LANGS)) {
    const todo = items.filter((i) => !i[l]);
    if (!todo.length) continue;
    try {
      const tr = await translate(todo.map((i) => i.en), code);
      if (tr) todo.forEach((i, k) => { i[l] = tr[k] || ''; });
    } catch (e) { console.error('news translate', l, e.message); }
  }
  const data = { updated: new Date().toISOString(), items };
  await s.setJSON('stage', data);
  return data;
}

export async function read() {
  return (await store().get('stage', { type: 'json' })) || null;
}
export { parse };
