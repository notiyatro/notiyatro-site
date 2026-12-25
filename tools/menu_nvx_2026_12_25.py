# Yeni menü (25.12.2026): "Menü" düğmesi tam ekran, siyah zeminli bir menü açar.
# Büyük satırlar: Eğitimler (Atölyeler, Kamplar, Yurt Dışı Eğitim) ve Prodüksiyonlar; sağda kırmızı
# "Bir atölye hediye et" kartı ve küçük bağlantılar. Bağlantılar ve adlar sayfanın kendi nav.main'inden okunur,
# böylece 8 dilde de doğru adreslere gider. Satır içi eski menü gizlenir. İdempotent: blokları yeniden yazar.
import re, json, pathlib, sys
R = pathlib.Path('/home/claude/notiyatro-site')
EDU = json.load(open('/tmp/edu.json'))
T = {l: {'k': EDU[l][0], 'd': list(EDU[l][1])} for l in EDU}
EXTRA = {
 'tr': ("NO Yapım'ın tiyatro ve film yapımları", 'Sevdiğine sahneyi armağan et', 'Kapat', 'Yapım'),
 'en': ('Theatre and film by NO Yapım', 'Give someone the stage', 'Close', 'Production'),
 'de': ('Theater- und Filmproduktionen von NO Yapım', 'Verschenke die Bühne', 'Schließen', 'Produktion'),
 'ru': ('Театральные и кинопостановки NO Yapım', 'Подарите сцену', 'Закрыть', 'Продюсирование'),
 'fr': ('Théâtre et cinéma produits par NO Yapım', 'Offrez la scène', 'Fermer', 'Production'),
 'es': ('Teatro y cine producidos por NO Yapım', 'Regala el escenario', 'Cerrar', 'Producción'),
 'it': ('Teatro e cinema prodotti da NO Yapım', 'Regala il palcoscenico', 'Chiudi', 'Produzione'),
 'el': ('Θεατρικές και κινηματογραφικές παραγωγές της NO Yapım', 'Χάρισε τη σκηνή', 'Κλείσιμο', 'Παραγωγή'),
}
for l in T:
    T[l].update(p=EXTRA[l][0], g=EXTRA[l][1], c=EXTRA[l][2], pk=EXTRA[l][3])

