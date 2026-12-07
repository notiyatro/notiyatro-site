// Sıradaki programlar için ayrı detay sayfaları: /program/<id>/ ve /<dil>/program/<id>/
// Ana sayfadaki sezon verisini ve bilgi paneli şablonunu aynen kullanır (8 dil).
import fs from 'fs';
import vm from 'vm';
const ROOT = '/home/claude/notiyatro';
const B = 'https://notiyatro.com';
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];
const UI = {
  tr: { back: 'Tüm programlar', ask: 'WhatsApp’tan sor', ready: 'Başvurmaya hazır mısın?', wa: 'Merhaba, {t} programı hakkında bilgi almak istiyorum.' },
  en: { back: 'All programmes', ask: 'Ask on WhatsApp', ready: 'Ready to apply?', wa: 'Hello, I’d like some information about {t}.' },
  de: { back: 'Alle Programme', ask: 'Auf WhatsApp fragen', ready: 'Bereit für deine Bewerbung?', wa: 'Hallo, ich hätte gerne Informationen zu {t}.' },
  ru: { back: 'Все программы', ask: 'Спросить в WhatsApp', ready: 'Готовы подать заявку?', wa: 'Здравствуйте, я хотел(а) бы узнать о программе {t}.' },
  fr: { back: 'Tous les programmes', ask: 'Poser une question sur WhatsApp', ready: 'Prêt·e à candidater ?', wa: 'Bonjour, je souhaiterais des informations sur {t}.' },
  es: { back: 'Todos los programas', ask: 'Preguntar por WhatsApp', ready: '¿Listo para inscribirte?', wa: 'Hola, me gustaría recibir información sobre {t}.' },
  it: { back: 'Tutti i programmi', ask: 'Chiedi su WhatsApp', ready: 'Pronto a candidarti?', wa: 'Ciao, vorrei ricevere informazioni su {t}.' },
  el: { back: 'Όλα τα προγράμματα', ask: 'Ρωτήστε στο WhatsApp', ready: 'Έτοιμοι να κάνετε αίτηση;', wa: 'Γεια σας, θα ήθελα πληροφορίες για το {t}.' },
};
const LOC = { tr: 'tr_TR', en: 'en_GB', de: 'de_DE', ru: 'ru_RU', fr: 'fr_FR', es: 'es_ES', it: 'it_IT', el: 'el_GR' };
const pre = l => (l === 'tr' ? '/' : `/${l}/`);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const WA = '905304808292';
const CSS = `#prog .pg{padding-bottom:clamp(32px,4vw,56px)}
.pgback{display:inline-block;font-weight:800;font-size:14px;text-decoration:none;color:inherit;opacity:.7;margin-bottom:22px}.pgback:hover{opacity:1}
.pghead{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:clamp(24px,4vw,56px);align-items:center}
.pgimg{border-radius:22px;overflow:hidden;aspect-ratio:4/3;background:#eee}.pgimg img{width:100%;height:100%;object-fit:cover;display:block}
.pgtags{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13px;font-weight:700}
.pgtxt h1{font-size:clamp(32px,4.6vw,60px);line-height:1.02;margin:14px 0 12px;letter-spacing:-.02em}
.pgwhen{font-size:20px;font-weight:900;margin:0 0 14px}.pgwhen span{font-weight:600;opacity:.6;margin-left:6px}
.pglead{font-size:17px;line-height:1.6;margin:0 0 24px}
.pgacts{display:flex;flex-wrap:wrap;gap:10px}.pgacts .btn{min-width:170px;justify-content:center}
#prog .pgbody{padding-top:0}#prog .pgbody .season{border-top:0}
#prog .pgbody .info{margin-top:0}
.pgcta{display:flex;flex-wrap:wrap;gap:16px 28px;align-items:center;justify-content:space-between;border-top:2px solid currentColor;margin-top:clamp(32px,4vw,56px);padding-top:28px}
.pgcta h2{margin:0;font-size:clamp(24px,3vw,36px)}
.pglb{position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;padding:4vw}.pglb[hidden]{display:none}
.pglb img{max-width:100%;max-height:100%;border-radius:8px}.pglb button{position:absolute;top:14px;right:18px;background:none;border:0;color:#fff;font-size:40px;cursor:pointer}
@media(max-width:820px){#prog .season .info{grid-template-columns:1fr;padding:20px 18px}#prog .season .ifacts{grid-template-columns:1fr}.pghead{grid-template-columns:1fr}.pgacts .btn{flex:1 1 100%}.pgcta .btn{width:100%;justify-content:center}}`;

