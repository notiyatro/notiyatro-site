// Site haritası eşitleme (29.12.2026): verilen klasördeki (varsayılan: depo kökü) yayındaki her index.html'i tarar.
// Sayfa noindex değilse ve canonical'ı kendi adresiyse ama sitemap.xml'de yoksa, sayfanın kendi hreflang
// bağlantılarıyla birlikte ekler. Netlify derlemesinde dist/ üzerinde çalışır; böylece yeni eklenen her sayfa
// (ör. tek seferlik betikle üretilen program sayfaları) site haritasına kendiliğinden girer.
// Kullanım: node tools/sitemap_sync.mjs [klasör] [--dry]
import fs from 'node:fs';
import path from 'node:path';

const B = 'https://notiyatro.com';
const dir = path.resolve(process.argv.slice(2).find((a) => !a.startsWith('--')) || '.');
const dry = process.argv.includes('--dry');
const sm = path.join(dir, 'sitemap.xml');
if (!fs.existsSync(sm)) { console.log('sitemap_sync: sitemap.xml yok, atlandı'); process.exit(0); }

// Site haritasına girmemesi gereken bölümler (robots.txt ile aynı + işlem sayfaları)
const SKIP = /^(yonetim|odeme|api|netlify|node_modules|tools|dist|\.git|[a-z]{2}\/payment)(\/|$)/;

let xml = fs.readFileSync(sm, 'utf8');
const have = new Set([...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]));
const today = new Date().toISOString().slice(0, 10);
const added = [];

function walk(d) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    const rel = path.relative(dir, p).split(path.sep).join('/');
    if (e.isDirectory()) { if (!SKIP.test(rel + '/')) walk(p); continue; }
    if (e.name !== 'index.html') continue;
    const h = fs.readFileSync(p, 'utf8').slice(0, 200000);
    if (/<meta name="robots" content="[^"]*noindex/i.test(h)) continue;
    const canon = (h.match(/<link rel="canonical" href="([^"]+)"/) || [])[1];
    const self = B + '/' + rel.replace(/index\.html$/, '');
    if (!canon || canon !== self || have.has(canon)) continue;
    const alts = [...h.matchAll(/<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/g)]
      .map((m) => `<xhtml:link rel="alternate" hreflang="${m[1]}" href="${m[2]}"/>`).join('');
    const pr = /\/program\//.test(canon) ? '0.9' : /\/(legal|yasal)\//.test(canon) ? '0.3' : '0.7';
    added.push(`<url><loc>${canon}</loc><lastmod>${today}</lastmod>${alts}<priority>${pr}</priority></url>`);
    have.add(canon);
  }
}
walk(dir);

if (added.length && !dry) {
  xml = xml.replace('</urlset>', added.join('\n') + '\n</urlset>');
  fs.writeFileSync(sm, xml);
}
console.log(`sitemap_sync: ${added.length} sayfa ${dry ? 'eklenecek' : 'eklendi'}; toplam ${have.size}`);
if (dry || process.argv.includes('--list')) for (const a of added) console.log('  +', a.match(/<loc>([^<]+)/)[1]);
