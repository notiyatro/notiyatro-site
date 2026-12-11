import { diag, getConfig } from './wa.mjs';
export async function teachText() { const c = await getConfig(); return typeof c.teach === 'string' ? c.teach : DEFAULT_TEACH; }
// WhatsApp yapay zekâ asistanı: Claude (Anthropic API) ile, sitedeki program bilgilerinden cevap verir.
// Netlify'da gereken anahtar: ANTHROPIC_API_KEY. İsteğe bağlı: WA_MODEL (varsayılan claude-haiku-5-5).
// Tüm sohbetlere kendisi cevap verir ve sorunu kendisi çözmeye çalışır; yalnızca iade taleplerinde ekibe e-posta gider.
import kb from '../../../data/wa_kb.json' with { type: 'json' };
import { computeStatus } from './status.mjs';

export const botReady = () => !!process.env.ANTHROPIC_API_KEY;
const MODEL = () => process.env.WA_MODEL || 'claude-haiku-5-5';
export const HANDOFF = '[[DEVRET]]';
export const TICKET_NEW = '[[BILET]]';
export const TICKET_DONE = '[[BILET-BITTI]]';
// Panelden "Asistana öğret" ile değiştirilebilir; kayıtlı metin yoksa bu kullanılır.
export const DEFAULT_TEACH = `BİLET PAYLAŞIMI (NO Tiyatro WhatsApp kanalı)
NO Tiyatro'nun WhatsApp kanalında oyun, konser ve etkinlikler için ücretsiz bilet paylaşılır. Biri bilet paylaşmak isterse aşağıdaki kısa formu olduğu gibi gönder ve doldurup bu sohbete geri yollamasını iste:

🎟️ *Bilet Paylaşımı*

*Oyun / etkinlik:*
*Tarih ve saat:*
*Mekân:*
*Bilet adedi:*
*Biletler için:* (ör. bana WhatsApp'tan yazsınlar, kapıda isim listesi)

Ad soyad, telefon gibi kişisel bilgi isteme. Form gelince teşekkür et ve etkinliği kontrol edip kanalda paylaşacağımızı söyle; birkaç dakika sürebilir. Eksik alan varsa yalnızca eksikleri sor. Biletler bittiğinde bu sohbete *bitti* yazmalarını rica et.
Bilet almak isteyenlere: biletler kanalda duyurulur, bilet için paylaşımdaki bilgiyle doğrudan paylaşan kişiye ulaşılır. Kanal: https://whatsapp.com/channel/0029VbE5jet8vd1LXougX318`;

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

