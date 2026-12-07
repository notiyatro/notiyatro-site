// "Oyunculuk Eğitimi" açılış sayfası: /oyunculuk-egitimi/ ve /<dil>/acting-training/
// Ana sayfayı kabuk olarak kullanır (üst menü, alt bilgi, diller); sıradaki programlar atölye verisinden gelir.
import fs from 'fs';
import { C as C0, SLUG } from './landing_text.mjs';
import { M } from './landing_more.mjs';
const C = Object.fromEntries(Object.entries(C0).map(([l, t]) => { const m = M[l] || {}; return [l, { ...t, ...m, faq: [...t.faq, ...(m.faq || [])], how: t.how.map(x => x[2] === 'abroad' && m.abroad ? [x[0], m.abroad, x[2]] : x) }]; }));
const ROOT = '/home/claude/notiyatro';
const B = 'https://notiyatro.com';
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];
const LOC = { tr: 'tr_TR', en: 'en_GB', de: 'de_DE', ru: 'ru_RU', fr: 'fr_FR', es: 'es_ES', it: 'it_IT', el: 'el_GR' };
const WA = '905304808292';
const pre = l => (l === 'tr' ? '/' : `/${l}/`);
const slug = l => SLUG[l] || SLUG['*'];
const path = l => `${pre(l)}${slug(l)}/`;
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const LINK = l => l === 'tr'
  ? { ws: '/atolyeler/', camp: '/kamplar/', pass: '/uyelik/', abroad: '/yurt-disi-egitim/', up: '/atolyeler/#siradaki' }
  : { ws: `/${l}/workshops/`, camp: `/${l}/camps/`, pass: `/${l}/membership/`, abroad: `/${l}/study-abroad/`, up: `/${l}/workshops/#upcoming` };

const CSS = `#lp>section.band:not(.lphero){padding-top:0;padding-bottom:0}#lp>section.band:last-child{padding-bottom:clamp(40px,6vw,80px)}#lp .lphero{padding-bottom:clamp(28px,4vw,48px)}
#lp .lphero h1{font-size:clamp(44px,7vw,96px);line-height:.95;letter-spacing:-.02em;margin:10px 0 18px}
#lp .lphero .lede{max-width:760px;font-size:clamp(17px,1.6vw,21px);line-height:1.55}
#lp .lpacts{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
#lp h2{font-size:clamp(28px,3.4vw,44px);margin:0 0 22px}
#lp .lpsec{padding-top:clamp(36px,5vw,64px);padding-bottom:clamp(36px,5vw,64px);border-top:2px solid #000}
#lp .lpup{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
#lp .lpcard{display:flex;flex-direction:column;text-decoration:none;color:inherit}
#lp .lpcard .im{aspect-ratio:4/3;border-radius:16px;overflow:hidden;background:#111;margin-bottom:12px}
#lp .lpcard img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}
#lp .lpcard:hover img{transform:scale(1.03)}
#lp .lpcard b{color:var(--red);font-size:15px}#lp .lpcard h3{font-size:20px;margin:4px 0 4px}#lp .lpcard span{font-size:14px;opacity:.7;font-weight:700}
#lp .lpmore{display:inline-block;margin-top:22px;font-weight:800}
#lp .lpchips{display:flex;flex-wrap:wrap;gap:10px}
#lp .lpchips span{border:1.5px solid #000;border-radius:999px;padding:10px 18px;font-weight:800;font-size:16px}
#lp .lphow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
#lp .lphow a{display:flex;flex-direction:column;gap:8px;padding:22px 20px;border:1.5px solid #000;border-radius:18px;background:#fff;box-shadow:4px 4px 0 #000;text-decoration:none;color:inherit;transition:transform .15s,box-shadow .15s}
#lp .lphow a:hover{transform:translate(-2px,-2px);box-shadow:6px 6px 0 #000}
#lp .lphow h3{margin:0;font-size:22px}#lp .lphow p{margin:0;font-size:15px;line-height:1.5;opacity:.8}#lp .lphow i{font-style:normal;font-weight:800;margin-top:auto;color:var(--red)}
#lp .lpnum{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
#lp .lpnum div{padding:22px 20px;border-radius:18px;background:#000;color:#F3EFD8}
#lp .lpnum b{display:block;font-family:"Trim Web","Gilroy",sans-serif;font-size:clamp(36px,4.4vw,56px);line-height:1;color:#E4452F}
#lp .lpnum span{display:block;margin-top:8px;font-weight:700}
#lp details{border-bottom:1.5px solid #000;padding:18px 0}#lp details:first-of-type{border-top:1.5px solid #000}
#lp summary{cursor:pointer;font-weight:800;font-size:clamp(17px,1.6vw,20px);list-style:none;display:flex;justify-content:space-between;gap:16px}
#lp summary::-webkit-details-marker{display:none}#lp summary::after{content:"+";font-size:26px;line-height:1}#lp details[open] summary::after{content:"–"}
#lp details p{margin:12px 0 0;max-width:820px;font-size:16px;line-height:1.6}
#lp .lpintro p{max-width:860px;font-size:clamp(16px,1.4vw,19px);line-height:1.65;margin:0 0 14px}
#lp .lpmeth{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}#lp .lpmeth div{padding:22px 20px;border-radius:18px;background:#F3EFD8;border:1.5px solid #000}#lp .lpmeth h3{margin:0 0 8px;font-size:21px}#lp .lpmeth p{margin:0;font-size:15px;line-height:1.55}
#lp .lpcity{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}#lp .lpcity a{display:block;padding:22px 20px;border-radius:18px;background:#000;color:#F3EFD8;text-decoration:none;transition:transform .15s}#lp .lpcity a:hover{transform:translateY(-3px)}#lp .lpcity h3{margin:0 0 8px;font-size:26px;color:#E4452F}#lp .lpcity p{margin:0;font-size:15px;line-height:1.55;opacity:.9}
#lp .lpend{display:flex;flex-wrap:wrap;gap:16px 28px;align-items:center;justify-content:space-between}
#lp .lpend h2{margin:0}
@media(max-width:980px){#lp .lpmeth,#lp .lpcity{grid-template-columns:repeat(2,minmax(0,1fr))}#lp .lpup{grid-template-columns:repeat(2,minmax(0,1fr))}#lp .lphow,#lp .lpnum{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){#lp .lphero h1{font-size:clamp(30px,8.6vw,56px);hyphens:auto}#lp .lpup,#lp .lphow,#lp .lpmeth,#lp .lpcity{grid-template-columns:1fr}#lp .lpacts .btn{flex:1 1 100%;justify-content:center}}`;

