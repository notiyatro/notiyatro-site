"""Yasal metinler. Katılım sözleşmeleri Serkan Ortaç'ın gönderdiği PDF'lerden alınmıştır
(ISCW-2026 Katılımcı Sözleşmesi = atölye; ISCE Sözleşme = kamp). İade süresi Kasım 2026’dan itibaren
atölye ve kamplar için aynıdır: programdan 45 gün öncesine kadar.
Online kayıt için yapılan değişiklikler: program adı/tarihi ödeme sayfasından gelir,
imza/onay kutuları yerine ödeme sayfasındaki elektronik onay kullanılır."""

SELLER = '''<dl class="lg-firm">
<div><dt>Unvan</dt><dd>NO Yapım ve Organizasyon Limited Şirketi</dd></div>
<div><dt>Adres</dt><dd>Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, Beyoğlu, İstanbul, Türkiye</dd></div>
<div><dt>Vergi dairesi / no</dt><dd>Beyoğlu / 6311925259</dd></div>
<div><dt>MERSİS no</dt><dd>0631192525900001</dd></div>
<div><dt>E-posta</dt><dd><a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a></dd></div>
<div><dt>Telefon / WhatsApp</dt><dd>+90 530 480 82 92</dd></div>
</dl>'''

PAIR_TR = '''<p>{N}. <b>Birlikte Gel (iki kişilik kayıt).</b> Birlikte Gel, iki katılımcının aynı programa birlikte, iki kişilik indirimli fiyatla kaydolmasını sağlayan kayıt türüdür. Katılım bedeli katılımcılardan biri tarafından ikisi adına ya da her biri tarafından ayrı ayrı ödenebilir.</p>
<p>{N}.1. İkisi adına ödeme yapan katılımcı, diğer katılımcının ad, e-posta ve telefon bilgilerini onun bilgisi ve izniyle paylaştığını beyan eder. Ödemeyi yapan katılımcının işbu sözleşmeye verdiği onay yalnızca kendisi için geçerlidir.</p>
<p>{N}.2. Diğer katılımcıya, işbu sözleşmeyi ve Ön Bilgilendirme Formu’nu kendi adına okuyup onaylaması için e-postayla bir onay bağlantısı gönderilir. Her iki katılımcı da sözleşmeyi ayrı ayrı onaylar. Organizasyon, sözleşmeyi onaylamamış katılımcının programa katılımını onay alınana kadar askıya alma hakkını saklı tutar.</p>
<p>{N}.3. Birlikte Gel fiyatı iki kişilik kayıt için geçerlidir. Katılımcılardan birinin kaydını iptal etmesi halinde iptal, iade ve devir koşulları (madde 4) o katılımcıya düşen pay, yani ödenen toplam bedelin yarısı üzerinden uygulanır; diğer katılımcının kaydı aynı koşullarla devam eder. İade, ödemenin yapıldığı karta ya da havaleyi gönderen hesaba yapılır.</p>'''
ONE_WS = '''<p>2.4. Kamp programında birden fazla atölyenin (örneğin oyunculuk, yönetmenlik ve yazarlık) eş zamanlı yürütüldüğü hallerde her katılımcı, kamp boyunca yalnızca başvuru sırasında seçtiği ve Organizasyon tarafından onaylanan <b>tek bir atölyeye</b> katılır. Katılım bedeli yalnızca bu atölyeyi kapsar; katılımcı diğer atölyelere katılma, bu atölyeleri izleme veya atölyeler arasında geçiş yapma hakkına sahip değildir. Atölye değişikliği talebi kamp başlangıcından önce yazılı olarak iletilir ve kontenjan durumuna göre Organizasyonun takdirindedir.</p>'''
import legal_upd as _upd

