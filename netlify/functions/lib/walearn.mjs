// WhatsApp asistanı, ekibin (telefondan ya da panelden) verdiği gerçek yanıtlardan öğrenir.
// Sohbetlerdeki "müşteri sorusu → bizim cevabımız" çiftleri toplanır, kişisel bilgiler maskelenir ve
// Claude bunlardan genel bir "yanıt rehberi" çıkarır. Rehber config.learned alanında saklanır ve asistanın sistem metnine girer.
import crypto from 'node:crypto';
import { waStore, getConfig, setConfig, diag } from './wa.mjs';

// Ekip dışı (otomatik) gönderenler: bunlar öğrenme örneği sayılmaz.
const NOT_HUMAN = new Set(['bot', 'auto', 'system', 'customer', 'participant', 'template']);
const MAX_PAIRS = 160;
const MAX_CHARS = 60000;
export const learnSig = (k) => crypto.createHmac('sha256', (process.env.WA_360_KEY || process.env.ADMIN_PASSWORD || 'x') + '|learn').update(k).digest('hex');

// Telefon, e-posta, IBAN, kart numarası, uzun rakam dizileri ve bağlantı içindeki kişisel parametreler gizlenir.
export function mask(s) {
  return String(s || '')
    .replace(/[\w.+-]+@[\w-]+\.[\w.-]+/g, '[e-posta]')
    .replace(/\bTR\s?\d{2}(?:\s?\d{4}){5}\s?\d{2}\b/gi, '[IBAN]')
    .replace(/(?:\+?\d[\d\s().-]{8,}\d)/g, '[numara]')
    .replace(/(https:\/\/[^\s?]+)\?[^\s]*/g, '$1')
    .replace(/\s+\n/g, '\n').trim();
}

