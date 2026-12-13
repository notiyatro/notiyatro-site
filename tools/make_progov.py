# Panelden değiştirilen program fiyatını sitedeki "Ücret" satırlarına uygular (8 dil).
# /api/status, fiyatı değişen programlar için {b: ilk fiyat, n: yeni fiyat, bp/np: Birlikte Gel} döner;
# betik yalnızca o programın kartı (li#p-<id>) ve program sayfası (#prog[data-id]) içindeki TL tutarlarını değiştirir.
import re, glob
ROOT = '/home/claude/notiyatro'
JS = r'''<script id="pov-js">(()=>{const done=new WeakSet,NUM=/(\d{1,3}(?:([.,   ])\d{3})+|\d{4,})(?=\s?TL)/g;
const fmt=(n,s)=>s?String(n).replace(/\B(?=(\d{3})+(?!\d))/g,s):String(n),val=m=>+m.replace(/\D/g,'');
const fix=(t,f)=>{let o=t;if(f.bp&&!f.np){const p=o.split(' · ');for(let i=p.length-1;i>0;i--){const ms=p[i].match(NUM)||[];if(ms.some(m=>val(m)===f.bp)){const tail=p[i].replace(/^[\s\S]*?TL \+ (MwSt\.|[^\s.]+)/,'');p[i-1]+=tail;p.splice(i,1)}}o=p.join(' · ')}
return o.replace(NUM,(m,_,s)=>{const v=val(m);return f.n&&v===f.b?fmt(f.n,s):(f.np&&v===f.bp?fmt(f.np,s):m)})};
const LG=(document.documentElement.lang||'tr').slice(0,2),CL={tr:'Son kayıt',en:'Registration closes',de:'Anmeldeschluss',ru:'Запись до',fr:'Clôture des inscriptions',es:'Cierre de inscripciones',it:'Chiusura iscrizioni',el:'Λήξη εγγραφών'};
const closeTxt=c=>{try{return (CL[LG]||CL.en)+': '+new Date(c).toLocaleString(LG,{day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',timeZone:'Europe/Istanbul'})}catch(_){return ''}};
let ST=null;const run=()=>{if(!ST)return;for(const id in ST){const x=ST[id]||{},f=x.fee;if(!f&&!x.close)continue;
document.querySelectorAll('li#p-'+CSS.escape(id)+',#prog[data-id="'+id+'"]').forEach(root=>{if(f){const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(done.has(n)||n.nodeValue.indexOf('TL')<0)continue;const v=fix(n.nodeValue,f);done.add(n);if(v!==n.nodeValue)n.nodeValue=v}}
if(x.close)root.querySelectorAll('.inote').forEach(e=>{if(done.has(e))return;done.add(e);const t=e.textContent,i=t.indexOf('. ');e.textContent=(i>0?t.slice(0,i+1)+' ':'')+closeTxt(x.close)+'.'})})}};
fetch('/api/status').then(r=>r.ok?r.json():{}).then(st=>{if(!Object.values(st).some(x=>x&&(x.fee||x.close)))return;ST=st;run();new MutationObserver(run).observe(document.body,{childList:true,subtree:true})}).catch(()=>{})})()</script>'''
RX = re.compile(r'<script id="pov-js">.*?</script>', re.S)
n = 0
for f in glob.glob(f'{ROOT}/**/index.html', recursive=True):
    if '/yonetim/' in f or '/node_modules/' in f: continue
    s = open(f).read()
    if 'id="p-' not in s and 'id="prog"' not in s and "id=\"p-${" not in s: continue
    t = RX.sub('', s).replace('</body>', JS + '</body>', 1)
    if t != s: open(f, 'w').write(t); n += 1
print('progov', n)
