// Yönetim paneli: tarayıcının confirm / prompt / alert pencerelerini sayfa içi onay kutusuyla değiştirir.
// Onay adımı aynen kalır; yalnızca tarayıcı penceresi yerine sayfanın içinde gösterilir
// (bazı tarayıcılar ve otomasyon araçları native pencereleri kendiliğinden kapatıyor).
// confirm(x) -> await askOk(x) · prompt(x, d) -> await askText(x, d) · alert(x) -> notify(x)
import fs from 'node:fs';
import * as acorn from 'acorn';
import * as walk from 'acorn-walk';

const FILE = process.argv[2] || '/home/claude/notiyatro/yonetim/index.html';
let html = fs.readFileSync(FILE, 'utf8');
if (html.includes('id="np-js"')) { console.log('noprompt: zaten uygulanmış'); process.exit(0); }

const HELPER = `<style id="np-css">.np-ov{position:fixed;inset:0;z-index:9999;background:rgba(20,18,12,.45);display:flex;align-items:center;justify-content:center;padding:18px}.np-box{background:#F3EFD8;color:#111;border-radius:18px;max-width:520px;width:100%;padding:22px 22px 18px;box-shadow:0 18px 50px rgba(0,0,0,.25);font:inherit}.np-msg{white-space:pre-wrap;line-height:1.5;margin:0 0 16px;font-size:15px}.np-in{width:100%;box-sizing:border-box;margin:0 0 14px;padding:11px 12px;border:1.5px solid #111;border-radius:10px;background:#fff;font:inherit}.np-act{display:flex;gap:10px;flex-wrap:wrap;justify-content:flex-end}.np-act button{min-height:44px;padding:0 18px;border-radius:999px;border:1.5px solid #111;background:#fff;color:#111;font:inherit;font-weight:700;cursor:pointer}.np-act .np-ok{background:#E4452F;border-color:#E4452F;color:#fff}</style>
<script id="np-js">(function(){
function box(msg,opt){return new Promise(function(done){
var ov=document.createElement("div");ov.className="np-ov";ov.setAttribute("role","dialog");ov.setAttribute("aria-modal","true");
var b=document.createElement("div");b.className="np-box";var p=document.createElement("p");p.className="np-msg";p.textContent=String(msg==null?"":msg);b.appendChild(p);
var inp=null;if(opt.input){inp=document.createElement("input");inp.className="np-in";inp.value=opt.value||"";b.appendChild(inp)}
var act=document.createElement("div");act.className="np-act";
function end(v){document.removeEventListener("keydown",key,true);ov.remove();done(v)}
if(opt.cancel){var c=document.createElement("button");c.type="button";c.textContent="Vazgeç";c.onclick=function(){end(opt.input?null:false)};act.appendChild(c)}
var ok=document.createElement("button");ok.type="button";ok.className="np-ok";ok.textContent=opt.ok;ok.onclick=function(){end(opt.input?inp.value:true)};act.appendChild(ok);
b.appendChild(act);ov.appendChild(b);document.body.appendChild(ov);
function key(e){if(e.key==="Escape"){e.preventDefault();end(opt.cancel?(opt.input?null:false):true)}}
document.addEventListener("keydown",key,true);(inp||(opt.cancel?act.firstChild:ok)).focus()})}
function label(m){m=String(m||"").toLocaleLowerCase("tr");return /kesilecek|fatura kes/.test(m)?"Eminim, kes":/silin|sil /.test(m)?"Eminim, sil":/gönderil|gönder/.test(m)?"Eminim, gönder":/kapat/.test(m)?"Eminim, kapat":"Eminim, devam et"}
window.askOk=function(m){return box(m,{ok:label(m),cancel:true})};
window.askText=function(m,v){return box(m,{ok:"Tamam",cancel:true,input:true,value:v})};
window.notify=function(m){return box(m,{ok:"Tamam",cancel:false})};
})();</script>`;

const re = /<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g;
let out = '', last = 0, m, count = 0;
while ((m = re.exec(html))) {
  const attrs = m[1], code = m[2];
  if (!/\b(confirm|prompt|alert)\(/.test(code)) continue;
  const ast = acorn.parse(code, { ecmaVersion: 'latest', sourceType: /module/.test(attrs) ? 'module' : 'script', allowAwaitOutsideFunction: true });
  const edits = []; // [pos, deleteLen, insert]
  const fixed = new Set();
  walk.ancestor(ast, {
    CallExpression(node, anc) {
      const c = node.callee;
      const name = c.type === 'Identifier' ? c.name : (c.type === 'MemberExpression' && c.object.type === 'Identifier' && c.object.name === 'window' && !c.computed ? c.property.name : null);
      if (!['confirm', 'prompt', 'alert'].includes(name)) return;
      const to = { confirm: 'await askOk', prompt: 'await askText', alert: 'notify' }[name];
      edits.push([c.start, c.end - c.start, to]);
      count++;
      if (name === 'alert') return;
      // Senkron fonksiyon içindeyse: yalnızca hemen çağrılan ok/isimsiz fonksiyonu (IIFE) async yapıp bekletebiliriz.
      const chain = [...anc].reverse();
      const fnIdx = chain.findIndex((a) => a !== node && /Function/.test(a.type));
      if (fnIdx < 0) return;
      const fn = chain[fnIdx];
      if (fn.async || fixed.has(fn)) return;
      const parent = chain[fnIdx + 1];
      if (parent && parent.type === 'CallExpression' && parent.callee === fn) {
        const outer = chain.slice(fnIdx + 1).find((a) => /Function/.test(a.type));
        if (!outer || !outer.async) throw new Error('senkron bağlam (dış fonksiyon async değil) @' + node.start);
        edits.push([fn.start, 0, 'async ']);
        edits.push([parent.start, 0, 'await ']);
        fixed.add(fn);
      } else throw new Error('senkron fonksiyon içinde ' + name + ' @' + node.start + ': ' + code.slice(fn.start, fn.start + 80));
    },
  });
  edits.sort((a, b) => b[0] - a[0] || a[1] - b[1]);
  let nc = code;
  for (const [pos, del, ins] of edits) nc = nc.slice(0, pos) + ins + nc.slice(pos + del);
  acorn.parse(nc, { ecmaVersion: 'latest', sourceType: /module/.test(attrs) ? 'module' : 'script', allowAwaitOutsideFunction: true });
  const s = m.index + m[0].indexOf(code);
  out += html.slice(last, s) + nc; last = s + code.length;
}
out += html.slice(last);
// Yardımcıyı ilk inline script'ten önce koy
const first = out.search(/<script(?![^>]*\bsrc=)[^>]*>/);
out = out.slice(0, first) + HELPER + '\n' + out.slice(first);
fs.writeFileSync(FILE, out);
console.log('noprompt: ' + count + ' pencere sayfa içine alındı');