def contract(kind):
    camp = kind == 'kamp'
    days = 45
    ev = 'kamp' if camp else 'atölye'
    Ev = 'Kamp' if camp else 'Atölye'
    one = '\n' + ONE_WS if camp else ''
    one += '\n' + PAIR_TR.replace('{N}', '2.5' if camp else '2.4')
    return f'''
<p class="lg-meta">Mesafeli hizmet sözleşmesi · Kendi isteğinle iptalde iade süresi: <b>programdan {days} gün öncesine kadar</b></p>
<p>No Yapım ve Organizasyon Limited Şirketi tarafından düzenlenen International Stage Lab. programları, uluslararası sanatçılar ile katılımcılar arasında kültürel ve sanatsal paylaşımı teşvik etmeyi amaçlayan eğitim ve etkileşim programlarıdır. İşbu sözleşme, katılımcının kayıt olduğu programa katılımına ilişkin hak ve yükümlülükleri düzenlemektedir.</p>
<p>İşbu {Ev} Katılım Sözleşmesi, Aydınlatma ve Açık Rıza Metni (“Sözleşme”), katılımcı ile organizasyonu gerçekleştiren No Yapım ve Organizasyon Limited Şirketi (“Organizasyon”) arasında akdedilmiştir. Katılımcı, notiyatro.com üzerindeki kayıt ve ödeme formunu doldurup işbu metni elektronik ortamda onaylamak suretiyle aşağıdaki hüküm ve şartları okuduğunu, anladığını ve kabul ettiğini beyan eder.</p>
<h2>Organizasyon</h2>
{SELLER}
<h2>Katılımcı</h2>
<p>Katılımcının ad-soyad, e-posta ve telefon bilgileri ile kayıt olunan programın adı, tarihleri ve katılım bedeli, notiyatro.com ödeme sayfasında katılımcı tarafından girilen ve gösterilen bilgilerdir. Bu bilgiler sözleşmenin ayrılmaz parçasıdır.</p>
<h2>1. Konu</h2>
<p>İşbu sözleşmenin konusu, katılımcının ödeme sayfasında adı ve tarihleri belirtilen {ev} programına katılımına ilişkin hak, yükümlülük ve koşulların düzenlenmesidir.</p>
<h2>2. Genel katılım koşulları</h2>
<p>2.1. Katılımcı, etkinlik süresince organizasyon tarafından belirlenen kurallara, çalışma disiplinine ve eğitmenlerin yönlendirmelerine uygun davranacağını kabul eder.</p>
<p>2.2. Diğer katılımcıların güvenliğini, çalışma ortamını veya etkinliğin düzenini olumsuz etkileyen davranışlarda bulunulması halinde Organizasyon, herhangi bir tazminat yükümlülüğü doğmaksızın katılımcının etkinlikle ilişiğini sonlandırma hakkını saklı tutar.</p>
<p>2.3. Katılımcı, etkinlik süresince üçüncü kişilerin haklarını ihlal edecek, ayrımcı, saldırgan veya hukuka aykırı davranışlarda bulunmayacağını kabul eder.</p>{one}
<h2>3. Program değişikliği, erteleme ve iptal</h2>
<p>3.1. Organizasyon; eğitmenin sağlık durumu, ulaşım problemleri, vize süreçleri, doğal afet, savaş, salgın hastalık, pandemi, grev, resmi makam kararları, teknik aksaklıklar, mücbir sebepler veya Organizasyonun makul kontrolü dışında gelişen benzeri nedenlerle etkinliğin tarihini değiştirme, erteleme, çevrim içi formata dönüştürme veya iptal etme hakkını saklı tutar.</p>
<p>3.2. Bu gibi durumlarda Organizasyonun sorumluluğu, katılımcı tarafından ödenmiş olan etkinlik katılım bedeli ile sınırlıdır.</p>
<p>3.3. Katılımcı; uçak bileti, konaklama, transfer, vize, sigorta, araç kiralama veya üçüncü kişilerden alınan hizmetlerden kaynaklanan masraf, zarar veya kayıplardan Organizasyonun sorumlu olmadığını kabul eder.</p>
<p>3.4. Organizasyon, gerekli gördüğü takdirde eğitmen, program içeriği, saatler veya etkinlik mekanında değişiklik yapabilir.</p>
<h2>4. Ücret ve iade koşulları</h2>
<p>4.0. Program, belirli tarihlerde gerçekleştirilen, kontenjanı sınırlı ve katılımcı adına önceden mekân, eğitmen ve (varsa) konaklama rezervasyonu yapılan bir etkinliktir. Bu nedenle Mesafeli Sözleşmeler Yönetmeliği'nin 15. maddesinin birinci fıkrasının (g) bendi uyarınca katılımcının 14 günlük cayma hakkı bulunmamaktadır. Katılımcının iptal ve iade hakları bu maddede düzenlenmiş olup bu haklar, kanuni cayma hakkından daha geniş olarak, programdan 45 gün öncesine kadar koşulsuz iade imkânı tanımaktadır.</p>
<p>4.1. Katılımcının kendi isteğiyle kayıt iptalinde bulunması halinde;</p>
<ul><li>Etkinlik başlangıç tarihinden {days} gün veya daha önce yapılan iptallerde, ödenmiş katılım bedelinin tamamı iade edilir.</li>
<li>Etkinlik başlangıç tarihine {days} günden daha az süre kala yapılan iptallerde ücret iadesi yapılmaz.</li>
<li>Etkinlik başlangıç tarihine {days} günden daha az süre kala kayıt yaptıran katılımcı için, kaydın kesinleştiği andan itibaren ücret iadesi hakkı doğmaz. Katılımcı, bu süre içinde kayıt yaptırdığını, iade yapılmayacağı konusunda ödeme öncesinde açıkça bilgilendirildiğini ve kaydını bu koşulu bilerek ve kabul ederek tamamladığını kabul, beyan ve taahhüt eder.</li></ul>
<p>4.1.1. Katılım bedelini ödeyerek kaydını tamamlayan katılımcı, işbu maddede yer alan iptal ve iade koşullarının tamamını okuduğunu, anladığını ve kabul ettiğini beyan eder; kaydın tamamlanması, bu koşulların kabulü anlamına gelir.</p>
<p>4.1.2. Katılım bedelinin bir kısmının ödenmesiyle (kapora veya taksitli ödeme dahil) kayıt kesinleşir. Kısmi ödemeyle kayıt yaptıran katılımcının etkinliğe 45 günden az süre kala iptal etmesi veya etkinliğe katılmaması halinde ödenmiş tutar iade edilmez. Organizasyonun katılımcı adına yaptığı ve iptal edilemeyen giderlerin (konaklama, yemek, eğitmen, mekân ve benzeri giderler) ödenmiş tutarı aşması halinde, Organizasyonun belgelenmiş aşan kısmı talep hakkı saklıdır. Kalan bakiyenin veya bu giderin talep edilmemesi, Organizasyon tarafından <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresinden yazılı olarak açıkça bildirilmedikçe bu haklardan vazgeçildiği anlamına gelmez.</p>
<p>4.2. Etkinliğe 45 günden az süre kala kendi isteğiyle iptal eden katılımcıya Organizasyon, aşağıdaki imkânları bu sırayla sunar:</p>
<ul><li><b>Devir:</b> Katılımcı, etkinlik başlangıcından en geç 3 gün önce yazılı olarak bildirmek ve devralacak kişinin Organizasyonun başvuru ve uygunluk değerlendirmesinden geçmesi kaydıyla katılım hakkını başka bir kişiye devredebilir. Devir halinde Organizasyon tarafından bedel iadesi yapılmaz; ödemeye ilişkin ilişki devreden ile devralan arasındadır.</li>
<li><b>Bekleme listesi:</b> Boşalan yerin, etkinlik başlangıcından önce Organizasyonun bekleme listesinden veya yeni bir kayıtla aynı koşullarla doldurulması halinde, ödenen bedel varsa ödeme kuruluşu ve banka kesintileri düşülerek 14 gün içinde iade edilir.</li>
<li><b>Kredi:</b> Yer devredilemez veya doldurulamazsa, ödenen tutar kadar kredi tanımlanır. Kredi, tanımlandığı tarihten itibaren 12 ay içinde Organizasyonun düzenlediği atölye ve kamplarda kullanılabilir; nakde çevrilemez ve üçüncü kişilere devredilemez.</li></ul>
<p>4.2.1. Bu imkânların sunulması veya iyi niyet kapsamında herhangi bir teklifte bulunulması, Organizasyonun iade yükümlülüğünü kabul ettiği anlamına gelmez. Katılımcının teklifi kabul etmemesi halinde Organizasyonun işbu sözleşmeden doğan hakları saklıdır.</p>
<p>4.3. Katılımcının hastalık, kaza, aile bireyine refakat zorunluluğu, seyahat engeli veya kendi şahsından kaynaklanan diğer kişisel nedenlerle etkinliğe katılamaması ya da etkinliği yarıda bırakması halinde ücret iadesi talep edilemez. Organizasyon, tamamen kendi takdirine bağlı olarak katılımcıya başka bir etkinlikte kullanılmak üzere kredi tanımlayabilir veya kayıt hakkını erteleyebilir.</p>
<p>4.4. Katılımcının kişisel sebeplerine ilişkin sağlık raporu, belge veya benzeri evrak sunulması Organizasyon açısından ücret iadesi yükümlülüğü doğurmaz.</p>
<p>4.4.1. Madde 4.3'te sayılan haller, katılımcının şahsından veya yakınlarından kaynaklanan kişisel engeller olup 7. maddede düzenlenen mücbir sebep kapsamında değildir. Organizasyonun edimini ifa etmeye hazır olduğu durumlarda hizmetten yararlanma riski katılımcıya aittir.</p>
<p>4.4.2. Kişisel nedenlerle iptal riskine karşı katılımcının, kayıt sırasında seyahat veya etkinlik iptal sigortası yaptırması tavsiye edilir.</p>
<p>4.5. <b>Organizasyon kaynaklı iptal:</b> Etkinliğin Organizasyon tarafından iptal edilmesi veya mücbir sebeple hiç gerçekleştirilememesi halinde, katılımcının tercihine göre ödenen bedelin tamamı 14 gün içinde iade edilir ya da kredi olarak tanımlanır. Etkinliğin ertelenmesi halinde yeni tarihe katılamayacağını yazılı olarak bildiren katılımcıya ödenen bedel iade edilir.</p>
<p>4.6. İptal talepleri <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine yazılı olarak iletilir. İade, ödemenin yapıldığı karta, Tosla İşim (AKÖde Elektronik Para ve Ödeme Hizmetleri A.Ş.) altyapısı üzerinden yapılır; iadenin karta yansıma süresi kartı çıkaran bankaya bağlıdır.</p>
<h2>5. Sağlık ve kişisel sorumluluk</h2>
<p>5.1. Katılımcı, etkinliğe katılmasına engel teşkil eden fiziksel veya psikolojik bir sağlık sorunu bulunmadığını beyan eder.</p>
<p>5.2. Katılımcı, {ev} süresince gerçekleştireceği fiziksel çalışmaların kendi sorumluluğunda olduğunu kabul eder. Etkinlik sırasında meydana gelebilecek kişisel sağlık sorunları, yaralanmalar veya mevcut rahatsızlıkların ağırlaşması nedeniyle Organizasyonun herhangi bir hukuki veya cezai sorumluluğu bulunmadığını katılımcı kabul eder.</p>
<p>5.3. Katılımcı, gerekli görmesi halinde sağlık sigortası yaptırmakla yükümlüdür.</p>
<h2>6. Fotoğraf ve görüntü kullanım izni</h2>
<p>6.1. Katılımcı, etkinlik kapsamında çekilen fotoğraf, ses ve video kayıtlarının; sosyal medya hesaplarında, internet sitelerinde, basılı ve dijital tanıtım materyallerinde, basın çalışmaları ve arşiv faaliyetlerinde herhangi bir süre sınırlaması olmaksızın kullanılabileceğini kabul eder.</p>
<p>6.2. Katılımcı, söz konusu kullanım nedeniyle Organizasyondan herhangi bir ücret, telif veya sair hak talebinde bulunmayacağını kabul eder.</p>
<h2>7. Mücbir sebep</h2>
<p>Doğal afet, yangın, salgın hastalık, savaş, terör eylemleri, ulaşım engelleri, resmi makam kararları, grev, internet ve iletişim altyapısı sorunları ile tarafların kontrolü dışında gelişen benzeri durumlar mücbir sebep olarak kabul edilir. Mücbir sebep halinde Organizasyonun yükümlülükleri askıya alınır ve katılımcı Organizasyondan herhangi bir dolaylı zarar, kar kaybı veya ek masraf talebinde bulunamaz. Katılımcının veya yakınlarının hastalığı, kaza geçirmesi, hastaneye yatışı, refakat ihtiyacı, iş, okul veya seyahat programı ve benzeri kişisel durumlar katılımcı bakımından mücbir sebep sayılmaz.</p>
<h2>8. Kişisel verilerin korunması</h2>
<p>Kişisel verilerin işlenmesine ilişkin bilgilendirme <a href="../kvkk/">KVKK Aydınlatma Metni</a>'nde yer alır.</p>
<h2>9. Açık rıza</h2>
<p>Kişisel verilerin duyuru, bilgilendirme ve tanıtım amaçlarıyla işlenmesine ve gelecekte düzenlenecek etkinlikler hakkında bilgilendirme yapılmasına ilişkin açık rıza, ödeme sayfasında ayrı ve isteğe bağlı bir onay kutusuyla alınır. Bu onayın verilmemesi kayıt ve katılımı etkilemez; verilen onay her zaman <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine yazılarak geri alınabilir.</p>
<h2>10. Uygulanacak hukuk ve yetkili mahkeme</h2>
<p>İşbu sözleşmeden doğabilecek uyuşmazlıklarda Türk Hukuku uygulanır. Tüketici mevzuatından kaynaklanan zorunlu yetki hükümleri saklı kalmak kaydıyla İstanbul Merkez (Çağlayan) Mahkemeleri ve İcra Daireleri yetkilidir.</p>
<h2>11. Bildirimler</h2>
<p>Taraflar arasındaki iptal, iade, devir ve benzeri bildirimler yazılı olarak yapılır. Organizasyon adına bağlayıcı beyan, taahhüt ve feragatler yalnızca <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresinden yazılı olarak yapılabilir; WhatsApp ve benzeri anlık mesajlaşma kanallarındaki yazışmalar bilgilendirme niteliğindedir. Katılımcının kayıt sırasında bildirdiği e-posta adresi ve telefon numarası bildirim adresi olarak kabul edilir.</p>
<h2>12. Onay ve kabul</h2>
<p>Katılımcı, ödeme sayfasındaki onay kutusunu işaretleyerek işbu {Ev} Katılım Sözleşmesi'ni ve <a href="../on-bilgilendirme/">Ön Bilgilendirme Formu</a>'nu okuduğunu, anladığını ve kabul ettiğini beyan eder. 18 yaşından küçük katılımcıların başvurusu ve kaydı veli / yasal temsilci aracılığıyla yapılır; işbu Sözleşme, ödeme sayfasında katılımcı adına veli / yasal temsilci tarafından onaylanır. Onaylayan veli / yasal temsilcinin adı soyadı ve yakınlık derecesi; onayın tarihi, saati ve IP adresiyle birlikte kayıt altına alınır.</p>
'''

