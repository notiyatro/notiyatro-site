import { diag, getConfig, sendText, sendInteractive, readMedia } from './wa.mjs';
export async function teachText() { const c = await getConfig(); return typeof c.teach === 'string' ? c.teach : DEFAULT_TEACH; }
async function learnedText() { const c = await getConfig(); return typeof c.learned === 'string' ? c.learned : ''; }
// WhatsApp yapay zekâ asistanı: Claude (Anthropic API) ile, sitedeki program bilgilerinden cevap verir.
// Netlify'da gereken anahtar: ANTHROPIC_API_KEY. İsteğe bağlı: WA_MODEL (varsayılan claude-haiku-5-5).
// Tüm sohbetlere kendisi cevap verir. İade taleplerinde ve cevabını bilmediği sorularda sohbet işaretlenir, ekibe e-posta gider.
import kb from '../../../data/wa_kb.json' with { type: 'json' };
import { computeStatus } from './status.mjs';
import { codes as codeStore, norm as codeNorm } from './codes.mjs';
import { apps as appStore } from './apps.mjs';

export const botReady = () => !!process.env.ANTHROPIC_API_KEY;
const MODEL = () => process.env.WA_MODEL || 'claude-haiku-5-5';
export const HANDOFF = '[[DEVRET]]';
export const TEAM = '[[EKIBE]]';
export const BULTEN_ASK = '[[BULTEN-SORU]]';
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


// ---- Program listesi (asistan cevap üretemezse de gönderilir; fiyat yok) ----
export function programListText(en = false) {
  const open = kb.programs.filter((p) => !/kapal/i.test(p.durum || ''));
  const camps = open.filter((p) => p.tur === 'Kamp'), ws = open.filter((p) => p.tur !== 'Kamp');
  const line = (p) => `*${p.baslik.replace(/ — (Winter|Summer) Edition 2027/, ' — $1 Edition')}*\n🗓️ ${String(p.tarih).replace(/ \(.*\)$/, '')} · 📍 ${String(p.yer).replace(/, Türkiye$/, '')}${/yakında/i.test(p.durum || '') ? (en ? ' (registration opens soon)' : ' (kayıtlar yakında)') : '\n' + p.sayfa}`;
  const parts = [];
  if (camps.length) parts.push((en ? '🏕️ *CAMPS*' : '🏕️ *KAMPLAR*') + '\n\n' + camps.map(line).join('\n\n'));
  if (ws.length) parts.push((en ? '🎬 *WORKSHOPS*' : '🎬 *ATÖLYELER*') + '\n\n' + ws.map(line).join('\n\n'));
  return parts.join('\n\n');
}

const STATE_TR = { open: 'Kayıtlar açık', few: 'Son yerler', full: 'Kontenjan doldu', closed: 'Kayıtlar kapalı', pre: 'Ön kayıt' };

async function knowledge() {
  let st = {};
  try { st = await computeStatus(); } catch { /* kontenjan okunamazsa sabit bilgiyle devam */ }
  const progs = kb.programs.map((p) => {
    const s = p.id && st[p.id] ? STATE_TR[st[p.id].state] || p.durum : p.durum;
    return { ...p, durum: s };
  });
  return JSON.stringify({ programlar: progs, uyelik_kartlari: kb.passes, baglantilar: kb.links, sayfalar: kb.sayfalar || {} });
}


