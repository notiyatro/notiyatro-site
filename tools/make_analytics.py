"""Ziyaretçi sayacı: tüm sayfalara küçük, çerezsiz bir sayaç betiği ekler ve yönetim paneline
"Ziyaretçiler" sekmesini yerleştirir. Tekrar çalıştırılabilir (önce eski eklemeleri siler)."""
import re
from pathlib import Path
import os
ROOT = Path(os.environ.get('NA_ROOT', '/home/claude/notiyatro'))

# Sayfa açılışı + başvuru/ödeme olayları. Paneli açan tarayıcı (no-me) sayılmaz.
SITE_JS = ('<script id="na-js">(()=>{try{if(!sessionStorage.getItem("no-land"))sessionStorage.setItem("no-land",JSON.stringify({r:document.referrer.slice(0,300),q:location.search.slice(0,200),p:location.pathname.slice(0,90)}))}catch(_){}'
  'try{if(/[?&]nome=1/.test(location.search)){localStorage.setItem("no-me","1");history.replaceState(null,"",location.pathname+location.hash)}}catch(_){}'
  'try{if(localStorage.getItem("no-me")||navigator.webdriver)return}catch(_){}'
  'const U="/api/hit",B=()=>({p:location.pathname,l:(document.documentElement.lang||"").slice(0,2),w:screen.width}),'
  'S=o=>{try{const j=JSON.stringify(o);if(!(navigator.sendBeacon&&navigator.sendBeacon(U,new Blob([j],{type:"text/plain"}))))fetch(U,{method:"POST",body:j,keepalive:true})}catch(_){}};'
  'S(Object.assign(B(),{t:"pv",r:document.referrer,q:location.search.slice(0,200)}));'
  'const o=window.noTrack;window.noTrack=(n,p)=>{if(!(n==="apply"&&p&&p.dup))S(Object.assign(B(),{t:"ev",e:n}));if(o)return o(n,p)}})()</script>')
SITE_RX = re.compile(r'<script id="na-js">.*?</script>', re.S)

PANEL_TAB = '<button class="tab" role="tab" data-v="vis" aria-selected="false">Ziyaretçiler <span class="n" id="n-vis"></span></button>'
PANEL_VIEW = '''<div id="v-vis" hidden>
  <div class="adm-bar"><select id="vdays" aria-label="Dönem"><option value="1">Bugün</option><option value="7" selected>Son 7 gün</option><option value="30">Son 30 gün</option><option value="90">Son 90 gün</option></select><button type="button" id="vref">Yenile</button><span class="vnote">Çerezsiz sayım · kişisel veri tutulmaz · panelin açık olduğu tarayıcı sayılmaz</span></div>
  <p class="vnote" style="margin:10px 0 0">Ekibin ziyaretleri sayılmaz: paneli açan tarayıcı kendiliğinden hariç tutulur. Telefonda ya da başka bir tarayıcıda siteyi geziyorsan, o tarayıcıda bir kez <b>notiyatro.com/?nome=1</b> adresini aç; o tarayıcı da artık sayılmaz.</p>
  <div id="vbox"><p class="vnote">Yükleniyor…</p></div>
</div>'''
PANEL_CSS = ('<style id="na-css">.adm-tabs{flex-wrap:wrap!important;overflow:visible!important;row-gap:2px}#v-vis .vnote{font-size:12px;color:#777;margin-left:8px}'
  '#v-vis .vk{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:14px 0}'
  '#v-vis .vk div{background:#fff;border-radius:14px;padding:14px 16px}#v-vis .vk b{display:block;font:700 30px/1.1 "Trim Web",Gilroy,sans-serif}#v-vis .vk span{font-size:13px;color:#555}'
  '#v-vis .vk .live b{color:#E4452F}#v-vis .vk .live b:before{content:"";display:inline-block;width:10px;height:10px;border-radius:50%;background:#E4452F;margin-right:8px;vertical-align:middle;animation:vpl 1.6s infinite}'
  '@keyframes vpl{50%{opacity:.25}}#v-vis .vg{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}'
  '#v-vis .vc{background:#fff;border-radius:14px;padding:14px 16px}#v-vis .vc h4{margin:0 0 10px;font:700 16px "Trim Web",Gilroy,sans-serif}'
  '#v-vis .vr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;font-size:13px;padding:4px 0;position:relative}#v-vis .vr i{position:absolute;left:0;bottom:0;height:3px;background:#E4452F;border-radius:2px;opacity:.75}'
  '#v-vis .vr span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#v-vis .vbars{display:flex;align-items:flex-end;gap:3px;height:120px;margin-top:6px}'
  '#v-vis .vbars div{flex:1;background:#E4452F;border-radius:4px 4px 0 0;min-height:2px;position:relative}#v-vis .vbars div:hover:after{content:attr(data-t);position:absolute;bottom:100%;left:50%;transform:translateX(-50%);background:#000;color:#fff;font-size:11px;padding:3px 6px;border-radius:6px;white-space:nowrap}'
  '#v-vis .vx{display:flex;justify-content:space-between;font-size:11px;color:#777;margin-top:4px}</style>')