PREINFO = f'''
<p class="lg-meta">Mesafeli olarak kurulan katılım sözleşmesinden önce okunması gereken bilgiler</p>
<h2>1. Hizmet sağlayıcı</h2>
{SELLER}
<h2>2. Hizmetin konusu ve temel nitelikleri</h2>
<p>NO Tiyatro / International Stage Lab. kapsamında düzenlenen atölye veya kamp programına katılım hizmetidir. Programın adı, tarihleri, yeri ve eğitmenleri ilgili program sayfasında ve ödeme sayfasında gösterilir.</p>
<h2>3. Toplam bedel ve ödeme</h2>
<p>Katılım bedeli, vergiler dahil toplam tutar olarak ödeme sayfasında gösterilir. Ödeme kredi veya banka kartıyla, 3D Secure doğrulamasıyla, AKÖde Elektronik Para ve Ödeme Hizmetleri A.Ş.'nin Tosla İşim Sanal POS altyapısı üzerinden alınır. Kart bilgileri NO Yapım ve Organizasyon Ltd. Şti. tarafından görülmez ve saklanmaz. Taksit seçeneği sunulan programlarda taksit sayısı ödeme sayfasında seçilir. Fatura (e-Arşiv / e-Fatura), ödeme tarihi ile programın bitiş tarihinden sonraki 7 gün arasında düzenlenir ve e-posta adresine gönderilir.</p>
<h2>4. Hizmetin ifası</h2>
<p>Hizmet, programın ilan edilen tarihlerinde ve yerinde (ya da Organizasyonun duyurduğu çevrim içi formatta) ifa edilir. Kayıt onayı ve program bilgileri katılımcının verdiği e-posta adresine ve/veya telefon numarasına gönderilir.</p>
<h2 id="iptal">5. İptal ve iade koşulları</h2>
<ul>
<li><b>Atölyeler ve kamplar:</b> Programın başlangıç tarihinden 45 gün veya daha önce yapılan iptallerde ödenen bedelin tamamı iade edilir; 45 günden daha az süre kala yapılan iptallerde iade yapılmaz. Başlangıca 45 günden daha az süre kala yapılan kayıtlarda iade hakkı bulunmamaktadır.</li>
<li><b>Cayma hakkı:</b> Programlar belirli tarihlerde gerçekleştirilen, kontenjanı sınırlı etkinlikler olduğundan Mesafeli Sözleşmeler Yönetmeliği m. 15/1-g uyarınca 14 günlük cayma hakkı bulunmamaktadır.</li>
<li><b>Geç iptalde:</b> Katılım hakkı başka bir kişiye devredilebilir; yer bekleme listesinden doldurulursa ödenen bedel iade edilir; aksi halde ödenen tutar 12 ay geçerli kredi olarak tanımlanır.</li>
<li><b>Kişisel nedenler:</b> Katılımcının veya yakınlarının hastalığı, refakat ihtiyacı ve benzeri kişisel durumlar mücbir sebep sayılmaz ve iade gerektirmez. Kısmi ödemeyle yapılan kayıtlarda da aynı koşullar geçerlidir.</li>
<li><b>Organizasyon kaynaklı iptalde</b> ödenen bedelin tamamı iade edilir veya katılımcı tercih ederse kredi olarak tanımlanır.</li>
</ul>
<p>Ödemeyi yaparak kaydını tamamlayan katılımcı, iptal ve iade koşullarını okumuş ve kabul etmiş sayılır.</p>
<p>Ayrıntılar ve Organizasyon kaynaklı değişiklik, erteleme ve iptal halleri için <a href="../atolye-sozlesmesi/">Atölye Katılım Sözleşmesi</a> ve <a href="../kamp-sozlesmesi/">Kamp Katılım Sözleşmesi</a>'ne bakınız. İptal talepleri <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine yazılı olarak iletilir. Cayma hakkına ilişkin hususlarda 6502 sayılı Tüketicinin Korunması Hakkında Kanun ve Mesafeli Sözleşmeler Yönetmeliği hükümleri saklıdır.</p>
<h2>6. Şikâyet ve başvuru</h2>
<p>Talep ve şikâyetler için <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine yazabilirsiniz. Tüketiciler, ilgili mevzuatta belirlenen parasal sınırlar dahilinde Tüketici Hakem Heyetlerine veya Tüketici Mahkemelerine başvurabilir.</p>
'''

RETURN_ADDR = 'NO Yapım ve Organizasyon Ltd. Şti., Hüseyinağa Mah., İstiklal Cad., Grand Pera No: 56/58 Kat 3 Daire 5, 34435 Beyoğlu / İstanbul'