// Kapak görselleri: atölyeler sayfasındaki veriden (pid -> img)
const wsPage = fs.readFileSync(`${ROOT}/atolyeler/index.html`, 'utf8');
const D = JSON.parse(wsPage.match(/const D=(\[.*?\]);/s)[1]);
const IMG = {}; for (const w of D) if (w.pid && w.img) IMG[w.pid] = w.img;
const wsPath = { tr: { atolye: 'atolyeler/', kamp: 'kamplar/' } };
for (const l of LANGS.slice(1)) wsPath[l] = { atolye: 'workshops/', kamp: 'camps/' };

function load(l) {
  const html = fs.readFileSync(`${ROOT}${l === 'tr' ? '' : '/' + l}/index.html`, 'utf8');
  const s = html.indexOf('<script>'), e = html.indexOf('</script>', s);
  const js = html.slice(s + 8, e);
  const a = js.indexOf('const season'), b = js.indexOf("</li>`;}).join('');", a) + "</li>`;}).join('');".length;
  const ctx = { out: '', document: { getElementById: () => ({ set innerHTML(v) { ctx.out = v; } }) } };
  vm.createContext(ctx);
  vm.runInContext(js.slice(a, b) + ';this.R={season,L,APPLY,PROG};', ctx);
  return { html, js: [s, e], R: ctx.R, out: ctx.out };
}