const wsFile = l => `${ROOT}${l === 'tr' ? '/atolyeler' : '/' + l + '/workshops'}/index.html`;
let n = 0;
for (const l of LANGS) {
  const t = C[l], K = LINK(l);
  const home = fs.readFileSync(`${ROOT}${l === 'tr' ? '' : '/' + l}/index.html`, 'utf8');
  const D = JSON.parse(fs.readFileSync(wsFile(l), 'utf8').match(/const D=(\[.*?\]);/s)[1]);
  const up = D.filter(w => w.s === 'up' && w.pid && !w.soon).sort((a, b) => (a.sd || '').localeCompare(b.sd || '')).slice(0, 6);
  const upH = up.length ? `<div class="lpup">${up.map(w => `<a class="lpcard" href="${pre(l)}program/${w.pid}/">${w.img ? `<div class="im"><img src="/img/${w.img}.jpg" alt="${esc(w.t)}" loading="lazy" width="800" height="600"></div>` : ''}<b>${esc(w.d)}</b><h3>${esc(w.t)}</h3>${w.pl ? `<span>${esc(w.pl)}</span>` : ''}</a>`).join('')}</div>` : `<p>${esc(t.upEmpty)}</p>`;
  const wa = `https://wa.me/${WA}?text=${encodeURIComponent(t.wa)}`;
  const main = `<main id="lp">
<section class="band lphero"><div class="wrap">
  <p class="kick2">${esc(t.kick)}</p>
  <h1>${esc(t.h1)}</h1>
  <p class="lede">${esc(t.lede)}</p>
  <div class="lpacts"><a class="btn solid" href="${K.up}">${esc(t.cta1)}</a><a class="btn ghost" href="${wa}" target="_blank" rel="noopener">${esc(t.cta2)}</a></div>
</div></section>
<section class="band"><div class="wrap lpsec lpintro">
  <h2>${esc(t.introH)}</h2>${t.intro.map(x => `<p>${esc(x)}</p>`).join('')}
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.upH)}</h2>${upH}
  <a class="lpmore" href="${K.ws}">${esc(t.upMore)} →</a>
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.whatH)}</h2>
  <div class="lpchips">${t.what.map(x => `<span>${esc(x)}</span>`).join('')}</div>
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.methH)}</h2>
  <div class="lpmeth">${t.meth.map(([h, p]) => `<div><h3>${esc(h)}</h3><p>${esc(p)}</p></div>`).join('')}</div>
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.howH)}</h2>
  <div class="lphow">${t.how.map(([h, p, k]) => `<a href="${K[k]}"><h3>${esc(h)}</h3><p>${esc(p)}</p><i>→</i></a>`).join('')}</div>
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.cityH)}</h2>
  <div class="lpcity">${t.city.map(([h, p], i) => `<a href="${i === 2 ? K.camp : K.ws}"><h3>${esc(h)}</h3><p>${esc(p)}</p></a>`).join('')}</div>
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.numH)}</h2>
  <div class="lpnum">${t.nums.map(([a, b]) => `<div><b>${esc(a)}</b><span>${esc(b)}</span></div>`).join('')}</div>
</div></section>
<section class="band"><div class="wrap lpsec">
  <h2>${esc(t.faqH)}</h2>
  ${t.faq.map(([q, a]) => `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')}
</div></section>
<section class="band"><div class="wrap lpsec lpend">
  <h2>${esc(t.endH)}</h2><div class="lpacts" style="margin:0"><a class="btn solid" href="${K.up}">${esc(t.cta1)}</a><a class="btn ghost" href="${wa}" target="_blank" rel="noopener">${esc(t.cta2)}</a></div>
</div></section>
</main>`;
  const s = home.indexOf('<script>'), e = home.indexOf('</script>', s);
  let h = home.slice(0, s) + home.slice(e + 9);
  h = h.replace(/<main>[\s\S]*<\/main>/, main);
  h = h.replace(/<!--seo-->[\s\S]*?<!--\/seo-->/, '');
  h = h.replace(/<meta name="google-site-verification"[^>]*>/, '');
  h = h.replace(/<link rel="(?:canonical|alternate)"[^>]*>/g, '');
  h = h.replace(/<head>/, `<head><base href="${pre(l)}">`);
  h = h.replace(/<title>[^<]*<\/title>/, `<title>${esc(t.title)}</title>`);
  h = h.replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(t.desc)}">`);
  h = h.replace(/<meta property="og:[^>]*>|<meta name="twitter:[^>]*>/g, '');
  const url = B + path(l);
  const alts = LANGS.map(x => `<link rel="alternate" hreflang="${x}" href="${B}${path(x)}">`).join('') + `<link rel="alternate" hreflang="x-default" href="${B}${path('en')}">`;
  const og = `<meta property="og:type" content="website"><meta property="og:site_name" content="NO Tiyatro"><meta property="og:title" content="${esc(t.title)}"><meta property="og:description" content="${esc(t.desc)}"><meta property="og:url" content="${url}"><meta property="og:image" content="${B}/img/og.jpg"><meta property="og:locale" content="${LOC[l]}"><meta name="twitter:card" content="summary_large_image">`;
  const ld = [{ '@context': 'https://schema.org', '@type': 'FAQPage', inLanguage: l, mainEntity: t.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) },
    { '@context': 'https://schema.org', '@type': 'EducationalOrganization', '@id': B + '/#org', name: 'NO Tiyatro', alternateName: ['NO Yapım ve Organizasyon', 'International Stage Lab.'], url: B + pre(l), logo: B + '/img/og.jpg', foundingDate: '2017', email: 'hello@notiyatro.com', telephone: '+90 530 480 82 92',
      address: { '@type': 'PostalAddress', streetAddress: 'Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5', addressLocality: 'Beyoğlu, İstanbul', addressCountry: 'TR' },
      areaServed: ['İstanbul', 'Ankara', 'Türkiye'], knowsAbout: t.meth.map(x => x[0]), sameAs: ['https://www.instagram.com/notiyatro/', 'https://www.instagram.com/internationalstagelab/', 'https://www.youtube.com/@notiyatro'] },
    ...(up.length ? [{ '@context': 'https://schema.org', '@type': 'ItemList', name: t.upH, itemListElement: up.map((w, i) => ({ '@type': 'ListItem', position: i + 1, url: B + pre(l) + 'program/' + w.pid + '/', name: w.t })) }] : []),
    { '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: [{ '@type': 'ListItem', position: 1, name: 'NO Tiyatro', item: B + pre(l) }, { '@type': 'ListItem', position: 2, name: t.h1, item: url }] }];
  const ldH = ld.map(x => `<script type="application/ld+json">${JSON.stringify(x).replace(/</g, '\\u003c')}</script>`).join('');
  h = h.replace('</head>', `<link rel="canonical" href="${url}">${alts}${og}<style id="lp-css">${CSS}</style>${ldH}</head>`);
  h = h.replace('</body>', `<script id="lp-js">(()=>{const h=document.getElementById('top'),m=document.getElementById('menu');if(h&&m)m.addEventListener('click',()=>{const o=h.classList.toggle('open');m.setAttribute('aria-expanded',o)})})()</script></body>`);
  const dir = `${ROOT}${path(l)}`;
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(`${dir}index.html`, h);
  n++;
}
// sitemap
const sm = `${ROOT}/sitemap.xml`;
if (fs.existsSync(sm)) {
  let x = fs.readFileSync(sm, 'utf8').replace(/<url><loc>[^<]*\/(?:oyunculuk-egitimi|acting-training)\/<\/loc>[\s\S]*?<\/url>\n?/g, '');
  const today = new Date().toISOString().slice(0, 10);
  const add = LANGS.map(l => `<url><loc>${B}${path(l)}</loc><lastmod>${today}</lastmod>${LANGS.map(y => `<xhtml:link rel="alternate" hreflang="${y}" href="${B}${path(y)}"/>`).join('')}<priority>0.9</priority></url>`).join('\n');
  fs.writeFileSync(sm, x.replace('</urlset>', add + '\n</urlset>'));
}
console.log('landing pages:', n);