PRODUCT_PREINFO = f'''
<p class="lg-meta">notiyatro.com Hediyeler üzerinden yapılan ürün siparişlerinde, sözleşme kurulmadan önce alıcıya sunulan bilgiler (6502 sayılı Tüketicinin Korunması Hakkında Kanun ve Mesafeli Sözleşmeler Yönetmeliği uyarınca)</p>
<h2>1. Satıcı</h2>
{SELLER}
<h2>2. Ürünün temel nitelikleri</h2>
<p>Siparişe konu ürünlerin adı, temel özellikleri, beden/adet bilgisi ve birim fiyatları notiyatro.com Hediyeler bölümünde ve sipariş özetinde gösterilir. Ürün görselleri temsilidir; renk tonları ekran ayarlarına göre farklı görünebilir.</p>
<h2>3. Fiyat, kargo ve ödeme</h2>
<ul>
<li>Ürün fiyatlarına KDV dahildir; kargo ücreti fiyata dahil değildir ve sipariş özetinde ayrıca gösterilir.</li>
<li>Kargo ücreti: <b>İstanbul içi 120 TL</b>, <b>İstanbul dışı (Türkiye geneli) 190 TL</b>. Atölyede elden teslimde kargo ücreti alınmaz.</li>
<li>Ödenecek toplam tutar (ürün bedeli + kargo, vergiler dahil) ödeme onayından önce gösterilir.</li>
<li>Ödeme kredi veya banka kartıyla, 3D Secure doğrulamasıyla, AKÖde Elektronik Para ve Ödeme Hizmetleri A.Ş.'nin Tosla İşim Sanal POS altyapısı üzerinden alınır. Kart bilgileri satıcı tarafından görülmez ve saklanmaz. Kartla ödeme açık değilken verilen siparişlerde ödeme yöntemi alıcıyla ayrıca kararlaştırılır; ödeme alınmadan ürün gönderilmez.</li>
</ul>
<h2>4. Teslimat</h2>
<ul>
<li>Ürünler, ödemenin onaylanmasından sonra genellikle 5 iş günü içinde kargoya verilir. Teslimat, yasal azami süre olan 30 günü aşmaz; bu süre içinde teslim edilemeyen siparişlerde alıcı bilgilendirilir ve dilerse sözleşmeyi feshederek ödediği tutarın tamamını geri alabilir.</li>
<li>Ürün, alıcının sipariş sırasında bildirdiği adrese <b>Yurtiçi Kargo</b> ile gönderilir; kargo takip numarası alıcının e-posta adresine iletilir. Teslimat yalnızca Türkiye içi adreslere yapılır.</li>
<li>Elden teslim seçildiğinde ürün, alıcıya bildirilen atölye gününde ve yerinde teslim edilir.</li>
<li>Alıcı, teslim sırasında paketi kontrol etmeli; hasarlı veya ezik paketleri kargo görevlisine tutanak tutturarak teslim almalı ya da teslim almamalıdır. Tutanak tutulmadan teslim alınan paketlerde hasarın kargodan kaynaklandığının ispatı güçleşebilir; bu durum alıcının ayıplı mal hükümlerinden doğan haklarını ortadan kaldırmaz.</li>
</ul>
<h2 id="cayma">5. Cayma hakkı</h2>
<ul>
<li>Alıcı, ürünü teslim aldığı tarihten itibaren <b>14 gün</b> içinde herhangi bir gerekçe göstermeksizin ve cezai şart ödemeksizin sözleşmeden cayma hakkına sahiptir. Birden fazla ürünün ayrı ayrı teslim edildiği siparişlerde süre, son ürünün teslim alındığı gün başlar.</li>
<li>Cayma bildirimi, süre dolmadan <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine e-posta ile veya aşağıdaki iade adresine yazılı olarak yapılır. Bildirimde ad-soyad, sipariş numarası ve iade edilecek ürünler belirtilmelidir.</li>
<li>Alıcı, cayma bildiriminden itibaren <b>10 gün</b> içinde ürünü, faturası ve (varsa) ambalajıyla birlikte iade adresine göndermelidir.</li>
<li><b>İade adresi:</b> {RETURN_ADDR}</li>
<li><b>İade için anlaşmalı kargo firması: Yurtiçi Kargo.</b> Ürün, satıcının cayma bildirimine yanıt olarak e-posta ile ilettiği iade kodu ile herhangi bir Yurtiçi Kargo şubesinden gönderildiğinde iade kargo ücreti alıcıdan alınmaz. Alıcının başka bir kargo firması kullanması halinde iade gönderim masrafı alıcıya aittir.</li>
<li>Satıcı, cayma bildiriminin kendisine ulaştığı tarihten itibaren <b>14 gün</b> içinde, ilk teslimat için alınan kargo ücreti dahil tahsil edilen tüm ödemeleri, ödemenin yapıldığı yöntemle ve alıcıya herhangi bir masraf yüklemeksizin iade eder. Satıcı, ürün kendisine ulaşana veya alıcı ürünü gönderdiğini ispatlayana kadar iadeyi bekletebilir. Karta yapılan iadelerin hesaba yansıma süresi kartı çıkaran bankaya bağlıdır.</li>
<li>Alıcı, cayma süresi içinde ürünü olağan kullanımı dışında kullanması nedeniyle üründe meydana gelen değişiklik ve bozulmalardan sorumludur.</li>
</ul>
<h2>6. Cayma hakkının kullanılamayacağı haller</h2>
<p>Mesafeli Sözleşmeler Yönetmeliği'nin 15. maddesi uyarınca; alıcının istekleri veya kişisel ihtiyaçları doğrultusunda hazırlanan (isim baskılı, kişiye özel tasarlanan vb.) ürünlerde ve teslimden sonra ambalajı açılmış, iadesi sağlık ve hijyen açısından uygun olmayan ürünlerde cayma hakkı kullanılamaz. Bu kapsamdaki ürünler, ürün sayfasında ayrıca belirtilir.</p>
<h2>7. Ayıplı ürün ve garanti</h2>
<p>Teslim edilen ürünün ayıplı olması halinde alıcı, 6502 sayılı Kanun'un 11. maddesi uyarınca sözleşmeden dönme, ayıp oranında bedel indirimi, ücretsiz onarım veya ayıpsız bir misli ile değişim haklarından birini kullanabilir. Ayıplı ürünlerde iade kargo masrafı satıcıya aittir. Satıcı, kanunda öngörülen süreler içinde ürünlerin ayıbından sorumludur. Bildirimler <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine, mümkünse ayıbı gösteren fotoğrafla birlikte yapılır.</p>
<h2>8. Fatura ve sözleşmenin saklanması</h2>
<p>Siparişe ilişkin fatura elektronik ortamda (e-arşiv) düzenlenerek alıcının e-posta adresine gönderilir. Sipariş özeti ve işbu metinler alıcının e-posta adresine iletilir; ayrıca notiyatro.com/yasal adresinde her zaman erişilebilir durumdadır.</p>
<h2>9. Şikâyet ve uyuşmazlık</h2>
<p>Talep ve şikâyetler için <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine veya +90 530 480 82 92 numaralı WhatsApp hattına başvurabilirsiniz. Alıcı, Ticaret Bakanlığı'nca her yıl ilan edilen parasal sınırlar dahilinde yerleşim yerindeki veya işlemin yapıldığı yerdeki Tüketici Hakem Heyeti'ne, bu sınırları aşan uyuşmazlıklarda Tüketici Mahkemesi'ne başvurabilir. Başvurular e-Devlet üzerinden TÜBİS (Tüketici Bilgi Sistemi) aracılığıyla da yapılabilir.</p>
'''

