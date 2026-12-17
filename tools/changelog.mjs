// Site güncellemeleri listesi: git geçmişinden son 600 değişiklik → netlify/functions/data/changelog.json (panel → Güncellemeler).
import { execSync } from 'node:child_process';
import fs from 'node:fs';
const out = 'netlify/functions/data/changelog.json';
let raw = '';
try { raw = execSync("git log -600 --date=iso-strict --pretty=format:'%H%x09%ad%x09%s'", { encoding: 'utf8', maxBuffer: 1 << 24 }); } catch { raw = ''; }
const rows = raw.split('\n').filter(Boolean).map((l) => { const [h, at, ...s] = l.split('\t'); return { h: h.slice(0, 7), at, s: s.join('\t') }; });
if (rows.length > 5 || !fs.existsSync(out)) fs.writeFileSync(out, JSON.stringify({ generatedAt: new Date().toISOString(), rows }));
console.log('changelog', rows.length);
