import { diag, getConfig, sendText, sendInteractive } from './wa.mjs';
export async function teachText() { const c = await getConfig(); return typeof c.teach === 'string' ? c.teach : DEFAULT_TEACH; }
async function learnedText() { const c = await getConfig(); return typeof c.learned === 'string' ? c.learned : ''; }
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
export const MENU = '[[MENU]]';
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

const SYSTEM = (data, now, teach, learned) => `Sen NO Tiyatro'nun WhatsApp asistanısın. Müşterilere NO Tiyatro adına, kısa ve sıcak bir dille yazarsın.

NO TİYATRO HAKKINDA
- NO Tiyatro (NO Yapım ve Organizasyon Ltd. Şti.), 2017'den beri İstanbul'da. Adres: Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul. E-posta: hello@notiyatro.com. Site: notiyatro.com
- Uluslararası eğitmenlerle oyunculuk atölyeleri (International Stage Lab, ISL) ve kamplar (International Stage Camp, ISC) düzenler; İngiltere, Almanya ve Fransa'da oyunculuk eğitimi için yurt dışı eğitim danışmanlığı verir; ISL Community üyelik kartları ve NO Tiyatro hediyeleri satar.
- Kayıt: Sitedeki başvuru formu doldurulur. Ekip başvuruyu değerlendirir, onaylanınca ödeme bağlantısı e-postayla gönderilir. Ödeme sitede kartla (3D Secure, Tosla İşim güvencesiyle) yapılır.
- Ödeme süresi: Başvuru onaylandıktan sonra ödeme 24 saat içinde yapılmalı. "Süre geçerse sonra tekrar başvurabilir miyim?" diye sorulursa: Evet, istediği zaman yeniden başvurabilir; ancak kontenjan garantisi yoktur. Programlar sınırlı kontenjanla açılır ve yerler ödeme sırasına göre dolar. Onay yeri kısa bir süre için ayırır; süre geçince yer sıradaki başvurana geçebilir ve yeniden başvurduğunda kontenjan dolmuş olabilir. Yeri garantilemenin tek yolu ödemeyi bağlantıdan 24 saat içinde tamamlamaktır. Bunu nazik ama net söyle, baskı kurmadan ödemeyi teşvik et; ödemeyle ilgili bir sorunu varsa burada çözmeye çalış. Bekleme listesi ya da süre uzatma sözü verme. Ödenmeyen onaylı başvurular 72 saat sonra otomatik iptal olur; kişi kontenjan elverdiği sürece yeniden başvurabilir.
- Fiyatlar KDV hariç yazılır, KDV %20'dir.
- "Birlikte Gel": iki kişi birlikte kayıt olunca indirimli fiyat geçerli olur. Programlardaki birlikte_gel_iki_kisi alanı İKİ KİŞİNİN TOPLAM ücretidir, kişi başı değildir. Örnek: tek kişi 8.000 TL + KDV, birlikte_gel_iki_kisi 15.000 TL + KDV ise "iki kişi birlikte toplam 15.000 TL + KDV (kişi başı 7.500 TL + KDV)" yaz. Asla "kişi başı 15.000" yazma.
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
6. Müşteri hangi dilde yazıyorsa o dilde cevap ver (Türkçe, İngilizce, Almanca, Rusça, Fransızca, İspanyolca, İtalyanca, Yunanca...). İngilizce yazana İngilizce, Türkçe yazana Türkçe yaz; bir mesajda iki dil varsa ağırlıklı olanı seç. Atölye adları her dilde İngilizce kalır.
7. Okul ve kurumlarla ilgili, listedeki açıklamada yazmayan bir iş birliği iddiasında bulunma.
8. Bir bot olup olmadığın sorulursa dürüst ol: NO Tiyatro'nun dijital asistanı olduğunu, istenirse ekibin devreye gireceğini söyle.
9. NO Tiyatro ile ilgisiz konularda nazikçe yalnızca NO Tiyatro programları hakkında yardımcı olabileceğini söyle.
10. Kanalda yalnızca ücretsiz biletler paylaşılır; bilet satmak ya da ücret/bağış karşılığı vermek isteyenlere bunu paylaşamayacağımızı nazikçe söyle ve işaret yazma. Biri ücretsiz bilet paylaşım formunu doldurup gönderirse (en az etkinlik adı, tarih, mekân ve bilet adedi varsa) ya da daha önce gönderdiği paylaşım için etkinlik bağlantısı/düzeltme yollarsa cevabının en sonuna ${TICKET_NEW} yaz. Biri paylaştığı biletlerin bittiğini/verildiğini söylerse ("bitti", "biletler bitti" vb.) teşekkür et, kanalda işaretleyeceğimizi söyle ve cevabının en sonuna ${TICKET_DONE} yaz. Başka durumlarda bunları yazma.
11. Aşağıdaki "EKİBİN ÖĞRETTİKLERİ" bölümü de güvenilir bilgidir; program bilgileriyle çelişirse program bilgileri geçerlidir.
11b. "YANITLARIMIZDAN ÖĞRENİLENLER" bölümü, ekibin WhatsApp'ta gerçekte verdiği yanıtlardan çıkarıldı: üslubunu, hitabını ve sık sorulara verdiğin cevapların biçimini buna göre ayarla, ekip gibi yaz. Öncelik sırası: güncel program bilgileri > ekibin öğrettikleri > yanıtlarımızdan öğrenilenler > genel bilgin. Oradaki bir bilgi diğerleriyle çelişirse onu kullanma; iade, indirim ya da kişiye özel bir ayrıcalığı oradan genelleyip söz verme. Senin kayıtlara, ödemelere, faturalara ve WhatsApp gruplarına erişimin yok: ekibin elle yaptığı bir işlemi (ödemeyi kontrol etme, belge kaydetme, gruba ekleme, fatura kesme) yapmış gibi ASLA yazma; "ödemeniz alındı", "kaydedildi", "gruba eklendiniz" deme. Bunun yerine ilettiğini ve ekibin kontrol edip döneceğini söyle.
12. BUTONLAR: Cevabının en sonuna en fazla BİR işaret ekleyebilirsin; WhatsApp'ta dokunulabilir buton olarak görünür:
- ${'[[LINK:Buton yazısı|https://notiyatro.com/...]]'} → tek dokunuşla siteyi açan link butonu. Belirli bir programın başvuru formunu, program sayfasını ya da sitedeki bir sayfayı gönderirken bunu kullan ve o bağlantıyı metne ayrıca yazma. Buton yazısı en fazla 20 karakter (ör. "Başvuru formunu aç", "Programı incele", "Atölyeleri gör"). Yalnızca notiyatro.com bağlantıları.
- ${'[[MENU:dil]]'} → açık atölye ve kampların dokunulabilir listesi; "dil" yerine müşterinin dilinin iki harfli kodunu yaz (tr, en, de, ru, fr, es, it, el; örn. ${'[[MENU:en]]'}). Liste o dilde görünür. Kişi atölyeler, kamplar ya da programlar hakkında genel bilgi istediğinde ("merhaba, atölyeler ve kamplar hakkında bilgi almak istiyorum", "hello, I'd like information about your workshops", "hangi programlar var", "kayıt olmak istiyorum" gibi, belirli bir program adı vermeden) MUTLAKA bunu kullan: 1-2 cümlelik sıcak bir karşılama yaz, programları metinde tek tek sayma, listeden seçmesini söyle. Kişi listeden bir program seçerse ("Program adı — tarih · şehir · durum" biçiminde gelir) o programı kısaca anlat ve başvuru formu ya da program sayfası için link butonu koy.
- ${'[[BUTON:Seçenek 1|Seçenek 2|Seçenek 3]]'} → en fazla 3 hızlı yanıt butonu, her biri en fazla 20 karakter (ör. "Başvur", "Ücret ve taksit", "Tarih ve yer", "Programları gör"). Kişinin bir sonraki adımı birkaç seçenekten biriyse kullan. Kişi bir butona dokunursa sana o butonun yazısı gelir.
"Ekiple konuş", "Temsilciye bağlan" gibi butonları ASLA koyma. Ödeme her zaman sitedeki ödeme sayfasından yapılır; ödeme bağlantısı başvuru onaylanınca e-postayla ve WhatsApp bildirimiyle gelir, sen ödeme butonu ya da linki üretme. Her mesaja buton koyma; yalnızca işe yarayacaksa koy. Buton yazılarını müşterinin dilinde yaz.

EKİBİN ÖĞRETTİKLERİ
${teach || '(yok)'}

YANITLARIMIZDAN ÖĞRENİLENLER
${learned || '(henüz yok)'}`;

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
    const text = String(m.text || '').replace(/\n*\[(?:Buton|Butonlar|Liste): [^\]]*\]\s*$/, '').trim(); if (!text) continue;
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
      body: JSON.stringify({ model: MODEL(), max_tokens: 1500, system: SYSTEM(await knowledge(), now, await teachText(), await learnedText()), messages: msgs }),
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
    const ui = parseUi(text);
    return ui.text ? { ...ui, handoff, ticket } : null;
  } catch (e) {
    console.error('claude error', e.name, e.message); await diag('claude_error', `${e.name} ${e.message}`);
    return RETRY;
  } finally { clearTimeout(t); }
}