PANEL_JS = r'''<script id="na-adm">(()=>{try{localStorage.setItem("no-me","1")}catch(_){}
const $=i=>document.getElementById(i),E=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const SRC={instagram:"Instagram",google:"Google","google-ads":"Google Ads",direct:"Doğrudan / link",whatsapp:"WhatsApp",facebook:"Facebook",youtube:"YouTube",x:"X (Twitter)",linkedin:"LinkedIn",bing:"Bing",yandex:"Yandex",tiktok:"TikTok"};
const DEV={m:"Mobil",d:"Masaüstü",t:"Tablet"},LANG={tr:"Türkçe",en:"İngilizce",de:"Almanca",ru:"Rusça",fr:"Fransızca",es:"İspanyolca",it:"İtalyanca",el:"Yunanca"};
const CC={TR:"Türkiye",DE:"Almanya",GB:"Birleşik Krallık",US:"ABD",NL:"Hollanda",FR:"Fransa",RU:"Rusya",GR:"Yunanistan",AZ:"Azerbaycan",CY:"Kıbrıs",AT:"Avusturya",CH:"İsviçre",BE:"Belçika",IT:"İtalya",ES:"İspanya",UA:"Ukrayna",IE:"İrlanda",SE:"İsveç",CZ:"Çekya"};
const PG=p=>{const m={"/":"Ana sayfa","/en/":"Ana sayfa (EN)","/hediye/":"Hediyeler","/iletisim/":"İletişim","/produksiyonlar/":"Prodüksiyonlar","/basvuru/":"Başvuru formu","/hakkimizda/":"Hakkımızda","/uyelik/":"Üyelik","/kamplar/":"Kamplar","/atolyeler/":"Atölyeler","/yurt-disi-egitim/":"Yurt dışı eğitim"};return m[p]||p};
const api=u=>{let pw="";try{pw=sessionStorage.getItem("no_adm")||""}catch(_){}return fetch(u,{headers:{Authorization:"Bearer "+pw}})};
const list=(t,rows,lab)=>{const mx=Math.max(1,...rows.map(r=>r[1]));return `<div class="vc"><h4>${t}</h4>${rows.length?rows.map(([k,n])=>`<div class="vr"><span title="${E(k)}">${E(lab?lab(k):k)}</span><b>${n}</b><i style="width:${Math.round(n/mx*100)}%"></i></div>`).join(""):'<p class="vnote">Henüz veri yok</p>'}</div>`};
let T=null;
async function load(){const box=$("vbox");try{const r=await api("/api/admin/analytics?days="+$("vdays").value);if(!r.ok){box.innerHTML='<p class="vnote">Veriler alınamadı ('+r.status+').</p>';return}const d=await r.json();
$("n-vis").textContent=d.live.n||"";const f=d.funnel||{},mx=Math.max(1,...d.daily.map(x=>x.uv)),hm=Math.max(1,...d.hours);
const fr=[["Siteye giren",f.visitors],["Program sayfası açan",f.program],["Başvuru formunu açan",f.apply],["Başvuru gönderen",f.applied],["Ödeme sayfasına gelen",f.pay],["Ödeme yapan",f.paid]].map(([k,n])=>[k,n||0]);
box.innerHTML=`<div class="vk"><div class="live"><b>${d.live.n}</b><span>Şu an sitede (son 5 dk)</span></div><div><b>${d.total.uv.toLocaleString("tr")}</b><span>Ziyaretçi</span></div><div><b>${d.total.pv.toLocaleString("tr")}</b><span>Sayfa görüntüleme</span></div><div><b>${d.total.uv?(d.total.pv/d.total.uv).toFixed(1):0}</b><span>Kişi başı sayfa</span></div><div><b>%${d.total.bounce}</b><span>Tek sayfa bakıp çıkan</span></div></div>
<div class="vg">${d.daily.length>1?`<div class="vc" style="grid-column:1/-1"><h4>Günlük ziyaretçi</h4><div class="vbars">${d.daily.map(x=>`<div style="height:${Math.round(x.uv/mx*100)}%" data-t="${x.day.slice(8)}.${x.day.slice(5,7)} · ${x.uv} kişi · ${x.pv} sayfa"></div>`).join("")}</div><div class="vx"><span>${d.daily[0].day.split("-").reverse().join(".")}</span><span>${d.today.split("-").reverse().join(".")}</span></div></div>`:""}
${d.live.n?list("Şu an bakılan sayfalar",d.live.pages,PG):""}
${list("Nereden geldiler",d.sources,k=>SRC[k]||k)}${list("En çok bakılan sayfalar",d.pages,PG)}${list("Başvuru ve ödeme hunisi",fr)}
<div class="vc"><h4>Saatlere göre (TSİ)</h4><div class="vbars">${d.hours.map((n,i)=>`<div style="height:${Math.round(n/hm*100)}%" data-t="${String(i).padStart(2,"0")}:00 · ${n}"></div>`).join("")}</div><div class="vx"><span>00</span><span>06</span><span>12</span><span>18</span><span>23</span></div></div>
${list("Şehir",d.cities)}${list("Ülke",d.countries,k=>CC[k]||k)}${list("Cihaz",d.devices,k=>DEV[k]||k)}${list("Site dili",d.langs,k=>LANG[k]||k)}</div>`}catch(e){box.innerHTML='<p class="vnote">Veriler alınamadı.</p>'}}
document.querySelectorAll(".adm-tabs .tab").forEach(t=>t.addEventListener("click",()=>{const on=t.dataset.v==="vis";$("v-vis").hidden=!on;clearInterval(T);if(on){load();T=setInterval(load,60000)}}));
$("vdays").addEventListener("change",load);$("vref").addEventListener("click",load);
setTimeout(()=>api("/api/admin/analytics?days=1").then(r=>r.ok&&r.json()).then(d=>{if(d)$("n-vis").textContent=d.live.n||""}).catch(()=>{}),1500)})()</script>'''