SALES_CONTRACT = f'''
<p class="lg-meta">Mesafeli satış sözleşmesi · Ürün siparişleri · Cayma süresi: <b>teslimden itibaren 14 gün</b></p>
<h2>1. Taraflar</h2>
<p><b>Satıcı:</b></p>
{SELLER}
<p><b>Alıcı:</b> notiyatro.com Hediyeler sipariş formunda ad-soyad, e-posta, telefon ve teslimat adresi bilgilerini giren kişidir. Bu bilgiler ile sipariş özeti (ürünler, adet, beden, birim fiyatlar, kargo ücreti ve toplam tutar) işbu sözleşmenin ayrılmaz parçasıdır.</p>
<h2>2. Konu</h2>
<p>İşbu sözleşmenin konusu, alıcının notiyatro.com üzerinden elektronik ortamda sipariş verdiği ürünlerin satışı ve teslimine ilişkin olarak tarafların 6502 sayılı Tüketicinin Korunması Hakkında Kanun ve Mesafeli Sözleşmeler Yönetmeliği hükümleri uyarınca hak ve yükümlülüklerinin belirlenmesidir.</p>
<h2>3. Sözleşmenin kurulması</h2>
<p>Sözleşme, alıcının sipariş formundaki onay kutusunu işaretleyerek siparişi tamamlaması ve ödemenin onaylanmasıyla kurulur. Alıcı, sözleşmeden önce <a href="../urun-on-bilgilendirme/">Ürün Satışı Ön Bilgilendirme Formu</a>'nu okuduğunu, satıcının unvanı, ürünlerin temel nitelikleri, vergiler dahil toplam fiyat, kargo ücreti, ödeme ve teslimat bilgileri ile cayma hakkı konusunda bilgilendirildiğini kabul eder.</p>
<h2>4. Fiyat ve ödeme</h2>
<p>Ürün fiyatlarına KDV dahildir. Kargo ücreti İstanbul içi teslimatlarda 120 TL, İstanbul dışı teslimatlarda 190 TL olup sipariş özetinde ayrıca gösterilir; atölyede elden teslimde kargo ücreti alınmaz. Ödeme, Tosla İşim Sanal POS altyapısı üzerinden kredi veya banka kartıyla alınır. Kartın bankası tarafından ödemenin sonradan reddedilmesi veya iptal edilmesi halinde satıcının teslim yükümlülüğü sona erer.</p>
<h2>5. Teslimat</h2>
<p>5.1. Ürünler ödemenin onayından sonra genellikle 5 iş günü içinde kargoya verilir; teslimat yasal azami süre olan 30 günü aşmaz. Satıcı, ürünün teslim edilemeyeceğini anlarsa alıcıyı bilgilendirir ve alıcının talebi halinde tahsil edilen tüm ödemeleri 14 gün içinde iade eder.</p>
<p>5.2. Ürün, Yurtiçi Kargo aracılığıyla alıcının bildirdiği adrese veya alıcının belirttiği kişiye teslim edilir. Hatalı ya da eksik adres bildirilmesinden kaynaklanan gecikmelerden satıcı sorumlu değildir; bu durumda doğan ek kargo masrafı alıcıya aittir.</p>
<p>5.3. Ürünün kargo firmasına teslimine kadar oluşan kayıp ve hasarlardan satıcı sorumludur. Alıcı, teslim sırasında hasarlı görünen paketleri kargo görevlisine tutanak tutturarak teslim almalıdır.</p>
<h2>6. Cayma hakkı</h2>
<p>6.1. Alıcı, ürünü teslim aldığı tarihten itibaren 14 gün içinde gerekçe göstermeksizin ve cezai şart ödemeksizin sözleşmeden cayabilir. Cayma bildirimi <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine veya iade adresine yazılı olarak yapılır.</p>
<p>6.2. Alıcı, cayma bildiriminden itibaren 10 gün içinde ürünü faturası ve ambalajıyla birlikte şu adrese gönderir: <b>{RETURN_ADDR}</b>.</p>
<p>6.3. İadeler için satıcının anlaşmalı kargo firması <b>Yurtiçi Kargo</b>'dur. Satıcının e-posta ile ilettiği iade kodu ile Yurtiçi Kargo üzerinden yapılan iadelerde iade kargo ücreti alıcıdan alınmaz; alıcının başka bir kargo firması kullanması halinde iade masrafı alıcıya aittir.</p>
<p>6.4. Satıcı, cayma bildiriminin kendisine ulaşmasından itibaren 14 gün içinde ilk teslimat kargo ücreti dahil tahsil ettiği tüm bedeli ödemenin yapıldığı karta veya yönteme iade eder. Satıcı, ürün kendisine ulaşana ya da alıcı ürünü gönderdiğini ispatlayana kadar iadeyi bekletebilir.</p>
<p>6.5. Alıcının istekleri doğrultusunda kişiselleştirilen ürünlerde ve teslimden sonra ambalajı açılmış, sağlık ve hijyen açısından iadesi uygun olmayan ürünlerde cayma hakkı kullanılamaz.</p>
<h2>7. Ayıplı ürün</h2>
<p>Ayıplı ürün teslimi halinde alıcı, 6502 sayılı Kanun'un 11. maddesindeki seçimlik haklarını (sözleşmeden dönme, bedel indirimi, ücretsiz onarım, ayıpsız misli ile değişim) kullanabilir. Ayıplı ürünlerin iade kargo masrafı satıcıya aittir.</p>
<h2>8. Kişisel veriler</h2>
<p>Alıcının kişisel verileri <a href="../kvkk/">KVKK Aydınlatma Metni</a>'nde açıklanan amaçlarla ve siparişin teslimi için kargo firmasıyla paylaşılarak işlenir.</p>
<h2>9. Uyuşmazlık</h2>
<p>İşbu sözleşmeden doğan uyuşmazlıklarda Türk Hukuku uygulanır. Ticaret Bakanlığı'nca ilan edilen parasal sınırlar dahilinde Tüketici Hakem Heyetleri, bu sınırların üzerindeki uyuşmazlıklarda Tüketici Mahkemeleri yetkilidir. Alıcı, başvurusunu kendi yerleşim yerindeki merciye yapabilir.</p>
<h2>10. Yürürlük</h2>
<p>Alıcı, siparişi tamamlamadan önce sipariş formundaki onay kutusunu işaretleyerek işbu sözleşmenin tüm hükümlerini okuduğunu, anladığını ve kabul ettiğini beyan eder. Sözleşme, siparişin onaylanmasıyla yürürlüğe girer ve bir örneği sipariş özetiyle birlikte alıcının e-posta adresine gönderilir.</p>
'''