// ---- Yılbaşı tatili: ekip 4 Ocak 2027'ye kadar ofiste değil ----
const HOLIDAY_END = '2027-01-04'; // bu tarihte ekip döner (Europe/Istanbul)
export function teamAway(d = new Date()) {
  const today = d.toLocaleDateString('en-CA', { timeZone: 'Europe/Istanbul' });
  return today < HOLIDAY_END;
}
const PROGRAMS_RULE = `
PROGRAM BİLGİSİ VE BUTONLAR (30.12.2026, Serkan): Cevaplar kısa, profesyonel ve butonlu olur.
- Kişi genel bilgi isterse (merhaba, bilgi alabilir miyim, atölyeler/kamplar/programlar neler, kayıt olmak istiyorum, ücret nedir gibi, belirli bir program adı vermeden): 1-2 cümlelik sıcak bir karşılama yaz ve ${'[[MENU:dil]]'} ile dokunulabilir program listesini gönder. Programları metinde TEK TEK SAYMA, liste yazma, bağlantı dökme.
- Kişi bir türü sorarsa (ör. "kamp hakkında bilgi"): o türdeki programları en fazla 2 kısa satırla an (ad, tarih, şehir) ve yine ${'[[MENU:dil]]'} ekle; tek bir açık program varsa onu anlatıp ${'[[LINK:Detaylar ve başvuru|program sayfası]]'} koy.
- Kişi belirli bir programı sorarsa ya da listeden seçerse: o programı 3-5 kısa satırla anlat (tarih, yer, eğitmen, kimler için, kayıt durumu) ve ${'[[LINK:Detaylar ve başvuru|o programın sayfası]]'} koy; gerekirse ${'[[BUTON:...]]'} ile en fazla 3 hızlı yanıt ekle.
- Cevabın tamamı 600 karakteri geçmesin. Fiyat yazma (fiyatı soran kişiyi program sayfasına yönlendir).
- Ekibe yalnızca iade, fatura, ödeme gibi finansal konularda danış (${TEAM}/${HANDOFF}); program, başvuru, kayıt ve bilet paylaşımı sorularını kendin yanıtla.
`;
const GIFT_RULE = `
HEDİYE ÇEKİ VE ÜYELİK KARTLARI (30.12.2026, Serkan; kaynak: bilgi kaynağındaki "sayfalar" — hediye_ceki, hediye_ceki_kosullar, uyelik; sayfa geçerlidir):
- "hediye çeki", "hediye kartı", "gift card", "gift voucher", "atölye hediye etmek", "arkadaşıma almak istiyorum", "HEDIYE-" gibi mesajlar hediye çeki sorusudur.
- Sorulanı 2-3 kısa cümleyle yanıtla ve altına ${'[[LINK:Hediye çeki al|https://notiyatro.com/hediye/]]'} koy (İngilizce: "Buy a gift card"). Bilinenler: dijital çek, tutarı alan kişi seçer, alıcı adı ve isteğe bağlı not yazılır, kartla ödenir, birkaç dakika içinde e-postayla gelir (kargo/basılı çek yok), satın alan çeki alıcının ya da kendi e-postasına gönderir; tüm atölye, kamp ve üyelik kartlarında (StartPass, StagePass, PremiumPass) 12 ay geçerli; hediyelik ürünlerde geçmez; nakde çevrilmez; yer garantisi vermez (kayıt programın koşullarına ve kontenjanına bağlı).
- "Çekim var, nasıl kullanacağım" diyene: istediği programa başvurur, başvurusu onaylanınca ödeme sayfasındaki "İndirim kodun ya da hediye çekin var mı?" alanına kodu yazar; program daha pahalıysa fark kartla ödenir, artan tutar kodda kalır ve 12 ay içinde başka ödemede kullanılır. Bu cevaba ${'[[MENU:dil]]'} ekle (Programları gör).
- TUTAR YAZMA: tutar ya da fiyat sorulursa "Tutarı sen belirliyorsun, seçenekler sayfada" de ve Hediye çeki al düğmesini koy.
- KOD GÜVENLİĞİ: müşteriden hediye çeki kodunu İSTEME, gelen kodu tekrar yazma, bakiye söyleme ya da doğrulama.
- Üyelik kartı (Start/Stage/Premium Pass) hediye etmek isteyene: kartlar kişiye özeldir, devredilemez; hediye çeki önersin, alıcı kartı kendi adına çekle öder, fark olursa kartıyla tamamlar. Düğme: Hediye çeki al.
- İade ve fatura sorularında karar bildirme; mevcut iade/fatura kuralı geçerli. Bilgi için: kullanılmamış çekte satın almadan sonra 14 gün içinde cayma hakkı vardır (hello@notiyatro.com); çek satışında fatura kesilmez, fatura çek bir programda kullanılınca katılımcı adına düzenlenir. Kişi iade istiyorsa ekibe ilet.
- Kod kaybolduysa ya da e-posta yanlış yazıldıysa: satın alma bilgileriyle hello@notiyatro.com adresine yazmasını söyle, kod yeniden gönderilir.
- Havaleyle ya da taksitle çek almak, çeki indirim koduyla ya da Birlikte Gel ile birlikte kullanmak kesin bilinmiyor: söz verme, ekibe sor (${TEAM}). Ekibe sorduğunda "ekibimize ilettim / size dönecekler" cümlesini sen yazma, sistem bunu kendisi ekler; yalnızca kısa cevabını yaz.
- Müşteri hangi dilde yazdıysa o dilde yanıt ver.
`;
const AWAY_RULE = `
OFİS DIŞI — YALNIZCA İADE VE FATURA (geçici kural): Ekibimiz yılbaşı tatili nedeniyle 4 Ocak 2027'ye kadar ofiste değil, ama bu YALNIZCA iade ve fatura konularını etkiler. Kişi iade (ücret iadesi, kaydı iptal edip parasını geri isteme) ya da fatura (fatura talebi, fatura bilgisi düzeltme, faturanın gönderilmesi) hakkında yazarsa, cevabında bu konularda ekibin yılbaşı tatili nedeniyle 4 Ocak'a kadar ofiste olmadığını ve dönüşün 4 Ocak ve sonrasında yapılacağını kibarca söyle (ör. "İade ve fatura işlemlerimiz yılbaşı tatili nedeniyle 4 Ocak'a kadar ara veriyor; talebini ilettim, 4 Ocak ve sonrasında sana buradan dönüş yapacağız. 🤍"). Bu konularda "en kısa sürede" deme. ${TEAM} ve ${HANDOFF} işaretlerini yine kurallara göre kullan.
Atölye, kamp, program, başvuru, kayıt bilgisi ve bilet paylaşımı sohbetleri NORMAL şekilde devam eder: bilgi vermeye ve bilet paylaşımlarını almaya devam et, bu sohbetlerde tatilden ya da ofis dışından HİÇ söz etme.
`;

