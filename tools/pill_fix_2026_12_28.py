# Mobil başlıkta "Vajra" ve "Oyuncular Gelmedi" butonlarının sıkışıp yazının kesilmesini önler (28.12.2026).
# Butonlar asla daralmaz. Telefonda yazı büyük olduğu için yer yetmezse Vajra butonu başlıktan gizlenir (menüde durur).
import pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
NEW=('<style id="pill-fix">@media(max-width:600px){header .portals{min-width:0;overflow:hidden;padding:2px 0}'
 'header .portals>.btn{flex:0 0 auto!important;min-width:max-content!important;white-space:nowrap!important}'
 'header .portals.fit0>.btn{padding:0 6px!important}header .portals.fit1>.btn.ghost{display:none!important}}</style>'
 '<script id="pill-fit">(()=>{const f=()=>{const p=document.querySelector("header .portals");if(!p)return;p.classList.remove("fit0","fit1");if(innerWidth>600)return;'
 'const o=()=>p.scrollWidth>p.clientWidth+1;if(o())p.classList.add("fit0");if(o())p.classList.add("fit1")};addEventListener("DOMContentLoaded",f);addEventListener("load",f);'
 'addEventListener("resize",f);if(document.fonts)document.fonts.ready.then(f)})()</script>')
n=0
for p in ROOT.rglob('*.html'):
    if 'node_modules' in p.parts: continue
    s=p.read_text(encoding='utf-8')
    if 'class="portals"' not in s or '</head>' not in s: continue
    s2=re.sub(r'<style id="pill-fix">.*?</style>(<script id="pill-fit">.*?</script>)?','',s,flags=re.S)
    s2=s2.replace('</head>',NEW+'</head>',1)
    if s2!=s: p.write_text(s2,encoding='utf-8'); n+=1
print(n)