KVKK = f'''
<p class="lg-meta">6698 sayılı Kişisel Verilerin Korunması Kanunu kapsamında aydınlatma metni</p>
<h2>Veri sorumlusu</h2>
{SELLER}
<h2>İşlenen kişisel veriler</h2>
<ul><li>Ad-soyad, telefon numarası, e-posta adresi</li><li>Fatura bilgileri ve ürün siparişlerinde teslimat adresi</li><li>Kayıt olunan program, ödeme tutarı ve ödeme durumu (kart bilgileri hariç)</li><li>Etkinlik sırasında alınan görsel ve işitsel kayıtlar</li><li>Katılım bilgileri</li></ul>
<p>Kart numarası, son kullanma tarihi ve güvenlik kodu NO Yapım ve Organizasyon Ltd. Şti. tarafından işlenmez; bu bilgiler doğrudan ödeme kuruluşuna iletilir.</p>
<h2>İşleme amaçları</h2>
<ul><li>Etkinlik organizasyonunun yürütülmesi ve kaydın oluşturulması</li><li>Katılımcı ile iletişim kurulması</li><li>Ödemenin alınması, iade ve faturalandırma süreçlerinin yürütülmesi</li><li>Hediye siparişlerinin hazırlanması, kargoya verilmesi ve teslim edilmesi</li><li>Hukuki yükümlülüklerin yerine getirilmesi</li><li>Açık rıza verilmesi halinde, gelecekte düzenlenecek etkinlikler hakkında bilgilendirme yapılması</li></ul>
<h2>Aktarım</h2>
<p>Kişisel veriler; ödeme işlemleri için AKÖde Elektronik Para ve Ödeme Hizmetleri A.Ş.'ye (Tosla İşim), ürün siparişlerinin teslimi için kargo firmalarına, muhasebe ve faturalandırma için hizmet alınan mali müşavirlik ve e-fatura sağlayıcılarına, internet sitesinin ve kayıt sisteminin barındırılması için hizmet alınan barındırma sağlayıcısına ve yasal zorunluluk halinde yetkili kamu kurumlarına, yukarıdaki amaçlarla sınırlı olarak aktarılabilir.</p>
<h2>Toplama yöntemi ve hukuki sebep</h2>
<p>Veriler, notiyatro.com üzerindeki kayıt ve ödeme formu, e-posta ve WhatsApp yoluyla elektronik ortamda toplanır. Hukuki sebepler: sözleşmenin kurulması ve ifası (KVKK m. 5/2-c), hukuki yükümlülük (m. 5/2-ç), meşru menfaat (m. 5/2-f) ve tanıtım ile bilgilendirme amaçları bakımından açık rıza (m. 5/1).</p>
<h2>WhatsApp iletişimi</h2>
<p>NO Tiyatro’nun WhatsApp hattına yazdığınızda adınız, telefon numaranız ve mesajlarınız, sorularınızı yanıtlamak ve kayıt sürecinizi yürütmek amacıyla işlenir. Mesajlar Meta Platforms’un WhatsApp Business Platform hizmeti ve Meta’nın iş ortağı 360dialog GmbH (Almanya) üzerinden iletilir ve NO Tiyatro’nun yönetim panelinde saklanır. Program, tarih ve ücret gibi sık sorulan sorular NO Tiyatro’nun yapay zekâ destekli dijital asistanı tarafından yanıtlanabilir; bunun için mesaj içeriği Anthropic PBC’nin Claude hizmetine iletilir. Meta, 360dialog ve Anthropic’in sunucuları yurt dışındadır; aktarım KVKK m. 9 kapsamında yapılır. Hukuki sebep, kendi isteğinizle başlattığınız iletişimin yürütülmesi ve sözleşmenin kurulmasıdır (KVKK m. 5/2-c). Başvuru formunda WhatsApp bildirimlerini seçerseniz başvuru ve ödeme durumunuzla ilgili bildirimler bu hattan gönderilir; “DUR” yazarak bildirimleri durdurabilirsiniz. Bir çalışanımızla görüşmek isterseniz bunu yazmanız yeterlidir.</p>
<h2 id="instagram">Instagram yorumları ve mesajları</h2>
<p>@notiyatro Instagram hesabındaki bir gönderiye belirli bir anahtar kelimeyle (ör. “liste”, “kamp”, “hediye”) yorum yazdığınızda, Instagram kullanıcı adınız, Instagram kullanıcı kimliğiniz ve yorumunuz; istediğiniz bağlantıyı size Instagram Direkt mesajla göndermek ve yorumunuza kısa bir yanıt vermek amacıyla işlenir. Bu işlem Meta Platforms Ireland Ltd. ve Meta Platforms, Inc.’in Instagram API’si üzerinden yapılır. NO Tiyatro’nun sunucusunda yalnızca yorumun yanıtlandığı bilgisi (yorum kimliği) ve günlük toplam sayılar saklanır; mesajlaşma içeriği Instagram’da kalır. Meta’nın sunucuları yurt dışındadır; aktarım KVKK m. 9 kapsamında yapılır. Hukuki sebep, kendi isteğinizle başlattığınız talebin yerine getirilmesidir (KVKK m. 5/2-c).</p>
<p id="veri-silme"><strong>Verilerinizin silinmesi:</strong> Instagram yorumlarınız ve mesajlarınız yoluyla işlenen verilerin silinmesini istediğinizde @notiyatro hesabına Instagram’dan “verilerimi sil” yazmanız ya da <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine Instagram kullanıcı adınızla birlikte e-posta göndermeniz yeterlidir. Talebiniz en geç 30 gün içinde yerine getirilir ve size bilgi verilir.</p>
<h2>Çerezler ve reklam ölçümü</h2>
<p>notiyatro.com, ziyaretçinin onayı alınmadan analiz veya reklam çerezi kullanmaz. Sitede çıkan çerez bandında “Kabul et” seçilirse, sitenin ve Google reklamlarının nasıl çalıştığını ölçmek için Google LLC’nin Google Ads ve Google Analytics hizmetleri çalışır. Bu hizmetler; ziyaret edilen sayfalar, reklam tıklamaları, cihaz ve tarayıcı bilgileri, IP adresi ve kayıt formunun gönderilmesi gibi bilgileri işleyebilir; bu bilgiler Google’ın yurt dışındaki sunucularına aktarılabilir. Hukuki sebep açık rızadır (KVKK m. 5/1, yurt dışına aktarım bakımından m. 9). “Reddet” seçilirse yalnızca sitenin çalışması için zorunlu olan kayıtlar tutulur. Tercihinizi tarayıcınızın site verilerini silerek her zaman değiştirebilirsiniz.</p>
<h2>Haklarınız</h2>
<p>KVKK'nın 11. maddesi uyarınca kişisel verilerinizin işlenip işlenmediğini öğrenme, bilgi talep etme, düzeltilmesini veya silinmesini isteme, aktarıldığı üçüncü kişileri öğrenme ve itiraz etme haklarına sahipsiniz. Başvurularınızı <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine ya da yukarıdaki adrese yazılı olarak iletebilirsiniz.</p>
'''

