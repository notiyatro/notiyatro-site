// eLogo (Logo Özel Entegratör) PostBoxService — SOAP 1.1.
// Fatura yalnızca panelde "Fatura kes" onaylanınca gönderilir; burada otomatik kesim yoktur.
// Kimlik bilgileri Netlify ortam değişkenlerinde durur: ELOGO_USER, ELOGO_PASS (kod içinde ya da depoda asla yok).
// İlk faturalar için ELOGO_DRAFT=1 verilirse belge eLogo'nun Taslaklar ekranına düşer, portaldan onaylanır.
import crypto from 'node:crypto';

const URL_LIVE = 'https://pb.elogo.com.tr/PostBoxService.svc';
const NS = 'xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:tem="http://tempuri.org/" xmlns:efat="http://schemas.datacontract.org/2004/07/eFaturaWebService" xmlns:arr="http://schemas.microsoft.com/2003/10/Serialization/Arrays"';

export const elogoReady = () => !!(process.env.ELOGO_USER && process.env.ELOGO_PASS);
export const esc = (v) => String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&apos;');
const tag = (xml, name) => { const m = String(xml).match(new RegExp(`<(?:[\\w-]+:)?${name}(?=[\\s/>])[^>]*>([\\s\\S]*?)<\\/(?:[\\w-]+:)?${name}\\s*>`, 'i')); return m ? m[1].trim() : null; };
const params = (list) => `<tem:paramList>${list.map((p) => `<arr:string>${esc(p)}</arr:string>`).join('')}</tem:paramList>`;

async function call(op, body) {
  const res = await fetch(process.env.ELOGO_URL || URL_LIVE, {
    method: 'POST',
    headers: { 'Content-Type': 'text/xml; charset=utf-8', SOAPAction: `"http://tempuri.org/IPostBoxService/${op}"` },
    body: `<?xml version="1.0" encoding="UTF-8"?><soapenv:Envelope ${NS}><soapenv:Header/><soapenv:Body>${body}</soapenv:Body></soapenv:Envelope>`,
    signal: AbortSignal.timeout(15000),
  });
  const text = await res.text();
  const fault = tag(text, 'faultstring');
  if (fault) throw new Error(`eLogo ${op}: ${fault}`);
  if (!res.ok) throw new Error(`eLogo ${op}: HTTP ${res.status}`);
  const code = tag(text, 'resultCode');
  if (code && code !== '1') throw new Error(`eLogo ${op}: ${tag(text, 'resultMsg') || 'kod ' + code}`);
  return text;
}

async function login() {
  const x = await call('Login', `<tem:Login><tem:login><efat:appStr>notiyatro.com</efat:appStr><efat:passWord>${esc(process.env.ELOGO_PASS)}</efat:passWord><efat:source>ES</efat:source><efat:userName>${esc(process.env.ELOGO_USER)}</efat:userName><efat:version>1.0</efat:version></tem:login></tem:Login>`);
  const sid = tag(x, 'sessionID');
  if (!sid || sid.length < 8) throw new Error('eLogo girişi başarısız (kullanıcı kodu ya da şifre hatalı olabilir).');
  return sid;
}
async function logout(sid) { await call('Logout', `<tem:Logout><tem:sessionID>${esc(sid)}</tem:sessionID></tem:Logout>`).catch(() => {}); }
export async function withSession(fn) { const sid = await login(); try { return await fn(sid); } finally { await logout(sid); } }

