// Program yönetimi: panelden girilen fiyat / taksit / kayıt kapanış ayarları.
// programs.json temel kayıttır; "settings" deposundaki "programs" anahtarı onun üzerine yazılır.
// applyOverrides() her istekte çağrılır: programs.json nesnesini yerinde günceller, böylece
// fiyatı okuyan tüm kodlar (ödeme, indirim, e-posta) aynı değeri görür.
import { getStore } from '@netlify/blobs';
import data from '../../../data/programs.json' with { type: 'json' };

const settings = () => getStore({ name: 'settings', consistency: 'strong' });
const KEYS = ['price', 'net', 'pair', 'pairNet', 'vat', 'maxInstallment', 'priceText', 'closeAt'];
const BASE = new Map(data.programs.map((p) => [p.id, JSON.parse(JSON.stringify(Object.fromEntries(KEYS.map((k) => [k, p[k] ?? null]))))]));

// Fiyatı panelden değiştirilebilen programlar: atölye ve kamplar (üyelik kartlarının fiyatı üyelik sayfasında metin olarak yazılı).
export const editable = (p) => !!p && !/^pass-/.test(p.id) && (p.currency || 'TRY') === 'TRY';
export const baseOf = (id) => BASE.get(id) || null;

const fmtTR = (n) => Number(n).toLocaleString('tr-TR');
const fmtEN = (n) => Number(n).toLocaleString('en-US');
const gross = (net, vat) => Math.round(net * (1 + vat / 100));

export async function readOverrides() {
  return (await settings().get('programs', { type: 'json' }).catch(() => null)) || {};
}
export async function saveOverrides(o) { await settings().setJSON('programs', o); }

export async function applyOverrides() {
  const ov = await readOverrides();
  for (const p of data.programs) {
    const b = BASE.get(p.id); if (!b) continue;
    for (const k of KEYS) p[k] = b[k] === null ? undefined : JSON.parse(JSON.stringify(b[k]));
    const o = ov[p.id]; if (!o) continue;
    if (o.closeAt) p.closeAt = o.closeAt;
    if (!editable(p)) continue;
    const vat = Number.isFinite(o.vat) ? o.vat : (b.vat ?? 20);
    if (o.net > 0) {
      p.net = o.net; p.vat = vat; p.price = gross(o.net, vat);
      p.priceText = { tr: `${fmtTR(o.net)} TL + KDV`, en: `${fmtEN(o.net)} TL + VAT` };
    }
    if (o.pairNet > 0) { p.pairNet = o.pairNet; p.pair = gross(o.pairNet, vat); }
    else if (o.pairNet === 0) { p.pairNet = undefined; p.pair = undefined; }
    if (o.maxInstallment >= 1) p.maxInstallment = o.maxInstallment;
  }
  return ov;
}

// Kayıt kapanış zamanı geçti mi?
export const closedByDate = (p, now = Date.now()) => !!(p && p.closeAt && Date.parse(p.closeAt) <= now);

// Sitedeki "Ücret" metnini güncellemek için: temel ve güncel KDV hariç fiyatlar (yalnızca değişmişse)
export function feeChange(p) {
  const b = BASE.get(p.id); if (!b || !editable(p)) return null;
  const n = p.net ?? null, np = p.pairNet ?? null;
  if (n === b.net && np === b.pairNet) return null;
  return { b: b.net, n, bp: b.pairNet, np };
}
