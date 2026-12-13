"""Yönetim paneli 2.0: solda menü, açılışta "Özet" ekranı, sade başlıklar ve başvuru kartlarında aşama çizgisi.
Mevcut panelin işlevleri (sekmeler, kartlar, düğmeler) olduğu gibi kalır; bu adım yalnızca düzeni ve görünümü
değiştirir ve Özet ekranını ekler. make_analytics.py'den sonra çalışır; tekrar çalıştırılabilir."""
import re
from pathlib import Path
F = Path('/home/claude/notiyatro/yonetim/index.html')

CSS = r'''<style id="a2-css">
@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-latin-600-normal.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212,U+FEFF,U+FFFD}@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-latin-ext-600-normal.woff2) format("woff2");unicode-range:U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}@font-face{font-family:"Caveat";font-weight:600;font-display:swap;src:url(/img/fonts/caveat-cyrillic-600-normal.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
body.a2in{background:#FBF9F1}
body:not(.a2in) #a2{display:none!important}
body:not(.a2in) main>.band>.wrap{max-width:480px!important}
body:not(.a2in) main h1{font-size:clamp(34px,5vw,48px)!important;margin-bottom:22px!important}
#login.adm-login{background:#fff;border:1px solid #ECE6CC;border-radius:20px;padding:26px 26px 22px;box-shadow:0 8px 30px rgba(0,0,0,.05);max-width:440px}
#login.adm-login input#pw{width:100%}
#login .rem{display:flex;align-items:center;gap:10px;margin:14px 0 18px;font:600 14px Gilroy,system-ui,sans-serif;cursor:pointer}
#login .rem input{width:18px;height:18px;accent-color:#E4452F;margin:0}
#login .btn{width:100%}
body.a2in main>.band{padding:0!important;background:none}
body.a2in main>.band>.wrap{max-width:none!important;padding:0!important;margin:0!important}
body.a2in .kick2,body.a2in main h1{display:none}
body.a2in #top.admhead{position:sticky;top:0;z-index:50;background:#fff}
body.a2in footer,body.a2in #nocb,body.a2in .wa-float,body.a2in #wa-fab{display:none!important}
body.a2in #top.admhead .bar{max-width:none!important;padding-left:24px!important;padding-right:24px!important}
body.a2in #out{display:none!important}
#a2{display:grid;grid-template-columns:248px minmax(0,1fr);min-height:calc(100vh - 72px)}
#a2side{background:#F3EFD8;color:#111;border-right:1px solid #E0DBBA;padding:22px 14px 24px;position:sticky;top:72px;height:calc(100vh - 72px);overflow:auto;display:flex;flex-direction:column}
#a2side .adm-tabs{display:flex!important;flex-direction:column!important;flex-wrap:nowrap!important;gap:2px!important;border:0!important;margin:0!important;overflow:visible!important}
#a2side .grp{font:800 11px Gilroy,system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#8a8466;margin:18px 10px 6px}
#a2side .grp:first-child{margin-top:0}
#a2side .tab{display:flex!important;align-items:center;gap:10px;width:100%;text-align:left;color:#1a1a1a!important;font:700 15px Gilroy,system-ui,sans-serif!important;padding:10px 12px!important;border:0!important;border-radius:10px;margin:0!important;background:none}
#a2side .tab:hover{background:#E0DBBA}
#a2side .tab[aria-selected="true"]{background:#E4452F;color:#fff!important}
#a2side .tab .n{margin-left:auto;background:#E4452F;color:#fff;border-radius:999px;font-size:11px;padding:2px 7px;min-width:20px;text-align:center}
#a2side .tab[aria-selected="true"] .n{background:#fff;color:#E4452F}
#a2side .tab .n:empty{display:none}
#a2side .ic{width:18px;height:18px;flex:none;opacity:.9}
#a2side .foot{margin-top:auto;padding-top:18px;border-top:1px solid #E0DBBA;display:flex;flex-direction:column;gap:4px}
#a2side .foot a,#a2side .foot button{all:unset;cursor:pointer;color:#555;font:700 14px Gilroy,system-ui,sans-serif;padding:8px 12px;border-radius:10px}
#a2side .foot a:hover,#a2side .foot button:hover{background:#E0DBBA;color:#000}
#a2main{padding:28px 34px 60px;min-width:0}
#a2head{display:flex;flex-direction:column;gap:2px;margin-bottom:20px}
#a2head h2{font:700 30px/1.05 "Trim Web",Gilroy,sans-serif;margin:10px 0 0}
#a2head p{margin:6px 0 0;color:#555;font-size:14px;max-width:760px}
#a2head .who{order:-1;line-height:1.05}
#a2head .who .g{display:block;font:600 34px/1 Caveat,cursive!important;color:#E4452F}
#a2head.big .who .g{font-size:clamp(44px,5vw,64px)!important}
#a2head .who .d{display:block;font:600 13px Gilroy,system-ui,sans-serif;color:#555;margin-top:6px}
#a2head.big h2{font-size:22px;color:#333;margin-top:18px}
#a2head .who .t{font-variant-numeric:tabular-nums;color:#111;font-weight:800}
body.a2in #panel>[id^="v-"]{background:#fff;border-radius:18px;padding:20px 22px}
body.a2in #panel>#v-home,body.a2in #panel>#v-vis,body.a2in #panel>#v-tix,body.a2in #panel>#v-inv,body.a2in #panel>#v-exp{background:none;padding:0;border:0!important;box-shadow:none!important}
.tk{background:#fff;border:1px solid #ECE6CC;border-radius:16px;margin-bottom:12px;overflow:hidden}.tkh{display:flex;flex-wrap:wrap;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid #f1ecd6}.tkh b{font-size:16px}.tks{font-size:12px;font-weight:800;padding:4px 10px;border-radius:999px}.tkd{color:#666;font-size:13px}.tka{margin-left:auto;color:#999;font-size:12px}
.tkb{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px;padding:14px 18px}.tkb pre{margin:0;white-space:pre-wrap;font:14px/1.5 Gilroy,system-ui,sans-serif;background:#faf7e8;border-radius:12px;padding:12px 14px}.tkm p{margin:0 0 8px;font-size:13px;overflow-wrap:anywhere}.tkx{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}.tkx .btn{min-height:38px;font-size:13px}
@media(max-width:860px){.tkb{grid-template-columns:1fr}}
body.a2in .adm-bar{gap:8px!important}
body.a2in .adm-stats>div,body.a2in .adm-stats>*{border-radius:14px}
body.a2in .acard{border-radius:14px!important;border:1px solid #ebe6cc!important;margin-bottom:10px!important;background:#fffdf5}
body.a2in .acard[open]{background:#fff;box-shadow:0 6px 24px rgba(0,0,0,.06)}
.st.cancelled{background:#f3e3e0;color:#9a3324}
.stp{display:inline-flex;align-items:center;gap:4px;margin-left:auto;font:700 11px Gilroy,system-ui,sans-serif;color:#9a9682;white-space:nowrap}
.stp i{display:inline-flex;align-items:center;gap:4px;font-style:normal}
.stp i:before{content:"";width:9px;height:9px;border-radius:50%;border:2px solid #cfcab0;background:#fff}
.stp i.ok{color:#1d7a46}.stp i.ok:before{background:#1d7a46;border-color:#1d7a46}
.stp i.now{color:#E4452F}.stp i.now:before{border-color:#E4452F;background:#E4452F;box-shadow:0 0 0 3px rgba(228,69,47,.18)}
.stp i.no{color:#999}.stp i.no:before{background:#999;border-color:#999}
.stp b{width:14px;height:2px;background:#ddd8bd;display:inline-block}
/* Özet */
#v-home .hk{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:14px}
#v-home .hk div{background:#fff;border-radius:16px;padding:16px 18px}
#v-home .hk b{display:block;font:700 30px/1.1 "Trim Web",Gilroy,sans-serif}
#v-home .hk span{font-size:13px;color:#555}
#v-home .hk small{display:block;color:#888;font-size:12px;margin-top:2px}
#v-home .hk .live b{color:#E4452F}
#v-home .hg{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:14px}
#v-home .hc{background:#fff;border-radius:18px;padding:18px 20px;min-width:0}
#v-home .hc h3{font:700 19px "Trim Web",Gilroy,sans-serif;margin:0 0 4px}
#v-home .hc .sub{font-size:13px;color:#777;margin:0 0 12px}
#v-home .todo{display:flex;flex-direction:column;gap:8px}
#v-home .todo button{all:unset;cursor:pointer;display:grid;grid-template-columns:44px minmax(0,1fr) auto;align-items:center;gap:12px;padding:10px 12px;border-radius:12px;background:#faf7e8}
#v-home .todo button:hover{background:#f3eed4}
#v-home .todo .c{font:700 22px "Trim Web",Gilroy,sans-serif;text-align:center}
#v-home .todo .t b{display:block;font-size:14px}#v-home .todo .t span{font-size:12px;color:#666}
#v-home .todo .go{font-size:13px;font-weight:800;color:#E4452F}
#v-home .todo button.hot .c{color:#E4452F}
#v-home .todo .done{padding:12px;border-radius:12px;background:#ecf6ef;color:#1d7a46;font-weight:700;font-size:14px}
#v-home .pipe{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin:4px 0 2px}
#v-home .pipe button{all:unset;cursor:pointer;position:relative;padding:12px 10px 12px 18px;background:#faf7e8;text-align:left;min-width:0}
#v-home .pipe button:first-child{border-radius:12px 0 0 12px}#v-home .pipe button:last-child{border-radius:0 12px 12px 0;background:#ecf6ef}
#v-home .pipe button:not(:last-child):after{content:"";position:absolute;right:-9px;top:50%;width:18px;height:18px;background:inherit;transform:translateY(-50%) rotate(45deg);z-index:1;border-top:3px solid #fff;border-right:3px solid #fff}
#v-home .pipe button:hover{filter:brightness(.97)}
#v-home .pipe b{display:block;font:700 26px "Trim Web",Gilroy,sans-serif}
#v-home .pipe span{font-size:12px;color:#555;display:block;line-height:1.25}
#v-home .prog{display:flex;flex-direction:column;gap:12px}
#v-home .pr .l{display:flex;justify-content:space-between;gap:10px;font-size:13px}
#v-home .pr .l b{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#v-home .pr .l span{color:#666;white-space:nowrap}
#v-home .bar2{height:8px;background:#eee9d0;border-radius:99px;overflow:hidden;display:flex;margin-top:5px}
#v-home .bar2 i{display:block;height:100%}
#v-home .bar2 .p{background:#1d7a46}#v-home .bar2 .h{background:#E4452F;opacity:.55}#v-home .bar2 .o{background:#000;opacity:.35}
#v-home .lg{display:flex;gap:14px;font-size:11px;color:#777;margin-top:10px}
#v-home .lg i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px;vertical-align:middle}
#v-home .recent{display:flex;flex-direction:column}
#v-home .recent div{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;padding:9px 0;border-bottom:1px solid #f0ecd8;font-size:13px}
#v-home .recent div:last-child{border:0}
#v-home .recent b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#v-home .recent span{color:#777;font-size:12px}
#v-home .recent em{font-style:normal;font-weight:800;text-align:right}
#v-home .recent em small{display:block;font-weight:600;color:#888;font-size:11px}
#v-home .full{grid-column:1/-1}
#v-home .hk div,#v-home .hc,body.a2in #panel>[id^="v-"]:not(#v-home):not(#v-vis),body.a2in #v-vis .vc,body.a2in #v-vis .vk div{border:1px solid #ECE6CC;box-shadow:0 1px 2px rgba(0,0,0,.03)}
#v-inv .ik{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:14px}#v-inv .ik div{background:#fff;border:1px solid #ECE6CC;border-radius:16px;padding:16px 18px}#v-inv .ik b{display:block;font:700 28px/1.1 "Trim Web",Gilroy,sans-serif}#v-inv .ik span{font-size:13px;color:#555}#v-inv .ik .warn b{color:#E4452F}
#v-inv .ic2{background:#fff;border:1px solid #ECE6CC;border-radius:18px;padding:18px 20px;margin-bottom:14px}#v-inv h3{font:700 19px "Trim Web",Gilroy,sans-serif;margin:0 0 4px}#v-inv .sub{font-size:13px;color:#777;margin:0 0 12px}
#v-inv table{width:100%;border-collapse:collapse;font-size:13px}#v-inv th{text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#888;padding:8px 8px;border-bottom:1px solid #eee}#v-inv td{padding:10px 8px;border-bottom:1px solid #f3efdc;vertical-align:top}#v-inv td.r{text-align:right;white-space:nowrap}#v-inv tr:hover td{background:#fcfaf1}
#v-inv .mini{font-size:12px;color:#777}#v-inv .cchips{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}#v-inv .cchip{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:8px;background:#fff;border:1px solid #ECE6CC;border-radius:999px;padding:9px 16px;font-weight:800;font-size:14px}#v-inv .cchip span{background:#F3EFD8;border-radius:99px;padding:1px 8px;font-size:12px}#v-inv .cchip em{font-style:normal;color:#E4452F;font-size:12px}#v-inv .cchip.on{background:#000;color:#fff;border-color:#000}#v-inv .cchip.on span{background:#E4452F;color:#fff}#v-inv .cat{display:inline-block;font-size:11px;font-weight:800;padding:2px 8px;border-radius:99px;margin-top:4px;background:#eee;color:#555}#v-inv .c-program{background:#fde4df;color:#9a3324}#v-inv .c-giftcard{background:#fff4d6;color:#7a5600}#v-inv .c-membership{background:#e4efff;color:#1a4fa0}#v-inv .c-shop{background:#e7f4ea;color:#1d7a46}#v-inv .dl{display:inline-block;font-size:12px;font-weight:800;padding:3px 9px;border-radius:99px;white-space:nowrap}#v-inv .dl.o{background:#e7f4ea;color:#1d7a46}#v-inv .dl.w{background:#fff4d6;color:#7a5600}#v-inv .dl.x{background:#f3e3e0;color:#9a3324}#v-inv .dl.s{background:#eee;color:#555}#v-inv .cw{background:#fff4d6;color:#5c4300;border-radius:10px;padding:8px 12px;font-size:13px;margin:0 0 8px}#v-inv label[hidden],#v-inv [hidden],#v-exp [hidden]{display:none!important}#v-inv textarea{width:100%;font:inherit;font-weight:400!important;border:1px solid #ddd;border-radius:10px;padding:8px}#v-inv .ck{display:flex!important;flex-direction:row!important;align-items:center;gap:8px}#v-inv .ck input{width:auto!important}#v-inv .lnk{all:unset;cursor:pointer;color:#E4452F;font-weight:800;font-size:13px;white-space:nowrap}#v-inv .lnk.g{color:#555}
#v-inv form{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}#v-inv form label{display:flex;flex-direction:column;gap:5px;font:700 12px Gilroy,system-ui,sans-serif;color:#444}#v-inv form .w2{grid-column:span 2}#v-inv form .w4{grid-column:1/-1}
#v-inv form input,#v-inv form select{font:15px Gilroy,system-ui,sans-serif;padding:10px 12px;border:1px solid #ddd6b8;border-radius:10px;background:#fffdf6}#v-inv .fx{grid-column:1/-1;display:flex;gap:10px;align-items:center}#v-inv .err{color:#b3261e;font-weight:700;font-size:13px}
#v-exp .ik{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:14px}#v-exp .ik div{background:#fff;border:1px solid #ECE6CC;border-radius:16px;padding:16px 18px}#v-exp .ik b{display:block;font:700 28px/1.1 "Trim Web",Gilroy,sans-serif}#v-exp .ik span{font-size:13px;color:#555}#v-exp .ik .warn b{color:#E4452F}
#v-exp .ic2{background:#fff;border:1px solid #ECE6CC;border-radius:18px;padding:18px 20px;margin-bottom:14px}#v-exp h3{font:700 19px "Trim Web",Gilroy,sans-serif;margin:0 0 4px}#v-exp .sub{font-size:13px;color:#777;margin:0 0 12px}
#v-exp table{width:100%;border-collapse:collapse;font-size:13px}#v-exp th{text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:#888;padding:8px 8px;border-bottom:1px solid #eee}#v-exp td{padding:10px 8px;border-bottom:1px solid #f3efdc;vertical-align:top}#v-exp td.r{text-align:right;white-space:nowrap}#v-exp tr:hover td{background:#fcfaf1}
#v-exp .mini{font-size:12px;color:#777}#v-exp .cchips{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}#v-exp .cchip{all:unset;cursor:pointer;display:inline-flex;align-items:center;gap:8px;background:#fff;border:1px solid #ECE6CC;border-radius:999px;padding:9px 16px;font-weight:800;font-size:14px}#v-exp .cchip span{background:#F3EFD8;border-radius:99px;padding:1px 8px;font-size:12px}#v-exp .cchip em{font-style:normal;color:#E4452F;font-size:12px}#v-exp .cchip.on{background:#000;color:#fff;border-color:#000}#v-exp .cchip.on span{background:#E4452F;color:#fff}#v-exp .cat{display:inline-block;font-size:11px;font-weight:800;padding:2px 8px;border-radius:99px;margin-top:4px;background:#eee;color:#555}#v-exp .c-program{background:#fde4df;color:#9a3324}#v-exp .c-giftcard{background:#fff4d6;color:#7a5600}#v-exp .c-membership{background:#e4efff;color:#1a4fa0}#v-exp .c-shop{background:#e7f4ea;color:#1d7a46}#v-exp .dl{display:inline-block;font-size:12px;font-weight:800;padding:3px 9px;border-radius:99px;white-space:nowrap}#v-exp .dl.o{background:#e7f4ea;color:#1d7a46}#v-exp .dl.w{background:#fff4d6;color:#7a5600}#v-exp .dl.x{background:#f3e3e0;color:#9a3324}#v-exp .dl.s{background:#eee;color:#555}#v-exp .cw{background:#fff4d6;color:#5c4300;border-radius:10px;padding:8px 12px;font-size:13px;margin:0 0 8px}#v-exp label[hidden],#v-exp [hidden]{display:none!important}#v-exp textarea{width:100%;font:inherit;font-weight:400!important;border:1px solid #ddd;border-radius:10px;padding:8px}#v-exp .ck{display:flex!important;flex-direction:row!important;align-items:center;gap:8px}#v-exp .ck input{width:auto!important}#v-exp .lnk{all:unset;cursor:pointer;color:#E4452F;font-weight:800;font-size:13px;white-space:nowrap}#v-exp .lnk.g{color:#555}
#v-exp form{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}#v-exp form label{display:flex;flex-direction:column;gap:5px;font:700 12px Gilroy,system-ui,sans-serif;color:#444}#v-exp form .w2{grid-column:span 2}#v-exp form .w4{grid-column:1/-1}
#v-exp form input,#v-exp form select{font:15px Gilroy,system-ui,sans-serif;padding:10px 12px;border:1px solid #ddd6b8;border-radius:10px;background:#fffdf6}#v-exp .fx{grid-column:1/-1;display:flex;gap:10px;align-items:center}#v-exp .err{color:#b3261e;font-weight:700;font-size:13px}
#v-exp .pos{color:#1d7a46;font-weight:800}#v-exp .neg{color:#b3261e;font-weight:800}#v-exp tr.sel td{background:#FBF5DE}#v-exp tr[data-pf]{cursor:pointer}#v-exp tfoot td{font-weight:800;border-top:2px solid #000}
@media(max-width:860px){#v-exp .ik{grid-template-columns:1fr}#v-exp form{grid-template-columns:1fr 1fr}#v-exp form .w2{grid-column:1/-1}#v-exp .tw{overflow-x:auto}}
@media(max-width:860px){#v-inv .ik{grid-template-columns:1fr}#v-inv form{grid-template-columns:1fr 1fr}#v-inv form .w2{grid-column:1/-1}#v-inv .tw{overflow-x:auto}}
@media(max-width:1100px){#v-home .hk{grid-template-columns:repeat(2,minmax(0,1fr))}#v-home .hg{grid-template-columns:1fr}}
@media(max-width:860px){
 #a2{grid-template-columns:1fr}
 #a2side{position:sticky;top:72px;height:auto;z-index:40;padding:8px 10px;flex-direction:row;overflow-x:auto;scrollbar-width:none}
 #a2side::-webkit-scrollbar{display:none}
 #a2side .adm-tabs{flex-direction:row!important}
 #a2side .grp,#a2side .foot,#a2side .ic{display:none!important}
 #a2side .tab{white-space:nowrap;width:auto;padding:8px 12px!important;font-size:14px!important}
 #a2main{padding:18px 14px 50px}
 #a2head h2{font-size:24px}#a2head.big .who .g{font-size:38px!important}#a2head .who .g{font-size:26px!important}
 body.a2in #panel>[id^="v-"]{padding:14px}
 #v-home .pipe{grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
 #v-home .pipe button{border-radius:12px!important}#v-home .pipe button:after{display:none}
 .stp{display:none}
 #v-home .pr .l{flex-wrap:wrap;gap:2px 10px}#v-home .pr .l span{white-space:normal}
}
</style>'''