# "Beni hatırla": şifre değil, sunucunun verdiği 30 günlük imzalı oturum jetonu bu tarayıcıda saklanır.
KEEP_HEAD = ('<script id="keep-head">try{if(!sessionStorage.getItem("no_adm")){const k=localStorage.getItem("no_adm_keep");'
  'if(k&&/^nt[12]\\./.test(k))sessionStorage.setItem("no_adm",k)}}catch(_){}</script>')
KEEP_JS = (r'''<script id="keep-js">(()=>{const $=i=>document.getElementById(i),P=$("panel"),L=$("login");if(!P||!L)return;
const drop=()=>{try{localStorage.removeItem("no_adm_keep")}catch(_){}};
const renew=()=>{let t="";try{t=sessionStorage.getItem("no_adm")||""}catch(_){}if(!t)return;
let rem=true;try{rem=localStorage.getItem("no_adm_rem")!=="0"}catch(_){}
fetch("/api/admin/session",{method:"POST",headers:{Authorization:"Bearer "+t}}).then(r=>r.ok?r.json():null).then(d=>{if(d&&d.token){try{sessionStorage.setItem("no_adm",d.token);if(rem)localStorage.setItem("no_adm_keep",d.token);else localStorage.removeItem("no_adm_keep")}catch(_){}}}).catch(()=>{})};
let was=P.hidden;new MutationObserver(()=>{if(was&&!P.hidden)renew();was=P.hidden;if(!L.hidden){let t="";try{t=sessionStorage.getItem("no_adm")||""}catch(_){}if(!t)drop()}}).observe(P,{attributes:true,attributeFilter:["hidden"]});
new MutationObserver(()=>{if(!L.hidden){let t="";try{t=sessionStorage.getItem("no_adm")||""}catch(_){}if(!t)drop()}}).observe(L,{attributes:true,attributeFilter:["hidden"]});
if(!P.hidden)renew();const o=$("out");o&&o.addEventListener("click",drop)})()</script>''')