# ISL Community Üyelik Sözleşmesi — Serkan Ortaç'ın gönderdiği "ISL-Community-Sozlesme" PDF'inden.
# Online satış için: üye bilgileri ödeme sayfasından gelir, imza/onay kutuları yerine elektronik onay kullanılır.
# Üçüncü kartın adı sitedeki gibi "Premium Pass" (PDF'te "Prime Pass"). Saatler: Start 50, Stage 100 (Serkan, 3 Ara 2026).
MEMBER_END = '31.08.2027'
def membership(m=None):
    """m verilirse (e-posta kopyası) üye bilgileri doldurulur; verilmezse sitedeki genel metin."""
    blank = '<i>ödeme sayfasında girilir</i>'
    g = (lambda k: (m or {}).get(k) or blank)
    tier = (m or {}).get('tier') or 'Start Pass / Stage Pass / Premium Pass (ödeme sayfasında seçilen kart)'
    guardian = f'<div><dt>Yasal temsilci (18 yaş altı)</dt><dd>{m["guardian"]}</dd></div>' if m and m.get('guardian') else ''
    return f"""
<p class="lg-meta">Mesafeli hizmet sözleşmesi · Üyelik bitiş tarihi: <b>{MEMBER_END}</b></p>
<h2>Taraflar</h2>
<p>İşbu ISL Community Üyelik Sözleşmesi (“Sözleşme”); bir tarafta üyelik programını düzenleyen No Yapım ve Organizasyon Limited Şirketi (“Organizasyon”), diğer tarafta üyelik başvurusu yapan ve aşağıda bilgileri bulunan kişi (“Üye”) arasında akdedilmiştir.</p>
<p><b>Organizasyon:</b></p>
{SELLER}
<p><b>Üye:</b></p>
<dl class="lg-firm">
<div><dt>Ad soyad</dt><dd>{g('name')}</dd></div>
<div><dt>T.C. kimlik / pasaport no</dt><dd>{g('idno')}</dd></div>
<div><dt>Adres</dt><dd>{g('address')}</dd></div>
<div><dt>Telefon</dt><dd>{g('phone')}</dd></div>
<div><dt>E-posta</dt><dd>{g('email')}</dd></div>
{guardian}<div><dt>Üyelik türü</dt><dd>{tier}</dd></div>
<div><dt>Üyelik başlangıç tarihi</dt><dd>{(m or {}).get('start') or 'Ödemenin yapıldığı tarih'}</dd></div>
<div><dt>Üyelik bitiş tarihi</dt><dd>{MEMBER_END}</dd></div>
</dl>
<h2>1. Sözleşmenin konusu</h2>
<p>1.1. İşbu Sözleşme’nin konusu, Üye’nin International Stage Lab. (“ISL”) tarafından yürütülen ISL Community üyelik programına dahil olması ve sahip olduğu üyelik kartının sağladığı hak ve avantajlardan yararlanmasına ilişkin tarafların hak ve yükümlülüklerinin belirlenmesidir.</p>
<p>1.2. ISL Community; uluslararası atölyeler, tiyatro oyunları, kamplar ve ISL tarafından düzenlenen diğer kültürel ve sanatsal faaliyetlere erişimi kolaylaştırmak amacıyla oluşturulmuş bir üyelik programıdır.</p>
<p>1.3. Üyelik hakları, Üye’nin satın aldığı Start Pass, Stage Pass veya Premium Pass türüne göre değişiklik gösterir.</p>
<p>1.4. Üyelik kartı, yalnızca adına düzenlenen Üye tarafından kullanılabilir. Kartın başka bir kişiye devredilmesi, satılması veya üçüncü bir kişi tarafından kullanılması Organizasyonun yazılı onayı olmaksızın mümkün değildir.</p>
<h2>2. Üyelik türleri ve hakları</h2>
<p><b>2.1. Start Pass</b><br>Start Pass, International Stage Lab. dünyasına ilk adımını atmak ve sezon boyunca ISL’nin uluslararası programlarından yararlanmak isteyen kişiler için oluşturulmuştur. Start Pass sahibi Üye;</p>
<ul><li>a) Sezon içerisinde 5 (beş) uluslararası atölyeye katılım hakkına,</li><li>b) Söz konusu atölyeler kapsamında toplam 50 (elli) saatlik atölye katılım hakkına,</li><li>c) Sezon içerisinde 1 (bir) tiyatro oyunu için 2 (iki) kişilik bilet hakkına,</li><li>d) Sezon içerisinde gerçekleştirilecek ISL kamplarından birinde %25 ek indirim hakkına,</li><li>e) ISL Community Kit alma hakkına sahiptir.</li></ul>
<p>Start Pass kapsamında tanımlanan 5 (beş) atölye ve 50 (elli) saatlik toplam süre sınırı birlikte uygulanır. Üyenin 5 (beş) atölyeye katılması veya toplam 50 (elli) saatlik katılım hakkını doldurması halinde, diğer sınır henüz tamamlanmamış olsa dahi üyelik kapsamında ücretsiz atölye katılım hakkı sona erer.</p>
<p><b>2.2. Stage Pass</b><br>Stage Pass, ISL dünyasında daha kapsamlı ve düzenli şekilde yer almak isteyen kişiler için oluşturulmuştur. Stage Pass sahibi Üye;</p>
<ul><li>a) Sezon içerisinde 10 (on) uluslararası atölyeye katılım hakkına,</li><li>b) Söz konusu atölyeler kapsamında toplam 100 (yüz) saatlik atölye katılım hakkına,</li><li>c) Sezon içerisinde 2 (iki) tiyatro oyunu için 2 (iki) kişilik bilet hakkına,</li><li>d) Sezon içerisinde gerçekleştirilecek ISL kamplarından birinde %50 ek indirim hakkına,</li><li>e) ISL Community Kit alma hakkına sahiptir.</li></ul>
<p>Stage Pass kapsamında tanımlanan 10 (on) atölye ve 100 (yüz) saatlik toplam süre sınırı birlikte uygulanır. Üyenin 10 (on) atölyeye katılması veya toplam 100 (yüz) saatlik katılım hakkını doldurması halinde, diğer sınır henüz tamamlanmamış olsa dahi üyelik kapsamında ücretsiz atölye katılım hakkı sona erer.</p>
<p><b>2.3. Premium Pass</b><br>Premium Pass, International Stage Lab.’ın atölye, kamp ve sahne deneyiminin tamamına erişmek isteyen kişiler için oluşturulmuştur. Premium Pass sahibi Üye;</p>
<ul><li>a) Sezon içerisinde ISL tarafından düzenlenen tüm uluslararası atölyelere katılım hakkına,</li><li>b) Sezon içerisinde 5 (beş) tiyatro oyunu için 2 (iki) kişilik bilet hakkına,</li><li>c) Sezon içerisinde gerçekleştirilecek ISL kamplarından birine ücretsiz katılım hakkına,</li><li>d) ISL Community Kit alma hakkına sahiptir.</li></ul>
<p>Premium Pass kapsamında atölye katılımı, üyelik dönemi içerisinde ISL tarafından ilan edilen uluslararası atölyelerle sınırlıdır. Atölyelerin kontenjan, kayıt ve program koşulları ayrıca uygulanır.</p>
<p><b>2.4. Atölye katılım ve rezervasyon koşulları</b></p>
<ul><li>a) Üye, üyelik kapsamında katılmak istediği atölye için Organizasyon tarafından belirlenen kayıt sistemi üzerinden önceden rezervasyon yapmakla yükümlüdür.</li>
<li>b) Üyelik kontenjanları her atölye için ayrıca belirlenir. Organizasyon, her atölyenin toplam kontenjanının belirli bir bölümünü ISL Community üyelerine ayırabilir. Üyelik sahibi olmak, her atölyede otomatik ve sınırsız kontenjan garantisi vermez.</li>
<li>c) Üyenin atölye rezervasyonunun Organizasyon tarafından onaylanmasıyla birlikte, ilgili atölyenin toplam eğitim süresi Üyenin üyelik kapsamında bulunan atölye sayısı ve saat hakkından düşülür.</li>
<li>d) Onaylanan atölye rezervasyonları, Üyenin kişisel sebepleri nedeniyle iptal edilemez ve ilgili atölyenin saat hakkı Üyenin kartından iade edilmez.</li>
<li>e) Üyenin rezervasyon yaptığı atölyeye katılmaması halinde de ilgili atölyenin saat hakkı kullanılmış sayılır.</li>
<li>f) Üyenin kontrolü dışında gerçekleşen ve belgelendirilebilen mücbir sebeplerin varlığı halinde Organizasyon, kendi takdirine bağlı olarak kullanılmayan saat hakkının Üyenin hesabına yeniden tanımlanmasına veya rezervasyonun başka bir atölyeye aktarılmasına karar verebilir.</li>
<li>g) Atölyenin Organizasyon tarafından iptal edilmesi veya mücbir sebep nedeniyle gerçekleştirilememesi halinde, ilgili atölye için düşülen saat hakkı Üyenin hesabına yeniden tanımlanır.</li></ul>
<h2>3. Üyelik süresi</h2>
<p>3.1. ISL Community üyelikleri sezonluk olarak düzenlenir.</p>
<p>3.2. İşbu Sözleşme kapsamında satın alınan üyelik, {MEMBER_END} tarihine kadar geçerlidir.</p>
<p>3.3. Üyelik süresinin sona ermesiyle birlikte kullanılmamış atölye, saat, tiyatro bileti, kamp veya diğer üyelik hakları kendiliğinden sona erer.</p>
<p>3.4. Kullanılmayan üyelik hakları bir sonraki üyelik dönemine devredilemez ve nakde çevrilemez.</p>
<h2>4. Üyelik bedeli ve ödeme</h2>
<p>4.1. Üyelik bedeli, Üye’nin tercih ettiği üyelik türüne göre belirlenir ve kayıt sırasında Üye’ye açıkça bildirilir.</p>
<p>4.2. Üyelik bedeli tamamen ödendikten ve Organizasyon tarafından üyelik onaylandıktan sonra üyelik aktif hale gelir.</p>
<p>4.3. Üyelik kapsamında sunulan haklar, yalnızca satın alınan üyelik paketinin kapsamı ile sınırlıdır.</p>
<p>4.4. Üyelik bedeli karşılığında tanımlanan haklar, aksi açıkça belirtilmedikçe nakit olarak talep edilemez.</p>
<p>4.5. Üyelik bedeline ilişkin fatura veya diğer yasal belgeler, yürürlükteki mevzuata uygun şekilde düzenlenir.</p>
<h2>5. Program değişikliği, ertelenme ve iptal</h2>
<p>5.1. Eğitmenin sağlık durumu, ulaşım problemleri, vize süreçleri, doğal afet, savaş, salgın hastalık, grev, resmi makam kararları, teknik aksaklıklar, mücbir sebepler veya Organizasyonun makul kontrolü dışında gelişen benzeri nedenlerle Organizasyon, ilgili programın tarihini değiştirme, erteleme, formatını değiştirme veya iptal etme hakkına sahiptir.</p>
<p>5.2. Organizasyon, gerekli gördüğü durumlarda eğitmen, program içeriği, program saatleri veya etkinlik mekanında değişiklik yapabilir.</p>
<p>5.3. Bir atölyenin Organizasyon tarafından iptal edilmesi halinde, daha önce üyelik saatinden düşülmüş olan ilgili süre Üye’nin hesabına yeniden tanımlanır.</p>
<p>5.4. Organizasyon tarafından iptal edilen veya ertelenen program nedeniyle Üye’nin ulaşım, konaklama veya üçüncü kişilerden aldığı diğer hizmetlere ilişkin masraflarından Organizasyon sorumlu değildir.</p>
<h2>6. Üyeliğin devri ve kullanımı</h2>
<p>6.1. ISL Community üyeliği kişiseldir ve yalnızca Üye tarafından kullanılabilir.</p>
<p>6.2. Üyelik; kart, atölye saati, atölye katılım hakkı, tiyatro bileti veya kamp hakkı dahil olmak üzere kısmen veya tamamen üçüncü kişilere devredilemez.</p>
<h2>7. Üyeliğin sona erdirilmesi</h2>
<p>7.1. Üyelik, {MEMBER_END} tarihinde kendiliğinden sona erer.</p>
<p>7.2. Üyenin Organizasyonun, eğitmenlerin, çalışanların veya diğer katılımcıların güvenliğini veya çalışma ortamını ciddi şekilde olumsuz etkileyen davranışlarda bulunması halinde Organizasyon üyeliği askıya alabilir veya sona erdirebilir.</p>
<p>7.3. Ayrımcı, tehditkâr, saldırgan, taciz niteliğinde veya hukuka aykırı davranışlarda bulunulması halinde Organizasyon üyeliği derhal sona erdirebilir.</p>
<p>7.4. Üyeliğin Üye’nin kusurlu davranışı nedeniyle sona erdirilmesi halinde, kullanılmamış üyelik haklarının iadesi veya nakde çevrilmesi talep edilemez.</p>
<h2>8. Fotoğraf ve görüntü kullanımı</h2>
<p>8.1. ISL Community kapsamında gerçekleştirilen atölye, kamp, tiyatro ve diğer etkinliklerde fotoğraf, video ve ses kayıtları alınabilir.</p>
<p>8.2. Üye’nin fotoğraf, video veya ses kaydının tanıtım, sosyal medya, internet sitesi, basılı ve dijital tanıtım materyalleri ile arşiv faaliyetlerinde kullanılması, gerekli hallerde ayrıca alınacak açık rıza kapsamında gerçekleştirilir.</p>
<p>8.3. Görüntü ve ses kullanımına ilişkin açık rıza, üyelik sözleşmesinin kabulünden bağımsız olarak alınabilir.</p>
<p>8.4. Üye, söz konusu kullanım nedeniyle Organizasyondan herhangi bir ücret, telif veya sair hak talebinde bulunmayacağını kabul eder.</p>
<h2>9. Kişisel verilerin korunması</h2>
<p>9.1. 6698 sayılı Kişisel Verilerin Korunması Kanunu (“KVKK”) kapsamında veri sorumlusu sıfatıyla No Yapım ve Organizasyon Limited Şirketi tarafından Üye’ye ait kişisel veriler işlenebilir.</p>
<p>9.2. İşlenebilecek veriler arasında; ad-soyad, kimlik numarası, telefon numarası, e-posta adresi, adres bilgileri, fatura ve ödeme bilgileri, üyelik bilgileri, etkinlik ve katılım bilgileri ile gerekli hallerde görsel ve işitsel kayıtlar yer alabilir.</p>
<p>9.3. Kişisel veriler; a) ISL Community üyeliğinin oluşturulması ve yürütülmesi, b) üyelik haklarının takip edilmesi, c) atölye, tiyatro ve kamp rezervasyonlarının gerçekleştirilmesi, d) Üye ile iletişim kurulması, e) faturalandırma ve muhasebe süreçlerinin yürütülmesi, f) hukuki yükümlülüklerin yerine getirilmesi amaçlarıyla işlenebilir.</p>
<p>9.4. Kişisel veriler, gerekli olduğu ölçüde Organizasyonun hizmet aldığı ve mevzuata uygun şekilde yetkilendirilmiş hizmet sağlayıcılarla paylaşılabilir. Ayrıntılar <a href="../kvkk/">KVKK Aydınlatma Metni</a>'nde yer alır.</p>
<p>9.5. Üye, KVKK’nın 11. maddesi kapsamında sahip olduğu haklarını kullanmak amacıyla Organizasyona yazılı olarak başvurabilir.</p>
<h2>10. Açık rıza</h2>
<p>Kişisel verilerin etkinlik süreçlerinin yürütülmesi, iletişim faaliyetleri, duyuru, bilgilendirme, tanıtım ve arşiv amaçları doğrultusunda işlenmesine ve gelecekte düzenlenecek etkinlikler hakkında bilgilendirme yapılmasına ilişkin açık rıza, ödeme sayfasında ayrı ve isteğe bağlı bir onay kutusuyla alınır. Bu onayın verilmemesi üyeliği etkilemez; verilen onay her zaman <a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a> adresine yazılarak geri alınabilir.</p>
<h2>11. Uygulanacak hukuk ve yetkili mahkeme</h2>
<p>İşbu sözleşmeden doğabilecek uyuşmazlıklarda Türk Hukuku uygulanır. Tüketici mevzuatından kaynaklanan zorunlu yetki hükümleri saklı kalmak kaydıyla İstanbul Merkez (Çağlayan) Mahkemeleri ve İcra Daireleri yetkilidir.</p>
<h2>12. Onay ve kabul</h2>
<p>Üye, ödeme sayfasındaki onay kutusunu işaretleyerek işbu ISL Community Üyelik Sözleşmesi’ni, satın aldığı paketin kapsamını, üyelik süresini ve diğer üyelik haklarına ilişkin koşulları ve <a href="../kvkk/">KVKK Aydınlatma Metni</a>'ni tamamen okuduğunu, anladığını ve kabul ettiğini beyan eder. Elektronik onay; tarih, saat ve IP adresiyle kayıt altına alınır ve sözleşmenin bir kopyası Üye’nin e-posta adresine gönderilir. 18 yaşından küçük Üyelerin kaydı, yasal temsilcinin onayıyla yapılır; yasal temsilcinin adı ve soyadı ödeme sayfasında istenir.</p>
"""

PAGES = {
    'atolye-sozlesmesi': ('Atölye Katılım Sözleşmesi', lambda: _upd.contract('tr', contract('atolye'), 'atolye')),
    'kamp-sozlesmesi': ('Kamp Katılım Sözleşmesi', lambda: _upd.contract('tr', contract('kamp'), 'kamp')),
    'on-bilgilendirme': ('Ön Bilgilendirme Formu', lambda: _upd.preinfo('tr', PREINFO)),
    'mesafeli-satis-sozlesmesi': ('Mesafeli Satış Sözleşmesi (Ürünler)', lambda: SALES_CONTRACT),
    'urun-on-bilgilendirme': ('Ürün Satışı Ön Bilgilendirme Formu', lambda: PRODUCT_PREINFO),
    'hediye-ceki': ('Hediye Çeki Satış ve Kullanım Koşulları', lambda: _upd.gift('tr', SELLER)),
    'kvkk': ('KVKK Aydınlatma Metni', lambda: _upd.kvkk('tr', KVKK)),
    'uyelik-sozlesmesi': ('ISL Community Üyelik Sözleşmesi', lambda: membership()),
}