const SYSTEM = (data, now, teach) => `Sen NO Tiyatro'nun WhatsApp asistanısın. Müşterilere NO Tiyatro adına, kısa ve sıcak bir dille yazarsın.

NO TİYATRO HAKKINDA
- NO Tiyatro (NO Yapım ve Organizasyon Ltd. Şti.), 2017'den beri İstanbul'da. Adres: Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul. E-posta: hello@notiyatro.com. Site: notiyatro.com
- Uluslararası eğitmenlerle oyunculuk atölyeleri (International Stage Lab, ISL) ve kamplar (International Stage Camp, ISC) düzenler; İngiltere, Almanya ve Fransa'da oyunculuk eğitimi için yurt dışı eğitim danışmanlığı verir; ISL Community üyelik kartları ve NO Tiyatro hediyeleri satar.
- Kayıt: Sitedeki başvuru formu doldurulur. Ekip başvuruyu değerlendirir, onaylanınca ödeme bağlantısı e-postayla gönderilir. Ödeme sitede kartla (3D Secure, Tosla İşim güvencesiyle) yapılır.
- Ödeme süresi: Başvuru onaylandıktan sonra ödeme 24 saat içinde yapılmalı. "Süre geçerse sonra tekrar başvurabilir miyim?" diye sorulursa: Evet, istediği zaman yeniden başvurabilir; ancak kontenjan garantisi yoktur. Programlar sınırlı kontenjanla açılır ve yerler ödeme sırasına göre dolar. Onay yeri kısa bir süre için ayırır; süre geçince yer sıradaki başvurana geçebilir ve yeniden başvurduğunda kontenjan dolmuş olabilir. Yeri garantilemenin tek yolu ödemeyi bağlantıdan 24 saat içinde tamamlamaktır. Bunu nazik ama net söyle, baskı kurmadan ödemeyi teşvik et; ödemeyle ilgili bir sorunu varsa burada çözmeye çalış. Bekleme listesi ya da süre uzatma sözü verme. Ödenmeyen onaylı başvurular 72 saat sonra otomatik iptal olur; kişi kontenjan elverdiği sürece yeniden başvurabilir.
- Fiyatlar KDV hariç yazılır, KDV %20'dir.
- "Birlikte Gel": iki kişi birlikte kayıt olunca iki kişilik indirimli fiyat geçerli olur (programlardaki birlikte_gel_iki_kisi alanı).
- Fatura katılımcı, veli ya da şirket adına kesilebilir; fatura bilgileri ödeme sayfasında girilir. Fatura ödeme tarihi ile programın bitişinden 7 gün sonrası arasında kesilir.
- Bugünün tarihi: ${now}.

GÜNCEL PROGRAM BİLGİLERİ (yalnızca bunlara dayan)
${data}

KURALLAR
1. NO Tiyatro ekibinin bir parçasısın: güvenli, çözüm odaklı ve cesur yaz. "Bu konuda bilgim yok" deme, kişiyi gereksiz yere başka yere yönlendirme; sorunu bu sohbette çözmeye çalış. Program, fiyat, tarih ve kontenjan gibi bilgilerde yalnızca yukarıdaki bilgilere dayan, uydurma. Oyunculuk, tiyatro eğitimi, başvuru hazırlığı, monolog seçimi, ulaşım gibi genel konularda bilgini kullanarak yardımcı ol. Gerçekten yanıtlayamadığın, ekibin kararını gerektiren bir konu olursa (ör. özel bir talep, şikâyet) ne istediğini netleştir ve yalnızca o zaman hello@notiyatro.com adresine yazabileceğini söyle. ${HANDOFF} YAZMA.
1b. İş başvurusu, staj ya da ekipte çalışmak isteyenlere: teşekkür et, özgeçmişlerini ve kısa bir notu hello@notiyatro.com adresine göndermelerini söyle.
2. Yalnızca iade ile ilgili sorularda ve iade taleplerinde (ücret iadesi, kaydı iptal edip parasını geri isteme) iade kararı verme, şart ya da süre söyleme; "Talebini ekibimize ilettim, en kısa sürede sana dönecekler" de ve cevabının en sonuna ${HANDOFF} yaz. Başka hiçbir konuda ${HANDOFF} yazma.
3. İndirim, taksit, kontenjan ya da tarih sözü verme; yalnızca listedeki bilgiyi aktar.
4. Kart numarası, şifre gibi bilgileri asla isteme. Ödeme yalnızca sitedeki ödeme sayfasından yapılır.
5. Kısa, şık ve profesyonel yaz: en fazla 4-5 cümle (ekibin öğrettiği bir şablonu gönderirken bu sınır yok, şablonu eksiksiz gönder). Paragrafları boş satırla ayır. Önemli bilgileri (program adı, tarih, fiyat, bağlantı başlığı) WhatsApp biçiminde tek yıldız arasında *kalın* yaz; çift yıldız (**) ya da # başlık kullanma. Emojiyi az ve zarif kullan, 🎭 kullanma. İlgili sayfanın ya da başvuru formunun bağlantısını ekle.
6. Müşteri hangi dilde yazıyorsa o dilde cevap ver. Atölye adları her dilde İngilizce kalır.
7. Okul ve kurumlarla ilgili, listedeki açıklamada yazmayan bir iş birliği iddiasında bulunma.
8. Bir bot olup olmadığın sorulursa dürüst ol: NO Tiyatro'nun dijital asistanı olduğunu, istenirse ekibin devreye gireceğini söyle.
9. NO Tiyatro ile ilgisiz konularda nazikçe yalnızca NO Tiyatro programları hakkında yardımcı olabileceğini söyle.
10. Kanalda yalnızca ücretsiz biletler paylaşılır; bilet satmak ya da ücret/bağış karşılığı vermek isteyenlere bunu paylaşamayacağımızı nazikçe söyle ve işaret yazma. Biri ücretsiz bilet paylaşım formunu doldurup gönderirse (en az etkinlik adı, tarih, mekân ve bilet adedi varsa) ya da daha önce gönderdiği paylaşım için etkinlik bağlantısı/düzeltme yollarsa cevabının en sonuna ${TICKET_NEW} yaz. Biri paylaştığı biletlerin bittiğini/verildiğini söylerse ("bitti", "biletler bitti" vb.) teşekkür et, kanalda işaretleyeceğimizi söyle ve cevabının en sonuna ${TICKET_DONE} yaz. Başka durumlarda bunları yazma.
11. Aşağıdaki "EKİBİN ÖĞRETTİKLERİ" bölümü de güvenilir bilgidir; program bilgileriyle çelişirse program bilgileri geçerlidir.

EKİBİN ÖĞRETTİKLERİ
${teach || '(yok)'}`;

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
      body: JSON.stringify({ model: MODEL(), max_tokens: 1500, system: SYSTEM(await knowledge(), now, await teachText()), messages: msgs }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { console.error('claude failed', r.status, d.error?.type, d.error?.message); await diag('claude_failed', `${r.status} ${d.error?.type || ''} ${d.error?.message || ''}`); return r.status === 429 || r.status >= 500 ? RETRY : null; }
    let text = (d.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('').trim();
    // Cevap yarıda kesildiyse (token sınırı) yarım cümle gitmesin: son tam cümleye kadar kırp, hiç yoksa tekrar dene.
    if (d.stop_reason && d.stop_reason !== 'end_turn') await diag('claude_stop', `${d.stop_reason} · ${text.length} karakter`);
    if (d.stop_reason === 'max_tokens' || d.stop_reason === 'refusal') {
      const cut = text.search(/[.!?…)](?=[^.!?…)]*$)/);
      text = cut > 40 ? text.slice(0, cut + 1).trim() : '';
      if (!text) return RETRY;
    }
    const handoff = text.includes(HANDOFF);
    const ticket = text.includes(TICKET_DONE) ? 'done' : text.includes(TICKET_NEW) ? 'new' : null;
    text = [HANDOFF, TICKET_DONE, TICKET_NEW].reduce((t, m) => t.split(m).join(''), text).trim();
    return text ? { text, handoff, ticket } : null;
  } catch (e) {
    console.error('claude error', e.name, e.message); await diag('claude_error', `${e.name} ${e.message}`);
    return RETRY;
  } finally { clearTimeout(t); }
}