# Panelin üst çubuğu: site menüsü yerine sade bir yönetim başlığı (logo + siteye dön).
ADM_HEADER = ('<header id="top" class="admhead"><div class="bar"><a class="logo" href="/" aria-label="NO Tiyatro ana sayfa">'
  '<svg class="mark" viewBox="0 0 342 165"><use href="#nstar"/></svg></a><span class="admtag">Yönetim paneli</span>'
  '<a class="btn ghost admsite" href="/?nome=1" target="_blank" rel="noopener">Siteyi aç ↗</a></div></header>')
ADM_HEAD_CSS = ('<style id="admhead-css">#top.admhead .bar{display:flex;align-items:center;gap:16px}#top.admhead .admtag{font:700 15px "Trim Web",Gilroy,sans-serif;'
  'color:#555;border-left:1.5px solid #000;padding-left:14px}#top.admhead .admsite{margin-left:auto;white-space:nowrap}'
  '#top.admhead nav,#top.admhead .portals,#top.admhead .langs,#top.admhead .menu{display:none!important}</style>')


def patch_panel():
    f = ROOT / 'yonetim' / 'index.html'
    s = f.read_text()
    s = re.sub(r'<style id="admhead-css">.*?</style>', '', s, flags=re.S)
    i = s.index('<header id="top"'); j = s.index('</header>', i) + len('</header>')
    s = s[:i] + ADM_HEADER + s[j:]
    s = s.replace('</head>', ADM_HEAD_CSS + '</head>', 1)
    s = re.sub(r'<button class="tab" role="tab" data-v="vis".*?</button>\s*', '', s, flags=re.S)
    s = re.sub(r'<div id="v-vis" hidden>.*?\n</div>\s*', '', s, flags=re.S)
    s = re.sub(r'<style id="na-css">.*?</style>|<script id="na-adm">.*?</script>|<script id="keep-(?:head|js)">.*?</script>', '', s, flags=re.S)
    wa = s.index('<button class="tab" role="tab" data-v="wa"')
    end = s.index('</button>', wa) + len('</button>')
    s = s[:end] + '\n        ' + PANEL_TAB + s[end:]
    i = s.index('<div id="v-apps">')
    s = s[:i] + PANEL_VIEW + '\n      ' + s[i:]
    s = s.replace('</head>', PANEL_CSS + KEEP_HEAD + '</head>', 1)
    j = s.rindex('</body>')
    s = s[:j] + PANEL_JS + KEEP_JS + s[j:]
    f.write_text(s)


def main():
    n = 0
    for f in ROOT.rglob('index.html'):
        rel = f.relative_to(ROOT).parts
        if rel and rel[0] in ('yonetim', 'tools', 'node_modules', '.git', 'netlify'): continue
        if 'arsiv' in rel: continue
        t = f.read_text()
        if '</body>' not in t: continue
        u = SITE_RX.sub('', t)
        k = u.rindex('</body>')
        u = u[:k] + SITE_JS + u[k:]
        if u != t: f.write_text(u)
        n += 1
    patch_panel()
    print('analytics: sayaç', n, 'sayfa · panel sekmesi eklendi')


if __name__ == '__main__':
    main()