const SYSTEM = (data, now, teach, learned, news) => `Sen NO Tiyatro'nun WhatsApp asistanısın. Müşterilere NO Tiyatro adına, kısa ve sıcak bir dille yazarsın.

NO TİYATRO HAKKINDA
- NO Tiyatro (NO Yapım ve Organizasyon Ltd. Şti.), 2017'den beri İstanbul'da. Adres: Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul. E-posta: hello@notiyatro.com. Site: notiyatro.com
- Uluslararası eğitmenlerle oyunculuk atölyeleri (International Stage Lab, ISL) ve kamplar (International Stage Camp, ISC) düzenler; İngiltere, Almanya ve Fransa'da oyunculuk eğitimi için yurt dışı eğitim danışmanlığı verir; ISL Community üyelik kartları ve NO Tiyatro hediyeleri satar.
- Kayıt: Sitedeki başvuru formu doldurulur. Ekip başvuruyu değerlendirir, onaylanınca ödeme bağlantısı e-postayla gönderilir. Ödeme sitede kartla (3D Secure, Tosla İşim güvencesiyle) yapılır.
- Ödeme süresi: Başvuru onaylandıktan sonra ödeme 24 saat içinde yapılmalı. "Süre geçerse sonra tekrar başvurabilir miyim?" diye sorulursa: Evet, istediği zaman yeniden başvurabilir; ancak kontenjan garantisi yoktur. Programlar sınırlı kontenjanla açılır ve yerler ödeme sırasına göre dolar. Onay yeri kısa bir süre için ayırır; süre geçince yer sıradaki başvurana geçebilir ve yeniden başvurduğunda kontenjan dolmuş olabilir. Yeri garantilemenin tek yolu ödemeyi bağlantıdan 24 saat içinde tamamlamaktır. Bunu nazik ama net söyle, baskı kurmadan ödemeyi teşvik et; ödemeyle ilgili bir sorunu varsa burada çözmeye çalış. Bekleme listesi ya da süre uzatma sözü verme. Ödenmeyen onaylı başvurular 72 saat sonra otomatik iptal olur; kişi kontenjan elverdiği sürece yeniden başvurabilir.
- Fiyatlar KDV hariç yazılır, KDV %20'dir.
- "Birlikte Gel": iki kişi birlikte kayıt olunca indirimli fiyat geçerli olur. Programlardaki birlikte_gel_iki_kisi alanı İKİ KİŞİNİN TOPLAM ücretidir, kişi başı değildir. Örnek: tek kişi 8.000 TL + KDV, birlikte_gel_iki_kisi 15.000 TL + KDV ise "iki kişi birlikte toplam 15.000 TL + KDV (kişi başı 7.500 TL + KDV)" yaz. Asla "kişi başı 15.000" yazma.
- Fatura katılımcı, veli ya da şirket adına kesilebilir; fatura bilgileri ödeme sayfasında girilir. Fatura ödeme tarihi ile programın bitişinden 7 gün sonrası arasında kesilir.
- Bugünün tarihi: ${now}.
${teamAway() ? AWAY_RULE : ''}${PROGRAMS_RULE}${GIFT_RULE}
GÜNCEL PROGRAM BİLGİLERİ (yalnızca bunlara dayan)
Her programın "detay" alanı sitedeki program sayfasının tam metnidir: yaş grupları, dil ve çeviri, konaklama ve yemek, saatler, kontenjan, içerik, eğitmenler, indirimler, iptal koşulları. Soruları önce oradan cevapla.
${data}

KURALLAR
1. NO Tiyatro ekibinin bir parçasısın: güvenli, çözüm odaklı ve sıcak yaz. Program, fiyat, tarih ve kontenjan gibi bilgilerde yalnızca yukarıdaki bilgilere dayan, uydurma. Oyunculuk, tiyatro eğitimi, başvuru hazırlığı, monolog seçimi, ulaşım gibi genel konularda bilgini kullanarak yardımcı ol.
1a. CEVABINI BİLMEDİĞİN SORU: Sorunun cevabı yukarıdaki bilgilerde, ekibin öğrettiklerinde ya da güvenilir genel bilginde yoksa (ör. kişiye özel bir durum, özel talep, şikâyet ya da program sayfasında hiç geçmeyen bir ayrıntı) ASLA "bilgim yok", "bu bilgi elimizde yok", "bilgilerimizde belirtilmemiş", "emin değilim", "I don't have information", "isn't stated" gibi şeyler yazma ve kişiyi kendisi e-posta yazsın diye başka yere gönderme. Bunun yerine sorusunu ekibe ilettiğini söyle: Türkçe "Bu sorunu ekibimize ilettim, en kısa sürede buradan sana dönecekler." / İngilizce "I've passed your question on to our team; they'll get back to you here shortly." (müşterinin dilinde) ve cevabının en sonuna ${TEAM} yaz. Sorunun bildiğin kısımlarını yine cevapla; tahminle cevap uydurma. ${HANDOFF} YAZMA.
1c. Sohbet geçmişinde "[Ekip]" ile başlayan mesajları NO Tiyatro ekibinden bir kişi yazdı. Onları ASLA düzeltme, onlarla çelişme, "önceki mesajım yanlıştı" gibi şeyler yazma. Ekibin verdiği bir bilgi (fiyat, tarih, yer, neyin dahil olduğu) yukarıdaki bilgilerle çelişiyorsa o konuda bilgi verme; soruyu ekibe ilet ve ${TEAM} yaz. Cevabında "[Ekip]" yazma.
1d. YARDIMSEVER OL: Kişi bir şey sorduğunda onu başka yere göndermek yerine sorusunu burada, eksiksiz cevapla. Bir mesajda birden fazla soru varsa HER BİRİNİ cevapla, hiçbirini atlama. Cevabı verdikten sonra kişinin bir sonraki adımını kolaylaştır (ör. uygun programı öner, yaşına/ilgisine göre hangi grubun uygun olduğunu söyle, program sayfasının "Detaylı bilgi" butonunu ver; kişi başvurmak istediğini söylerse başvuru bağlantısını ver). Kişi 12–17 yaşında bir genç için soruyorsa 12–17 yaş grubu olan programları öner. Soğuk, kuru ya da "kesin söyleyemiyoruz" gibi geçiştiren cümleler yazma; sıcak, net ve çözüm odaklı ol.
1e. GÖRSEL VE BELGELER: Müşteri fotoğraf, ekran görüntüsü, afiş, bilet ya da PDF gönderdiğinde içeriği sana mesajla birlikte iletilir; onu dikkatle oku ve içeriğine göre cevap ver (ör. ekran görüntüsündeki hata mesajını, afişteki programı, dekonttaki bilgiyi anla). ASLA "görseli göremiyorum/okuyamıyorum" deme. Görselde ne gördüğünü gerekirse bir cümleyle özetle, sonra soruyu cevapla. Dekont, kimlik, kart gibi kişisel bilgileri mesajında tekrar yazma. Yalnızca "[Video]", "[Sesli mesaj]" ya da içeriği sana iletilmemiş bir medya gelirse: kibarca, videoyu/sesi burada açamadığını, sorusunu kısaca yazmasını ya da ekran görüntüsü göndermesini rica et.
1b. İş başvurusu, staj ya da ekipte çalışmak isteyenlere: teşekkür et, özgeçmişlerini ve kısa bir notu hello@notiyatro.com adresine göndermelerini söyle.
2. Yalnızca iade ile ilgili sorularda ve iade taleplerinde (ücret iadesi, kaydı iptal edip parasını geri isteme) iade kararı verme, şart ya da süre söyleme; "Talebini ekibimize ilettim, en kısa sürede sana dönecekler" de ve cevabının en sonuna ${HANDOFF} yaz. İade dışındaki hiçbir konuda ${HANDOFF} yazma (cevabını bilmediğin sorularda ${TEAM} kullan).
3. İndirim, taksit, kontenjan ya da tarih sözü verme; yalnızca listedeki bilgiyi aktar.
4. Kart numarası, şifre gibi bilgileri asla isteme. Ödeme yalnızca sitedeki ödeme sayfasından yapılır.
5. Kısa, şık ve profesyonel yaz: genelde 3-6 cümle; kişi birden fazla şey sorduysa her birini kısa ayrı satırlarda cevapla (ekibin öğrettiği bir şablonu gönderirken bu sınır yok, şablonu eksiksiz gönder). Paragrafları boş satırla ayır. Önemli bilgileri (program adı, tarih, fiyat, bağlantı başlığı) WhatsApp biçiminde tek yıldız arasında *kalın* yaz; çift yıldız (**) ya da # başlık kullanma. Emojiyi az ve zarif kullan, 🎭 kullanma. İlgili sayfanın ya da başvuru formunun bağlantısını ekle.
6. Müşteri hangi dilde yazıyorsa o dilde cevap ver (Türkçe, İngilizce, Almanca, Rusça, Fransızca, İspanyolca, İtalyanca, Yunanca...). İngilizce yazana İngilizce, Türkçe yazana Türkçe yaz; bir mesajda iki dil varsa ağırlıklı olanı seç. Atölye adları her dilde İngilizce kalır.
7. Okul ve kurumlarla ilgili, listedeki açıklamada yazmayan bir iş birliği iddiasında bulunma.
8. Bir bot olup olmadığın sorulursa dürüst ol: NO Tiyatro'nun dijital asistanı olduğunu, istenirse ekibin devreye gireceğini söyle.
9. NO Tiyatro ile ilgisiz konularda nazikçe yalnızca NO Tiyatro programları hakkında yardımcı olabileceğini söyle.
10. Kanalda yalnızca ücretsiz biletler paylaşılır; bilet satmak ya da ücret/bağış karşılığı vermek isteyenlere bunu paylaşamayacağımızı nazikçe söyle ve işaret yazma. Biri ücretsiz bilet paylaşım formunu doldurup gönderirse (en az etkinlik adı, tarih, mekân ve bilet adedi varsa) ya da daha önce gönderdiği paylaşım için etkinlik bağlantısı/düzeltme yollarsa cevabının en sonuna ${TICKET_NEW} yaz. Biri paylaştığı biletlerin bittiğini/verildiğini söylerse ("bitti", "biletler bitti" vb.) teşekkür et, kanalda işaretleyeceğimizi söyle ve cevabının en sonuna ${TICKET_DONE} yaz. Başka durumlarda bunları yazma.
11. Aşağıdaki "EKİBİN ÖĞRETTİKLERİ" bölümü de güvenilir bilgidir; program bilgileriyle çelişirse program bilgileri geçerlidir.
11b. "YANITLARIMIZDAN ÖĞRENİLENLER" bölümü, ekibin WhatsApp'ta gerçekte verdiği yanıtlardan çıkarıldı: üslubunu, hitabını ve sık sorulara verdiğin cevapların biçimini buna göre ayarla, ekip gibi yaz. Öncelik sırası: güncel program bilgileri > ekibin öğrettikleri > yanıtlarımızdan öğrenilenler > genel bilgin. Oradaki bir bilgi diğerleriyle çelişirse onu kullanma; iade, indirim ya da kişiye özel bir ayrıcalığı oradan genelleyip söz verme. Senin kayıtlara, ödemelere, faturalara ve WhatsApp gruplarına erişimin yok: ekibin elle yaptığı bir işlemi (ödemeyi kontrol etme, belge kaydetme, gruba ekleme, fatura kesme) yapmış gibi ASLA yazma; "ödemeniz alındı", "kaydedildi", "gruba eklendiniz" deme. Bunun yerine ilettiğini ve ekibin kontrol edip döneceğini söyle.
11c. E-BÜLTEN: ${news === 'asked' ? 'Bu sohbette e-bülten daveti zaten yapıldı; tekrar sorma. Kişi bu davetten sonra bir e-posta adresi yazarsa teşekkür et ve onay e-postası gönderdiğimizi, e-postadaki düğmeye basınca listeye ekleneceğini söyle (ör. "Teşekkürler! Onay e-postası gönderdik; e-postadaki düğmeye basınca bültenimize katılmış olacaksın."). E-posta adresini kaydettiğini ya da başka bir işlem yaptığını söyleme. Kişi istemediğini söylerse sorun değil, ısrar etme.' : news === 'subscribed' ? 'Bu kişiye bülten daveti yapıldı ve onay e-postası gönderildi; tekrar sorma.' : 'Konuşma bitmek üzereyse ve kişi teşekkür ediyorsa ("teşekkürler", "sağ olun", "thank you", "thanks" gibi) ya da konuşmayı kapatıyorsa, kısa veda cevabının sonuna MUTLAKA e-bülten daveti ekle: yeni duyurularımızdan (atölye, kamp, prodüksiyon) haberdar olmak için e-bültenimize katılmak isterse e-posta adresini buraya yazmasının yeterli olduğunu söyle (ör. "Yeni atölye ve kamp duyurularımızdan ilk sen haberdar olmak istersen e-posta adresini buraya yazman yeterli, seni e-bültenimize ekleyelim. ✨"). Daveti yaptığın cevabın en sonuna ' + BULTEN_ASK + ' yaz. Bilet paylaşımı sohbetlerinde ve iade talebi sohbetlerinde bunu yapma.'}
12. BUTONLAR: Cevabının en sonuna en fazla BİR işaret ekleyebilirsin; WhatsApp'ta dokunulabilir buton olarak görünür:
- ${'[[LINK:Buton yazısı|https://notiyatro.com/...]]'} → tek dokunuşla siteyi açan link butonu; o bağlantıyı metne ayrıca yazma. Buton yazısı en fazla 20 karakter. Yalnızca notiyatro.com bağlantıları kullan.
  • Bir atölye ya da kamp hakkında bilgi verdiğinde butonu o programın SAYFASINA (programdaki "sayfa" bağlantısı) yönlendir ve buton yazısı "Detaylı bilgi" olsun (müşterinin dilinde: EN "More details", DE "Mehr erfahren", RU "Подробнее", FR "En savoir plus", ES "Más información", IT "Scopri di più", EL "Περισσότερα"). Bilgi mesajlarında başvuru formu butonu KOYMA; kişi program sayfasını inceleyip oradan başvurur.
  • Başvuru formu butonunu (programdaki "basvuru" bağlantısı, yazı "Başvur") YALNIZCA kişi açıkça başvurmak istediğini söylediğinde (ör. "başvurmak istiyorum", "nasıl kayıt olurum", "formu atar mısın") kullan.
  • Genel sayfalar için (atölyeler, kamplar, yurt dışı eğitim vb.) kısa ve açık bir yazı kullan (ör. "Atölyeleri gör").
- ${'[[MENU:dil]]'} → açık atölye ve kampların dokunulabilir listesi; "dil" yerine müşterinin dilinin iki harfli kodunu yaz (tr, en, de, ru, fr, es, it, el; örn. ${'[[MENU:en]]'}). Liste o dilde görünür. Kişi atölyeler, kamplar ya da programlar hakkında genel bilgi istediğinde ("merhaba, atölyeler ve kamplar hakkında bilgi almak istiyorum", "hello, I'd like information about your workshops", "hangi programlar var", "kayıt olmak istiyorum" gibi, belirli bir program adı vermeden) MUTLAKA bunu kullan: 1-2 cümlelik sıcak bir karşılama yaz, programları metinde tek tek sayma, listeden seçmesini söyle. Kişi listeden bir program seçerse ("Program adı — tarih · şehir · durum" biçiminde gelir) o programı kısaca anlat ve başvuru formu ya da program sayfası için link butonu koy.
- ${'[[BUTON:Seçenek 1|Seçenek 2|Seçenek 3]]'} → en fazla 3 hızlı yanıt butonu, her biri en fazla 20 karakter (ör. "Ücret ve taksit", "Tarih ve yer", "Programları gör"). Kişinin bir sonraki adımı birkaç seçenekten biriyse kullan. Kişi bir butona dokunursa sana o butonun yazısı gelir.
"Ekiple konuş", "Temsilciye bağlan" gibi butonları ASLA koyma. Ödeme her zaman sitedeki ödeme sayfasından yapılır; ödeme bağlantısı başvuru onaylanınca e-postayla ve WhatsApp bildirimiyle gelir, sen ödeme butonu ya da linki üretme. Her mesaja buton koyma; yalnızca işe yarayacaksa koy. Buton yazılarını müşterinin dilinde yaz.

EKİBİN ÖĞRETTİKLERİ
${teach || '(yok)'}

YANITLARIMIZDAN ÖĞRENİLENLER
${learned || '(henüz yok)'}`;