// Tek dosyalı ZIP (STORE) — eLogo SendDocument zip + MD5 ister.
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
const crc32 = (b) => { let c = 0xffffffff; for (const x of b) c = CRC[(c ^ x) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
export function zipOne(name, content) {
  const n = Buffer.from(name), crc = crc32(content), sz = content.length;
  const lh = Buffer.alloc(30); lh.writeUInt32LE(0x04034b50, 0); lh.writeUInt16LE(20, 4); lh.writeUInt32LE(crc, 14); lh.writeUInt32LE(sz, 18); lh.writeUInt32LE(sz, 22); lh.writeUInt16LE(n.length, 26);
  const ch = Buffer.alloc(46); ch.writeUInt32LE(0x02014b50, 0); ch.writeUInt16LE(20, 4); ch.writeUInt16LE(20, 6); ch.writeUInt32LE(crc, 16); ch.writeUInt32LE(sz, 20); ch.writeUInt32LE(sz, 24); ch.writeUInt16LE(n.length, 28);
  const cd = Buffer.concat([ch, n]);
  const end = Buffer.alloc(22); end.writeUInt32LE(0x06054b50, 0); end.writeUInt16LE(1, 8); end.writeUInt16LE(1, 10); end.writeUInt32LE(cd.length, 12); end.writeUInt32LE(30 + n.length + sz, 16);
  return Buffer.concat([lh, n, content, cd, end]);
}

// Kurumsal alıcı e-Fatura mükellefi mi? (Mükellefse e-Arşiv değil e-Fatura kesilmesi gerekir.)
export async function isEInvoiceUser(sid, vkn) {
  const x = await call('CheckGibUser', `<tem:CheckGibUser><tem:sessionID>${esc(sid)}</tem:sessionID><tem:vknTcknList><arr:string>${esc(vkn)}</arr:string></tem:vknTcknList></tem:CheckGibUser>`);
  return new RegExp(`>\\s*${vkn}\\s*<`).test(x) && /urn:mail:/i.test(x);
}

// e-Arşiv gönderimi.
export async function sendEArchive(sid, uuid, ublXml) { // fatura numarası UBL içinde (cbc:ID) gelir
  const zip = zipOne(`${uuid}.xml`, Buffer.from(ublXml, 'utf8'));
  const p = ['DOCUMENTTYPE=EARCHIVE', 'SIGNED=0'];
  if (process.env.ELOGO_DRAFT === '1') p.push('DRAFT=1');
  if (process.env.ELOGO_XSLT) p.push(`XSLTUUID=${process.env.ELOGO_XSLT}`);
  const x = await call('SendDocument', `<tem:SendDocument><tem:sessionID>${esc(sid)}</tem:sessionID>${params(p)}<tem:document><efat:binaryData><efat:Value>${zip.toString('base64')}</efat:Value><efat:contentType>base64</efat:contentType></efat:binaryData><efat:currentDate>${new Date().toISOString().slice(0, 10)}</efat:currentDate><efat:fileName>${uuid}.zip</efat:fileName><efat:hash>${crypto.createHash('md5').update(zip).digest('hex').toUpperCase()}</efat:hash></tem:document></tem:SendDocument>`);
  return { refId: tag(x, 'refId'), draft: process.env.ELOGO_DRAFT === '1' };
}

export async function status(sid, uuid) {
  const x = await call('GetDocumentStatus', `<tem:GetDocumentStatus><tem:sessionID>${esc(sid)}</tem:sessionID><tem:uuid>${esc(uuid)}</tem:uuid>${params(['DOCUMENTTYPE=EARCHIVE'])}</tem:GetDocumentStatus>`);
  const st = Number(tag(x, 'Status') ?? tag(x, 'status'));
  return { status: st, done: st === 2, failed: st === 0 || st < 0, no: tag(x, 'ElementId') || tag(x, 'elementId') || null, message: tag(x, 'Description') || tag(x, 'description') || null };
}

export async function pdf(sid, uuid) {
  for (const dt of ['EARCHIVE', 'EARCHIVETYPE2']) {
    try {
      const x = await call('GetDocumentData', `<tem:GetDocumentData><tem:sessionID>${esc(sid)}</tem:sessionID><tem:uuid>${esc(uuid)}</tem:uuid>${params([`DOCUMENTTYPE=${dt}`, 'DATAFORMAT=PDF'])}</tem:GetDocumentData>`);
      const v = (tag(x, 'Value') || '').replace(/\s+/g, '');
      if (v.length < 40) continue;
      let buf = Buffer.from(v, 'base64');
      if (buf[0] === 0x50 && buf[1] === 0x4b) buf = unzipFirst(buf);
      if (buf && buf.subarray(0, 4).toString() === '%PDF') return buf;
    } catch { /* PDF henüz hazır olmayabilir */ }
  }
  return null;
}

import zlib from 'node:zlib';
// Portalda kesilmiş bir faturanın UBL'ini indirip içindeki görsel tasarımı (XSLT, base64) çıkarır.
export async function designFrom(sid, ettn) {
  for (const dt of ['EARCHIVE', 'EARCHIVETYPE2']) {
    try {
      const x = await call('GetDocumentData', `<tem:GetDocumentData><tem:sessionID>${esc(sid)}</tem:sessionID><tem:uuid>${esc(ettn)}</tem:uuid>${params([`DOCUMENTTYPE=${dt}`, 'DATAFORMAT=UBL'])}</tem:GetDocumentData>`);
      const v = (tag(x, 'Value') || '').replace(/\s+/g, ''); if (v.length < 40) continue;
      let buf = Buffer.from(v, 'base64'); if (buf[0] === 0x50 && buf[1] === 0x4b) buf = unzipFirst(buf); if (!buf) continue;
      const ubl = buf.toString('utf8');
      const m = ubl.match(/<cbc:EmbeddedDocumentBinaryObject[^>]*filename="([^"]+\.xslt?)"[^>]*>([\s\S]*?)<\/cbc:EmbeddedDocumentBinaryObject>/i) || ubl.match(/<cbc:EmbeddedDocumentBinaryObject[^>]*mimeCode="application\/xml"[^>]*>([\s\S]*?)<\/cbc:EmbeddedDocumentBinaryObject>/i);
      if (m) return { filename: m.length > 2 ? m[1] : 'tasarim.xslt', b64: (m.length > 2 ? m[2] : m[1]).replace(/\s+/g, '') };
    } catch { /* bir sonraki tipi dene */ }
  }
  return null;
}
function unzipFirst(b) {
  if (b.readUInt32LE(0) !== 0x04034b50) return null;
  const method = b.readUInt16LE(8); let csize = b.readUInt32LE(18); const nlen = b.readUInt16LE(26), xlen = b.readUInt16LE(28);
  if (!csize) { const c = b.indexOf(Buffer.from([0x50, 0x4b, 0x01, 0x02])); if (c > 0) csize = b.readUInt32LE(c + 20); }
  const start = 30 + nlen + xlen, data = b.subarray(start, start + csize);
  return method === 0 ? data : method === 8 ? zlib.inflateRawSync(data) : null;
}
