// WhatsApp asistanı bilgi kaynağı: hediye çeki ve üyelik kartı sayfalarının güncel metni (30.12.2026).
// Netlify derlemesinde (netlify.toml) fonksiyonlar paketlenmeden önce çalışır; sayfa değişince asistan da güncellenir.
// data/wa_kb.json → sayfalar: { hediye_ceki, hediye_ceki_kosullar, uyelik } = { url, metin }
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const KB = path.join(ROOT, 'data/wa_kb.json');
const PAGES = {
  hediye_ceki: ['hediye/index.html', 'https://notiyatro.com/hediye/'],
  hediye_ceki_kosullar: ['yasal/hediye-ceki/index.html', 'https://notiyatro.com/yasal/hediye-ceki/'],
  uyelik: ['uyelik/index.html', 'https://notiyatro.com/uyelik/'],
};
const ent = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', rsquo: '’', lsquo: '‘', ldquo: '“', rdquo: '”', ndash: '–', mdash: '—', hellip: '…' };
const unesc = (s) => s.replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (m, e) => e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10)) : (ent[e.toLowerCase()] ?? m));
const STOP = ['E-bülten', 'Yeni atölyeleri ilk sen duy', 'Özel Sanat Kulübü · Since 2017'];

function text(file) {
  const f = path.join(ROOT, file); if (!fs.existsSync(f)) return '';
  let s = fs.readFileSync(f, 'utf8');
  s = s.replace(/<(script|style|nav|header|footer|svg|noscript|form|dialog)[\s\S]*?<\/\1>/gi, ' ');
  const m = s.match(/<main[\s\S]*?<\/main>/i); s = m ? m[0] : s;
  s = s.replace(/<br\s*\/?>|<\/(p|li|h\d|div|tr|section|dt|dd|summary|details)>/gi, '\n');
  const out = [];
  for (let l of unesc(s.replace(/<[^>]+>/g, ' ')).split('\n')) {
    l = l.replace(/[ \t]+/g, ' ').trim();
    if (!l) continue; if (STOP.some((x) => l.startsWith(x))) break;
    if (out[out.length - 1] !== l) out.push(l);
  }
  return out.join('\n').slice(0, 6000);
}

const kb = JSON.parse(fs.readFileSync(KB, 'utf8'));
kb.sayfalar = {};
for (const [k, [file, url]] of Object.entries(PAGES)) { const metin = text(file); if (metin) kb.sayfalar[k] = { url, metin }; }
fs.writeFileSync(KB, JSON.stringify(kb, null, 1));
console.log('wa_kb sayfalar:', Object.entries(kb.sayfalar).map(([k, v]) => `${k} ${v.metin.length}`).join(', '));