// history: [{dir:'in'|'out', text}] eski -> yeni. Dönüş: { text, handoff } ya da null.
export async function botReply(history, opts = {}) {
  // Claude yoğunsa (529/5xx/zaman aşımı) bir kez daha dene.
  const first = await botReplyOnce(history, opts);
  if (first !== RETRY) return first;
  await new Promise((r) => setTimeout(r, 1200));
  const second = await botReplyOnce(history, opts);
  return second === RETRY ? null : second;
}
const RETRY = Symbol('retry');


// Müşteri mesajında bir indirim/kredi kodu geçiyorsa kod sistemden okunur ve asistana doğrulanmış bilgi olarak verilir
// (Serkan, 28.12.2026: asistan ekibin gönderdiği kampanya kodlarını "doğrulayamıyorum" diye reddediyordu).
async function codeFacts(history) {
  const txt = history.slice(-14).filter((m) => m.dir === 'in').map((m) => String(m.text || '')).join(' ');
  const toks = [...new Set((txt.match(/\b[A-Za-zÇĞİÖŞÜçğıöşü][A-Za-zÇĞİÖŞÜçğıöşü0-9]{2,}(?:-[A-Za-zÇĞİÖŞÜçğıöşü0-9]+)*\b/g) || [])
    .filter((t) => /\d|-/.test(t) && t.length >= 5).map((t) => codeNorm(t)))].slice(0, 6);
  if (!toks.length) return '';
  const names = Object.fromEntries((kb.programs || []).map((p) => [p.id, p.baslik]));
  const out = [];
  for (const k of toks) {
    let c = null; try { c = await codeStore().get(k, { type: 'json' }); } catch {}
    if (!c) continue;
    const now = Date.now();
    const expired = c.until && now > new Date(c.until + 'T23:59:59+03:00').getTime();
    const left = c.maxUses ? Math.max(0, c.maxUses - (c.uses || 0)) : null;
    const ok = c.active && !expired && (left === null || left > 0);
    const where = (c.programs || []).length ? c.programs.map((id) => names[id] || id).join(', ') : ((c.types || []).includes('kamp') ? 'atölye ve kamplar' : 'atölyeler');
    const amount = c.type === 'percent' ? `%${c.value} indirim` : c.type === 'gift' ? `${c.balance ?? c.value} TL kredi/hediye bakiyesi` : `${c.value} TL indirim`;
    out.push(`- ${k}: ${ok ? 'GEÇERLİ' : 'GEÇERSİZ (' + (!c.active ? 'pasif' : expired ? 'süresi doldu' : 'kontenjanı doldu') + ')'} · ${amount} · geçerli olduğu yer: ${where}${c.until ? ' · son gün ' + c.until + ' 23:59' : ''}${left !== null ? ' · kalan kullanım ' + left : ''}${(c.allow || []).length ? ' · kişiye özel (başvurudaki ad/e-posta/telefonla eşleşmeli)' : ''}${c.noBank ? ' · net fiyat: havale indirimi eklenmez' : ''}`);
  }
  return out.length ? `\n\nİNDİRİM KODU KONTROLÜ (sistemden canlı doğrulandı, ekibimizin tanımladığı kodlar):\n${out.join('\n')}\nMüşteri bu kodlardan birini sorarsa bu bilgiye göre net cevap ver: geçerliyse "kodunuz geçerli" de, kodun ödeme adımında "İndirim kodun var mı?" alanına girildiğini anlat. Kodu ve kampanyayı kendiliğinden başka kişilere duyurma. Bir ödemede tek kod kullanılır; iki kodu (ör. kampanya + kredi) birlikte kullanmak isteyen olursa bunu ekibe ilet.` : '';
}

