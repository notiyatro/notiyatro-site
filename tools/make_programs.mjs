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
    h = h.replace('</head>', `<link rel="canonical" href="${url}">${alts}${og}<style id="pg-css">${CSS}</style></head>`);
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
  const add = ids.flatMap(id => LANGS.map(l => `<url><loc>${B}${pre(l)}program/${id}/</loc><lastmod>${today}</lastmod>${LANGS.map(x => `<xhtml:link rel="alternate" hreflang="${x}" href="${B}${pre(x)}program/${id}/"/>`).join('')}<priority>0.9</priority></url>`)).join('\n');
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