const data = {}; for (const l of LANGS) data[l] = load(l);
const wsFile = l => `${ROOT}${l === 'tr' ? '/atolyeler' : '/' + l + '/workshops'}/index.html`;
const WD = {}, WT = {};
for (const l of LANGS) { const h = fs.readFileSync(wsFile(l), 'utf8'); WD[l] = JSON.parse(h.match(/const D=(\[.*?\]);/s)[1]); WT[l] = JSON.parse(h.match(/const T=(\{.*?\});/s)[1]); }
const PRICE = {}; for (const p of JSON.parse(fs.readFileSync(`${ROOT}/data/programs.json`, 'utf8')).programs) PRICE[p.id] = p;
const ORG = { '@type': 'Organization', name: 'NO Tiyatro', url: B + '/', logo: B + '/img/og.jpg' };
function eventLD(w, l, url, img, desc, offerUrl) {
  if (!w || !w.sd) return '';
  const ld = { '@context': 'https://schema.org', '@type': 'Event', name: w.t, startDate: w.sd, endDate: w.ed || w.sd,
    eventStatus: 'https://schema.org/EventScheduled', eventAttendanceMode: 'https://schema.org/OfflineEventAttendanceMode',
    location: { '@type': 'Place', name: (w.pl || 'İstanbul').split(',')[0], address: { '@type': 'PostalAddress', streetAddress: w.pl || '', addressLocality: /İzmir|Izmir/.test(w.pl || '') ? 'İzmir' : /Kocaeli|Kandıra/.test(w.pl || '') ? 'Kocaeli' : /Nevşehir|Ürgüp/.test(w.pl || '') ? 'Nevşehir' : 'İstanbul', addressCountry: 'TR' } },
    image: [B + (img || '/img/og.jpg')], description: desc, url, inLanguage: l, organizer: ORG };
  if (w.tut) ld.performer = w.tut.split(/,\s*/).filter(Boolean).map(n => ({ '@type': 'Person', name: n }));
  const pr = w.pid && PRICE[w.pid];
  if (offerUrl && pr && pr.price) ld.offers = { '@type': 'Offer', price: pr.price, priceCurrency: pr.currency || 'TRY', availability: pr.open === false ? 'https://schema.org/SoldOut' : 'https://schema.org/InStock', url: offerUrl, validFrom: '2026-11-01' };
  return `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>`;
}
const ids = data.tr.R.season.filter(s => !s.soon).map(s => s.id).filter(Boolean);
let n = 0;
for (const l of LANGS) {
  const { html, js, R, out } = data[l];
  const u = UI[l];
  // ana sayfa liste çıktısını li'lere böl
  const lis = out.split(/<li(?= id="p-)/).slice(1);
  for (const id of ids) {
    const s = R.season.find(x => x.id === id);
    const li = lis.find(x => x.startsWith(` id="p-${id}"`));
    if (!s || !li) continue;
    const tags = (li.match(/<div class="what">\s*<div>([\s\S]*?)<\/div>/) || [, ''])[1];
    const info = (li.match(/<div class="info" id="inf\d+" hidden>([\s\S]*)<\/div>\s*(?:<\/li>\s*)?$/) || [, ''])[1];
    const type = (R.PROG[id] || {}).type || 'atolye';
    const apply = `${pre(l)}${R.APPLY}?p=${id}`;
    const img = IMG[id] ? `/img/${IMG[id]}.jpg` : '';
    const title = `${s.t} — NO Tiyatro`;
    const desc = String(s.p).replace(/\*\*/g, '');
    const wa = `https://wa.me/${WA}?text=${encodeURIComponent(u.wa.replace('{t}', s.t))}`;
    const url = `${B}${pre(l)}program/${id}/`;
    const md = x => esc(x).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
    const main = `<main id="prog" data-id="${esc(id)}">
<section class="band pg">
  <div class="wrap">
    <a class="pgback" href="./#sezon">← ${esc(u.back)}</a>
    <div class="pghead">
      ${img ? `<div class="pgimg"><img src="${img}" alt="${esc(s.t)}" width="1200" height="900"></div>` : ''}
      <div class="pgtxt">
        <div class="pgtags">${tags}</div>
        <h1>${esc(s.t)}</h1>
        <p class="pgwhen">${esc(s.d)} <span>${esc(s.y)}</span></p>
        <p class="pglead">${md(s.p)}</p>
        <div class="pgacts"><a class="btn solid pgap" data-ap="${esc(id)}" href="${apply}">${esc(R.L.apply)}</a><a class="btn ghost" href="${wa}" target="_blank" rel="noopener">${esc(u.ask)}</a></div>
      </div>
    </div>
  </div>
</section>
<section class="band pgbody">
  <div class="wrap"><div class="season"><div class="info">${info}</div></div>
    <div class="pgcta"><h2>${esc(u.ready)}</h2><a class="btn solid pgap" data-ap="${esc(id)}" href="${apply}">${esc(R.L.apply)}</a></div>
  </div>
</section>
</main>`;
    let h = html.slice(0, js[0]) + html.slice(js[1] + 9);
    h = h.replace(/<main>[\s\S]*<\/main>/, main);
    h = h.replace(/<!--seo-->[\s\S]*?<!--\/seo-->/, '');
    h = h.replace(/<meta name="google-site-verification"[^>]*>/, '');
    h = h.replace(/<head>/, `<head><base href="${pre(l)}">`);
    h = h.replace(/<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`);
    h = h.replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(desc)}">`);
    const alts = LANGS.map(x => `<link rel="alternate" hreflang="${x}" href="${B}${pre(x)}program/${id}/">`).join('') + `<link rel="alternate" hreflang="x-default" href="${B}/en/program/${id}/">`;
    const og = `<meta property="og:type" content="website"><meta property="og:site_name" content="NO Tiyatro"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${url}"><meta property="og:image" content="${B}${img || '/img/og.jpg'}"><meta property="og:locale" content="${LOC[l]}"><meta name="twitter:card" content="summary_large_image">`;
    const wE = WD[l].find(x => x.pid === id);
    const ldE = eventLD(wE, l, url, img, desc, B + apply);
    h = h.replace('</head>', `<link rel="canonical" href="${url}">${alts}${og}<style id="pg-css">${CSS}</style>${ldE}</head>`);
    h = h.replace('</body>', `<script id="pg-js">${PJS(R.L)}</script></body>`);
    const dir = `${ROOT}${pre(l)}program/${id}`;
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(`${dir}/index.html`, h);
    n++;
  }
}
// Geçmiş programlar için detay sayfaları: /program/<slug>/ (8 dil)
const UIP = {
  tr: { done: 'Tamamlandı', ws: 'Tüm atölyeler', camp: 'Tüm kamplar', ctah: 'Sıradaki programlara göz at', ctab: 'Sıradaki programlar', nl: 'E-bültene kaydol', hp: 'siradaki', hpast: 'gecmis' },
  en: { done: 'Completed', ws: 'All workshops', camp: 'All camps', ctah: 'See what’s coming up', ctab: 'Upcoming programmes', nl: 'Sign up for the newsletter', hp: 'upcoming', hpast: 'past' },
  de: { done: 'Abgeschlossen', ws: 'Alle Workshops', camp: 'Alle Camps', ctah: 'Die nächsten Programme ansehen', ctab: 'Kommende Programme', nl: 'Newsletter abonnieren', hp: 'upcoming', hpast: 'past' },
  ru: { done: 'Завершено', ws: 'Все мастер-классы', camp: 'Все лагеря', ctah: 'Посмотрите ближайшие программы', ctab: 'Ближайшие программы', nl: 'Подписаться на рассылку', hp: 'upcoming', hpast: 'past' },
  fr: { done: 'Terminé', ws: 'Tous les ateliers', camp: 'Tous les camps', ctah: 'Découvrir les prochains programmes', ctab: 'Programmes à venir', nl: 'S’inscrire à la newsletter', hp: 'upcoming', hpast: 'past' },
  es: { done: 'Finalizado', ws: 'Todos los talleres', camp: 'Todos los campamentos', ctah: 'Descubre los próximos programas', ctab: 'Próximos programas', nl: 'Suscribirse al boletín', hp: 'upcoming', hpast: 'past' },
  it: { done: 'Concluso', ws: 'Tutti i workshop', camp: 'Tutti i campi', ctah: 'Scopri i prossimi programmi', ctab: 'Prossimi programmi', nl: 'Iscriviti alla newsletter', hp: 'upcoming', hpast: 'past' },
  el: { done: 'Ολοκληρώθηκε', ws: 'Όλα τα εργαστήρια', camp: 'Όλες οι κατασκηνώσεις', ctah: 'Δείτε τα επόμενα προγράμματα', ctab: 'Επόμενα προγράμματα', nl: 'Εγγραφή στο ενημερωτικό δελτίο', hp: 'upcoming', hpast: 'past' },
};
const PCSS = `.pgdone{display:inline-flex;align-items:center;gap:7px;font-size:12px;font-weight:800;padding:4px 11px 4px 9px;border-radius:999px;background:#eee;color:#444}.pgdone::before{content:"";width:8px;height:8px;border-radius:50%;background:currentColor}
.pgtags .tag{margin:0}.pgpl{font-weight:700;opacity:.7;margin:-6px 0 14px}.pgtut{font-size:15px;margin:0 0 22px}
.pggal{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}.pggal .igimg{display:block;aspect-ratio:3/4;border-radius:14px;overflow:hidden;background:#eee;cursor:zoom-in}.pggal img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}.pggal .igimg:hover img{transform:scale(1.04)}
.pggal h2{grid-column:1/-1;margin:0 0 6px;font-size:clamp(22px,2.6vw,30px)}
@media(max-width:820px){.pggal{grid-template-columns:repeat(2,minmax(0,1fr))}}`;
const past = WD.tr.map((w, i) => ({ w, i })).filter(x => x.w.u);
const pastIds = past.map(x => x.w.u);
for (const l of LANGS) {
  const { html, js, R } = data[l];
  const u = UIP[l], T = WT[l];
  for (const { i } of past) {
    const w = WD[l][i]; const id = w.u;
    const back = (w.type === 'kamp' ? wsPath[l].kamp : wsPath[l].atolye);
    const img = w.img ? `/img/${w.img}.jpg` : '';
    const title = `${w.t} — NO Tiyatro`;
    const desc = String(w.p || w.t).replace(/\*\*/g, '');
    const url = `${B}${pre(l)}program/${id}/`;
    const tags = `<span class="pgdone">${esc(u.done)}</span>` + (w.tags || []).map(g => `<span class="tag">${esc(g)}</span>`).join('');
    const gal = (w.gal || []);
    const galH = gal.length ? `<section class="band pgbody"><div class="wrap"><div class="pggal"><h2>${esc(T.photos)}</h2>${gal.map(g => `<a class="igimg" href="/img/${g}.jpg" data-full="/img/${g}.jpg"><img src="/img/${g}.jpg" alt="${esc(w.t)}" loading="lazy" width="700" height="933"></a>`).join('')}</div></div></section>` : '';
    const main = `<main id="prog" data-id="">
<section class="band pg">
  <div class="wrap">
    <a class="pgback" href="${back}#${u.hpast}">← ${esc(w.type === 'kamp' ? u.camp : u.ws)}</a>
    <div class="pghead">
      ${img ? `<div class="pgimg"><a class="igimg" href="${img}" data-full="${img}"><img src="${img}" alt="${esc(w.t)}" width="1200" height="900"></a></div>` : ''}
      <div class="pgtxt">
        <div class="pgtags">${tags}</div>
        <h1>${esc(w.t)}</h1>
        <p class="pgwhen">${esc(w.d)}</p>
        ${w.pl ? `<p class="pgpl">${esc(w.pl)}</p>` : ''}
        <p class="pglead">${esc(desc)}</p>
        ${w.tut ? `<p class="pgtut"><b>${esc(T.tut)}:</b> ${esc(w.tut)}</p>` : ''}
      </div>
    </div>
  </div>
</section>
${galH}
<section class="band pgbody"><div class="wrap">
  <div class="pgcta"><h2>${esc(u.ctah)}</h2><div class="pgacts"><a class="btn solid" href="${back}#${u.hp}">${esc(u.ctab)}</a><a class="btn ghost" href="${pre(l)}#bulten">${esc(u.nl)}</a></div></div>
</div></section>
</main>`;
    let h = html.slice(0, js[0]) + html.slice(js[1] + 9);
    h = h.replace(/<main>[\s\S]*<\/main>/, main);
    h = h.replace(/<!--seo-->[\s\S]*?<!--\/seo-->/, '');
    h = h.replace(/<meta name="google-site-verification"[^>]*>/, '');
    h = h.replace(/<head>/, `<head><base href="${pre(l)}">`);
    h = h.replace(/<title>[^<]*<\/title>/, `<title>${esc(title)}</title>`);
    h = h.replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(desc.slice(0, 300))}">`);
    const alts = LANGS.map(x => `<link rel="alternate" hreflang="${x}" href="${B}${pre(x)}program/${id}/">`).join('') + `<link rel="alternate" hreflang="x-default" href="${B}/en/program/${id}/">`;
    const og = `<meta property="og:type" content="website"><meta property="og:site_name" content="NO Tiyatro"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc.slice(0, 300))}"><meta property="og:url" content="${url}"><meta property="og:image" content="${B}${img || '/img/og.jpg'}"><meta property="og:locale" content="${LOC[l]}"><meta name="twitter:card" content="summary_large_image">`;
    h = h.replace('</head>', `<link rel="canonical" href="${url}">${alts}${og}<style id="pg-css">${CSS}${PCSS}</style>${eventLD(w, l, url, img, desc, '')}</head>`);
    h = h.replace('</body>', `<script id="pg-js">${PJS(R.L)}</script></body>`);
    const dir = `${ROOT}${pre(l)}program/${id}`;
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(`${dir}/index.html`, h);
    n++;
  }
}
// sitemap'e ekle
const sm = `${ROOT}/sitemap.xml`;
if (fs.existsSync(sm)) {
  let x = fs.readFileSync(sm, 'utf8').replace(/<url><loc>[^<]*\/program\/[\s\S]*?<\/url>\n?/g, '');
  const today = new Date().toISOString().slice(0, 10);
  const add = ids.concat(pastIds).flatMap(id => LANGS.map(l => `<url><loc>${B}${pre(l)}program/${id}/</loc><lastmod>${today}</lastmod>${LANGS.map(x => `<xhtml:link rel="alternate" hreflang="${x}" href="${B}${pre(x)}program/${id}/"/>`).join('')}<priority>0.9</priority></url>`)).join('\n');
  x = x.replace('</urlset>', add + '\n</urlset>');
  fs.writeFileSync(sm, x);
}
console.log('program pages:', n);


function PJS(L) {
  return `(()=>{const L=${JSON.stringify({ st_open: L.st_open, st_few: L.st_few, st_left: L.st_left, st_full: L.st_full, st_closed: L.st_closed, st_pre: L.st_pre, ap_pre: L.ap_pre })};
const h=document.getElementById('top'),m=document.getElementById('menu');if(h&&m){m.addEventListener('click',()=>{const o=h.classList.toggle('open');m.setAttribute('aria-expanded',o)})}
const pe=document.getElementById('prog'),id=pe&&pe.dataset.id;
if(id)fetch('/api/status').then(r=>r.ok?r.json():{}).then(st=>{const x=st[id];if(!x)return;document.querySelectorAll('.stb[data-st]').forEach(b=>{b.className='stb '+x.state;b.hidden=false;b.textContent=x.state==='few'?(x.left?L.st_left.replace('{n}',x.left):L.st_few):L['st_'+x.state]});
document.querySelectorAll('.pgap').forEach(a=>{if(x.state==='pre'&&L.ap_pre)a.textContent=L.ap_pre;if(x.state==='full'||x.state==='closed'){const s=document.createElement('span');s.className='btn solid dis';s.setAttribute('aria-disabled','true');s.textContent=L['st_'+x.state];a.replaceWith(s)}})}).catch(()=>{});
const lb=document.createElement('div');lb.className='pglb';lb.hidden=true;lb.innerHTML='<button type="button" aria-label="×">×</button><img alt="">';document.body.appendChild(lb);
document.addEventListener('click',e=>{const y=e.target.closest('.ytl');if(y){const f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/'+encodeURIComponent(y.dataset.v)+'?rel=0&autoplay=1';f.title=y.getAttribute('aria-label').replace(/^▶ /,'');f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;const d=document.createElement('div');d.className='ivid';d.appendChild(f);y.replaceWith(d);return}const g=e.target.closest('.igimg');if(g){e.preventDefault();lb.querySelector('img').src=g.dataset.full||g.querySelector('img').src;lb.hidden=false;return}if(!lb.hidden&&(e.target===lb||e.target.tagName==='BUTTON'))lb.hidden=true});
addEventListener('keydown',e=>{if(e.key==='Escape')lb.hidden=true});})()`;
}