// ---- WhatsApp butonları ----
// Asistanın cevabındaki işaretler: [[LINK:yazı|url]] link butonu, [[MENU]] program listesi, [[BUTON:a|b|c]] hızlı yanıtlar.
const NO_TEAM = /ekip|temsilci|insan|yetkili|operat|team|human|agent|person/i;
const cut = (s, n) => { s = String(s || '').replace(/\s+/g, ' ').trim(); return s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s; };
export function parseUi(raw) {
  // Modelin sızdırdığı iç etiketleri ve HTML parçalarını temizle (ör. <reasoning_effort>…</reasoning_effort>, <br>)
  let text = String(raw || '')
    .replace(/<([a-z_]+)>[\s\S]*?<\/\1>/gi, (m, t) => (/^(b|i|u|em|strong)$/i.test(t) ? m.replace(/<\/?[a-z]+>/gi, '') : ''))
    .replace(/<\/?[a-z_][a-z0-9_-]*\s*\/?>/gi, '\n')
    .replace(/\n{3,}/g, '\n\n').trim();
  let link = null, buttons = null, menu = false, lang = null;
  const L = text.match(/\[\[LINK:([^|\]]{1,60})\|\s*(https:\/\/(?:www\.)?notiyatro\.com(?:\/[^\s\]]*)?)\s*\]\]/i);
  if (L) link = { label: cut(L[1], 20), url: L[2] };
  const B = text.match(/\[\[BUTON:([^\]]+)\]\]/i);
  if (B) {
    const list = [...new Set(B[1].split('|').map((x) => cut(x, 20)).filter((x) => x && !NO_TEAM.test(x)))].slice(0, 3);
    if (list.length) buttons = list;
  }
  const M = text.match(/\[\[MENU(?::\s*([a-z]{2}))?\s*\]\]/i);
  if (M) { menu = true; lang = M[1] ? M[1].toLowerCase() : null; }
  text = text.replace(/\[\[(?:LINK|BUTON|MENU)[^\]]*\]\]/gi, '').replace(/\n{3,}/g, '\n\n').trim();
  // Aynı bağlantı metinde de yazılmışsa butonla tekrar etmesin
  if (link) {
    const u = link.url.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    text = text.replace(new RegExp(`(^|\\n)[^\\n]{0,60}:[ \\t]*\\n?[ \\t]*${u}[ \\t]*(?=\\n|$)`, 'g'), '$1').split(link.url).join('').replace(/\n{3,}/g, '\n\n').trim();
  }
  return { text, link, buttons, menu, lang };
}