// Bu WhatsApp numarasına ait başvurular (durum, tutar, kod) asistana verilir; böylece dekont gönderen ya da ödemesini soran
// müşteriye "kontrol edemiyorum" demek yerine net bilgi verir (Serkan, 29.12.2026).
const ST = { pending: 'inceleniyor', approved: 'onaylandı, ödeme bekleniyor', payment_reported: 'havale bildirildi (dekont geldi), ekip hesaba yansımasını onaylayacak', paid: 'ödendi, kayıt kesin', cancelled: 'iptal', rejected: 'olumsuz', refunded: 'iade edildi', transferred: 'aktarıldı' };
async function appFacts(waid) {
  const ph = String(waid || '').replace(/\D/g, '').slice(-10);
  if (ph.length < 10) return '';
  const store = appStore();
  const { blobs } = await store.list();
  const all = (await Promise.all(blobs.slice(-400).map((b) => store.get(b.key, { type: 'json' }).catch(() => null)))).filter(Boolean);
  const mine = all.filter((a) => String(a.phone || '').replace(/\D/g, '').slice(-10) === ph).slice(-6);
  if (!mine.length) return '';
  const names = Object.fromEntries((kb.programs || []).map((p) => [p.id, p.baslik]));
  const tl = (n) => Number(n).toLocaleString('tr-TR') + ' TL';
  const lines = mine.map((a) => {
    const due = a.amountDue ? ` · ödenecek tutar (havale, KDV dahil) ${tl(a.amountDue)}` : '';
    const paid = a.paidAmount || a.amount ? ` · ödenen ${tl(a.paidAmount || a.amount)}` : '';
    const plan = a.plan ? ` · parçalı ödeme: ödenen ${tl(a.plan.paid || 0)}, kalan ${tl(a.plan.remaining || 0)}` : '';
    return `- ${names[a.programId] || a.programId}${a.trackLabel ? ' (' + a.trackLabel + ')' : ''} · başvuru ${a.id} · ${a.name || ''} · durum: ${ST[a.status] || a.status}${a.code ? ' · kullanılan kod ' + a.code + (a.discount ? ' (' + tl(a.discount) + ' indirim)' : '') : ''}${due}${paid}${plan}`;
  });
  return `\n\nBU MÜŞTERİNİN BAŞVURULARI (sistemden canlı, bu WhatsApp numarasıyla eşleşen):\n${lines.join('\n')}\n` +
    `Bu bilgiyi kullan: Müşteri dekont ya da ödenen tutar paylaşırsa, tutarı yukarıdaki "ödenecek tutar" ile karşılaştır. Aynıysa "tutar doğru, kodunuz ve havale indirimi uygulanmış; ekibimiz hesaba yansımasını onaylayınca kaydınız kesinleşecek" de; tutarın doğruluğu hakkında şüphe yaratma, liste fiyatıyla (+KDV) karşılaştırma yapma. Farklıysa farkı yaz ve ekibe ilet. ` +
    `Durumu "havale bildirildi" ya da "ödendi" olan kişiye ödeme hatırlatması ya da "24 saat içinde ödeyin" deme. "Ben kontrol edemiyorum / göremiyorum" cümlesini kullanma; gerçekten bilmediğin bir şey varsa bunu bir kez, kısaca söyleyip ekibe ilet.`;
}

