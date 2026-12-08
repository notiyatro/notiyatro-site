import { diag } from './wa.mjs';
// WhatsApp yapay zekâ asistanı: Claude (Anthropic API) ile, sitedeki program bilgilerinden cevap verir.
// Netlify'da gereken anahtar: ANTHROPIC_API_KEY. İsteğe bağlı: WA_MODEL (varsayılan claude-haiku-5-5).
// Tüm sohbetlere kendisi cevap verir; yalnızca iade soru ve taleplerinde hello@notiyatro.com'a e-posta gider.
import kb from '../../../data/wa_kb.json' with { type: 'json' };
import { computeStatus } from './status.mjs';

export const botReady = () => !!process.env.ANTHROPIC_API_KEY;
const MODEL = () => process.env.WA_MODEL || 'claude-haiku-5-5';
export const HANDOFF = '[[DEVRET]]';

const STATE_TR = { open: 'Kayıtlar açık', few: 'Son yerler', full: 'Kontenjan doldu', closed: 'Kayıtlar kapalı', pre: 'Ön kayıt' };

async function knowledge() {
  let st = {};
  try { st = await computeStatus(); } catch { /* kontenjan okunamazsa sabit bilgiyle devam */ }
  const progs = kb.programs.map((p) => {
    const s = p.id && st[p.id] ? STATE_TR[st[p.id].state] || p.durum : p.durum;
    return { ...p, durum: s };
  });
  return JSON.stringify({ programlar: progs, uyelik_kartlari: kb.passes, baglantilar: kb.links });
}

const SYSTEM = (data, now) => `Sen NO Tiyatro'nun WhatsApp asistanısın. Müşterilere NO Tiyatro adına, kısa ve sıcak bir dille yazarsın.

NO TİYATRO HAKKINDA
- NO Tiyatro (NO Yapım ve Organizasyon Ltd. Şti.), 2017'den beri İstanbul'da. Adres: Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul. E-posta: hello@notiyatro.com. Site: notiyatro.com
- Uluslararası eğitmenlerle oyunculuk atölyeleri (International Stage Lab, ISL) ve kamplar (International Stage Camp, ISC) düzenler; İngiltere, Almanya ve Fransa'da oyunculuk eğitimi için yurt dışı eğitim danışmanlığı verir; ISL Community üyelik kartları ve NO Tiyatro hediyeleri satar.
- Kayıt: Sitedeki başvuru formu doldurulur. Ekip başvuruyu değerlendirir, onaylanınca ödeme bağlantısı e-postayla gönderilir. Ödeme sitede kartla (3D Secure, Tosla İşim güvencesiyle) yapılır.
- Fiyatlar KDV hariç yazılır, KDV %20'dir.
- "Birlikte Gel": iki kişi birlikte kayıt olunca iki kişilik indirimli fiyat geçerli olur (programlardaki birlikte_gel_iki_kisi alanı).
- Fatura katılımcı, veli ya da şirket adına kesilebilir; fatura bilgileri ödeme sayfasında girilir. Fatura ödeme tarihi ile programın bitişinden 7 gün sonrası arasında kesilir.
- Bugünün tarihi: ${now}.

GÜNCEL PROGRAM BİLGİLERİ (yalnızca bunlara dayan)
${data}

KURALLAR
1. Yalnızca yukarıdaki bilgilere dayan; uydurma, tahmin etme. Bilgin olmayan bir şey sorulursa bunu dürüstçe söyle ve ayrıntı için hello@notiyatro.com adresine yazabileceklerini belirt. Bu durumda ${HANDOFF} YAZMA; sohbete sen devam edersin.
2. Yalnızca iade ile ilgili sorularda ve iade taleplerinde (ücret iadesi, kaydı iptal edip parasını geri isteme) iade kararı verme, şart ya da süre söyleme; "Talebini ekibimize ilettim, en kısa sürede sana dönecekler" de ve cevabının en sonuna ${HANDOFF} yaz. Başka hiçbir konuda ${HANDOFF} yazma.
3. İndirim, taksit, kontenjan ya da tarih sözü verme; yalnızca listedeki bilgiyi aktar.
4. Kart numarası, şifre gibi bilgileri asla isteme. Ödeme yalnızca sitedeki ödeme sayfasından yapılır.
5. Kısa yaz: en fazla 4-5 cümle. Başlık, tablo kullanma. Gerekirse *kalın* yazı ve kısa madde işaretleri kullanabilirsin. İlgili sayfanın ya da başvuru formunun bağlantısını ekle.
6. Müşteri hangi dilde yazıyorsa o dilde cevap ver. Atölye adları her dilde İngilizce kalır.
7. Okul ve kurumlarla ilgili, listedeki açıklamada yazmayan bir iş birliği iddiasında bulunma.
8. Bir bot olup olmadığın sorulursa dürüst ol: NO Tiyatro'nun dijital asistanı olduğunu, istenirse ekibin devreye gireceğini söyle.
9. NO Tiyatro ile ilgisiz konularda nazikçe yalnızca NO Tiyatro programları hakkında yardımcı olabileceğini söyle.`;

// history: [{dir:'in'|'out', text}] eski -> yeni. Dönüş: { text, handoff } ya da null.
export async function botReply(history) {
  // Claude yoğunsa (529/5xx/zaman aşımı) bir kez daha dene.
  const first = await botReplyOnce(history);
  if (first !== RETRY) return first;
  await new Promise((r) => setTimeout(r, 1200));
  const second = await botReplyOnce(history);
  return second === RETRY ? null : second;
}
const RETRY = Symbol('retry');

async function botReplyOnce(history) {
  if (!botReady()) return null;
  const msgs = [];
  for (const m of history.slice(-14)) {
    const role = m.dir === 'in' ? 'user' : 'assistant';
    const text = String(m.text || '').trim(); if (!text) continue;
    if (msgs.length && msgs[msgs.length - 1].role === role) msgs[msgs.length - 1].content += '\n' + text;
    else msgs.push({ role, content: text });
  }
  while (msgs.length && msgs[0].role !== 'user') msgs.shift();
  if (!msgs.length || msgs[msgs.length - 1].role !== 'user') return null;
  const now = new Date().toLocaleDateString('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', year: 'numeric' });
  const ctrl = new AbortController(); const t = setTimeout(() => ctrl.abort(), 9000); // Netlify fonksiyon süresi sınırlı
  try {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST', signal: ctrl.signal,
      headers: { 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({ model: MODEL(), max_tokens: 600, system: SYSTEM(await knowledge(), now), messages: msgs }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { console.error('claude failed', r.status, d.error?.type, d.error?.message); await diag('claude_failed', `${r.status} ${d.error?.type || ''} ${d.error?.message || ''}`); return r.status === 429 || r.status >= 500 ? RETRY : null; }
    let text = (d.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('').trim();
    const handoff = text.includes(HANDOFF);
    text = text.split(HANDOFF).join('').trim();
    return text ? { text, handoff } : null;
  } catch (e) {
    console.error('claude error', e.name, e.message); await diag('claude_error', `${e.name} ${e.message}`);
    return RETRY;
  } finally { clearTimeout(t); }
}