JS = r'''<script id="a2-js">(()=>{const $=i=>document.getElementById(i),P=$("panel"),L=$("login");if(!P)return;
const ICON={home:'<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',apps:'<path d="M5 3h10l4 4v14H5z"/><path d="M9 12h6M9 16h6"/>',orders:'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',bank:'<path d="M3 10l9-6 9 6M5 10v8M10 10v8M14 10v8M19 10v8M3 20h18"/>',gifts:'<rect x="3" y="8" width="18" height="13" rx="1"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1s6 1 6 1 6 1 6-1-4-3-6 1"/>',cap:'<circle cx="9" cy="8" r="3"/><path d="M3 20c0-4 3-6 6-6s6 2 6 6M16 11a3 3 0 1 0 0-6M21 20c0-3-2-5-4-5.5"/>',codes:'<path d="M20 12l-8 8-9-9V3h8z"/><circle cx="7.5" cy="7.5" r="1.5"/>',subs:'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',wa:'<path d="M4 20l1.3-4A8 8 0 1 1 8 19z"/>',vis:'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',src:'<circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.3 11l7.4-3.8M8.3 13l7.4 3.8"/>',inv:'<path d="M6 2h9l3 3v17l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h4"/>',exp:'<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',tix:'<path d="M3 8a2 2 0 0 0 0 4v4h18v-4a2 2 0 0 1 0-4V4H3z"/><path d="M13 4v16" stroke-dasharray="2 2"/>'};
const META={home:["Özet","Bugün ne yapman gerektiği, gelen para, programların doluluğu ve sitedeki hareket tek bakışta."],
apps:["Başvurular","Sitedeki başvuru formundan gelenler. Her kartta kişinin hangi aşamada olduğu görünür: Başvuru → Onay → Ödeme."],
orders:["Kartlı ödemeler","Sitede kartla yapılan atölye, kamp ve ürün ödemeleri; Tosla linkiyle alınanlar da burada."],
bank:["Havale ile ödenenler","Havale/EFT ile ödeyip panelden 'Ödendi' işaretlenen kayıtlar ve toplam tutar."],
gifts:["Hediyeler","Satılan hediye çekleri ve bakiyeleri."],
cap:["Programlar","Her programın fiyatı, Birlikte Gel fiyatı, taksiti, kontenjanı, sitede görünen durumu ve kayıtların kapanacağı zaman."],
src:["Kaynak raporu","Başvuruların hangi kanaldan geldiği: Google reklamı, Google arama, Instagram, WhatsApp… Kaçı onaylandı, kaçı ödedi, ne kadar ciro getirdi."],
codes:["İndirim kodları","Kişiye özel ya da genel indirim kodları ve kullanım durumları."],
subs:["Bülten listesi","E-bültene kaydolanlar."],
wa:["WhatsApp","Gelen WhatsApp mesajları ve otomatik asistanın konuşmaları."],
exp:["Giderler ve kârlılık","Program başına gelir, gider ve kâr. Eğitmen ücreti, otel, mekân gibi giderleri ve site dışı gelirleri buraya gir; kâr kendiliğinden hesaplanır."],
inv:["Faturalar","Kesilen e-Arşiv / e-Fatura kayıtları ve faturası henüz kesilmemiş ödemeler. Fatura kes ile fatura eLogo üzerinden kesilir ve buraya kendiliğinden işlenir; portaldan kestiklerini Fatura ekle ile işle."],
tix:["Bilet paylaşımları","WhatsApp'tan gelen ücretsiz bilet paylaşımları. Asistan etkinliği bilet sitelerinde doğrular, kanal metnini hazırlar; paylaşan kişi 'bitti' yazınca işaretlenir."],
vis:["Ziyaretçiler","Siteye kimin, nereden geldiği ve başvuru hunisi. Çerezsiz sayım, kişisel veri tutulmaz."]};
const GROUPS=[["",["home"]],["Kayıtlar",["apps","orders","bank","gifts","inv","exp"]],["Programlar",["cap","codes"]],["İletişim",["wa","tix","subs"]],["Analiz",["vis","src"]]];
// Giriş ekranı: başlık ve "Beni hatırla"
{const h=document.querySelector("main h1");if(h)h.textContent="Yönetim paneline giriş";const L=$("login"),btn=L&&L.querySelector("button[type=submit]");
if(L&&btn&&!$("rem")){let on=true;try{on=localStorage.getItem("no_adm_rem")!=="0"}catch(_){}btn.insertAdjacentHTML("beforebegin",'<label class="rem"><input type="checkbox" id="rem"'+(on?" checked":"")+'> Beni hatırla <span style="font-weight:500;color:#888">(30 gün)</span></label>');
L.addEventListener("submit",()=>{try{localStorage.setItem("no_adm_rem",$("rem").checked?"1":"0");if(!$("rem").checked)localStorage.removeItem("no_adm_keep")}catch(_){}},true)}}
const tabs=P.querySelector(".adm-tabs");if(!tabs||$("a2"))return;
// Özet sekmesi ve görünümü
const ht=document.createElement("button");ht.className="tab";ht.setAttribute("role","tab");ht.dataset.v="home";ht.setAttribute("aria-selected","false");ht.innerHTML='Özet <span class="n" id="n-home"></span>';tabs.prepend(ht);
const hv=document.createElement("div");hv.id="v-home";hv.hidden=true;hv.innerHTML='<p class="sub">Yükleniyor…</p>';tabs.after(hv);
const tt=document.createElement("button");tt.className="tab";tt.setAttribute("role","tab");tt.dataset.v="tix";tt.setAttribute("aria-selected","false");tt.innerHTML='Bilet paylaşımları <span class="n" id="n-tix"></span>';tabs.append(tt);
const it=document.createElement("button");it.className="tab";it.setAttribute("role","tab");it.dataset.v="inv";it.setAttribute("aria-selected","false");it.innerHTML='Faturalar <span class="n" id="n-inv"></span>';tabs.append(it);
const iv=document.createElement("div");iv.id="v-inv";iv.hidden=true;
const et=document.createElement("button");et.className="tab";et.setAttribute("role","tab");et.dataset.v="exp";et.setAttribute("aria-selected","false");et.innerHTML='Giderler';tabs.append(et);
const ev=document.createElement("div");ev.id="v-exp";ev.hidden=true;
const tv=document.createElement("div");tv.id="v-tix";tv.hidden=true;tv.innerHTML='<p class="sub">Yükleniyor…</p>';hv.after(tv);tv.after(iv);iv.after(ev);
// Menü: gruplar + ikonlar
const byV={};tabs.querySelectorAll(".tab").forEach(t=>{byV[t.dataset.v]=t;if(ICON[t.dataset.v]&&!t.querySelector(".ic"))t.insertAdjacentHTML("afterbegin",'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+ICON[t.dataset.v]+'</svg>')});
tabs.innerHTML="";GROUPS.forEach(([g,vs])=>{if(g)tabs.insertAdjacentHTML("beforeend",'<div class="grp">'+g+'</div>');vs.forEach(v=>byV[v]&&tabs.append(byV[v]))});
Object.keys(byV).forEach(v=>{if(!tabs.contains(byV[v]))tabs.append(byV[v])});
// İskelet: sol menü + içerik
const a2=document.createElement("div");a2.id="a2";const side=document.createElement("aside");side.id="a2side";const main=document.createElement("div");main.id="a2main";
main.innerHTML='<div id="a2head"><div><h2 id="a2t">Özet</h2><p id="a2d"></p></div><span class="who" id="a2who"></span></div>';
P.parentNode.insertBefore(a2,P);side.append(tabs);side.insertAdjacentHTML("beforeend",'<div class="foot"><a href="/" target="_blank" rel="noopener">Siteyi aç ↗</a><button type="button" id="a2out">Çıkış</button></div>');
a2.append(side,main);main.append(P);
$("a2out").addEventListener("click",()=>{const o=$("out");o&&o.click()});
const setHead=v=>{const m=META[v]||[v,""];$("a2t").textContent=m[0];$("a2d").textContent=m[1];$("a2head").classList.toggle("big",v==="home")};
const sync=()=>document.body.classList.toggle("a2in",!P.hidden);new MutationObserver(sync).observe(P,{attributes:true,attributeFilter:["hidden"]});sync();
Object.values(byV).forEach(t=>t.addEventListener("click",()=>{setHead(t.dataset.v);const on=t.dataset.v==="home";hv.hidden=!on;const ont=t.dataset.v==="tix";tv.hidden=!ont;const oni=t.dataset.v==="inv";iv.hidden=!oni;const one=t.dataset.v==="exp";ev.hidden=!one;if(one){P.querySelectorAll(":scope>[id^='v-']").forEach(v=>{v.hidden=v!==ev});tabs.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-selected",x===et));loadExp()}if(oni){P.querySelectorAll(":scope>[id^='v-']").forEach(v=>{v.hidden=v!==iv});tabs.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-selected",x===it));loadInv()}if(ont){P.querySelectorAll(":scope>[id^='v-']").forEach(v=>{v.hidden=v!==tv});tabs.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-selected",x===tt));loadTix()}if(on){P.querySelectorAll(":scope>[id^='v-']").forEach(v=>{v.hidden=v!==hv});tabs.querySelectorAll(".tab").forEach(x=>x.setAttribute("aria-selected",x===ht));loadHome()}window.scrollTo({top:0})}));
const go=(v,filter)=>{const t=byV[v];if(!t)return;t.click();if(filter!=null){const s=$("ast");if(s){s.value=filter;s.dispatchEvent(new Event("change"))}}};
// Başvuru kartlarına aşama çizgisi
const STEP={pending:1,approved:2,payment_reported:2,paid:3};
const deco=()=>document.querySelectorAll("#alist .acard>summary").forEach(su=>{if(su.querySelector(".stp"))return;const st=su.querySelector(".st");if(!st)return;const s=[...st.classList].find(c=>c!=="st")||"";
let h;if(s==="rejected"||s==="cancelled")h='<i class="ok">Başvuru</i><b></b><i class="no">'+(s==="cancelled"?"İptal (süre doldu)":"Reddedildi")+'</i>';else{const n=STEP[s]||1,c=(k)=>k<n?"ok":k===n&&s!=="paid"?"now":s==="paid"?"ok":"";
h='<i class="'+c(1)+'">Başvuru</i><b></b><i class="'+c(2)+'">Onay</i><b></b><i class="'+(s==="paid"?"ok":s==="payment_reported"||s==="approved"?"now":"")+'">'+(s==="payment_reported"?"Ödeme bildirildi":"Ödeme")+'</i>'}
su.insertAdjacentHTML("beforeend",'<span class="stp">'+h+'</span>')});
const al=$("alist");al&&new MutationObserver(deco).observe(al,{childList:true,subtree:true});
// Özet verileri
const tok=()=>{try{return sessionStorage.getItem("no_adm")||""}catch(_){return ""}};
const get=u=>fetch(u,{headers:{Authorization:"Bearer "+tok()}}).then(r=>r.ok?r.json():null).catch(()=>null);
const E=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const TL=n=>Math.round(n).toLocaleString("tr-TR")+" TL";
const trD=d=>new Date(new Date(d).getTime()+3*3600e3).toISOString().slice(0,10);
const ago=d=>{const m=Math.round((Date.now()-Date.parse(d))/6e4);return m<60?m+" dk önce":m<1440?Math.round(m/60)+" sa önce":new Date(d).toLocaleDateString("tr-TR",{day:"numeric",month:"short"})};
let busy=false;
async function loadHome(){if(busy)return;busy=true;try{
const [ra,ro,rs,rv]=await Promise.all([get("/api/admin/applications"),get("/api/admin/orders"),get("/api/admin/status"),get("/api/admin/analytics?days=1")]);
const A=(ra&&ra.applications)||[],O=((ro&&ro.orders)||[]).filter(o=>o.status==="paid");
const now=Date.now(),today=trD(now),wk=now-7*864e5,mo=today.slice(0,7);
const pay=[];O.forEach(o=>pay.push({at:o.updatedAt||o.createdAt,amt:Number(o.amount)||0,name:o.name,what:o.program||o.title||"Sipariş",how:o.paidBy==="gift"?"hediye çeki":o.type==="urun"||o.items?"ürün":"kart"}));
const hasOrder=new Set(O.map(o=>o.appId).filter(Boolean)),hasOid=new Set(O.map(o=>o.orderId));
A.filter(a=>a.status==="paid"&&!["gift","pair","transfer"].includes(a.paidBy)&&!(a.orderId&&hasOid.has(a.orderId))&&!hasOrder.has(a.id)).forEach(a=>pay.push({at:a.paidAt||a.createdAt,amt:Number(a.amountDue)||0,name:a.name,what:a.program,how:a.paidBy==="card"?"kart (link)":"havale",pid:a.programId,cat:"program"}));
const sum=f=>pay.filter(f).reduce((t,p)=>t+p.amt,0);
const tD=sum(p=>trD(p.at)===today),tW=sum(p=>Date.parse(p.at)>=wk),tM=sum(p=>trD(p.at).slice(0,7)===mo);
const nD=pay.filter(p=>trD(p.at)===today).length;
const c=s=>A.filter(a=>a.status===s).length;
const over=A.filter(a=>a.status==="approved"&&a.payLink&&a.approvedAt&&now-Date.parse(a.approvedAt)>864e5).length;
const pend=c("pending"),appr=c("approved"),rep=c("payment_reported"),paid=c("paid");
$("n-home").textContent=(pend+rep+over)||"";
const todo=[[pend,"Yeni başvuru","Onayla ya da reddet","apps","pending",true],[rep,"Ödeme bildirildi","Havaleyi kontrol edip 'Ödendi' işaretle","apps","payment_reported",true],[over,"24 saati geçti, ödeme yok","Ödeme hatırlatması gönder","apps","overdue",true],[appr-over,"Ödeme bekleniyor","Onaylandı, ödeme linki gitti","apps","approved",false]].filter(x=>x[0]>0);
const live=rv&&rv.live?rv.live.n:0,vis=rv&&rv.total?rv.total.uv:0;
const progs=((rs&&rs.programs)||[]).filter(p=>p.cap||p.paid||p.held).sort((a,b)=>(b.paid+b.held)-(a.paid+a.held));
const recent=pay.sort((a,b)=>Date.parse(b.at)-Date.parse(a.at)).slice(0,7);

hv.innerHTML=`<div class="hk"><div><b>${TL(tD)}</b><span>Bugün gelen ödeme</span><small>${nD} ödeme</small></div><div><b>${TL(tW)}</b><span>Son 7 gün</span></div><div><b>${TL(tM)}</b><span>Bu ay</span></div><div class="live"><b>${live}</b><span>Şu an sitede</span><small>Bugün ${vis} ziyaretçi</small></div></div>
<div class="hg"><div class="hc"><h3>Yapılacaklar</h3><p class="sub">Dokun, ilgili listeye filtreli olarak gider.</p><div class="todo">${todo.length?todo.map(x=>`<button type="button" class="${x[5]?"hot":""}" data-go="${x[3]}" data-f="${x[4]}"><span class="c">${x[0]}</span><span class="t"><b>${x[1]}</b><span>${x[2]}</span></span><span class="go">Aç →</span></button>`).join(""):'<div class="done">Bekleyen iş yok. Her şey güncel.</div>'}</div></div>
<div class="hc"><h3>Kayıt aşamaları</h3><p class="sub">Başvurudan kesin kayda kadar kim nerede.</p><div class="pipe"><button type="button" data-go="apps" data-f="pending"><b>${pend}</b><span>Başvuru<br>onay bekliyor</span></button><button type="button" data-go="apps" data-f="approved"><b>${appr}</b><span>Onaylandı<br>ödeme bekleniyor</span></button><button type="button" data-go="apps" data-f="payment_reported"><b>${rep}</b><span>Ödeme<br>bildirildi</span></button><button type="button" data-go="apps" data-f="paid"><b>${paid}</b><span>Kesin<br>kayıt</span></button></div></div>
<div class="hc"><h3>Program doluluğu</h3><p class="sub">Ödeyen, ödeme bekleyen ve site dışı kayıtlar.</p><div class="prog">${progs.length?progs.map(p=>{const cap=p.cap||Math.max(1,p.taken);const w=v=>Math.min(100,v/cap*100);return `<div class="pr"><div class="l"><b>${E(p.title)}</b><span>${p.paid} ödedi${p.held?" · "+p.held+" bekliyor":""}${p.cap?" · "+Math.max(0,p.cap-p.taken)+" yer kaldı":""}</span></div><div class="bar2"><i class="p" style="width:${w(p.paid)}%"></i><i class="h" style="width:${w(p.held)}%"></i><i class="o" style="width:${w(p.offline||0)}%"></i></div></div>`}).join(""):'<p class="sub">Kontenjan girilmiş program yok.</p>'}</div><div class="lg"><span><i style="background:#1d7a46"></i>Ödedi</span><span><i style="background:#E4452F;opacity:.55"></i>Ödeme bekliyor</span><span><i style="background:#000;opacity:.35"></i>Site dışı</span></div></div>
<div class="hc"><h3>Son ödemeler</h3><p class="sub">Kart, havale ve hediye çeki.</p><div class="recent">${recent.length?recent.map(p=>`<div><span><b>${E(p.name)}</b>${E(p.what)} · ${E(p.how)}</span><em>${p.amt?TL(p.amt):"—"}<small>${ago(p.at)}</small></em></div>`).join(""):'<p class="sub">Henüz ödeme yok.</p>'}</div></div></div>`;
hv.querySelectorAll("[data-go]").forEach(b=>b.addEventListener("click",()=>go(b.dataset.go,b.dataset.f)));
}finally{busy=false}}
// Kartlı ödemeler / hediyeler: her satıra "Delil dosyası"
const rows=$("rows");
const evBtn=()=>rows&&rows.querySelectorAll("tr").forEach(tr=>{if(tr.querySelector("[data-oev]"))return;const del=tr.querySelector("[data-odel]");let q="";if(del)q="order="+encodeURIComponent(del.dataset.odel);else{const m=tr.textContent.match(/\bB\d{6}[A-Z0-9]{4}\b/);if(m)q="id="+m[0]}if(!q)return;const td=tr.lastElementChild;td&&td.insertAdjacentHTML("afterbegin",`<button class="btn ghost" data-oev="${q}" style="padding:6px 14px;font-size:13px;white-space:nowrap;margin-bottom:6px">Delil dosyası</button><br>`)});
rows&&new MutationObserver(evBtn).observe(rows,{childList:true});
rows&&rows.addEventListener("click",async e=>{const b=e.target.closest("[data-oev]");if(!b)return;e.stopPropagation();const w=window.open("","_blank");if(w)w.document.write('<p style="font:14px Arial;padding:20px">Delil dosyası hazırlanıyor…</p>');
const r=await fetch("/api/admin/evidence?"+b.dataset.oev,{headers:{Authorization:"Bearer "+tok()}}).catch(()=>null);if(!r||!r.ok){if(w)w.close();alert("Delil dosyası hazırlanamadı.");return}const h=await r.text();if(w){w.document.open();w.document.write(h);w.document.close()}},true);
// Faturalar
let INV=[],PAYS=[],GIFTS=[],EI={programs:{}},CAT="all";
const CATS=[["all","Tümü"],["program","Atölye / Kamp"],["membership","Üyelik"],["shop","Hediyeler"],["giftcard","Hediye Çeki"]];
const icat=i=>i.category||({atolye:"program",kamp:"program",uyelik:"membership",shop:"shop",gift:"giftcard"}[i.kind])||(/hediye\s*çek/i.test((i.desc||"")+" "+(i.note||""))?"giftcard":/üyelik|kulüp/i.test((i.desc||"")+" "+(i.note||""))?"membership":/hediyeler|çanta|tişört|ürün|kargo/i.test((i.desc||"")+" "+(i.note||""))?"shop":"program");
async function loadInv(){iv.innerHTML='<p class="sub">Yükleniyor…</p>';const [ri,ra,ro,re,rc]=await Promise.all([get("/api/admin/invoices"),get("/api/admin/applications"),get("/api/admin/orders"),get("/api/admin/einvoice"),get("/api/admin/codes")]);EI=re||{programs:{}};
INV=(ri&&ri.invoices)||[];const A=(ra&&ra.applications)||[],O=((ro&&ro.orders)||[]).filter(o=>o.status==="paid"&&o.type!=="gift");GIFTS=((rc&&rc.codes)||[]).filter(c=>c.type==="gift");const hasOid=new Set(O.map(o=>o.orderId)),hasApp=new Set(O.map(o=>o.appId).filter(Boolean));
PAYS=[];O.forEach(o=>PAYS.push({kind:"order",id:o.orderId,at:o.updatedAt||o.createdAt,amt:(Number(o.amount)||0)+(Number(o.giftUsed)||0)||(o.paidBy==="gift"?Number(o.listPrice)||0:0),name:o.name||"",email:o.email||"",what:o.program||o.title||"Sipariş",how:(o.paidBy==="gift"?"tamamı hediye çeki":"kart")+(o.giftUsed>0&&o.paidBy!=="gift"?" + hediye çeki "+TL(o.giftUsed):""),pid:o.programId,ptype:o.type,cat:{uyelik:"membership",shop:"shop",gift:"giftcard"}[o.type]||"program"}));
A.filter(a=>a.status==="paid"&&!["gift","pair","transfer"].includes(a.paidBy)&&!(a.orderId&&hasOid.has(a.orderId))&&!hasApp.has(a.id)).forEach(a=>PAYS.push({kind:"app",id:a.id,at:a.paidAt||a.createdAt,amt:Number(a.amountDue)||0,name:(a.guardian&&a.guardian.name)||a.name||"",email:(a.guardian&&a.guardian.email)||a.email||"",what:a.program||"",how:a.paidBy==="card"?"kart (link)":"havale",pid:a.programId,cat:"program"}));
PAYS.sort((a,b)=>Date.parse(b.at)-Date.parse(a.at));
const nk=x=>String(x||"").toLocaleLowerCase("tr").replace(/[^a-zçğıöşü]/g,"");const done=new Set(INV.filter(i=>i.ref).map(i=>i.ref.kind+":"+i.ref.id)),loose=INV.filter(i=>!i.ref).map(i=>nk(i.name)+"|"+Math.round(i.amount));
const today=trD(Date.now()),add7=d=>{const x=new Date(d+"T12:00:00Z");x.setUTCDate(x.getUTCDate()+7);return x.toISOString().slice(0,10)};
const open=PAYS.filter(p=>{if(!(p.amt>0)||done.has(p.kind+":"+p.id))return false;const k=nk(p.name)+"|"+Math.round(p.amt),j=loose.indexOf(k);if(j>=0){loose[j]=null;return false}return true}).map(p=>{const pr=EI.programs[p.pid]||{},end=pr.end||null,base=end||trD(p.at);return {...p,end,etext:pr.text||"",dl:add7(base),before:end&&end>=today}}).sort((a,b)=>a.dl<b.dl?-1:1);
const dlb=p=>{const d=Math.round((Date.parse(p.dl)-Date.parse(today))/864e5);const f=p.dl.split("-").reverse().join(".");if(p.before)return `<span class="dl s">Etkinlik bitmedi</span><br><span class="mini">Son gün ${f}</span>`;if(d<0)return `<span class="dl x">Süre geçti</span><br><span class="mini">Son gün ${f}</span>`;return `<span class="dl ${d<=2?"w":"o"}">${d===0?"Bugün son gün":d+" gün kaldı"}</span><br><span class="mini">Son gün ${f}</span>`};
$("n-inv").textContent=open.length||"";const ALLINV=INV,ALLOPEN=open;const inC=x=>CAT==="all"||x===CAT;const INVc=INV.filter(i=>inC(icat(i))),openc=open.filter(p=>inC(p.cat));
const mo=trD(Date.now()).slice(0,7),yr=mo.slice(0,4),mInv=INVc.filter(i=>(i.date||"").slice(0,7)===mo&&(i.currency||"TRY")==="TRY"),yInv=INVc.filter(i=>(i.date||"").slice(0,4)===yr&&(i.currency||"TRY")==="TRY");
const chips=`<div class="cchips">${CATS.map(([k,l])=>{const n=k==="all"?ALLINV.length:k==="giftcard"?GIFTS.length:ALLINV.filter(i=>icat(i)===k).length,o=k==="all"?ALLOPEN.length:ALLOPEN.filter(p=>p.cat===k).length;return `<button class="cchip${CAT===k?" on":""}" data-cat="${k}">${l}<span>${n}</span>${o?`<em>${o} bekliyor</em>`:""}</button>`}).join("")}</div>`;const CM=i=>(i.currency&&i.currency!=="TRY")?(n=>Number(n||0).toLocaleString("tr-TR",{minimumFractionDigits:2})+" "+i.currency):TL;
const ref=i=>{if(!i.ref)return '<span class="mini">—</span>';const p=PAYS.find(x=>x.kind===i.ref.kind&&x.id===i.ref.id);if(p)return '<span class="mini">'+E(p.what+" · "+p.how)+'</span>';const MT={bank:"havale",card:"kart",cash:"nakit",gift:"hediye çeki"},dd=x=>x?x.split("-").reverse().join("."):"";const t=[i.ref.kind==="manual"?"Elle kesildi":"",i.title,i.event&&i.event.text,i.pay&&i.pay.date?"ödeme "+dd(i.pay.date)+(i.pay.method?" "+(MT[i.pay.method]||i.pay.method):""):""].filter(Boolean).join(" · ");return '<span class="mini">'+E(t||i.ref.id)+'</span>'};
const cl=(CATS.find(c=>c[0]===CAT)||[])[1];const gv=GIFTS.reduce((t,c)=>t+(Number(c.value)||0),0),gb=GIFTS.filter(c=>!(c.until&&c.until<today)).reduce((t,c)=>t+(Number(c.balance)||0),0),ge=GIFTS.filter(c=>c.until&&c.until<today).reduce((t,c)=>t+(Number(c.balance)||0),0);
iv.innerHTML=`${chips}${CAT==="giftcard"?`<div class="ik"><div><b>${TL(gv)}</b><span>Satılan hediye çeki (${GIFTS.length})</span></div><div><b>${TL(gb)}</b><span>Kullanılmamış bakiye (avans)</span></div><div class="${ge?"warn":""}"><b>${TL(ge)}</b><span>Süresi dolmuş, kullanılmamış</span></div></div>`:""}<div class="ik"${CAT==="giftcard"?" hidden":""}><div><b>${TL(mInv.reduce((t,i)=>t+i.amount,0))}</b><span>Bu ay kesilen${CAT!=="all"?" · "+cl:""} (${mInv.length})</span></div><div><b>${TL(yInv.reduce((t,i)=>t+i.amount,0))}</b><span>${yr} toplamı · KDV ${TL(yInv.reduce((t,i)=>t+(i.vat||0),0))}</span></div><div class="${openc.length?"warn":""}"><b>${openc.length}</b><span>Faturası kesilmemiş ödeme</span></div></div>
<div class="ic2" id="invform" hidden></div>
${CAT==="giftcard"?`<div class="ic2"><h3>Satılan hediye çekleri</h3><p class="sub">Hediye çeki satışı avanstır; satışta fatura kesilmez. Çek bir atölye ya da kampta kullanıldığında, faturanın tamamı katılımcı adına Atölye / Kamp sekmesinden kesilir.</p><div class="tw"><table><thead><tr><th>Kod</th><th>Alan</th><th class="r">Tutar</th><th class="r">Kalan</th><th>Son kullanma</th><th>Durum</th></tr></thead><tbody>${GIFTS.length?GIFTS.map(c=>{const bal=Number(c.balance)||0,val=Number(c.value)||0,exp=c.until&&c.until<today;return `<tr><td><b>${E(c.code)}</b></td><td>${E((c.gift&&c.gift.buyer)||c.note||"")}${c.gift&&c.gift.to?'<br><span class="mini">→ '+E(c.gift.to)+'</span>':""}</td><td class="r">${TL(val)}</td><td class="r">${TL(bal)}</td><td>${c.until?E(c.until.split("-").reverse().join(".")):"—"}</td><td>${bal<=0?'<span class="dl o">Tamamı kullanıldı</span>':exp?'<span class="dl x">Süresi doldu · kullanılmadı</span>':bal<val?'<span class="dl w">Kısmen kullanıldı</span>':'<span class="dl s">Kullanılmadı</span>'}</td></tr>`}).join(""):'<tr><td colspan="6" class="mini">Henüz satılmış hediye çeki yok.</td></tr>'}</tbody></table></div></div>`:""}${CAT==="giftcard"?"":`<div class="ic2"><h3>Faturası kesilmemiş ödemeler</h3><p class="sub">${{program:"Atölye ve kamp faturası, etkinlik bittikten sonra en geç 7 gün içinde kesilmeli.",shop:"Hediye siparişlerinin faturası, sipariş tarihinden itibaren en geç 7 gün içinde kesilmeli.",membership:"Üyelik faturası, ödeme tarihinden itibaren en geç 7 gün içinde kesilmeli."}[CAT]||"Son gün: atölye ve kampta etkinlik bitişinden, hediye ve üyelikte sipariş tarihinden itibaren 7 gün."} Liste son güne göre sıralı. "Fatura kes" önizlemeyi açar, fatura sen onaylayınca kesilir.${EI.ready?(EI.draft?" <b>Taslak modu açık:</b> faturalar önce eLogo Taslaklar ekranına düşer.":""):" <b>eLogo bağlantısı henüz yok</b> (Netlify'da ELOGO_USER / ELOGO_PASS)."}</p><div class="tw"><table><thead><tr><th>Ödeme</th><th>Kişi</th><th>Program / ürün</th><th>${CAT==="shop"||CAT==="membership"?"":"Etkinlik"}</th><th>Fatura süresi</th><th class="r">Tutar</th><th></th></tr></thead><tbody>${openc.length?openc.map(p=>[p,open.indexOf(p)]).map(([p,k])=>`<tr><td>${new Date(p.at).toLocaleDateString("tr-TR")}<br><span class="mini">${E(p.how)}</span></td><td>${E(p.name)}<br><span class="mini">${E(p.email)}</span></td><td>${E(p.what)}</td><td>${p.etext?E(p.etext):'<span class="mini">—</span>'}</td><td>${dlb(p)}</td><td class="r">${TL(p.amt)}</td><td class="r">${EI.ready?`<button class="btn solid" data-cut="${k}" style="padding:7px 14px;font-size:13px;min-height:0;white-space:nowrap">Fatura kes</button><br>`:""}<button class="lnk g" data-new="${k}" style="margin-top:6px">Elle ekle</button></td></tr>`).join(""):'<tr><td colspan="7" class="mini">Hepsi faturalandırılmış. 👏</td></tr>'}</tbody></table></div></div>`}
<div class="ic2"${CAT==="giftcard"&&!INVc.length?" hidden":""}><div style="display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap"><div><h3>Kesilen faturalar${CAT!=="all"?" · "+cl:""}</h3><p class="sub">${INVc.length} kayıt</p></div><span style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn ghost" data-manual="1" style="min-height:40px">Elle fatura kes</button><button class="btn solid" data-new="-1" style="min-height:40px">+ Fatura ekle</button></span></div><div class="tw"><table><thead><tr><th>Tarih</th><th>Fatura no</th><th>Alıcı</th><th>İlgili ödeme</th><th class="r">Tutar</th><th class="r">KDV</th><th></th></tr></thead><tbody>${INVc.length?INVc.map(i=>`<tr><td>${E(i.date.split("-").reverse().join("."))}</td><td><b>${E(i.no||"—")}</b>${i.source==="elogo-api"&&i.status!=="issued"?` <span class="dl ${i.status==="failed"?"x":"w"}">${{draft:"eLogo taslağında",sending:"İşleniyor",failed:"Hata"}[i.status]||i.status}</span>`:""}<br><span class="mini">${E(i.type)}${i.ettn?" · ETTN "+E(i.ettn.slice(0,8))+"…":""}</span></td><td>${E(i.name)}<br><span class="cat c-${icat(i)}">${E((CATS.find(c=>c[0]===icat(i))||[])[1])}</span>${i.taxTail?'<br><span class="mini">VKN/TCKN …'+E(i.taxTail)+'</span>':""}</td><td>${ref(i)}</td><td class="r">${CM(i)(i.amount)}</td><td class="r">${CM(i)(i.vat||0)}<br><span class="mini">%${i.vatRate}</span></td><td class="r">${i.source==="elogo-api"&&i.status!=="issued"?`<button class="lnk" data-ref="${E(i.id)}">Yenile</button> · `:""}${i.pdf?`<button class="lnk g" data-pdf="${E(i.id)}">PDF</button> · `:""}<button class="lnk" data-edit="${E(i.id)}">Düzenle</button></td></tr>`).join(""):'<tr><td colspan="7" class="mini">Henüz fatura kaydı yok.</td></tr>'}</tbody></table></div></div>`;
iv.querySelectorAll("[data-new]").forEach(b=>b.addEventListener("click",()=>invForm(null,b.dataset.new==="-1"?null:open[+b.dataset.new])));
iv.querySelectorAll("[data-cat]").forEach(b=>b.addEventListener("click",()=>{CAT=b.dataset.cat;loadInv()}));
iv.querySelectorAll("[data-cut]").forEach(b=>b.addEventListener("click",()=>cutForm(open[+b.dataset.cut])));
iv.querySelectorAll("[data-manual]").forEach(b=>b.addEventListener("click",()=>manualForm()));
iv.querySelectorAll("[data-ref]").forEach(b=>b.addEventListener("click",async()=>{b.textContent="…";const r=await fetch("/api/admin/einvoice",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify({action:"refresh",id:b.dataset.ref})});const d=await r.json().catch(()=>({}));if(!r.ok)alert(d.error||"Durum alınamadı.");loadInv()}));
iv.querySelectorAll("[data-edit]").forEach(b=>b.addEventListener("click",()=>invForm(INV.find(i=>i.id===b.dataset.edit))));
iv.querySelectorAll("[data-pdf]").forEach(b=>b.addEventListener("click",async()=>{const w=window.open("","_blank");const r=await fetch("/api/admin/invoices?pdf="+encodeURIComponent(b.dataset.pdf),{headers:{Authorization:"Bearer "+tok()}});if(!r.ok){if(w)w.close();alert("PDF açılamadı.");return}const u=URL.createObjectURL(await r.blob());if(w)w.location=u;else location.href=u}))}
async function cutForm(pay){const f=$("invform");f.hidden=false;f.innerHTML='<p class="sub">Fatura bilgileri hazırlanıyor…</p>';f.scrollIntoView({behavior:"smooth",block:"start"});
const d=await get("/api/admin/einvoice?prep="+pay.kind+":"+encodeURIComponent(pay.id));if(!d||!d.buyer){f.innerHTML='<p class="sub">Ödeme bilgisi alınamadı.</p>';return}
renderCut(d,pay)}
function renderCut(d,pay){const f=$("invform");f.hidden=false;f.scrollIntoView({behavior:"smooth",block:"start"});
const b=d.buyer,l=d.lines[0],corp=b.kind==="corp",fd=x=>x?x.split("-").reverse().join("."):"—",tod=trD(Date.now());
const warn=[];if(d.missing&&!d.manual)warn.push("Bu ödemede sitede doldurulmuş fatura bilgisi yok: alıcı bilgilerini sen tamamla.");if(d.event.end&&d.event.end>=tod)warn.push("Etkinlik henüz bitmedi ("+fd(d.event.end)+"). Fatura şimdi de kesilebilir; iade olursa iade faturası gerekir.");if(d.deadline<tod)warn.push("7 günlük süre "+fd(d.deadline)+" tarihinde doldu. Yine de hemen kesmek en doğrusu.");if(b.id==="11111111111")warn.push("Kimlik numarası yerine 11111111111 kullanılacak (yabancı uyruklu / numara verilmemiş).");if(d.giftUsed>0)warn.push("Ödemenin "+TL(d.giftUsed)+" kısmı hediye çekiyle yapıldı. Çek satışında fatura kesilmediği için bu fatura atölyenin tamamını kapsıyor; çekle ödenen kısım açıklamaya yazıldı.");if(d.currency!=="TRY")warn.push("Döviz faturası: o günün TCMB kurunu gir.");
f.innerHTML=`<h3>Fatura kes · ${E(pay.name)}</h3><p class="sub">${d.manual?"Sitede kaydı olmayan ödeme: alıcının fatura bilgilerini sen gir.":"Bilgiler ödemeyi yapan kişinin sitede doldurduğu fatura bilgilerinden geldi. Kontrol et, gerekirse düzelt."} Fatura tarihi: <b>bugün (${fd(tod)})</b> · Etkinlik: <b>${E(d.event.text||"—")}</b> · Son gün: <b>${fd(d.deadline)}</b></p>${warn.map(w=>`<p class="cw">${E(w)}</p>`).join("")}<form id="cutf">
<label>Alıcı türü<select name="kind"><option value="ind" ${corp?"":"selected"}>Bireysel</option><option value="corp" ${corp?"selected":""}>Kurumsal</option></select></label><label class="w2">${corp?"Unvan":"Ad soyad"}<input name="name" required value="${E(b.name||"")}"></label><label>${corp?"VKN":"T.C. kimlik no"}<input name="id" required inputmode="numeric" maxlength="11" value="${E(b.id||"")}"></label>
<label class="cv" ${corp?"":"hidden"}>Vergi dairesi<input name="office" value="${E(b.office||"")}"></label><label class="w2">Adres<input name="street" required value="${E(b.street||"")}"></label><label>İlçe<input name="district" value="${E(b.district||"")}"></label><label>İl<input name="city" required value="${E(b.city||"")}"></label><label class="w2">E-posta<input name="email" value="${E(b.email||"")}"></label>
<label class="w4">Hizmet açıklaması<input name="line" required value="${E(l.name)}"></label><label>Tutar (KDV dahil, ${E(d.currency)})<input name="total" required inputmode="decimal" value="${String(l.total).replace(".",",")}"></label><label>KDV oranı<select name="vat">${[20,10,1,0].map(r=>`<option value="${r}" ${l.vatRate==r?"selected":""}>%${r}</option>`).join("")}</select></label>${d.currency!=="TRY"?'<label>Kur (1 '+E(d.currency)+' = ? TL)<input name="fx" required inputmode="decimal"></label>':""}
<label class="w4">Genel açıklamalar (her satır ayrı)<textarea name="notes" rows="3">${E(d.notes.join("\n"))}</textarea></label>
<label class="w4 ck"><input type="checkbox" name="mail" checked> Fatura kesilince PDF'i alıcının e-posta adresine gönder</label>
<div class="fx"><button class="btn solid" type="submit">Faturayı kes</button><button class="btn ghost" type="button" id="cutx">Vazgeç</button><span class="err" id="cuterr"></span></div></form>`;
const F=$("cutf");F.kind.onchange=()=>{F.querySelector(".cv").hidden=F.kind.value!=="corp"};$("cutx").onclick=()=>{f.hidden=true};
F.onsubmit=async e=>{e.preventDefault();const n=v=>Number(String(v).replace(/\./g,"").replace(",","."));const tot=n(F.total.value);
const body={action:"issue",confirm:true,mail:F.mail.checked,ref:d.ref,manual:d.manual||undefined,form:{buyer:{kind:F.kind.value,name:F.name.value,id:F.id.value,office:F.office.value,street:F.street.value,district:F.district.value,city:F.city.value,email:F.email.value,country:b.country,countryCode:b.countryCode,phone:b.phone},lines:[{name:F.line.value,total:tot,vatRate:+F.vat.value}],notes:F.notes.value.split("\n").map(x=>x.trim()).filter(Boolean),fx:F.fx?n(F.fx.value):null}};
if(!confirm(`${F.name.value} adına ${tot.toLocaleString("tr-TR",{minimumFractionDigits:2})} ${d.currency==="TRY"?"TL":d.currency} tutarında e-Arşiv fatura kesilecek.\n\nKesilen fatura geri alınamaz, yalnızca iptal edilebilir. Onaylıyor musun?`))return;
const bt=F.querySelector("[type=submit]");bt.disabled=true;$("cuterr").textContent="Fatura kesiliyor…";
const r=await fetch("/api/admin/einvoice",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify(body)});const x=await r.json().catch(()=>({}));
if(!r.ok){bt.disabled=false;$("cuterr").textContent=x.error==="owner_only"?"Fatura yalnızca yönetici hesabıyla kesilebilir.":(x.error||"Fatura kesilemedi.");return}
let inv=x.invoice;for(let t=0;t<4&&inv&&inv.status==="sending";t++){$("cuterr").textContent="eLogo işliyor…";await new Promise(z=>setTimeout(z,3000));const rr=await fetch("/api/admin/einvoice",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify({action:"refresh",id:inv.id})});const y=await rr.json().catch(()=>({}));if(y.invoice)inv=y.invoice}
alert(inv.status==="issued"?`Fatura kesildi: ${inv.no}${inv.mailedAt?"\nPDF alıcıya e-postayla gönderildi.":""}`:inv.status==="draft"?"Fatura eLogo Taslaklar ekranına düştü. Portaldan kontrol edip gönder.":inv.status==="failed"?"eLogo faturayı reddetti: "+(inv.error||""):"Fatura gönderildi, eLogo hâlâ işliyor. Listeden \"Yenile\"ye bas.");loadInv()}}
function manualForm(){const f=$("invform");f.hidden=false;const tod=trD(Date.now());
const P=Object.entries(EI.programs||{}).filter(([k,p])=>p.type==="atolye"||p.type==="kamp").sort((a,b)=>String(b[1].start||"").localeCompare(String(a[1].start||"")));
f.innerHTML=`<h3>Elle fatura kes</h3><p class="sub">Sitede kaydı olmayan bir ödeme için (ör. siteden önce havaleyle alınmış) e-Arşiv fatura keser. Önce ödemeyi tanımla; sonra fatura önizlemesi açılır. Fatura yalnızca sen onaylayınca kesilir.</p><form id="manf">
<label class="w2">Program<select name="pid"><option value="">— Listede yok, aşağıya yaz —</option>${P.map(([k,p])=>`<option value="${E(k)}">${E(p.title)}${p.text?" · "+E(p.text):""}</option>`).join("")}</select></label>
<label class="w2">Program adı<input name="title" required placeholder="ör. ISL – Meisner Tekniği (Scott Trost)"></label>
<label>Tür<select name="type"><option value="atolye">Atölye</option><option value="kamp">Kamp</option></select></label><label>Etkinlik tarihleri<input name="etext" placeholder="ör. 28–29 Kasım 2026"></label><label>Etkinlik bitiş günü<input name="eend" type="date"></label><label>Katılımcı(lar)<input name="part" required></label>
<label>Ödeme yöntemi<select name="method"><option value="bank">Havale/EFT</option><option value="card">Kredi kartı</option></select></label><label>Ödeme tarihi<input name="pdate" type="date" required max="${tod}"></label><label>Tutar (KDV dahil, TL)<input name="amt" required inputmode="decimal"></label>
<div class="fx"><button class="btn solid" type="submit">Fatura önizlemesine geç</button><button class="btn ghost" type="button" id="manx">Vazgeç</button><span class="err" id="manerr"></span></div></form>`;
f.scrollIntoView({behavior:"smooth",block:"start"});$("manx").onclick=()=>{f.hidden=true};const F=$("manf");
F.pid.onchange=()=>{const p=EI.programs[F.pid.value];if(p){F.title.value=p.title;F.type.value=p.type==="kamp"?"kamp":"atolye";F.etext.value=p.text||"";F.eend.value=p.end||""}};
F.onsubmit=e=>{e.preventDefault();const n=v=>Number(String(v).replace(/\./g,"").replace(",","."));const amt=n(F.amt.value),title=F.title.value.trim(),part=F.part.value.trim(),et=F.etext.value.trim();
if(!(amt>0)){$("manerr").textContent="Tutar geçersiz.";return}
const lab=F.type.value==="kamp"?"Kamp":"Atölye",svc="Atölye Eğitim ve Organizasyon Hizmet Bedeli";
const end=F.eend.value||null,dl=(x=>{const d=new Date(x+"T12:00:00Z");d.setUTCDate(d.getUTCDate()+7);return d.toISOString().slice(0,10)})(end||F.pdate.value);
renderCut({ref:{kind:"manual"},manual:{type:F.type.value,title,eventText:et,eventEnd:end,participant:part,method:F.method.value,payDate:F.pdate.value,amount:amt},missing:true,giftUsed:0,currency:"TRY",
buyer:{kind:"ind",id:"",name:part,street:"",district:"",city:"",email:"",country:"Türkiye",countryCode:"TR",phone:""},
lines:[{name:svc,total:amt,vatRate:20}],notes:[lab+" Adı: "+title,...(et?[lab+" Tarihleri: "+et]:[]),lab+" Katılımcısı: "+part],event:{end,text:et},deadline:dl},{name:part})}}
function invForm(inv,pay){const f=$("invform");f.hidden=false;const v=inv||{};const today=trD(Date.now());
const opts=PAYS.map((p,k)=>`<option value="${k}" ${(inv&&inv.ref&&inv.ref.id===p.id)||(pay&&pay.id===p.id)?"selected":""}>${E(new Date(p.at).toLocaleDateString("tr-TR")+" · "+p.name+" · "+p.what+" · "+TL(p.amt))}</option>`).join("");
f.innerHTML=`<h3>${inv?"Faturayı düzenle":"Fatura ekle"}</h3><p class="sub">eLogo'da kestiğin faturanın bilgilerini gir. T.C. kimlik / vergi numarasının tamamı saklanmaz, yalnızca son 4 hanesi.</p><form id="invf">
<label>Fatura no<input name="no" required value="${E(v.no||"")}" placeholder="ör. NOE2026000000123"></label><label>Tarih<input name="date" type="date" required value="${E(v.date||(pay?trD(pay.at):today))}"></label><label>Tür<select name="type">${["e-Arşiv","e-Fatura","Kâğıt"].map(t=>`<option ${v.type===t?"selected":""}>${t}</option>`).join("")}</select></label><label>ETTN (isteğe bağlı)<input name="ettn" value="${E(v.ettn||"")}"></label>
<label class="w2">Alıcı adı / unvanı<input name="name" required value="${E(v.name||(pay?pay.name:""))}"></label><label>E-posta<input name="email" value="${E(v.email||(pay?pay.email:""))}"></label><label>VKN/TCKN son 4<input name="taxTail" inputmode="numeric" maxlength="4" value="${E(v.taxTail||"")}"></label>
<label>Tutar (KDV dahil, TL)<input name="amount" required inputmode="decimal" value="${E(v.amount!=null?String(v.amount).replace(".",","):(pay?String(pay.amt).replace(".",","):""))}"></label><label>KDV oranı<select name="vatRate">${[20,10,1,0].map(r=>`<option value="${r}" ${(v.vatRate??20)==r?"selected":""}>%${r}</option>`).join("")}</select></label><label>Tür<select name="category">${CATS.slice(1).map(([k,l])=>`<option value="${k}" ${(inv?icat(v):(pay?pay.cat:(CAT!=="all"?CAT:"program")))===k?"selected":""}>${l}</option>`).join("")}</select></label><label class="w2">Açıklama<input name="desc" value="${E(v.desc||(pay?pay.what:""))}"></label>
<label class="w4">İlgili ödeme<select name="ref"><option value="">— Eşleştirme yok —</option>${opts}</select></label><label class="w2">Not<input name="note" value="${E(v.note||"")}"></label><label class="w2">Fatura PDF'i ${v.pdf?"(yüklü, yenisini seçersen değişir)":"(isteğe bağlı, en fazla 3 MB)"}<input name="pdf" type="file" accept="application/pdf"></label>
<div class="fx"><button class="btn solid" type="submit">Kaydet</button><button class="btn ghost" type="button" id="invx">Vazgeç</button>${inv?'<button class="btn ghost" type="button" id="invdel" style="margin-left:auto">Sil</button>':""}<span class="err" id="inverr"></span></div></form>`;
f.scrollIntoView({behavior:"smooth",block:"start"});$("invx").onclick=()=>{f.hidden=true};
if(inv)$("invdel").onclick=async()=>{if(!confirm(v.no+" numaralı fatura kaydı silinsin mi? (eLogo'daki fatura etkilenmez)"))return;await fetch("/api/admin/invoices",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify({action:"delete",id:inv.id,confirm:true})});loadInv()};
$("invf").onsubmit=async e=>{e.preventDefault();const fd=new FormData(e.target),o=Object.fromEntries(fd);delete o.pdf;const k=o.ref;o.ref=k!==""&&PAYS[+k]?{kind:PAYS[+k].kind,id:PAYS[+k].id}:null;
const file=fd.get("pdf");if(file&&file.size){if(file.size>3*1024*1024){$("inverr").textContent="PDF 3 MB'tan büyük.";return}o.pdf=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(file)})}
o.action=inv?"update":"create";if(inv)o.id=inv.id;$("inverr").textContent="Kaydediliyor…";
const r=await fetch("/api/admin/invoices",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify(o)});const d=await r.json().catch(()=>({}));if(!r.ok){$("inverr").textContent=d.error||"Kaydedilemedi.";return}loadInv()}}

// Giderler ve kârlılık
const ECAT={egitmen:"Eğitmen ücreti",konaklama:"Konaklama / otel",mekan:"Mekân / salon",ulasim:"Ulaşım / uçak",yemek:"Yemek / ikram",tanitim:"Tanıtım / reklam",malzeme:"Malzeme / baskı",tercume:"Tercüme",personel:"Personel / asistan",komisyon:"Banka / POS komisyonu",diger:"Diğer"},EPAY={no:"NO Yapım",vajra:"Vajra Theatre",diger:"Diğer"};
let EXP=[],EPF="",EPR={};
async function loadExp(){ev.innerHTML='<p class="sub">Yükleniyor…</p>';const [rx,ra,ro,re]=await Promise.all([get("/api/admin/expenses"),get("/api/admin/applications"),get("/api/admin/orders"),get("/api/admin/einvoice")]);
EXP=(rx&&rx.items)||[];EPR=(re&&re.programs)||{};const A=(ra&&ra.applications)||[],O=((ro&&ro.orders)||[]).filter(o=>o.status==="paid"&&o.programId&&o.type!=="gift"&&o.type!=="shop");const hasOid=new Set(O.map(o=>o.orderId)),hasApp=new Set(O.map(o=>o.appId).filter(Boolean));
const R={};const row=id=>R[id]||(R[id]={id,title:id==="genel"?"Genel giderler":(EPR[id]&&EPR[id].title)||id,start:EPR[id]&&EPR[id].start,vat:EPR[id]?EPR[id].vat:20,n:0,gross:0,inc:0,exp:0});
O.forEach(o=>{const r=row(o.programId);r.n+=o.seats||1;r.gross+=(Number(o.amount)||0)+(Number(o.giftUsed)||0)||(o.paidBy==="gift"?Number(o.listPrice)||0:0)});
A.filter(a=>a.status==="paid"&&a.programId&&!["pair","transfer"].includes(a.paidBy)&&!(a.orderId&&hasOid.has(a.orderId))&&!hasApp.has(a.id)).forEach(a=>{const r=row(a.programId);r.n+=1;r.gross+=Number(a.amountDue)||0});
EXP.forEach(e=>{const id=e.programId==="diger"?"diger:"+(e.programLabel||"?"):e.programId;const r=row(id);if(e.programId==="diger")r.title=e.programLabel||"Diğer program";if(e.kind==="income")r.inc+=e.net;else r.exp+=e.net});
const rows=Object.values(R).map(r=>{r.rev=Math.round((r.gross/(1+(r.vat||0)/100)+r.inc)*100)/100;r.profit=Math.round((r.rev-r.exp)*100)/100;return r}).sort((a,b)=>a.id==="genel"?1:b.id==="genel"?-1:String(b.start||"").localeCompare(String(a.start||"")));
const T=rows.reduce((t,r)=>({rev:t.rev+r.rev,exp:t.exp+r.exp}),{rev:0,exp:0});T.profit=T.rev-T.exp;
const pc=v=>`<span class="${v<0?"neg":"pos"}">${TL(v)}</span>`,mg=r=>r.rev>0?Math.round(r.profit/r.rev*100)+"%":"—";
const list=EXP.filter(e=>!EPF||(e.programId==="diger"?"diger:"+(e.programLabel||"?"):e.programId)===EPF);
const opts=`<option value="genel">Genel gider (programa bağlı değil)</option>${Object.entries(EPR).sort((a,b)=>String(b[1].start||"").localeCompare(String(a[1].start||""))).map(([k,p])=>`<option value="${E(k)}">${E(p.title)}${p.start?" · "+E(p.start.split("-").reverse().join(".")):""}</option>`).join("")}<option value="diger">Diğer / geçmiş program (adını yaz)</option>`;
ev.innerHTML=`<div class="ik"><div><b>${TL(T.rev)}</b><span>Toplam gelir (KDV hariç)</span></div><div><b>${TL(T.exp)}</b><span>Toplam gider (KDV hariç)</span></div><div class="${T.profit<0?"warn":""}"><b>${TL(T.profit)}</b><span>Kâr</span></div></div>
<div class="ic2" id="expform" hidden></div>
<div class="ic2"><h3>Program kârlılığı</h3><p class="sub">Gelir: siteden ve havaleyle alınan ödemeler (hediye çekiyle ödenen kısım dahil, KDV hariç) ve elle girilen site dışı gelirler. Gider: KDV hariç tutar. Bir satıra tıklayınca giderleri aşağıda süzülür.</p><div class="tw"><table><thead><tr><th>Program</th><th class="r">Kişi</th><th class="r">Gelir</th><th class="r">Gider</th><th class="r">Kâr</th><th class="r">Marj</th></tr></thead><tbody>${rows.length?rows.map(r=>`<tr data-pf="${E(r.id)}" class="${EPF===r.id?"sel":""}"><td><b>${E(r.title)}</b>${r.start?'<br><span class="mini">'+E(r.start.split("-").reverse().join("."))+'</span>':""}</td><td class="r">${r.n||"—"}</td><td class="r">${TL(r.rev)}</td><td class="r">${TL(r.exp)}</td><td class="r">${pc(r.profit)}</td><td class="r">${mg(r)}</td></tr>`).join(""):'<tr><td colspan="6" class="mini">Henüz veri yok.</td></tr>'}</tbody><tfoot><tr><td>Toplam</td><td></td><td class="r">${TL(T.rev)}</td><td class="r">${TL(T.exp)}</td><td class="r">${pc(T.profit)}</td><td class="r">${T.rev>0?Math.round(T.profit/T.rev*100)+"%":"—"}</td></tr></tfoot></table></div></div>
${(()=>{const gid=e=>e.programId==="diger"?"diger:"+(e.programLabel||"?"):e.programId;const G={};EXP.forEach(e=>{(G[gid(e)]=G[gid(e)]||[]).push(e)});const order=Object.keys(G).sort((a,b)=>a==="genel"?1:b==="genel"?-1:String((R[b]||{}).start||"").localeCompare(String((R[a]||{}).start||"")));const keys=EPF?[EPF]:order;const ttl=k=>k==="genel"?"Günlük / genel giderler":(R[k]||{}).title||k;
const rowh=e=>`<tr><td>${E(e.date.split("-").reverse().join("."))}</td><td>${e.kind==="income"?'<span class="cat c-shop">Site dışı gelir</span>':'<span class="cat c-program">'+E(ECAT[e.category]||e.category)+'</span>'}</td><td>${E(e.desc||"")}${e.vendor?'<br><span class="mini">'+E(e.vendor)+'</span>':""}</td><td>${E(EPAY[e.payer]||"")}</td><td class="r">${e.currency!=="TRY"?Number(e.amount).toLocaleString("tr-TR",{minimumFractionDigits:2})+" "+E(e.currency)+'<br><span class="mini">'+TL(e.tl)+'</span>':TL(e.tl)}${e.vatRate?'<br><span class="mini">KDV %'+e.vatRate+'</span>':""}</td><td class="r">${e.docType?`<button class="lnk g" data-edoc="${E(e.id)}">Belge</button> · `:""}<button class="lnk" data-eedit="${E(e.id)}">Düzenle</button></td></tr>`;
const card=k=>{const L=(G[k]||[]).slice().sort((a,b)=>String(b.date).localeCompare(String(a.date)));const ex=L.filter(e=>e.kind!=="income"),inc=L.filter(e=>e.kind==="income");const sx=ex.reduce((s,e)=>s+(Number(e.tl)||0),0),si=inc.reduce((s,e)=>s+(Number(e.tl)||0),0);const C={};ex.forEach(e=>{C[e.category]=(C[e.category]||0)+(Number(e.tl)||0)});const cats=Object.entries(C).sort((a,b)=>b[1]-a[1]).map(([c,v])=>`<span class="cat c-program" style="margin:0 6px 6px 0;display:inline-block">${E(ECAT[c]||c)} · ${TL(v)}</span>`).join("");const r=R[k]||{};
return `<details class="ic2" ${EPF||k!=="genel"&&order.length<=4?"open":""} style="padding:0"><summary style="cursor:pointer;padding:18px 20px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center"><span><b style="font-size:17px">${E(ttl(k))}</b>${r.start&&k!=="genel"?' <span class="mini">· '+E(r.start.split("-").reverse().join("."))+'</span>':""}<br><span class="mini">${L.length} kayıt${k==="genel"?" · programa bağlı olmayan ofis, abonelik, günlük giderler":""}</span></span><span style="text-align:right"><b>${TL(sx)}</b> <span class="mini">gider (KDV dahil)</span>${si?'<br><span class="mini">+ '+TL(si)+' site dışı gelir</span>':""}${k!=="genel"&&r.rev!=null?'<br><span class="mini">Kâr (KDV hariç): '+pc(r.profit)+'</span>':""}</span></summary><div style="padding:0 20px 18px">${cats?'<div style="margin-bottom:10px">'+cats+'</div>':""}<div style="display:flex;gap:8px;margin-bottom:10px"><button class="btn ghost" data-enew="expense" data-eprog="${E(k)}" style="min-height:36px">+ Bu programa gider ekle</button>${k!=="genel"?`<button class="btn ghost" data-enew="income" data-eprog="${E(k)}" style="min-height:36px">+ Site dışı gelir</button>`:""}</div><div class="tw"><table><thead><tr><th>Tarih</th><th>Tür</th><th>Açıklama</th><th>Ödeyen</th><th class="r">Tutar</th><th></th></tr></thead><tbody>${L.length?L.map(rowh).join(""):'<tr><td colspan="6" class="mini">Bu programda kayıt yok.</td></tr>'}</tbody></table></div></div></details>`};
return `<div class="ic2"><div style="display:flex;justify-content:space-between;align-items:flex-end;gap:12px;flex-wrap:wrap"><div><h3>Gider ve gelir kayıtları · program program</h3><p class="sub">Her atölye ve kampın giderleri ayrı. Günlük / genel giderler en altta.${EPF?' · <button class="lnk" id="epclr">Tümünü göster</button>':""}</p></div><div style="display:flex;gap:8px"><button class="btn ghost" data-enew="income" style="min-height:40px">+ Site dışı gelir</button><button class="btn solid" data-enew="expense" style="min-height:40px">+ Gider ekle</button></div></div>${order.length?"":'<p class="mini">Kayıt yok. "+ Gider ekle" ile başla.</p>'}</div>${keys.filter(k=>G[k]||k===EPF).map(card).join("")}`})()}`;
ev.querySelectorAll("[data-pf]").forEach(t=>t.addEventListener("click",()=>{EPF=EPF===t.dataset.pf?"":t.dataset.pf;loadExp()}));const ec=$("epclr");if(ec)ec.onclick=()=>{EPF="";loadExp()};
ev.querySelectorAll("[data-enew]").forEach(b=>b.addEventListener("click",()=>expForm(null,b.dataset.enew,opts,b.dataset.eprog)));
ev.querySelectorAll("[data-eedit]").forEach(b=>b.addEventListener("click",()=>expForm(EXP.find(x=>x.id===b.dataset.eedit),null,opts)));
ev.querySelectorAll("[data-edoc]").forEach(b=>b.addEventListener("click",async()=>{const w=window.open("","_blank");const r=await fetch("/api/admin/expenses?doc="+encodeURIComponent(b.dataset.edoc),{headers:{Authorization:"Bearer "+tok()}});if(!r.ok){if(w)w.close();alert("Belge açılamadı.");return}const u=URL.createObjectURL(await r.blob());if(w)w.location=u;else location.href=u}))}
function expForm(x,kind,opts,prog){const f=$("expform");f.hidden=false;const v=x||{kind,date:trD(Date.now()),currency:"TRY",payer:"no",vatRate:kind==="income"?20:0,programId:prog&&!prog.startsWith("diger:")?prog:prog&&prog.startsWith("diger:")?"diger":EPF&&!EPF.startsWith("diger:")?EPF:"genel",programLabel:prog&&prog.startsWith("diger:")?prog.slice(6):""};const inc=v.kind==="income";
f.innerHTML=`<h3>${x?"Kaydı düzenle":inc?"Site dışı gelir ekle":"Gider ekle"}</h3><p class="sub">${inc?"Siteden geçmeyen ödemeler: elden, başka hesaba havale, kurum ödemesi vb.":"Eğitmen ücreti, otel, mekân, uçak gibi masraflar. Döviz ödemelerde o günün kurunu yaz; TL karşılığı hesaplanır."}</p><form id="expf">
<label>Tarih<input name="date" type="date" required value="${E(v.date||"")}"></label><label class="w2">Program<select name="programId">${opts}</select></label><label class="pl" ${v.programId==="diger"?"":"hidden"}>Program adı<input name="programLabel" value="${E(v.programLabel||"")}"></label>
${inc?"":`<label>Kategori<select name="category">${Object.entries(ECAT).map(([k,l])=>`<option value="${k}" ${v.category===k?"selected":""}>${l}</option>`).join("")}</select></label>`}<label class="w2">Açıklama<input name="desc" value="${E(v.desc||"")}" placeholder="${inc?"ör. 3 kişi elden ödeme":"ör. Max Webster eğitmen ücreti"}"></label><label>${inc?"Kimden":"Kime ödendi"}<input name="vendor" value="${E(v.vendor||"")}"></label>
<label>Tutar<input name="amount" required inputmode="decimal" value="${v.amount!=null?String(v.amount).replace(".",","):""}"></label><label>Para birimi<select name="currency">${["TRY","EUR","GBP","USD"].map(c=>`<option ${v.currency===c?"selected":""}>${c}</option>`).join("")}</select></label><label class="fxl" ${v.currency&&v.currency!=="TRY"?"":"hidden"}>Kur (1 döviz = ? TL)<input name="fx" inputmode="decimal" value="${v.fx&&v.currency!=="TRY"?String(v.fx).replace(".",","):""}"></label><label>KDV oranı (tutarın içinde)<select name="vatRate">${[0,1,10,20].map(r=>`<option value="${r}" ${(v.vatRate||0)==r?"selected":""}>${r?"%"+r:"KDV yok"}</option>`).join("")}</select></label>
<label>${inc?"Tahsil eden":"Ödeyen"}<select name="payer">${Object.entries(EPAY).map(([k,l])=>`<option value="${k}" ${v.payer===k?"selected":""}>${l}</option>`).join("")}</select></label><label class="w2">Belge (fatura / dekont, PDF·JPG·PNG, en fazla 4 MB)${v.docType?" · yüklü":""}<input name="doc" type="file" accept="application/pdf,image/jpeg,image/png"></label><label class="w4">Not<input name="note" value="${E(v.note||"")}"></label>
<div class="fx"><button class="btn solid" type="submit">Kaydet</button><button class="btn ghost" type="button" id="expx">Vazgeç</button>${x?'<button class="btn ghost" type="button" id="expdel" style="margin-left:auto">Sil</button>':""}<span class="err" id="experr"></span></div></form>`;
const F=$("expf");F.programId.value=v.programId||"genel";F.programId.onchange=()=>{F.querySelector(".pl").hidden=F.programId.value!=="diger"};F.currency.onchange=()=>{F.querySelector(".fxl").hidden=F.currency.value==="TRY"};
f.scrollIntoView({behavior:"smooth",block:"start"});$("expx").onclick=()=>{f.hidden=true};
if(x)$("expdel").onclick=async()=>{if(!confirm("Bu kayıt silinsin mi? Geri alınamaz."))return;const r=await fetch("/api/admin/expenses",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify({action:"delete",id:x.id,confirm:true})});const d=await r.json().catch(()=>({}));if(!r.ok){$("experr").textContent=d.error==="owner_only"?"Silme yalnızca yönetici hesabıyla yapılabilir.":(d.error||"Silinemedi.");return}loadExp()};
F.onsubmit=async e=>{e.preventDefault();const fd=new FormData(F),o=Object.fromEntries(fd);delete o.doc;o.kind=v.kind;const file=fd.get("doc");if(file&&file.size){if(file.size>4*1024*1024){$("experr").textContent="Belge 4 MB'tan büyük.";return}o.doc=await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(file)})}
o.action=x?"update":"create";if(x)o.id=x.id;$("experr").textContent="Kaydediliyor…";const r=await fetch("/api/admin/expenses",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify(o)});const d=await r.json().catch(()=>({}));if(!r.ok){$("experr").textContent=d.error||"Kaydedilemedi.";return}loadExp()}}

// Bilet paylaşımları
const TST={checking:["Kontrol ediliyor","#7a5600","#fff4d6"],ready:["Doğrulandı · kanala hazır","#1a4fa0","#e4efff"],posted:["Kanalda yayında","#1d7a46","#e7f4ea"],done:["Bitti ❌","#555","#eee"],unverified:["Doğrulanamadı · bağlantı istendi","#9a3324","#f3e3e0"],review:["Kontrol gerekiyor","#9a3324","#f3e3e0"],rejected:["Paylaşılmadı","#777","#eee"]};
async function loadTix(){const d=await get("/api/admin/tickets");const L=(d&&d.tickets)||[];$("n-tix").textContent=L.filter(t=>t.status==="ready"||t.status==="review").length||"";
tv.innerHTML=L.length?L.map(t=>{const s=TST[t.status]||[t.status,"#555","#eee"],f=t.fields||{};return `<div class="tk"><div class="tkh"><span class="tks" style="color:${s[1]};background:${s[2]}">${s[0]}</span><b>${E(f.event||"(etkinlik adı yok)")}</b><span class="tkd">${E(f.when||"")}${f.venue?" · "+E(f.venue):""}</span><span class="tka">${ago(t.createdAt)}</span></div>
<div class="tkb"><pre>${E(t.post||t.raw)}</pre><div class="tkm">${t.reason?`<p><b>Asistanın notu:</b> ${E(t.reason)}</p>`:""}${t.source?`<p><b>Kaynak:</b> <a href="${E(t.source)}" target="_blank" rel="noopener">${E(t.source.replace(/^https?:\/\//,"").slice(0,60))}</a></p>`:""}<p><b>Paylaşan:</b> ${E(t.name||"")} · <a href="https://wa.me/${E(t.waid)}" target="_blank" rel="noopener">WhatsApp</a></p>
<div class="tkx">${t.post?`<button class="btn solid" data-tcopy="${E(t.id)}">Kanal metnini kopyala</button>`:""}${["ready","review","unverified"].includes(t.status)?`<button class="btn ghost" data-tact="posted" data-id="${E(t.id)}">Kanalda paylaştım</button>`:""}${t.status==="review"||t.status==="unverified"?`<button class="btn ghost" data-tact="approve" data-id="${E(t.id)}">Yine de onayla</button>`:""}${t.status!=="done"?`<button class="btn ghost" data-tact="done" data-id="${E(t.id)}">Bitti olarak işaretle</button>`:""}</div></div></div></div>`}).join(""):'<p class="sub">Henüz bilet paylaşımı yok. Biri WhatsApp\'tan bilet paylaşmak istediğinde burada görünecek.</p>';
tv.querySelectorAll("[data-tcopy]").forEach(b=>b.addEventListener("click",()=>{const t=L.find(x=>x.id===b.dataset.tcopy);navigator.clipboard.writeText(t.post).then(()=>{b.textContent="Kopyalandı ✓"})}));
tv.querySelectorAll("[data-tact]").forEach(b=>b.addEventListener("click",async()=>{await fetch("/api/admin/tickets",{method:"POST",headers:{Authorization:"Bearer "+tok(),"Content-Type":"application/json"},body:JSON.stringify({id:b.dataset.id,action:b.dataset.tact})});loadTix()}))}
setTimeout(()=>get("/api/admin/tickets").then(d=>{if(d)$("n-tix").textContent=(d.tickets||[]).filter(t=>t.status==="ready"||t.status==="review").length||""}),2500);
// Selam ve canlı Türkiye saati
const GREET=[[5, ["Bugün sahne bizim, hadi başlayalım", "Erken kalkan oyuncu rolü kapar", "Yeni bir gün, yeni bir perde", "Bugün birinin hayatı bir atölyeyle değişecek", "İlk kahve, ilk zafer", "Güne alkışla başla"]], [9, ["Bugünün sahnesi senin", "Her başvuru bir hikâyenin ilk sahnesi", "Bugün kapalı gişe bir gün olacak", "Işıklar yandı, tempo bizde", "Bugün birini sahneye çıkaracağız", "Hazırız, perde!"]], [12, ["Yarı yoldayız, en güzel sahne şimdi", "Antrakt kısa, enerji yüksek", "Bir çay al, ikinci perde daha güçlü", "Bugün iyi gidiyor, devam", "Durmak yok, sahne sıcak", "Öğleden sonra da alkış bizim"]], [14, ["İkinci perde her zaman daha güçlüdür", "Tempo yüksek, alkış yakın", "Bu saatler kayıt saatleri, hadi", "Bugünü kapalı gişe kapatalım", "Sahnede kalan kazanır", "Bir mesaj, bir başvuru, bir hayal"]], [18, ["Işıklar kararıyor, bizim saatimiz geldi", "Gün güzel geçti, final daha güzel olsun", "Alkış saati yaklaşıyor", "Bu akşam da sahne bizim", "Perde kapanmadan son bir hamle", "Bugün iyi oynadık"]], [22, ["Gösteri bitti, emeğin sahnede kaldı", "Yarının kayıtları bu gece hazırlanır", "Kulis ışıkları hâlâ yanıyor, sen de", "Bugün harikaydık, yarın daha iyi", "Gece ekibine alkış", "Son bir bakış, sonra dinlen"]], [24, []]];
const NIGHT=["Bu saatte sahne bizim", "Hayalet ışığı yanık, korkma", "Herkes uyurken biz büyüyoruz", "Büyük oyunlar gece yazılır", "Boş salonda tek spot: sen", "Yarın bu emeğin alkışını alacağız"];
function trNow(){const p=Object.fromEntries(new Intl.DateTimeFormat("tr-TR",{timeZone:"Europe/Istanbul",hour:"2-digit",minute:"2-digit",hourCycle:"h23",weekday:"long",day:"numeric",month:"long",year:"numeric"}).formatToParts(new Date()).map(x=>[x.type,x.value]));return p}
function greet(){const p=trNow(),h=+p.hour;let pool=NIGHT;for(let i=0;i<GREET.length-1;i++)if(h>=GREET[i][0]&&h<GREET[i+1][0])pool=GREET[i][1];
const seed=(+p.day*7+h)%pool.length,w=$("a2who");if(w)w.innerHTML=`<span class="g">${pool[seed]}</span><span class="d">${p.weekday}, ${p.day} ${p.month} · <span class="t">${p.hour}:${p.minute}</span> TSİ</span>`}
greet();setInterval(greet,15000);
// Panel açılınca Özet ile başla
let first=true;const start=()=>{if(!P.hidden&&first){first=false;ht.click()}};new MutationObserver(start).observe(P,{attributes:true,attributeFilter:["hidden"]});setTimeout(start,50);
setInterval(()=>{if(!hv.hidden&&!document.hidden)loadHome()},120000);
})()</script>'''