const human = (m) => m.dir === 'out' && m.by && !NOT_HUMAN.has(m.by) && m.type !== 'template' && !/^\[(?:Şablon|Liste|Buton)/.test(m.text || '');

// Tüm sohbetlerden en yeni soru-cevap çiftlerini toplar.
export async function collectPairs() {
  const st = waStore();
  const { blobs } = await st.list({ prefix: 'chat/' });
  const pairs = [];
  const keys = blobs.map((b) => b.key);
  for (let i = 0; i < keys.length; i += 40) {
    const part = await Promise.all(keys.slice(i, i + 40).map((k) => st.get(k, { type: 'json' }).catch(() => null)));
    for (const c of part) {
      const msgs = (c && c.msgs) || [];
      for (let j = 0; j < msgs.length; j++) {
        if (!human(msgs[j])) continue;
        // Bu cevaptan önceki müşteri mesajları (en fazla 3) ve hemen ardından gelen ekip mesajları tek cevap sayılır.
        const q = []; for (let k = j - 1; k >= 0 && q.length < 3; k--) { if (msgs[k].dir === 'in') q.unshift(msgs[k].text); else if (q.length) break; }
        if (!q.length) continue;
        const a = [msgs[j].text]; while (j + 1 < msgs.length && human(msgs[j + 1])) a.push(msgs[++j].text);
        const Q = mask(q.join('\n')).slice(0, 600), A = mask(a.join('\n')).slice(0, 1200);
        if (A.length < 3 || /^\[(?:Fotoğraf|Video|Belge|Sesli|Çıkartma|Tepki)/.test(A)) continue;
        pairs.push({ at: msgs[j].at || '', q: Q, a: A });
      }
    }
  }
  pairs.sort((x, y) => String(y.at).localeCompare(String(x.at)));
  const out = []; let n = 0;
  for (const p of pairs) { const len = p.q.length + p.a.length + 20; if (out.length >= MAX_PAIRS || n + len > MAX_CHARS) break; out.push(p); n += len; }
  return { pairs: out, total: pairs.length };
}

const PROMPT = (pairs, prev) => `Aşağıda NO Tiyatro ekibinin WhatsApp'ta müşterilere verdiği GERÇEK yanıtlar var (müşteri mesajı → ekibin cevabı). Kişisel bilgiler maskelendi.

Görevin: Bu yanıtlardan, NO Tiyatro'nun WhatsApp asistanının ekip gibi cevap verebilmesi için kısa ve düzenli bir "Yanıt rehberi" çıkarmak. Türkçe yaz.

Rehberde şunlar olsun:
1. *Üslup*: Ekip nasıl hitap ediyor (sen/siz), selamlama ve kapanış alışkanlıkları, mesaj uzunluğu, emoji kullanımı. 3-5 madde.
2. *Sık sorulan konular ve ekibin cevap biçimi*: Her konu için bir başlık ve ekibin o soruya genelde nasıl cevap verdiği (genelleştirerek). En sık ve en faydalı 15-25 konu.
3. *Ekibin dikkat ettiği şeyler*: Ekibin tutarlı şekilde yaptığı ya da kaçındığı şeyler.

KURALLAR
- Kişi adı, telefon, e-posta, sipariş/fatura numarası, indirim kodu, tek kişiye özel durum ya da söz YAZMA. Yalnızca genelleştirilebilir bilgi.
- Program tarihlerini, fiyatlarını, kontenjanları YAZMA (asistan bunları siteden güncel okur; buradakiler eskimiş olabilir).
- İade konusunda karar, şart ya da süre YAZMA; iade talepleri her zaman ekibe iletilir.
- Ekibin yalnızca bir kez, belirli bir kişiye özel verdiği bir ayrıcalığı (ör. özel indirim, süre uzatma) genel kural gibi YAZMA.
- Ödeme yalnızca sitedeki ödeme sayfasından yapılır; sohbette ödeme bağlantısı üretilmez. Bununla çelişen bir şey yazma.
- Asistan kayıtlara, ödemelere, faturalara ve WhatsApp gruplarına ERİŞEMEZ. Ekibin elle yaptığı işlemleri (ödemeyi kontrol etme, belgeyi kaydetme, gruba ekleme, fatura kesme, kayıt aktarma) asistan yapmış gibi yazma; bu durumlarda asistanın ne diyeceğini "ekibimize ilettik, kontrol edip size dönecekler" biçiminde yaz. "Ödeme alındı", "kaydedildi", "gruba eklendi", "sizi ekibe bağladım" gibi bir işlemin yapıldığını bildiren cümleleri asistana önerme.
- Emin olmadığın bir şeyi kural gibi yazma. Birbiriyle çelişen cevaplar varsa daha yeni olanı esas al.
- WhatsApp biçiminde yaz: başlıklar *tek yıldız* arasında, maddeler "- " ile. En fazla 5000 karakter. Yalnızca rehberi yaz, başka açıklama ekleme.
${prev ? `\nÖnceki rehber (yeni yanıtlarla güncelle, hâlâ geçerli olanları koru):\n${prev.slice(0, 5000)}\n` : ''}
YANITLAR (en yeniden eskiye):
${pairs.map((p, i) => `#${i + 1} [${String(p.at).slice(0, 10)}]\nMüşteri: ${p.q}\nEkip: ${p.a}`).join('\n\n')}`;

// Rehberi üretir ve kaydeder. Dönüş: { ok, pairs, learned } ya da { ok:false, error }
export async function learnNow(by = 'otomatik') {
  if (!process.env.ANTHROPIC_API_KEY) return { ok: false, error: 'no_key' };
  const { pairs, total } = await collectPairs();
  if (pairs.length < 3) { await setConfig({ learnAt: new Date().toISOString(), learnNote: `Yeterli örnek yok (${total} yanıt).` }); return { ok: false, error: 'few', pairs: total }; }
  const cfg = await getConfig();
  const r = await fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: { 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
    body: JSON.stringify({ model: process.env.WA_LEARN_MODEL || 'claude-sonnet-5-5', max_tokens: 12000, messages: [{ role: 'user', content: PROMPT(pairs, cfg.learned || '') }] }),
  });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) { await diag('learn_failed', `${r.status} ${d.error?.message || ''}`); return { ok: false, error: 'claude', detail: d.error?.message || String(r.status) }; }
  let learned = mask((d.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('').trim());
  // Yanıt yarıda kesildiyse yarım cümle kaydedilmesin: son tam satıra kadar al.
  if (d.stop_reason === 'max_tokens' || learned.length > 6000) { learned = learned.slice(0, 6000); const k = learned.lastIndexOf('\n'); if (k > 500) learned = learned.slice(0, k).trim(); }
  await diag('learn_stop', `${d.stop_reason} · ${learned.length} karakter · ${d.usage?.output_tokens || '?'} token`);
  if (!learned) return { ok: false, error: 'empty' };
  await setConfig({ learned, learnAt: new Date().toISOString(), learnPairs: pairs.length, learnBy: by, learnNote: d.stop_reason && d.stop_reason !== 'end_turn' ? `uyarı: yanıt ${d.stop_reason} ile bitti, ${learned.length} karakter` : '' });
  await diag('learned', `${pairs.length} yanıttan rehber güncellendi (${by})`);
  return { ok: true, pairs: pairs.length, learned };
}