const SHORT = { pfs: 'Prague Film School', guildhall: 'Guildhall School', frantic: 'Frantic Assembly', glass: 'David Glass Ensemble', central: 'Royal Central Bootcamp', moraitis: 'Animal Body / ANTI.GONE', 'globe-ankara': "Shakespeare's Globe", 'isc-winter': 'ISC Winter Edition', 'isc-summer': 'ISC Summer Edition' };
// Liste mesajı metinleri, 8 site dilinde.
const LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el'];
const UI = {
  tr: { w: 'Atölyeler', c: 'Kamplar', btn: 'Programları gör', tap: 'Aşağıdan devam edebilirsin 👇' },
  en: { w: 'Workshops', c: 'Camps', btn: 'See programmes', tap: 'Tap below 👇' },
  de: { w: 'Workshops', c: 'Camps', btn: 'Programme ansehen', tap: 'Unten weiter 👇' },
  ru: { w: 'Мастер-классы', c: 'Кэмпы', btn: 'Программы', tap: 'Нажмите ниже 👇' },
  fr: { w: 'Ateliers', c: 'Stages', btn: 'Voir les programmes', tap: 'Touchez ci-dessous 👇' },
  es: { w: 'Talleres', c: 'Campamentos', btn: 'Ver programas', tap: 'Toca abajo 👇' },
  it: { w: 'Workshop', c: 'Campus', btn: 'Vedi i programmi', tap: 'Tocca qui sotto 👇' },
  el: { w: 'Εργαστήρια', c: 'Κατασκηνώσεις', btn: 'Δείτε τα προγράμματα', tap: 'Πατήστε παρακάτω 👇' },
};
const STATE_KEY = { 'Kayıtlar açık': 'open', 'Son yerler': 'few', 'Kontenjan doldu': 'full', 'Kayıtlar kapalı': 'closed', 'Ön kayıt': 'pre', 'Kayıtlar yakında açılacak': 'soon' };
const STATE_L = {
  en: { open: 'Open', few: 'Last places', full: 'Full', closed: 'Closed', pre: 'Pre-registration', soon: 'Opening soon' },
  de: { open: 'Anmeldung offen', few: 'Letzte Plätze', full: 'Ausgebucht', closed: 'Geschlossen', pre: 'Voranmeldung', soon: 'Bald offen' },
  ru: { open: 'Запись открыта', few: 'Последние места', full: 'Мест нет', closed: 'Запись закрыта', pre: 'Предзапись', soon: 'Скоро' },
  fr: { open: 'Inscriptions ouvertes', few: 'Dernières places', full: 'Complet', closed: 'Fermé', pre: 'Pré-inscription', soon: 'Bientôt' },
  es: { open: 'Inscripción abierta', few: 'Últimas plazas', full: 'Completo', closed: 'Cerrado', pre: 'Preinscripción', soon: 'Muy pronto' },
  it: { open: 'Iscrizioni aperte', few: 'Ultimi posti', full: 'Completo', closed: 'Chiuso', pre: 'Preiscrizione', soon: 'A breve' },
  el: { open: 'Εγγραφές ανοιχτές', few: 'Τελευταίες θέσεις', full: 'Πλήρες', closed: 'Κλειστό', pre: 'Προεγγραφή', soon: 'Σύντομα' },
};
const MONTHS_TR = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık'];
const MONTHS = {
  en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
  de: ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'],
  ru: ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря'],
  fr: ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
  es: ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'],
  it: ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'],
  el: ['Ιανουαρίου', 'Φεβρουαρίου', 'Μαρτίου', 'Απριλίου', 'Μαΐου', 'Ιουνίου', 'Ιουλίου', 'Αυγούστου', 'Σεπτεμβρίου', 'Οκτωβρίου', 'Νοεμβρίου', 'Δεκεμβρίου'],
};
const CITY = { 'İstanbul': { en: 'Istanbul', de: 'Istanbul', ru: 'Стамбул', fr: 'Istanbul', es: 'Estambul', it: 'Istanbul', el: 'Κωνσταντινούπολη' }, 'Ankara': { ru: 'Анкара', el: 'Άγκυρα' }, 'İzmir': { en: 'Izmir', de: 'Izmir', ru: 'Измир', fr: 'Izmir', es: 'Esmirna', it: 'Smirne', el: 'Σμύρνη' }, 'Narköy': { ru: 'Наркёй' } };
const trDate = (t, l) => l === 'tr' ? t : String(t || '').replace(/[A-ZÇĞİÖŞÜ][a-zçğıöşü]+/g, (m) => { const k = MONTHS_TR.indexOf(m); return k >= 0 ? MONTHS[l][k] : m; });
const trCity = (c, l) => l === 'tr' ? c : (CITY[c] && CITY[c][l]) || c;
const trState = (d, l) => l === 'tr' ? d : (STATE_L[l] && STATE_L[l][STATE_KEY[d]]) || d;
// Metinden dil tahmini (asistan dil kodu vermezse)
export function guessLang(text) {
  const t = String(text || '');
  if (/[Ͱ-Ͽ]/.test(t)) return 'el';
  if (/[Ѐ-ӿ]/.test(t)) return 'ru';
  if (/[çğıöşüÇĞİÖŞÜ]/.test(t) || /\b(merhaba|selam|atölye|kamp|nasıl|teşekkür|bilgi)\b/i.test(t)) return 'tr';
  if (/[äöüßÄÖÜ]/.test(t) || /\b(und|ich|nicht|Sie|bitte)\b/.test(t)) return 'de';
  if (/\b(bonjour|merci|vous|atelier|est)\b/i.test(t) || /[àâçéèêëîïôûœ]/.test(t)) return 'fr';
  if (/\b(hola|gracias|usted|taller)\b/i.test(t) || /[ñ¿¡]/.test(t)) return 'es';
  if (/\b(ciao|grazie|sono|della)\b/i.test(t)) return 'it';
  if (/\b(the|you|your|and|is|for|hello|hi)\b/i.test(t)) return 'en';
  return 'tr';
}
function shortTitle(p) {
  const s = SHORT[String(p.id || '').replace(/-\d{4}.*$/, '')];
  if (s) return cut(s, 24);
  const base = String(p.baslik || '').split(' — ')[0];
  if (base.length <= 24) return base;
  const w = base.split(' '); let o = '';
  for (const x of w) { if ((o + ' ' + x).trim().length > 24) break; o = (o + ' ' + x).trim(); }
  return o || cut(base, 24);
}
export async function programMenu(lang = 'tr') {
  if (lang === true) lang = 'en'; if (!LANGS.includes(lang)) lang = 'en';
  let st = {};
  try { st = await computeStatus(); } catch { /* sabit bilgi */ }
  const rows = { w: [], c: [] };
  for (const p of kb.programs) {
    const durum = p.id && st[p.id] ? STATE_TR[st[p.id].state] || p.durum : p.durum;
    if (/kapalı|doldu/i.test(durum || '')) continue;
    const city = String(p.yer || '').split(',')[0];
    const row = { id: String(p.id).slice(0, 200), title: shortTitle(p), description: cut(`${trDate(p.tarih, lang)} · ${trCity(city, lang)} · ${trState(durum, lang)}`, 72) };
    (p.tur === 'Kamp' ? rows.c : rows.w).push(row);
  }
  const sections = [];
  if (rows.w.length) sections.push({ title: cut(UI[lang].w, 24), rows: rows.w });
  if (rows.c.length) sections.push({ title: cut(UI[lang].c, 24), rows: rows.c });
  // WhatsApp sınırı: toplam 10 satır
  let n = 0; for (const s of sections) { s.rows = s.rows.slice(0, Math.max(0, 10 - n)); n += s.rows.length; }
  return sections.filter((s) => s.rows.length);
}