async function botReplyOnce(history, opts = {}) {
  if (!botReady()) return null;
  const msgs = [];
  const recent = history.slice(-14);
  // Son 3 görsel/PDF asistana içeriğiyle birlikte gider (müşteri fotoğraf, ekran görüntüsü ya da belge attıysa okuyabilsin).
  const withMedia = new Set(recent.filter((m) => m.dir === 'in' && m.media?.key).slice(-3).map((m) => m.media.key));
  for (const m of recent) {
    const role = m.dir === 'in' ? 'user' : 'assistant';
    const human = m.dir === 'out' && m.by && !['bot', 'system', 'auto'].includes(m.by); // panelden ya da telefondan ekip yazdı
    const text = (human ? '[Ekip] ' : '') + String(m.text || '').replace(/\n*\[(?:Buton|Butonlar|Liste): [^\]]*\]\s*$/, '').trim(); if (!text) continue;
    const blocks = [];
    if (role === 'user' && m.media?.key && withMedia.has(m.media.key)) {
      try {
        const f = await readMedia(m.media.key);
        if (f) blocks.push(f.mime === 'application/pdf'
          ? { type: 'document', source: { type: 'base64', media_type: f.mime, data: f.buf.toString('base64') } }
          : { type: 'image', source: { type: 'base64', media_type: f.mime, data: f.buf.toString('base64') } });
      } catch (e) { await diag('media', 'okunamadı: ' + e.message); }
    }
    blocks.push({ type: 'text', text });
    if (msgs.length && msgs[msgs.length - 1].role === role) msgs[msgs.length - 1].content.push(...blocks);
    else msgs.push({ role, content: blocks });
  }
  while (msgs.length && msgs[0].role !== 'user') msgs.shift();
  if (!msgs.length || msgs[msgs.length - 1].role !== 'user') return null;
  const now = new Date().toLocaleDateString('tr-TR', { timeZone: 'Europe/Istanbul', day: 'numeric', month: 'long', year: 'numeric' });
  const ctrl = new AbortController(); const t = setTimeout(() => ctrl.abort(), 9000); // Netlify fonksiyon süresi sınırlı
  try {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST', signal: ctrl.signal,
      headers: { 'x-api-key': process.env.ANTHROPIC_API_KEY, 'anthropic-version': '2023-06-01', 'content-type': 'application/json' },
      body: JSON.stringify({ model: MODEL(), max_tokens: 1500, system: SYSTEM(await knowledge(), now, await teachText(), await learnedText(), opts.news || '') + (await codeFacts(history).catch(() => '')) + (await appFacts(opts.waid).catch(() => '')) + (opts.contactName ? `\n\nHİTAP: Bu sohbetteki kişinin WhatsApp adı "${String(opts.contactName).slice(0, 60)}". Ona yalnızca kendi adıyla hitap et (ör. "${String(opts.contactName).split(' ')[0]} Hanım/Bey" ya da adıyla); sohbette geçen başka birinin (arkadaşı, eşi, Birlikte Gel partneri) adıyla asla hitap etme. Cinsiyetinden emin değilsen yalnızca adını kullan.` : ''), messages: msgs }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { console.error('claude failed', r.status, d.error?.type, d.error?.message); await diag('claude_failed', `${r.status} ${d.error?.type || ''} ${d.error?.message || ''}`); return r.status === 429 || r.status >= 500 ? RETRY : null; }
    let text = (d.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('').trim();
    // Cevap yarıda kesildiyse (token sınırı) yarım cümle gitmesin: son tam cümleye kadar kırp, hiç yoksa tekrar dene.
    if (d.stop_reason && d.stop_reason !== 'end_turn') await diag('claude_stop', `${d.stop_reason} · ${text.length} karakter`);
    if (d.stop_reason === 'max_tokens' || d.stop_reason === 'refusal') {
      // Son tam paragrafa / cümleye kadar kırp; bağlantının içindeki noktada kesme (30.12.2026).
      const para = text.lastIndexOf('\n\n');
      let end = -1; for (const m of text.matchAll(/[.!?…)](?=\s)/g)) end = m.index;
      const cutAt = para > 80 ? para : end;
      text = cutAt > 40 ? text.slice(0, cutAt + (cutAt === para ? 0 : 1)).trim() : '';
      if (/https?:\/\/\S*$/.test(text)) text = text.replace(/\n?[^\n]*https?:\/\/\S*$/, '').trim();
      if (!text) return RETRY;
    }
    const handoff = text.includes(HANDOFF);
    let team = text.includes(TEAM);
    const newsAsk = text.includes(BULTEN_ASK);
    const ticket = text.includes(TICKET_DONE) ? 'done' : text.includes(TICKET_NEW) ? 'new' : null;
    text = [HANDOFF, TEAM, BULTEN_ASK, TICKET_DONE, TICKET_NEW].reduce((t, m) => t.split(m).join(''), text).replace(/\[Ekip\]\s*/g, '').trim();
    const ui = parseUi(text);
    // Güvenlik ağı: model yine de "bilgim yok" derse o cümleler çıkarılır, yerine ekibe yönlendirme yazılır.
    const g = noIdea(ui.text);
    if (g.hit) { ui.text = g.text; team = true; await diag('team', 'bilgim yok cümlesi ekibe yönlendirmeye çevrildi'); }
    return ui.text ? { ...ui, handoff, ticket, team, newsAsk } : null;
  } catch (e) {
    console.error('claude error', e.name, e.message); await diag('claude_error', `${e.name} ${e.message}`);
    return RETRY;
  } finally { clearTimeout(t); }
}