CSS = r'''<style id="nvx-css">
nav.main{display:none!important}header .menu{display:inline-flex!important;align-items:center;gap:8px;margin-inline-start:6px;background:#E4452F!important;color:#fff!important;border:2px solid #E4452F!important;border-radius:999px!important;height:46px;padding:0 18px 0 16px!important;font:800 15px Gilroy,system-ui,sans-serif!important;cursor:pointer;width:auto!important}
header .menu::before{content:"";width:16px;height:10px;flex:none;background:linear-gradient(currentColor 0 0) top/100% 2px no-repeat,linear-gradient(currentColor 0 0) center/100% 2px no-repeat,linear-gradient(currentColor 0 0) bottom center/100% 2px no-repeat}
header .menu:hover{background:#000!important;border-color:#000!important;color:#fff!important}header .menu:hover::before{background:linear-gradient(#fff 0 0) top/100% 2px no-repeat,linear-gradient(#fff 0 0) center/100% 2px no-repeat,linear-gradient(#fff 0 0) bottom center/100% 2px no-repeat}
#nvx{position:fixed;inset:0;z-index:2147483000;background:#fff;color:#000;display:none;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}
#nvx.on{display:block;animation:nvxin .35s cubic-bezier(.2,.7,.2,1)}@keyframes nvxin{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0 0 0 0)}}
html.nvx-lock,html.nvx-lock body{overflow:hidden!important}
#nvx .nvt{display:flex;align-items:center;justify-content:space-between;gap:16px;max-width:1240px;margin:0 auto;padding:14px max(5vw,18px)}
#nvx .nvt .logo{color:#000;display:inline-flex}#nvx .nvt{border-bottom:1px solid rgba(0,0,0,.08)}
#nvx .nvc{appearance:none;display:inline-flex;align-items:center;gap:10px;height:44px;padding:0 16px;border-radius:999px;border:2px solid #000;background:none;color:#000;font:800 14px Gilroy,system-ui,sans-serif;cursor:pointer}
#nvx .nvc:hover{background:#000;color:#fff}#nvx .nvc span{font-size:20px;line-height:1}
#nvx .nvw{max-width:1240px;margin:0 auto;padding:8px max(5vw,18px) 48px;display:grid;grid-template-columns:minmax(0,1.6fr) minmax(280px,1fr);gap:48px;align-items:start}
#nvx .nvk{display:flex;align-items:center;gap:12px;margin:18px 0 6px;font:800 12px Gilroy,system-ui,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:#E4452F}
#nvx .nvk::after{content:"";flex:1;height:1px;background:rgba(0,0,0,.12)}
#nvx .nvr{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:6px 18px;padding:14px 0;border-bottom:1px solid rgba(0,0,0,.1);text-decoration:none;color:inherit;opacity:0;transform:translateY(14px)}
#nvx.on .nvr{animation:nvxr .5s cubic-bezier(.2,.7,.2,1) forwards}
#nvx.on .nvr:nth-of-type(1){animation-delay:.08s}#nvx.on .nvr:nth-of-type(2){animation-delay:.14s}#nvx.on .nvr:nth-of-type(3){animation-delay:.2s}#nvx.on .nvp .nvr{animation-delay:.26s}
@keyframes nvxr{to{opacity:1;transform:none}}
#nvx .nvr i{font:800 14px Gilroy,system-ui,sans-serif;font-style:normal;color:#E4452F;align-self:start;padding-top:.9em}
#nvx .nvr b{display:block;font-family:"Trim Web",Gilroy,system-ui,sans-serif!important;font-weight:700;font-size:clamp(38px,6.2vw,88px);line-height:.95;letter-spacing:-.02em;transition:color .2s,transform .25s}
#nvx .nvr small{display:block;margin-top:8px;font:600 15px/1.35 Gilroy,system-ui,sans-serif;color:#666}
#nvx .nvr em{font-style:normal;font-size:clamp(26px,3vw,40px);color:#E4452F;opacity:0;transform:translateX(-14px);transition:opacity .2s,transform .25s}
#nvx .nvr:hover b,#nvx .nvr:focus-visible b{color:#E4452F;transform:translateX(10px)}#nvx .nvr:hover em,#nvx .nvr:focus-visible em{opacity:1;transform:none}
:lang(ru) #nvx .nvr b,:lang(el) #nvx .nvr b{font-family:Gilroy,system-ui,sans-serif!important;font-weight:800}
#nvx .nvs{display:flex;flex-direction:column;gap:18px;padding-top:44px}
#nvx .nvg{position:relative;display:block;overflow:hidden;background:#E4452F;color:#fff;border-radius:22px;padding:24px 24px 26px;text-decoration:none;transition:transform .25s}
#nvx .nvg:hover{transform:translateY(-3px) rotate(-.6deg)}
#nvx .nvg b{display:block;font-family:"Trim Web",Gilroy,system-ui,sans-serif!important;font-weight:700;font-size:30px;line-height:1.02;letter-spacing:-.01em;padding-right:44px}
#nvx .nvg small{display:block;margin-top:10px;font:700 14px Gilroy,system-ui,sans-serif;opacity:.9}
#nvx .nvg::after{content:"→";position:absolute;right:20px;top:20px;width:38px;height:38px;border-radius:50%;background:#fff;color:#E4452F;display:grid;place-items:center;font:800 20px Gilroy,system-ui,sans-serif}
#nvx .nvg svg{position:absolute;right:-18px;bottom:-22px;width:120px;height:120px;opacity:.22;color:#000}
#nvx .nvl{display:flex;flex-direction:column;border-top:1px solid rgba(0,0,0,.1)}
#nvx .nvl a{display:flex;justify-content:space-between;align-items:center;padding:13px 2px;border-bottom:1px solid rgba(0,0,0,.1);color:#000;text-decoration:none;font:700 17px Gilroy,system-ui,sans-serif}
#nvx .nvl a::after{content:"↗";color:rgba(0,0,0,.35);transition:color .2s,transform .2s}#nvx .nvl a:hover{color:#E4452F}#nvx .nvl a:hover::after{color:#E4452F;transform:translate(2px,-2px)}
#nvx a:focus-visible,#nvx button:focus-visible{outline:3px solid #E4452F;outline-offset:3px}
@media(max-width:860px){#nvx .nvw{grid-template-columns:1fr;gap:8px;padding-bottom:36px}#nvx .nvs{padding-top:22px}#nvx .nvr{padding:12px 0;gap:4px 12px}#nvx .nvr small{font-size:13.5px;margin-top:6px}#nvx .nvr em{opacity:1;transform:none;font-size:24px}#nvx .nvg b{font-size:26px}#nvx .nvt{padding:12px max(5vw,18px)}}
.portals .btn.ogb{flex-shrink:0!important;white-space:nowrap!important}@media(max-width:600px){header .menu{font-size:0!important;gap:0!important;line-height:0;width:46px!important;height:46px;box-shadow:0 5px 14px rgba(228,69,47,.35);padding:0!important;justify-content:center}header .menu::before{width:18px;height:12px}}@media(max-width:380px){header .bar{gap:6px!important}header .logo .mark{width:46px!important;height:auto!important}.portals{gap:4px!important}.portals .btn{padding:0 8px!important;font-size:11.5px!important;min-height:36px!important}header .menu{width:40px!important;height:40px}}@media(max-width:340px){.portals .btn.ghost{display:none!important}}
@media(prefers-reduced-motion:reduce){#nvx.on,#nvx.on .nvr{animation:none;opacity:1;transform:none}#nvx .nvr b,#nvx .nvg{transition:none}}
.nvq{display:none}@media(min-width:1240px){.nvq{display:flex;align-items:center;gap:2px;margin-inline-start:auto}.nvq a{position:relative;padding:8px 12px;border-radius:999px;color:#000;text-decoration:none;font-family:"Trim Web",Gilroy,system-ui,sans-serif!important;font-weight:700;font-size:21px;line-height:1;letter-spacing:-.01em;white-space:nowrap;transition:background .15s,color .15s}.nvq a{flex-shrink:0;white-space:nowrap}.nvq.sm a{font-size:18px;padding:8px 9px}.nvq.off{display:none!important}.nvq a:hover{background:#F3EFD8;color:#E4452F}:lang(ru) .nvq a,:lang(el) .nvq a{font-family:Gilroy,system-ui,sans-serif!important;font-weight:800;font-size:17px}.nvq a[aria-current]::after{content:"";position:absolute;left:12px;right:12px;bottom:1px;height:2px;background:#E4452F;border-radius:2px}header .hright{margin-left:14px!important}header .menu{height:50px;padding:0 24px 0 20px!important;font-size:16px!important;gap:10px!important;box-shadow:0 8px 22px rgba(228,69,47,.35)}header .menu::before{width:18px;height:12px}}
@media(min-width:601px){header .langs>summary{min-height:44px!important;min-width:0!important;padding:0 13px 0 11px!important;border:2px solid #000;font-size:14px!important;gap:7px;background:#fff}header .langs>summary::before{content:"";width:16px;height:16px;flex:none;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='2'%3E%3Ccircle cx='12' cy='12' r='9.5'/%3E%3Cpath d='M2.5 12h19M12 2.5c3 3.2 3 15.8 0 19M12 2.5c-3 3.2-3 15.8 0 19'/%3E%3C/svg%3E") center/contain no-repeat}header .langs>summary:hover,header .langs[open]>summary{background:#000!important;color:#fff}header .langs>summary:hover::before,header .langs[open]>summary::before{filter:invert(1)}}
@media(min-width:861px){header .portals{gap:8px!important}header .portals .btn{min-height:46px!important;height:46px;padding:0 18px!important;border-width:2px!important;font-family:"Trim Web",Gilroy,system-ui,sans-serif!important;font-weight:700!important;font-size:17px!important;letter-spacing:-.005em;line-height:1}:lang(ru) header .portals .btn,:lang(el) header .portals .btn{font-size:16px!important}}
</style>'''