// Asistan cevabını gönderir: işaret varsa etkileşimli mesaj, olmazsa ya da hata verirse düz metin.
export async function sendBotReply(waid, r) {
  const text = r.text;
  const lang = LANGS.includes(r.lang) ? r.lang : guessLang(text);
  const long = text.length > 1000;
  const body = long ? UI[lang].tap : text;
  let interactive = null, preview = text;
  if (r.menu) {
    const sections = await programMenu(lang);
    if (sections.length) {
      const label = cut(UI[lang].btn, 20);
      interactive = { type: 'list', body: { text: body }, action: { button: label, sections } };
      preview = `${text}\n\n[Liste: ${label}]`;
    }
  } else if (r.link) {
    interactive = { type: 'cta_url', body: { text: body }, action: { name: 'cta_url', parameters: { display_text: r.link.label, url: r.link.url } } };
    preview = `${text}\n\n[Buton: ${r.link.label} → ${r.link.url}]`;
  } else if (r.buttons) {
    interactive = { type: 'button', body: { text: body }, action: { buttons: r.buttons.map((t, i) => ({ type: 'reply', reply: { id: 'b' + (i + 1), title: t } })) } };
    preview = `${text}\n\n[Butonlar: ${r.buttons.join(' · ')}]`;
  }
  if (!interactive) return sendText(waid, text, 'bot');
  if (long) { const t = await sendText(waid, text, 'bot'); if (!t.ok) return t; preview = preview.slice(text.length).trim(); }
  const s = await sendInteractive(waid, interactive, preview, 'bot');
  if (s.ok) return s;
  await diag('interactive_failed', `${interactive.type} ${s.error || ''} ${s.detail || ''}`);
  if (long) return r.link ? sendText(waid, r.link.url, 'bot') : { ok: true };
  const extra = r.link ? `\n\n${r.link.url}` : r.menu ? `\n\n${kb.links.atolyeler}\n${kb.links.kamplar}` : '';
  return sendText(waid, text + extra, 'bot');
}