def main():
    s = F.read_text()
    s = re.sub(r'<style id="a2-css">.*?</style>|<script id="a2-js">.*?</script>', '', s, flags=re.S)
    # İptal (ödeme süresi doldu) durumu: etiket, filtre seçeneği ve renk
    s = s.replace("rejected:'Reddedildi'};", "rejected:'Reddedildi', cancelled:'İptal · ödeme süresi doldu'};", 1)
    if 'value="cancelled"' not in s:
        s = s.replace('<option value="paid">Ödendi</option>', '<option value="paid">Ödendi</option><option value="cancelled">İptal · ödeme süresi doldu</option>', 1)
    # İptaller varsayılan listede gizli; durum filtresinden "İptal" seçilince görünür. 30 gün sonra otomatik silinir.
    s = s.replace("(q || o.status !== 'paid')", "(q || (o.status !== 'paid' && o.status !== 'cancelled'))", 1)
    s = s.replace('<option value="">Tüm başvurular (ödenenler hariç)</option>', '<option value="">Tüm başvurular (ödenenler ve iptaller hariç)</option>', 1)
    s = s.replace('<option value="cancelled">İptal · ödeme süresi doldu</option>', '<option value="cancelled">İptaller · 30 gün sonra otomatik silinir</option>', 1)
    s = s.replace('</head>', CSS + '</head>', 1)
    j = s.rindex('</body>')
    s = s[:j] + JS + s[j:]
    F.write_text(s)
    print('admin2: panel yeni düzen')


if __name__ == '__main__':
    main()