JS = r'''<script id="nvx-js">(()=>{const T=__T__;const h=document.querySelector("header"),nav=h&&h.querySelector("nav.main"),btn=h&&h.querySelector("#menu");if(!nav||!btn)return;
const L=(document.documentElement.lang||"tr").slice(0,2),t=T[L]||T.en,esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]));
const own=a=>{const n=[...a.childNodes].find(x=>x.nodeType===3&&x.textContent.trim());return ((n?n.textContent:a.textContent)||"").replace(/\s+/g," ").trim()},as=[...nav.querySelectorAll("a")].filter(a=>own(a)!==t.k),txt=own,pick=f=>as.find(f),hr=a=>a.getAttribute("href")||"";
const ws=pick(a=>/(atolyeler|workshops)\/?$/.test(hr(a))),cp=pick(a=>/(kamplar|camps)\/?$/.test(hr(a))),ab=pick(a=>/(yurt-disi-egitim|study-abroad)\/?$/.test(hr(a))),pr=pick(a=>/produksiyonlar/.test(hr(a))),
ps=pick(a=>/#pass$/.test(hr(a))),ce=pick(a=>/#sertifika$/.test(hr(a))),su=pick(a=>a.classList.contains("ftsup")),gi=pick(a=>a.classList.contains("nvgift")),abt=pick(a=>a.classList.contains("nvab")),
ct=pick(a=>/(iletisim|contact)\/?$/.test(hr(a)));
const row=(a,n,d)=>a?`<a class="nvr" href="${esc(hr(a))}"><i>${n}</i><span><b>${esc(txt(a))}</b><small>${esc(d)}</small></span><em aria-hidden="true">→</em></a>`:"";
const sm=[ps,ce,su,abt,ct].filter(Boolean).map(a=>`<a href="${esc(hr(a))}">${esc(txt(a))}</a>`).join("");
const gift=gi?`<a class="nvg" href="${esc(hr(gi))}"><b>${esc(txt(gi))}</b><small>${esc(t.g)}</small><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="8" width="18" height="13" rx="1.5"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S9 8 12 8Zm0 0c2-4 6-4 6-1.5S15 8 12 8Z"/></svg></a>`:"";
const lg=h.querySelector(".logo");const o=document.createElement("div");o.id="nvx";o.setAttribute("role","dialog");o.setAttribute("aria-modal","true");o.setAttribute("aria-label",btn.textContent.trim()||"Menu");
o.innerHTML=`<div class="nvt">${lg?lg.outerHTML:""}<button class="nvc" type="button">${esc(t.c)} <span aria-hidden="true">×</span></button></div><div class="nvw"><div><div class="nvk">${esc(t.k)}</div>${row(ws,"01",t.d[0])}${row(cp,"02",t.d[1])}${row(ab,"03",t.d[2])}<div class="nvp"><div class="nvk">${esc(t.pk)}</div>${row(pr,"04",t.p)}</div></div><div class="nvs">${gift}<div class="nvl">${sm}</div></div></div>`;
document.body.appendChild(o);const D=document.documentElement;const pt=h.querySelector(".portals");if(pt&&!h.querySelector(".nvq")){const q=document.createElement("nav");q.className="nvq";q.setAttribute("aria-label",t.k);const here=location.pathname;q.innerHTML=[ws,cp,ab,pr].filter(Boolean).map(a=>{const u=new URL(hr(a),location.href).pathname;return`<a href="${esc(hr(a))}"${u===here?' aria-current="page"':""}>${esc(txt(a))}</a>`}).join("");pt.after(q);const bar=q.parentElement,bad=()=>{const k=[...bar.children].filter(e=>e.offsetWidth&&getComputedStyle(e).display!=="none"&&getComputedStyle(e).position!=="absolute");for(let n=1;n<k.length;n++)if(k[n-1].getBoundingClientRect().right>k[n].getBoundingClientRect().left-6)return true;return bar.scrollWidth>bar.clientWidth+1||[...bar.querySelectorAll("a,summary,button")].some(e=>e.offsetWidth&&!e.closest(".langm")&&e.scrollWidth>e.clientWidth+1)};const fq=()=>{q.classList.remove("sm","off");if(getComputedStyle(q).display==="none")return;if(!bad())return;q.classList.add("sm");if(!bad())return;q.classList.add("off")};let tq;addEventListener("resize",()=>{clearTimeout(tq);tq=setTimeout(fq,80)});fq();document.fonts&&document.fonts.ready.then(fq);setTimeout(fq,500)}
const open=()=>{o.classList.add("on");D.classList.add("nvx-lock");btn.setAttribute("aria-expanded","true");setTimeout(()=>{const f=o.querySelector(".nvc");f&&f.focus({preventScroll:true})},30)};
const close=()=>{if(!o.classList.contains("on"))return;o.classList.remove("on");D.classList.remove("nvx-lock");btn.setAttribute("aria-expanded","false");h.classList.remove("open");btn.focus({preventScroll:true})};
document.addEventListener("click",e=>{if(e.target.closest&&e.target.closest("#menu")){e.preventDefault();e.stopImmediatePropagation();open()}},true);
o.addEventListener("click",e=>{if(e.target.closest(".nvc"))return close();const a=e.target.closest("a");if(a){const u=new URL(a.href,location.href);if(u.pathname===location.pathname&&u.hash)close()}});
addEventListener("keydown",e=>{if(e.key==="Escape")close()});addEventListener("pageshow",()=>{o.classList.remove("on");D.classList.remove("nvx-lock")})})()</script>'''
JS = JS.replace('__T__', json.dumps(T, ensure_ascii=False))

c = 0
for p in R.rglob('*.html'):
    rel = p.relative_to(R).parts
    if '.git' in rel or 'arsiv' in rel or rel[0] in ('yonetim', 'oyuncular-gelmedi'): continue
    s = p.read_text()
    if '<nav class="main"' not in s or 'id="menu"' not in s: continue
    o = s
    s = re.sub(r'<style id="nvx-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="nvx-js">.*?</script>', '', s, flags=re.S)
    s = s.replace('</head>', CSS + '</head>', 1)
    i = s.rfind('</body>')
    s = s[:i] + JS + s[i:]
    if s != o: p.write_text(s); c += 1
print('pages', c)