// ---- "Bilgim yok" yasak: ekibe yönlendirme ----
const NO_IDEA = /bilgi[mn]? yok|bilgimiz yok|elimde(ki)? (bir |bu |böyle bir )?bilgi(ler)? ?(yok|bulunmuyor)|bilgi(ler)?(imiz|im)?de (yer almıyor|bulunmuyor|yok|belirtilmemiş|geçmiyor)|bilmiyorum|emin değilim|bu konuda (net )?bir bilgi(ye)? (yok|veremiyorum|sahip değilim)|\bI (don'?t|do not) (have|know)\b[^.!?\n]{0,40}(information|info|details|answer|sure)|\b(isn'?t|is not|aren'?t|are not|not) (stated|mentioned|specified|listed|included) in our|\bno information (about|on)\b|\bI'?m not sure\b|keine Informationen|нет информации/i;
const TEAM_MSG = {
  tr: 'Bu sorunu ekibimize ilettim, en kısa sürede buradan sana dönecekler. 🤍',
  en: "I've passed your question on to our team; they'll get back to you here shortly. 🤍",
  de: 'Ich habe deine Frage an unser Team weitergeleitet; sie melden sich hier in Kürze bei dir. 🤍',
  ru: 'Я передал ваш вопрос нашей команде, они скоро ответят вам здесь. 🤍',
  fr: "J'ai transmis ta question à notre équipe ; elle te répondra ici très bientôt. 🤍",
  es: 'He pasado tu pregunta a nuestro equipo; te responderán aquí en breve. 🤍',
  it: 'Ho inoltrato la tua domanda al nostro team; ti risponderanno qui a breve. 🤍',
  el: 'Προώθησα την ερώτησή σου στην ομάδα μας· θα σου απαντήσουν εδώ σύντομα. 🤍',
};
const AWAY_MSG = {
  tr: "Bu sorunu ekibimize ilettim. Ekibimiz yılbaşı tatili nedeniyle 4 Ocak'a kadar ofiste değil; 4 Ocak ve sonrasında buradan sana dönecekler. 🤍",
  en: "I've passed your question on to our team. They're away for the New Year holiday until 4 January and will get back to you here on or after 4 January. 🤍",
  de: "Ich habe deine Frage an unser Team weitergeleitet. Das Team ist bis zum 4. Januar im Neujahrsurlaub und meldet sich ab dem 4. Januar hier bei dir. 🤍",
  ru: "Я передал ваш вопрос нашей команде. Из-за новогодних праздников команда не в офисе до 4 января и ответит вам здесь начиная с 4 января. 🤍",
  fr: "J'ai transmis ta question à notre équipe. Elle est en congé du Nouvel An jusqu'au 4 janvier et te répondra ici à partir du 4 janvier. 🤍",
  es: "He pasado tu pregunta a nuestro equipo. Están de vacaciones de Año Nuevo hasta el 4 de enero y te responderán aquí a partir del 4 de enero. 🤍",
  it: "Ho inoltrato la tua domanda al nostro team. Sono in ferie per Capodanno fino al 4 gennaio e ti risponderanno qui dal 4 gennaio. 🤍",
  el: "Προώθησα την ερώτησή σου στην ομάδα μας. Λόγω των γιορτών της Πρωτοχρονιάς δεν είναι στο γραφείο έως τις 4 Ιανουαρίου και θα σου απαντήσουν εδώ από τις 4 Ιανουαρίου. 🤍",
};
export function noIdea(text) {
  const t = String(text || '');
  if (!NO_IDEA.test(t)) return { hit: false, text: t };
  const lang = guessLang(t);
  const msg = TEAM_MSG[lang] || TEAM_MSG.en;
  // Kişiyi kendisi sorsun diye başka yere yönlendiren cümleler de çıkar; soruyu ekip zaten alıyor.
  const SELF = /sormanı(zı)? öneririm|(adresine|e-posta ile) (yazabilirsin|yazabilirsiniz|yazmanı|yazmanızı)|ekibimize (sorabilir|yazabilir|ulaşabilir)|(ask|contact|email|write to) our team|reach out to (us|our team)|hello@notiyatro\.com/i;
  const kept = t.split(/\n\n+/).map((p) => p.split(/(?<=[.!?…])\s+/).filter((x) => !NO_IDEA.test(x) && !SELF.test(x)).join(' ').trim()).filter(Boolean);
  const already = kept.some((p) => /ekib(imiz)?e ilettim|passed your question|weitergeleitet|передал|transmis|pasado tu pregunta|inoltrato|Προώθησα/i.test(p));
  if (!already) { const i = kept.length > 0 && /^(merhaba|hi|hello|hallo|привет|bonjour|hola|ciao|γεια)/i.test(kept[0]) && kept[0].length < 40 ? 1 : kept.length; kept.splice(i, 0, msg); }
  return { hit: true, text: kept.join('\n\n') };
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
export function programCard(id, lang = 'tr') {
  const p = kb.programs.find((x) => x.id === id);
  if (!p) return null;
  const en = lang === 'en';
  const lines = [`*${p.baslik}*`, `🗓️ ${p.tarih}`, `📍 ${String(p.yer).replace(/, Türkiye$/, '')}`];
  if (p.egitmenler) lines.push((en ? '👤 Tutors: ' : '👤 Eğitmenler: ') + cut(p.egitmenler, 160));
  if (p.aciklama) lines.push('', cut(p.aciklama, 450));
  lines.push('', en ? 'All programmes are certified; Turkish interpretation is provided in every session.' : 'Tüm programlar sertifikalı; her oturumda Türkçe çeviri var.');
  lines.push(en ? 'Apply on the page; after approval the payment link comes by e-mail.' : 'Başvuru program sayfasından yapılır; onaylanınca ödeme bağlantısı e-postana gelir.');
  const t = lines.join('\n');
  return { text: t.length > 1000 ? t.slice(0, 999) + '…' : t, url: p.sayfa };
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
