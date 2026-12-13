"""Ödeme sayfaları, sonuç sayfaları ve yönetim paneli.
Kullanım:  python3 make_payment.py --patch   (index.html'deki PAY listesini programs.json'dan günceller)
           python3 make_payment.py           (sayfaları üretir; make_en.py'den sonra çalıştır)"""
import re, os, sys, json
ROOT = '/home/claude/notiyatro'
CAT = json.load(open(f'{ROOT}/data/programs.json'))['programs']
PAID = [p['id'] for p in CAT if isinstance(p.get('price'), (int, float)) and p['price'] > 0]

if '--patch' in sys.argv:
    p = f'{ROOT}/index.html'; s = open(p).read()
    s2 = re.sub(r"const PAY = \[[^\]]*\];", "const PAY = " + json.dumps(PAID) + ";", s)
    PROG = {p['id']: {'start': p.get('start'), 'type': p.get('type', 'atolye')} for p in CAT}
    s2 = re.sub(r"const PROG = \{.*?\};\n", lambda m: "const PROG = " + json.dumps(PROG) + ";\n", s2, count=1)
    assert 'const PAY = ' in s2, 'PAY line missing in index.html'
    open(p, 'w').write(s2); print('patched PAY', PAID); sys.exit()

def part(src, start, end):
    i = src.index(start); j = src.index(end, i) + len(end); return src[i:j]

def shell(lang, prefix, lang_href, title, css, body, js, noindex=False):
    from langnorm import norm
    src = norm(open(f'{ROOT}/index.html' if lang == 'tr' else f'{ROOT}/en/index.html').read(), lang)
    head = src[:src.index('</head>')]
    head = re.sub(r'<style id="(?:bgpop|hx|trim|nl)-css">.*?</style>', '', head, flags=re.S)  # ana sayfa ekleri ödeme/yönetim sayfalarına taşınmasın
    head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
    head = re.sub(r'<link rel="alternate"[^>]*>', '', head)
    head = re.sub(r'<link rel="canonical"[^>]*>', '', head)
    head = re.sub(r'<!--seo-->.*?<!--/seo-->', '', head, flags=re.S)
    head = re.sub(r'<meta name="description".*?>\n?', '', head)
    if noindex: head = head.replace('<title>', '<meta name="robots" content="noindex,nofollow">\n<title>', 1)
    head = head.replace('</style>', css + '</style>', 1)
    i = src.index('<svg width="0" height="0"'); j = src.index('</defs>', i); j = src.index('</svg>', j) + 6
    defs = src[i:j]
    header = part(src, '<header id="top">', '</header>')
    footer = part(src, '<footer class="band" id="iletisim">', '</footer>')
    def fix(s):
        def rel(m):
            attr, url = m.group(1), m.group(2)
            if re.match(r'^(https?:|mailto:|tel:|/|data:|javascript:)', url): return m.group(0)
            if url == '#top': return m.group(0)
            if url.startswith('#'): return f'{attr}="{prefix}{url}"'
            return f'{attr}="{prefix}{url}"'
        s = re.sub(r'(?<![\w-])(href|src)="([^"]*)"', lambda m: m.group(0) if m.group(0).startswith('href="#') and False else rel(m), s)
        # SVG <use href="#..."> referanslarını geri al
        s = re.sub(r'(<use\b[^>]*?)href="' + re.escape(prefix) + '#', r'\1href="#', s)
        s = re.sub(r'(<a class="lang" href=")[^"]*"', r'\g<1>' + lang_href + '"', s)
        return s
    header, footer = fix(header), fix(footer)
    menu_js = '''<script>{const h=document.getElementById('top'),m=document.getElementById('menu');m&&m.addEventListener('click',()=>{const o=h.classList.toggle('open');m.setAttribute('aria-expanded',o)})}</script>'''
    return (re.sub(r'<html lang="[a-z]+">', f'<html lang="{lang}">', head) + '</head>\n<body>\n' + defs + '\n' + header +
            '\n<main>\n' + body + '\n</main>\n' + footer + '\n' + menu_js + '\n' + js + '\n</body>\n</html>\n')

T = {
 'tr': dict(
   title='Ödeme — NO Tiyatro', kick='Güvenli ödeme', h1='Kaydını tamamla',
   summary='Program', total='Toplam', inst='Taksit', single='Tek çekim', x='taksit',
   inv=dict(h='Fatura bilgileri', rq='Fatura kimin adına kesilir?', rule=['Fatura, ödemeyi yapan ya da hizmeti satın alan kişi veya kurum adına kesilir; katılımcıyla aynı kişi olması gerekmez.', '18 yaşından küçük katılımcılar için fatura velinin (anne, baba ya da yasal temsilci) adına ve onun T.C. kimlik numarasıyla kesilebilir.', 'Şirket adına (limited, anonim, şahıs şirketi vb.) fatura için <b>Kurumsal</b>ı seç; unvan, vergi no ve vergi dairesini yaz. e-Fatura mükellefi şirketlere e-Fatura, diğer herkese e-Arşiv fatura düzenlenir.', 'Faturanın açıklamasında her zaman program adı ve katılımcının adı yer alır.', 'Fatura, ödeme tarihi ile programın bitiş tarihinden sonraki 7 gün arasında kesilir ve e-postana gönderilir.', 'T.C. vatandaşı değilsen fatura, pasaportundaki ad soyadla düzenlenir.', 'Fatura düzenlendikten sonra ad, unvan ya da vergi bilgisini değiştirmek için iptal edilip yeniden kesilmesi gerekir; lütfen bilgileri kontrol ederek gir.'], name_h='Katılımcı 18 yaşından küçükse velinin adını yazabilirsin.', note='Ödemen için yasal e-Arşiv / e-Fatura bu bilgilerle, ödeme tarihi ile programın bitişinden sonraki 7 gün arasında düzenlenip e-postana gönderilir.', ind='Bireysel', corp='Kurumsal', name='Fatura adı soyadı', tckn='T.C. kimlik no', foreign='T.C. vatandaşı değilim', title='Şirket unvanı', vkn='Vergi no (VKN) / şahıs şirketi için TCKN', office='Vergi dairesi', addr='Fatura adresi', city='İl', dist='İlçe', country='Ülke', country_v='Türkiye',
     err=dict(name='Fatura adını yaz.', tckn='Geçerli bir T.C. kimlik no yaz.', title='Şirket unvanını yaz.', vkn='Geçerli bir vergi no (10 hane) ya da TCKN (11 hane) yaz.', office='Vergi dairesini yaz.', addr='Fatura adresini yaz.', city='İli yaz.', dist='İlçeyi yaz.', country='Ülkeyi yaz.')),
   you='Bilgilerin', name='Ad soyad', email='E-posta', phone='Telefon (WhatsApp)',
   card='Kart bilgileri', holder='Kart üzerindeki isim', cardno='Kart numarası', exp='Son kullanma (AA/YY)', cvv='CVV',
   consent='<a href="{p}yasal/{c}/" target="_blank">{cn}</a>\'ni ve <a href="{p}yasal/on-bilgilendirme/" target="_blank">Ön Bilgilendirme Formu</a>\'nu okudum, kabul ediyorum. Programa 45 günden az kala yapılan iptallerde ve kişisel nedenlerle katılamamam halinde iade yapılmayacağını biliyorum. <a href="{p}yasal/kvkk/" target="_blank">KVKK Aydınlatma Metni</a>\'ni okudum.',
   cn=dict(atolye='Atölye Katılım Sözleşmesi', kamp='Kamp Katılım Sözleşmesi'),
   gc_h='Veli onayı', gc_note_app='Katılımcı 18 yaşından küçük. Katılım sözleşmesini katılımcının velisi / yasal temsilcisi onaylamalıdır. Onaylayan kişinin adı, tarih, saat ve IP adresiyle kayda geçer.', gc_note_d='Katılımcı 18 yaşından küçükse kayıt ve sözleşme onayı veli / yasal temsilci tarafından yapılır. Yukarıdaki alanlara katılımcının bilgilerini, aşağıya velinin bilgilerini yazın.', gc_name='Onaylayan veli / yasal temsilcinin adı soyadı', gc_ok='Katılımcının{n} velisi / yasal temsilcisi olarak katılım sözleşmesini ve ön bilgilendirme formunu okudum; katılımcı adına onaylıyorum.', d_minor='Katılımcı 18 yaşından küçük (veli olarak dolduruyorum)', dg_name='Velinin adı soyadı', dg_rel='Yakınlığı', dg_rels=[('anne','Anne'),('baba','Baba'),('vasi','Yasal vasi'),('diger','Diğer yasal temsilci')], dg_phone='Velinin telefonu', dg_email='Velinin e-postası (isteğe bağlı)', gc_err=dict(gc_name='Onaylayan velinin adını ve soyadını yazın.', gc_ok='Sözleşmenin veli tarafından onaylanması gerekiyor.', g_name='Velinin adını ve soyadını yazın.', g_relation='Yakınlık derecesini seçin.', g_phone='Velinin telefon numarasını yazın.', g_email='Velinin e-posta adresini kontrol edin.', g_consent='Sözleşmenin veli tarafından onaylanması gerekiyor.'),
   pt_h='Kayıt türü', pt_single='Tek kişi', pt_pair='Birlikte Gel · 2 kişi', pt_each='kişi başı {m}', pt_partner='2. katılımcı', pt_note='Birlikte Gel ile ikiniz birlikte kaydoluyorsunuz. Ödemeyi sen yapıyorsun; arkadaşının bilgilerini yaz, onu da programa kaydedelim.', pt_note_app='Birlikte Gel ile ikiniz için tek ödeme yaparsın. Arkadaşının da bu programa başvurmuş ve başvurusunun onaylanmış olması gerekir; başvuruda kullandığı e-posta adresini yaz.', pt_email_app='Arkadaşının başvuruda kullandığı e-posta', pt_who='Ödemeyi kim yapacak?', pt_me='İkimizin ödemesini ben yapıyorum', pt_split='Herkes kendi payını ödesin', pt_split_s='senin payın {m}', pt_note_split='Sen yalnızca kendi payını ödersin; arkadaşına da kendi payını ödemesi için e-posta gider. Arkadaşının da bu programa başvurmuş ve onay almış olması gerekir; başvuruda kullandığı e-posta adresini yaz. Arkadaşın kendi payını ödemezse ekibimiz seninle iletişime geçer.', pt_locked='{n}, Birlikte Gel ile kendi payını ödedi. Senin payın {m}.', pt_choose='Kayıt türünü seç: Tek kişi ya da Birlikte Gel.', pt_choose_who='Ödemeyi kimin yapacağını seç.', pt_psplit='Arkadaşın Birlikte Gel ile kendi payını ödedi; senin de Birlikte Gel payını ödemen gerekiyor.', pt_name='Adı soyadı', pt_email='E-posta', pt_phone='Telefon (WhatsApp)', pt_err=dict(p_name='Arkadaşının adını ve soyadını yaz.', p_email='Arkadaşının e-posta adresini yaz.', p_same='Arkadaşının e-posta adresi seninkinden farklı olmalı.', p_phone='Arkadaşının telefon numarasını yaz.', p_noapp='Bu e-postayla bu programa yapılmış onaylı bir başvuru bulamadık. Arkadaşının da başvuru formunu doldurması ve başvurusunun onaylanması gerekiyor.', p_pending='Arkadaşının başvurusu henüz onaylanmadı. Onaylandığında Birlikte Gel ile ödemeyi yapabilirsin.', p_paid='Arkadaşının kaydı zaten ödenmiş ya da başka bir Birlikte Gel kaydına bağlı.', pair='Bu programda Birlikte Gel kaydı şu an yapılamıyor.'),
   pm_h='Nasıl ödemek istersin?', pm_card='Kredi kartı', pm_card_s='2 taksite kadar vade farksız', pm_bank='Havale / EFT', pm_bank_s='%5 indirimli', bank_disc='Havale indirimi (%5)', inst_fee='Vade farkı (%{r})', inst_line='{n} taksit × {m}', inst_opt1='Tek çekim', inst_optn='{n} taksit', inst_free='vade farksız', inst_plus='+%{r} vade farkı',
   mem='Üyelik bilgileri', mem_note='Bu bilgiler üyelik sözleşmesine ve faturaya yazılır.', idno='T.C. kimlik no (yabancı uyrukluysan pasaport no)', address='Açık adres', minorq='18 yaşından küçüğüm', guardian='Yasal temsilcinin (veli) adı soyadı',
   consent_m='<a href="{p}yasal/uyelik-sozlesmesi/" target="_blank">ISL Community Üyelik Sözleşmesi</a>\'ni okudum, kabul ediyorum. <a href="{p}yasal/kvkk/" target="_blank">KVKK Aydınlatma Metni</a>\'ni okudum.',
   mkt_m='<b>İsteğe bağlı:</b> Kişisel verilerimin duyuru, bilgilendirme, tanıtım ve arşiv amaçlarıyla işlenmesine ve gelecekteki etkinlikler hakkında bilgilendirilmeye açık rıza veriyorum.',
   mkt='<b>İsteğe bağlı:</b> Gelecekteki atölye ve kamplar hakkında bilgilendirme almak ve verilerimin bu amaçla işlenmesi için açık rıza veriyorum.',
   minor='18 yaşından küçüksen kayıt veli onayıyla yapılır; ödemeden sonra velinin bilgileri için seninle iletişime geçeriz.',
   refund_ok='{d} tarihine kadar iptal edersen ücretin tamamı iade edilir.', refund_no='Programa {n} günden az kaldığı için bu kayıtta iade yapılmaz.',
   pay='öde', paying='Bankaya yönlendiriliyorsun…',
   secure='Kart bilgilerin NO Tiyatro\'nun sunucularına iletilmez. Ödeme, Akbank iştiraki AKÖde\'nin Tosla İşim altyapısında 3D Secure ile alınır.',
   notfound='Bu program için online ödeme açık değil.', notfound2='Kayıt için WhatsApp\'tan yazabilirsin.',
   wa='WhatsApp\'tan yaz', back='Tüm atölyeler', backhref='atolyeler/',
   free_btn='Kaydı tamamla', free_note='Hediye çekin bu programın tamamını karşılıyor; kart bilgisi gerekmiyor.',
   dc=dict(q='İndirim kodun ya da hediye çekin var mı?', ph='KOD', lbl='İndirim kodu', apply='Uygula', rm='Kaldır', ok='{c} kodu uygulandı', line='İndirim', checking='Kontrol ediliyor…',
     e=dict(pair='Birlikte Gel fiyatı zaten indirimli; yalnızca hediye çekiyle birlikte kullanılabilir.', invalid='Bu kod geçerli değil.', inactive='Bu kod şu an kullanılamıyor.', expired='Bu kodun süresi dolmuş.', not_started='Bu kod henüz kullanıma açılmadı.', used_up='Bu kodun kullanım hakkı dolmuş.', program='Bu kod bu programda geçerli değil.', used_by_you='Bu kodu daha önce kullanmışsın.', min_total='Bu kod bu programa uygulanamıyor.', need_contact='Bu kod kişiye özel. Önce adını soyadını yaz, sonra kodu uygula.', not_listed='Bu kod yalnızca katılımcı listesindeki kişiler için geçerli. Adını soyadını atölye kaydındaki gibi yazdığından emin ol.', network='Kod kontrol edilemedi, tekrar dene.')),
   err=dict(idno='Geçerli bir T.C. kimlik ya da pasaport numarası yaz.', address='Açık adresini yaz.', guardian='Yasal temsilcinin adını ve soyadını yaz.', name='Adını ve soyadını yaz.', email='Geçerli bir e-posta adresi yaz.', phone='Telefon numaranı yaz.',
            holder='Kart üzerindeki ismi yaz.', cardno='Kart numarası geçersiz görünüyor.', exp='Son kullanma tarihini AA/YY olarak yaz.',
            expired='Kartın son kullanma tarihi geçmiş.', cvv='CVV 3 ya da 4 haneli olmalı.', consent='Devam etmek için sözleşmeleri onaylaman gerekiyor.',
            not_configured='Online ödeme şu an etkin değil. Kayıt için WhatsApp\'tan yazabilirsin.',
            gateway='Ödeme sistemi şu an yanıt vermiyor. Biraz sonra tekrar dene ya da WhatsApp\'tan yaz.',
            network='Bağlantı kurulamadı. İnternetini kontrol edip tekrar dene.', program='Bu program için online ödeme açık değil.'),
   regmsg=' programına kayıt olmak istiyorum',
   hello='Merhaba {n}, başvurun onaylandı. Kaydını tamamlamak için ödemeni yapabilirsin.', bank_h='Havale / EFT ile öde', bank_name='Alıcı', bank_bank='Banka', bank_ref='Açıklama', amount='Tutar', copy='Kopyala', copied='Kopyalandı',
   bank_note='Açıklama alanına yukarıdaki metni, başvuru numaranla birlikte yazmayı unutma. Ödemen hesabımıza geçince kaydını kesinleştirip sana haber vereceğiz.', qr='Akbank ya da mobil bankacılık uygulamanla bu kodu okutarak da ödeme yapabilirsin.', qr_alt='Akbank ödeme QR kodu',
   bank_done='Ödemeyi yaptım', bank_reported='Ödeme bildirimin bize ulaştı. Hesabımıza geçtiğinde kaydını kesinleştirip sana haber vereceğiz.',
   bank_paid='Ödemen onaylandı, kaydın tamam. Görüşmek üzere!', card_h='ya da kartla öde', badlink='Bu ödeme linki geçersiz ya da başvurun henüz onaylanmamış.',
   noiban='Banka bilgileri birazdan burada olacak. Şimdilik WhatsApp\'tan yazabilirsin.', vat='{net} + %{r} KDV ({v}) dahil', vat_in='KDV dahil', ct_h='Katılım sözleşmesi', ct_need='Onaylayabilmek için sözleşmeyi sonuna kadar kaydırarak oku.', ct_done='Sözleşmenin tamamını okudun, şimdi onaylayabilirsin.', ct_note='', bconsent='Devam etmek için sözleşmeyi onaylaman gerekiyor.'),
 'en': dict(
   title='Payment — NO Tiyatro', kick='Secure payment', h1='Complete your registration',
   summary='Programme', total='Total', inst='Instalments', single='Single payment', x='instalments',
   inv=dict(h='Invoice details', rq='Who is the invoice issued to?', rule=['The invoice is issued to the person or organisation paying for or buying the service; this does not have to be the participant.', 'For participants under 18, the invoice can be issued to a parent or legal guardian, with their Turkish ID number.', 'For an invoice to a company (limited, joint-stock, sole trader etc.), choose <b>Company</b> and enter the company name, tax number and tax office. Companies registered for e-Fatura receive an e-Fatura; everyone else receives an e-Arşiv invoice.', 'The programme and the participant’s name always appear in the invoice description.', 'The invoice is issued between the payment date and 7 days after the programme’s end date, and emailed to you.', 'If you are not a Turkish citizen, the invoice is issued in the name shown on your passport.', 'Once issued, changing the name, company name or tax details means cancelling and reissuing the invoice, so please check your details carefully.'], name_h='If the participant is under 18, you can enter a parent or guardian’s name.', note='A legal Turkish e-invoice (e-Arşiv / e-Fatura) for your payment is issued with these details between the payment date and 7 days after the programme ends, and emailed to you.', ind='Individual', corp='Company', name='Name on invoice', tckn='Turkish ID number (T.C. kimlik no)', foreign='I am not a Turkish citizen', title='Company name', vkn='Tax number (VKN)', office='Tax office', addr='Billing address', city='City / province', dist='District', country='Country', country_v='Türkiye',
     err=dict(name='Enter the name for the invoice.', tckn='Enter a valid Turkish ID number.', title='Enter the company name.', vkn='Enter a valid tax number (10 digits) or Turkish ID number (11 digits).', office='Enter the tax office.', addr='Enter the billing address.', city='Enter the city.', dist='Enter the district.', country='Enter the country.')),
   you='Your details', name='Full name', email='Email', phone='Phone (WhatsApp)',
   card='Card details', holder='Name on card', cardno='Card number', exp='Expiry (MM/YY)', cvv='CVV',
   consent='I have read and accept the <a href="{p}yasal/{c}/" target="_blank">{cn}</a> and the <a href="{p}yasal/on-bilgilendirme/" target="_blank">Pre-Information Form</a>; I understand that no refund is given for cancellations made less than 45 days before the programme or if I cannot attend for personal reasons; and I have read the <a href="{p}yasal/kvkk/" target="_blank">Privacy Notice (KVKK)</a>.',
   cn=dict(atolye='Workshop Participation Agreement', kamp='Camp Participation Agreement'),
   gc_h='Parent / guardian approval', gc_note_app='The participant is under 18. The participation agreement must be accepted by the participant’s parent or legal guardian. The name of the person accepting is recorded with the date, time and IP address.', gc_note_d='If the participant is under 18, registration and acceptance of the agreement are done by a parent or legal guardian. Enter the participant’s details above and the parent / guardian’s details below.', gc_name='Full name of the parent / guardian accepting', gc_ok='As the participant’s{n} parent / legal guardian, I have read the participation agreement and the pre-contract information form and accept them on the participant’s behalf.', d_minor='The participant is under 18 (I am filling this in as their parent / guardian)', dg_name='Parent / guardian full name', dg_rel='Relationship', dg_rels=[('anne','Mother'),('baba','Father'),('vasi','Legal guardian'),('diger','Other legal representative')], dg_phone='Parent / guardian phone', dg_email='Parent / guardian email (optional)', gc_err=dict(gc_name='Enter the full name of the parent / guardian accepting.', gc_ok='The agreement must be accepted by the parent / guardian.', g_name='Enter the parent / guardian’s full name.', g_relation='Select the relationship.', g_phone='Enter the parent / guardian’s phone number.', g_email='Check the parent / guardian’s email address.', g_consent='The agreement must be accepted by the parent / guardian.'),
   pt_h='Registration', pt_single='One person', pt_pair='Come Together · 2 people', pt_each='{m} per person', pt_partner='Second participant', pt_note='With Come Together you register as two. You pay for both; enter your friend’s details so we can register them too.', pt_note_app='With Come Together you pay once for both of you. Your friend must also have applied for this programme and been approved; enter the email address they used in their application.', pt_email_app='Email your friend used to apply', pt_who='Who is paying?', pt_me='I am paying for both of us', pt_split='Each of us pays our own share', pt_split_s='your share {m}', pt_note_split='You pay only your own share; your friend gets an email to pay theirs. Your friend must also have applied for this programme and been approved; enter the email address they used in their application. If your friend does not pay their share, our team will contact you.', pt_locked='{n} has paid their own share with Come Together. Your share is {m}.', pt_choose='Choose a registration type: One person or Come Together.', pt_choose_who='Choose who is paying.', pt_psplit='Your friend has paid their own Come Together share; you need to pay your Come Together share too.', pt_name='Full name', pt_email='Email', pt_phone='Phone (WhatsApp)', pt_err=dict(p_name='Enter your friend’s full name.', p_email='Enter your friend’s email address.', p_same='Your friend’s email must be different from yours.', p_phone='Enter your friend’s phone number.', p_noapp='We could not find an approved application for this programme with that email. Your friend also needs to apply and be approved.', p_pending='Your friend’s application has not been approved yet. Once it is, you can pay with Come Together.', p_paid='Your friend’s place is already paid or linked to another Come Together registration.', pair='Come Together registration is not available for this programme right now.'),
   pm_h='How would you like to pay?', pm_card='Credit card', pm_card_s='up to 2 instalments, no extra charge', pm_bank='Bank transfer', pm_bank_s='5% discount', bank_disc='Bank transfer discount (5%)', inst_fee='Instalment charge ({r}%)', inst_line='{n} instalments × {m}', inst_opt1='Single payment', inst_optn='{n} instalments', inst_free='no extra charge', inst_plus='+{r}% charge',
   mem='Membership details', mem_note='These details are written on the membership agreement and the invoice.', idno='Turkish ID number (passport number if you are not a Turkish citizen)', address='Full address', minorq='I am under 18', guardian='Full name of your parent or legal guardian',
   consent_m='I have read and accept the <a href="{p}yasal/uyelik-sozlesmesi/" target="_blank">ISL Community Membership Agreement</a>, and I have read the <a href="{p}yasal/kvkk/" target="_blank">Privacy Notice (KVKK)</a>.',
   mkt_m='<b>Optional:</b> I consent to my personal data being processed for announcements, information, promotion and archive purposes, and to receiving information about future events.',
   mkt='<b>Optional:</b> I consent to receiving information about future workshops and camps and to my data being processed for that purpose.',
   minor='If you are under 18, registration requires a parent or guardian’s consent; we will contact you after payment for their details.',
   refund_ok='Cancel by {d} for a full refund.', refund_no='Fewer than {n} days remain before the programme, so this booking is non-refundable.',
   pay='Pay', paying='Redirecting you to your bank…',
   secure='Your card details never reach NO Tiyatro’s servers. The payment is taken with 3D Secure on Tosla İşim, run by AKÖde, a subsidiary of Akbank.',
   notfound='Online payment is not open for this programme.', notfound2='Message us on WhatsApp to register.',
   wa='Message us on WhatsApp', back='All workshops', backhref='workshops/',
   free_btn='Complete registration', free_note='Your gift voucher covers the full price of this programme; no card details are needed.',
   dc=dict(q='Have a discount code or gift voucher?', ph='CODE', lbl='Discount code', apply='Apply', rm='Remove', ok='Code {c} applied', line='Discount', checking='Checking…',
     e=dict(pair='The Come Together price is already discounted; only a gift voucher can be added.', invalid='This code is not valid.', inactive='This code cannot be used right now.', expired='This code has expired.', not_started='This code is not active yet.', used_up='This code has reached its usage limit.', program='This code is not valid for this programme.', used_by_you='You have already used this code.', min_total='This code cannot be applied to this programme.', need_contact='This code is personal. Enter your full name first, then apply the code.', not_listed='This code is only valid for people on the participant list. Make sure your full name matches your workshop registration.', network='The code could not be checked. Please try again.')),
   err=dict(idno='Please enter a valid Turkish ID or passport number.', address='Please enter your full address.', guardian='Please enter your parent or guardian’s full name.', name='Please enter your full name.', email='Please enter a valid email address.', phone='Please enter your phone number.',
            holder='Please enter the name on the card.', cardno='This card number doesn’t look right.', exp='Enter the expiry date as MM/YY.',
            expired='This card has expired.', cvv='CVV must be 3 or 4 digits.', consent='Please accept the agreements to continue.',
            not_configured='Online payment isn’t active right now. Message us on WhatsApp to register.',
            gateway='The payment system isn’t responding. Please try again shortly or message us on WhatsApp.',
            network='We couldn’t connect. Check your internet connection and try again.', program='Online payment is not open for this programme.'),
   regmsg='',
   hello='Hi {n}, your application has been approved. You can now complete your registration by paying below.', bank_h='Pay by bank transfer', bank_name='Account holder', bank_bank='Bank', bank_ref='Payment reference', amount='Amount', copy='Copy', copied='Copied',
   bank_note='Please use the reference above, including your application number, for your transfer. Once the payment reaches our account, we will confirm your place and let you know.', qr='Turkish bank customers can also scan this code in their mobile banking app.', qr_alt='Akbank payment QR code',
   bank_done='I have made the payment', bank_reported='We have received your payment notice. Once it reaches our account, we will confirm your place and let you know.',
   bank_paid='Your payment is confirmed and you are registered. See you soon!', card_h='or pay by card', badlink='This payment link is invalid, or your application has not been approved yet.',
   noiban='Bank details will appear here shortly. In the meantime, message us on WhatsApp.', vat='Includes {net} + {r}% VAT ({v})', vat_in='VAT included', ct_h='Participation agreement', ct_need='Please scroll to the end of the agreement to be able to accept it.', ct_done='You have read the whole agreement and can now accept it.', ct_note='The English text is provided for information; the Turkish version is legally binding.', bconsent='Please accept the agreement to continue.'),
}

CSS = '''
.pay-wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);gap:48px;align-items:start;margin-top:34px}
.pay-sum{position:sticky;top:96px;background:#F6F4EA;border-radius:22px;padding:28px}
.pay-sum .lbl{font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#6b6b6b;margin:0 0 6px}
.pay-sum h2{font-size:clamp(22px,2.2vw,28px);margin:0 0 6px;line-height:1.15}
.pay-sum .dt{font-weight:700;color:#444;margin:0}
.pay-sum .tot{display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid rgba(0,0,0,.15);margin-top:22px;padding-top:16px}
.pay-sum .tot b{font-size:30px;font-weight:900}
.pay-sum .sec{display:flex;gap:10px;font-size:13px;color:#555;margin:20px 0 0;line-height:1.5}
.pay-sum .sec svg{flex:0 0 18px;margin-top:2px}
.pay-form fieldset{border:0;margin:0 0 26px;padding:0}
.pay-form legend{font-size:20px;font-weight:900;margin-bottom:14px;padding:0}
.fgrid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.fgrid .full{grid-column:1/-1}
.fld label{display:block;font-size:14px;font-weight:800;margin-bottom:6px}
.fld input,.fld select{width:100%;box-sizing:border-box;min-height:50px;border:1.5px solid #bdbdbd;border-radius:12px;padding:0 14px;font:600 16px Urbanist,system-ui,sans-serif;background:#fff;color:#000}
.fld textarea{width:100%;box-sizing:border-box;min-height:96px;border:1.5px solid #bdbdbd;border-radius:12px;padding:12px 14px;font:600 16px Urbanist,system-ui,sans-serif;background:#fff;color:#000;resize:vertical}.fld textarea:focus{outline:none;border-color:#000;box-shadow:0 0 0 3px rgba(228,69,47,.25)}
.fld input:focus,.fld select:focus{outline:none;border-color:#000;box-shadow:0 0 0 3px rgba(228,69,47,.25)}
.fld input[aria-invalid=true]{border-color:var(--red)}
.fld .msg{color:var(--red);font-size:13px;font-weight:700;margin-top:5px;min-height:0}
.cardno{letter-spacing:.06em}
.consent{display:flex;gap:12px;align-items:flex-start;font-size:14px;line-height:1.55;margin:4px 0 22px}
.consent input{width:22px;height:22px;flex:0 0 22px;margin-top:1px;accent-color:#000}
.consent a{color:inherit;font-weight:800}
.paybtn{width:100%;justify-content:center;min-height:56px;font-size:18px;background:#000;color:#fff;border-color:#000;cursor:pointer}
.paybtn[disabled]{opacity:.6;cursor:progress}
.vatl{font-size:13px;color:#555;text-align:right;margin:4px 0 0}.vatl:empty{display:none}
.refund{font-size:14px;font-weight:700;margin:12px 0 0;color:#333}
.refund.no{color:#9b2a18}
.minor{font-size:13px;color:#555;margin:-8px 0 20px;line-height:1.5}
.consent small{color:#666}
.bank{margin-bottom:34px}
.ctwrap{margin:6px 0 16px}.ct-h{font-weight:900;font-size:17px;margin:0 0 6px}.ct-note{font-size:13px;color:#666;margin:0 0 8px}
.ctbox{max-height:280px;overflow:auto;border:1.5px solid #bbb;border-radius:14px;padding:14px 18px;background:#fff;font-size:14px;line-height:1.6}
.ctbox:focus{outline:3px solid var(--red);outline-offset:2px}
.ctbox h2{font-size:15px;margin:16px 0 6px}.ctbox p,.ctbox li{margin:0 0 8px}.ctbox .lg-meta{font-weight:700;color:#444}.ctbox dl{margin:0 0 10px}.ctbox dl div{display:flex;gap:8px;flex-wrap:wrap}.ctbox dt{font-weight:800}.ctbox dd{margin:0}
.ct-state{font-size:13px;font-weight:700;color:#9b2a18;margin:8px 0 0}.ct-state.ok{color:#16632b}
.consent input:disabled+span{opacity:.55}
.hello{font-size:18px;font-weight:700;margin:0 0 18px;line-height:1.5}
.bh{font-size:22px;margin:0 0 14px}
.ibanbox{margin:0 0 14px;background:#F6F4EA;border-radius:16px;padding:6px 18px}
.ibanbox div{display:grid;grid-template-columns:130px 1fr;gap:12px;padding:12px 0;border-bottom:1px solid rgba(0,0,0,.1);align-items:center}
.ibanbox div:last-child{border-bottom:0}
.ibanbox dt{font-size:13px;font-weight:800;color:#555}.ibanbox dd{margin:0;font-weight:700;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.mono{font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:.02em;overflow-wrap:anywhere}
.copy{border:1.5px solid #000;background:#fff;border-radius:999px;padding:4px 12px;font:800 12px Urbanist,system-ui,sans-serif;cursor:pointer}
.bnote{font-size:14px;color:#444;margin:0 0 18px;line-height:1.55}
.qr{display:flex;gap:16px;align-items:center;margin:0 0 16px}.qr img{width:120px;height:120px;border-radius:10px;border:1px solid rgba(0,0,0,.1);background:#fff}.qr p{margin:0;font-size:14px;color:#444;line-height:1.5}
.bstate{background:#e7f4ea;color:#16632b;border-radius:14px;padding:14px 16px;font-weight:700;margin-top:14px}
.bstate[hidden],#card-h[hidden],.bank[hidden],.pay-sum .sec[hidden],.qr[hidden],.ibanbox[hidden]{display:none}
@media(max-width:480px){.ibanbox div{grid-template-columns:1fr;gap:4px}}
.pay-alert{background:#fde9e6;border:1.5px solid var(--red);color:#7a1d10;border-radius:14px;padding:14px 16px;font-weight:700;margin:0 0 18px}
.pay-alert[hidden]{display:none}
.pay-empty{max-width:640px;margin-top:30px}
.pay-empty .btn{margin:18px 10px 0 0}
.res{max-width:680px;margin:20px 0 10px}
.res .ic{width:64px;height:64px;border-radius:50%;display:grid;place-items:center;margin-bottom:18px}
.res .ok{background:#e7f4ea;color:#16632b}.res .no{background:#fde9e6;color:var(--red)}
.res .ord{font-weight:800;background:#F6F4EA;border-radius:12px;padding:12px 16px;display:inline-block;margin:6px 0 16px}
.res .btn{margin:10px 10px 0 0}
.paym[hidden],.paycol .hello[hidden]{display:none}
.paym{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 26px}.pm-h{grid-column:1/-1;font-weight:800;margin:0}
.pmb{appearance:none;-webkit-appearance:none;color:#111;text-align:left;border:1.5px solid #bbb;background:#fff;border-radius:16px;padding:14px 16px;cursor:pointer;font:inherit;display:grid;gap:3px}
#inv-fs [hidden]{display:none!important}.invr{margin:4px 4px 18px 0;border:2px solid #000;border-left:8px solid #E4452F;border-radius:14px;background:#F3EFD8;padding:0 18px;box-shadow:4px 4px 0 #000}.invr summary{cursor:pointer;list-style:none;display:flex;align-items:center;gap:10px;padding:14px 0;font-family:'Trim Web','Trim',sans-serif;font-weight:800;font-size:19px;line-height:1.2;letter-spacing:-.01em}.invr summary::-webkit-details-marker{display:none}.invr summary i{flex:0 0 28px;height:28px;border-radius:50%;background:#E4452F;color:#fff;font-style:normal;display:grid;place-items:center;font-size:16px}.invr summary span{flex:1}.invr summary::after{content:'+';font-size:22px;font-weight:800;transition:transform .2s}.invr[open] summary::after{transform:rotate(45deg)}.invr ul{margin:0 0 16px;padding-left:0;list-style:none;font-size:14.5px;line-height:1.55;border-top:1px solid rgba(0,0,0,.15);padding-top:10px}.invr li{position:relative;padding-left:20px;margin:7px 0}.invr li::before{content:'';position:absolute;left:2px;top:.6em;width:8px;height:8px;border-radius:50%;background:#E4452F}#inv-fs .hint{font-size:13px;color:#555;margin-top:4px}.invt{display:flex;gap:8px;margin:0 0 14px}.invb{appearance:none;-webkit-appearance:none;font:inherit;font-weight:800;color:#111;border:1.5px solid #bbb;background:#fff;border-radius:999px;padding:8px 18px;cursor:pointer}.invb[aria-checked=true]{border-color:#000;box-shadow:0 0 0 2px #000 inset;background:#F6F4EA}
.pmb b{font-size:17px}.pmb small{font-size:13px;color:#555;font-weight:700}.pmb[aria-checked=true]{border-color:#000;box-shadow:0 0 0 2px #000 inset;background:#F6F4EA}
.pinfo{font-size:13px;font-weight:700;color:#555;margin:6px 0 0;text-align:right}.pinfo:empty{display:none}
.memnote{font-size:13px;color:#555;margin:-4px 0 14px}
.ptype{display:grid;gap:8px;margin-top:18px}.ptype .lbl2{font-size:13px;font-weight:800;margin:0}
.ptb{appearance:none;-webkit-appearance:none;color:#111;text-align:left;border:1.5px solid #bbb;background:#fff;border-radius:14px;padding:11px 14px;cursor:pointer;font:inherit;display:grid;gap:2px}
.ptb b{font-size:15px}.ptb small{font-size:13px;color:#555;font-weight:700;white-space:nowrap}.ptb[aria-checked=true]{border-color:#000;box-shadow:0 0 0 2px #000 inset;background:#F6F4EA}
.ptb[data-pair="1"] b::before{content:'';display:inline-block;width:9px;height:9px;border-radius:50%;background:#E4452F;margin-right:7px;vertical-align:1px}
.pairfs [hidden],.gsec [hidden]{display:none!important}
.pairfs{border:0;margin:0 0 26px;padding:18px 18px 4px;background:#F6F4EA;border-radius:16px}.pairfs legend{font-size:20px;font-weight:900;padding:0;float:left;width:100%;margin-bottom:10px}.pairfs legend+*{clear:both}
#mem-fs textarea{font:inherit;padding:12px 14px;border:1.5px solid #bbb;border-radius:12px;width:100%;box-sizing:border-box;resize:vertical}
.dcode{margin:16px 0 0}
.dlink{appearance:none;background:none;border:0;padding:0;font:700 14px Urbanist,system-ui,sans-serif;text-decoration:underline;cursor:pointer;color:inherit}
.drow{display:flex;gap:8px;margin-top:10px}
.drow input{flex:1;min-width:0;font:700 15px Urbanist,system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:10px 12px;border:1.5px solid #000;border-radius:12px;background:#fff}
.drow input:disabled{background:#e7f4ea;border-color:#16632b;color:#16632b}
.drow .btn{padding:10px 16px;font-size:14px}
.freenote{background:#FFE42B;border-radius:14px;padding:14px 16px;font-weight:700;margin:0 0 18px}
.dmsg{font-size:13px;font-weight:700;margin:8px 0 0;min-height:0}.dmsg:empty{display:none}.dmsg.ok{color:#16632b}.dmsg.no{color:var(--red)}
.tot .old{color:#888;font-weight:600;font-size:.7em}.tot .old:empty{display:none}
@media(max-width:900px){.pay-wrap{grid-template-columns:1fr;gap:28px}.pay-sum{position:static}}
@media(max-width:480px){.fgrid{grid-template-columns:1fr 1fr}.fgrid .half-m{grid-column:1/-1}.pay-sum{padding:20px}}
'''

LOCK = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>'

def pay_page(lang):
    x = T[lang]
    prefix = '../' if lang == 'tr' else '../'          # odeme/ ve en/payment/ ikisi de kendi dil kökünden bir seviye aşağıda
    root = '../' if lang == 'tr' else '../../'          # yasal sayfalar TR kökünde
    lang_href = '../en/payment/' if lang == 'tr' else '../../odeme/'
    from legal_text import contract as _ct, PREINFO as _pre
    def _fix(h): return h.replace('href="../', 'href="' + root + 'yasal/').replace('<a ', '<a target="_blank" ')
    if lang == 'tr':
        CT_ATOLYE = _fix(_ct('atolye') + '<h2>Ön Bilgilendirme Formu</h2>' + _pre)
        CT_KAMP = _fix(_ct('kamp') + '<h2>Ön Bilgilendirme Formu</h2>' + _pre)
        CT_UYELIK = _fix(__import__('legal_text').membership())
    else:
        from legal_i18n import core as _lc
        def _fx(h): return h.replace('href="../', 'href="' + root + lang + '/legal/').replace('<a ', '<a target="_blank" ')
        _ep = '<h2>' + _lc.mod(lang).TITLES['on-bilgilendirme'] + '</h2>' + _lc.body(lang, 'on-bilgilendirme')
        CT_ATOLYE = _fx(_lc.body(lang, 'atolye-sozlesmesi') + _ep)
        CT_KAMP = _fx(_lc.body(lang, 'kamp-sozlesmesi') + _ep)
        CT_UYELIK = _fx(_lc.body(lang, 'uyelik-sozlesmesi'))
    cat = [dict(id=p['id'], t=p['title'][lang], d=p['date'][lang], price=p['price'], pair=p.get('pair'), pairNet=p.get('pairNet'), net=p.get('net'), vatr=p.get('vat'), cur=p['currency'], max=12, type=p.get('type', 'atolye'), start=p.get('start')) for p in CAT]
    body = f'''<section class="band" aria-labelledby="h-pay">
  <div class="wrap">
    <p class="kick2">{x["kick"]}</p>
    <h1 id="h-pay">{x["h1"]}</h1>
    <div id="pay-empty" class="pay-empty" hidden>
      <p class="lede" id="empty-msg">{x["notfound"]} {x["notfound2"]}</p>
      <a class="btn solid" id="wa-link" href="https://wa.me/905304808292" target="_blank" rel="noopener">{x["wa"]}</a>
      <a class="btn ghost" href="{prefix}{x["backhref"]}">{x["back"]}</a>
    </div>
    <div class="pay-wrap" id="pay-wrap" hidden>
      <aside class="pay-sum" aria-label="{x["summary"]}">
        <p class="lbl">{x["summary"]}</p>
        <h2 id="s-title"></h2>
        <p class="dt" id="s-date"></p>
        <div class="ptype" id="ptype" hidden role="radiogroup" aria-label="{x["pt_h"]}">
          <p class="lbl2">{x["pt_h"]}</p>
          <button type="button" class="ptb" role="radio" aria-checked="false" data-pair="0"><b>{x["pt_single"]}</b><small id="pt-s1"></small></button>
          <button type="button" class="ptb" role="radio" aria-checked="false" data-pair="1"><b>{x["pt_pair"]}</b><small id="pt-s2"></small></button>
          <div class="msg" id="m-ptype" style="color:var(--red);font-weight:700;font-size:13px"></div>
        </div>
        <div class="fld" id="inst-wrap" style="margin-top:18px" hidden>
          <label for="inst">{x["inst"]}</label>
          <select id="inst"></select>
        </div>
        <div class="dcode" id="dcode" hidden>
          <button type="button" class="dlink" id="d-open" aria-expanded="false">{x["dc"]["q"]}</button>
          <div class="drow" id="d-row" hidden><input id="d-in" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="24" placeholder="{x["dc"]["ph"]}" aria-label="{x["dc"]["lbl"]}"><button type="button" class="btn ghost" id="d-apply">{x["dc"]["apply"]}</button></div>
          <p class="dmsg" id="d-msg" role="status" aria-live="polite"></p>
        </div>
        <div class="tot"><span>{x["total"]}</span><b><s id="s-old" class="old"></s> <span id="s-total"></span></b></div>
        <p class="pinfo" id="s-line"></p>
        <p class="vatl" id="s-vat"></p>
        <p class="refund" id="s-refund"></p>
        <p class="sec">{LOCK}<span>{x["secure"]}</span></p>
      </aside>
      <div class="paycol">
      <p class="hello" id="b-hello" hidden></p>
      <div class="paym" id="paym" hidden role="radiogroup" aria-labelledby="pm-h">
        <p class="pm-h" id="pm-h">{x["pm_h"]}</p>
        <button type="button" class="pmb" role="radio" aria-checked="true" data-m="card"><b>{x["pm_card"]}</b></button>
        <button type="button" class="pmb" role="radio" aria-checked="false" data-m="bank"><b>{x["pm_bank"]}</b><small>{x["pm_bank_s"]}</small></button>
      </div>
      <fieldset id="gc-fs" class="pairfs" hidden>
        <legend>{x["gc_h"]}</legend>
        <p class="memnote" id="gc-note">{x["gc_note_app"]}</p>
        <div class="fgrid" id="dg-fields" hidden>
          <div class="fld half-m"><label for="dg-name">{x["dg_name"]}</label><input id="dg-name" autocomplete="off" maxlength="100"><div class="msg" id="m-g_name"></div></div>
          <div class="fld half-m"><label for="dg-rel">{x["dg_rel"]}</label><select id="dg-rel"><option value=""></option>{''.join(f'<option value="{k}">{v}</option>' for k, v in x['dg_rels'])}</select><div class="msg" id="m-g_relation"></div></div>
          <div class="fld half-m"><label for="dg-phone">{x["dg_phone"]}</label><input id="dg-phone" type="tel" inputmode="tel" autocomplete="off" maxlength="25"><div class="msg" id="m-g_phone"></div></div>
          <div class="fld half-m"><label for="dg-email">{x["dg_email"]}</label><input id="dg-email" type="email" inputmode="email" autocomplete="off" maxlength="120"><div class="msg" id="m-g_email"></div></div>
        </div>
        <div class="fld full" id="gc-name-w"><label for="gc-name">{x["gc_name"]}</label><input id="gc-name" autocomplete="off" maxlength="100"><div class="msg" id="m-gc_name"></div></div>
        <label class="consent full" style="margin:6px 0 0"><input type="checkbox" id="gc-ok"><span id="gc-t"></span></label>
        <div class="msg" id="m-gc_ok" style="color:var(--red);font-weight:700;font-size:13px"></div>
      </fieldset>
      <fieldset id="pair-fs" class="pairfs" hidden>
        <legend>{x["pt_partner"]}</legend>
        <div class="ptype" id="psplit" hidden role="radiogroup" aria-label="{x["pt_who"]}"><p class="lbl2">{x["pt_who"]}</p><button type="button" class="ptb psb" role="radio" aria-checked="false" data-split="0"><b>{x["pt_me"]}</b><small id="ps-s0"></small></button><button type="button" class="ptb psb" role="radio" aria-checked="false" data-split="1"><b>{x["pt_split"]}</b><small id="ps-s1"></small></button><div class="msg" id="m-psplit" style="color:var(--red);font-weight:700;font-size:13px"></div></div>
        <p class="memnote" id="pt-note">{x["pt_note"]}</p>
        <div class="fgrid">
          <div class="fld full" id="p-name-w"><label for="p-name">{x["pt_name"]}</label><input id="p-name" autocomplete="off" maxlength="100"><div class="msg" id="m-p_name"></div></div>
          <div class="fld half-m" id="p-email-w"><label for="p-email" id="p-email-l">{x["pt_email"]}</label><input id="p-email" type="email" autocomplete="off" inputmode="email" maxlength="120"><div class="msg" id="m-p_email"></div></div>
          <div class="fld half-m" id="p-phone-w"><label for="p-phone">{x["pt_phone"]}</label><input id="p-phone" type="tel" autocomplete="off" inputmode="tel" maxlength="25"><div class="msg" id="m-p_phone"></div></div>
        </div>
      </fieldset>
      <div id="bank" class="bank" hidden>
        <h2 class="bh">{x["bank_h"]}</h2>
        <dl class="ibanbox">
          <div><dt>{x["bank_name"]}</dt><dd id="b-name"></dd></div>
          <div id="b-bank-row"><dt>{x["bank_bank"]}</dt><dd id="b-bank"></dd></div>
          <div><dt>IBAN</dt><dd><span id="b-iban" class="mono"></span><button type="button" class="copy" data-copy="b-iban">{x["copy"]}</button></dd></div>
          <div><dt>{x["bank_ref"]}</dt><dd><span id="b-ref" class="mono"></span><button type="button" class="copy" data-copy="b-ref">{x["copy"]}</button></dd></div>
          <div><dt>{x["amount"]}</dt><dd id="b-amt"></dd></div>
        </dl>
        <div class="qr"><img src="{root}img/akbank-qr.png" alt="{x["qr_alt"]}" width="180" height="180" loading="lazy"><p>{x["qr"]}</p></div>
        <p class="bnote">{x["bank_note"]}</p>
        <div class="ctwrap" id="ctwrap">
          <p class="ct-h">{x["ct_h"]}</p>{('<p class="ct-note">' + x["ct_note"] + '</p>') if x["ct_note"] else ''}
          <div class="ctbox" id="ctbox" tabindex="0" role="region" aria-label="{x["ct_h"]}"></div>
          <p class="ct-state" id="ct-state">{x["ct_need"]}</p>
        </div>
        <template id="ct-atolye">{CT_ATOLYE}</template>
        <template id="ct-kamp">{CT_KAMP}</template>
        <template id="ct-uyelik">{CT_UYELIK}</template>
        <label class="consent"><input type="checkbox" id="b-media"><span id="b-media-t"></span></label><script>document.getElementById('b-media-t').innerHTML = document.documentElement.lang === 'en' ? '<b>Optional:</b> I consent to photos and videos of me (of the participant, if I am the parent / guardian) taken during the programme being used for promotional purposes. I can withdraw this at any time.' : '<b>İsteğe bağlı:</b> Program sırasında çekilen ve benim (veli isem katılımcının) yer aldığım fotoğraf ve videoların tanıtım amacıyla kullanılmasına açık rıza veriyorum. Bu onayı her zaman geri alabilirim.';</script>
        <label class="consent"><input type="checkbox" id="b-consent"><span id="b-consent-t"></span></label>
        <div class="msg" id="m-bconsent" style="color:var(--red);font-weight:700;font-size:13px;margin:-12px 0 14px"></div>
        <button class="btn paybtn" id="b-done" type="button">{x["bank_done"]}</button>
        <p class="bstate" id="b-state" role="status" hidden></p>
      </div>
      <h2 class="bh" id="card-h" hidden>{x["card_h"]}</h2>
      <form class="pay-form" id="pay-form" novalidate>
        <p class="pay-alert" id="alert" role="alert" hidden></p>
        <fieldset id="you-fs">
          <legend>{x["you"]}</legend>
          <div class="fgrid">
            <div class="fld full"><label for="f-name">{x["name"]}</label><input id="f-name" autocomplete="name" required><div class="msg" id="m-name"></div></div>
            <div class="fld half-m"><label for="f-email">{x["email"]}</label><input id="f-email" type="email" autocomplete="email" inputmode="email" required><div class="msg" id="m-email"></div></div>
            <div class="fld half-m"><label for="f-phone">{x["phone"]}</label><input id="f-phone" type="tel" autocomplete="tel" inputmode="tel" required><div class="msg" id="m-phone"></div></div>
            <label class="consent full" style="margin:0" id="d-minor-w" hidden><input type="checkbox" id="d-minor"><span>{x["d_minor"]}</span></label>
          </div>
        </fieldset>
        <fieldset id="inv-fs">
          <legend>{x["inv"]["h"]}</legend>
          <p class="memnote">{x["inv"]["note"]}</p>
          <details class="invr" open><summary><i aria-hidden="true">?</i><span>{x["inv"]["rq"]}</span></summary><ul>{"".join("<li>"+r+"</li>" for r in x["inv"]["rule"])}</ul></details>
          <div class="invt" role="radiogroup" aria-label="{x["inv"]["h"]}"><button type="button" class="invb" role="radio" aria-checked="true" data-t="ind">{x["inv"]["ind"]}</button><button type="button" class="invb" role="radio" aria-checked="false" data-t="corp">{x["inv"]["corp"]}</button></div>
          <div class="fgrid">
            <div class="fld full" data-inv="ind"><label for="i-name">{x["inv"]["name"]}</label><input id="i-name" autocomplete="name" maxlength="120" aria-describedby="h-i_name"><div class="hint" id="h-i_name">{x["inv"]["name_h"]}</div><div class="msg" id="m-i_name"></div></div>
            <div class="fld full" data-inv="ind"><label for="i-tckn">{x["inv"]["tckn"]}</label><input id="i-tckn" inputmode="numeric" autocomplete="off" maxlength="11"><div class="msg" id="m-i_tckn"></div></div>
            <label class="consent full" style="margin:0" data-inv="ind"><input type="checkbox" id="i-foreign"><span>{x["inv"]["foreign"]}</span></label>
            <div class="fld full" data-inv="corp" hidden><label for="i-title">{x["inv"]["title"]}</label><input id="i-title" autocomplete="organization" maxlength="200"><div class="msg" id="m-i_title"></div></div>
            <div class="fld half-m" data-inv="corp" hidden><label for="i-vkn">{x["inv"]["vkn"]}</label><input id="i-vkn" inputmode="numeric" autocomplete="off" maxlength="11"><div class="msg" id="m-i_vkn"></div></div>
            <div class="fld half-m" data-inv="corp" hidden><label for="i-office">{x["inv"]["office"]}</label><input id="i-office" autocomplete="off" maxlength="80"><div class="msg" id="m-i_office"></div></div>
            <div class="fld full"><label for="i-addr">{x["inv"]["addr"]}</label><textarea id="i-addr" rows="2" autocomplete="street-address" maxlength="300"></textarea><div class="msg" id="m-i_addr"></div></div>
            <div class="fld half-m"><label for="i-dist">{x["inv"]["dist"]}</label><input id="i-dist" autocomplete="address-level2" maxlength="60"><div class="msg" id="m-i_dist"></div></div>
            <div class="fld half-m"><label for="i-city">{x["inv"]["city"]}</label><input id="i-city" autocomplete="address-level1" maxlength="60"><div class="msg" id="m-i_city"></div></div>
            <div class="fld full"><label for="i-country">{x["inv"]["country"]}</label><select id="i-country" autocomplete="country"><option value="TR" selected>{x["inv"]["country_v"]}</option></select><div class="msg" id="m-i_country"></div></div>
          </div>
        </fieldset>
        <fieldset id="mem-fs" hidden>
          <legend>{x["mem"]}</legend>
          <p class="memnote">{x["mem_note"]}</p>
          <div class="fgrid">
            <div class="fld full"><label for="m-idno-i">{x["idno"]}</label><input id="m-idno-i" autocomplete="off" maxlength="20" required><div class="msg" id="m-idno"></div></div>
            <div class="fld full"><label for="m-addr-i">{x["address"]}</label><textarea id="m-addr-i" rows="2" autocomplete="street-address" maxlength="300" required></textarea><div class="msg" id="m-address"></div></div>
            <label class="consent full" style="margin:0"><input type="checkbox" id="m-minor"><span>{x["minorq"]}</span></label>
            <div class="fld full" id="m-guard-w" hidden><label for="m-guard-i">{x["guardian"]}</label><input id="m-guard-i" autocomplete="off" maxlength="100"><div class="msg" id="m-guardian"></div></div>
          </div>
        </fieldset>
        <p class="freenote" id="free-note" hidden>{x["free_note"]}</p>
        <fieldset id="card-fs">
          <legend>{x["card"]}</legend>
          <div class="fgrid">
            <div class="fld full"><label for="c-holder">{x["holder"]}</label><input id="c-holder" autocomplete="cc-name" required><div class="msg" id="m-holder"></div></div>
            <div class="fld full"><label for="c-no">{x["cardno"]}</label><input id="c-no" class="cardno" autocomplete="cc-number" inputmode="numeric" maxlength="23" placeholder="0000 0000 0000 0000" required><div class="msg" id="m-cardno"></div></div>
            <div class="fld"><label for="c-exp">{x["exp"]}</label><input id="c-exp" autocomplete="cc-exp" inputmode="numeric" maxlength="5" placeholder="AA/YY" required><div class="msg" id="m-exp"></div></div>
            <div class="fld"><label for="c-cvv">{x["cvv"]}</label><input id="c-cvv" autocomplete="cc-csc" inputmode="numeric" maxlength="4" placeholder="000" required><div class="msg" id="m-cvv"></div></div>
          </div>
        </fieldset>
        <label class="consent"><input type="checkbox" id="f-consent"><span id="consent-t"></span></label>
        <div class="msg" id="m-consent" style="color:var(--red);font-weight:700;font-size:13px;margin:-12px 0 14px"></div>
        <label class="consent"><input type="checkbox" id="f-media"><span id="media-t"></span></label><script>document.getElementById('media-t').innerHTML = document.documentElement.lang === 'en' ? '<b>Optional:</b> I consent to photos and videos of me (of the participant, if I am the parent / guardian) taken during the programme being used for promotional purposes (social media, website, promotional materials). I can withdraw this at any time.' : '<b>İsteğe bağlı:</b> Program sırasında çekilen ve benim (veli isem katılımcının) yer aldığım fotoğraf ve videoların tanıtım amacıyla (sosyal medya, internet sitesi, tanıtım materyalleri) kullanılmasına açık rıza veriyorum. Bu onayı her zaman geri alabilirim.';</script>
<label class="consent"><input type="checkbox" id="f-mkt"><span id="mkt-t">{x["mkt"]}</span></label>
        <p class="minor" id="minor-p" hidden>{x["minor"]}</p>
        <button class="btn paybtn" id="paybtn" type="submit"></button>
      </form>
      </div>
    </div>
  </div>
</section>'''
    if lang == 'en': body = body.replace('placeholder="AA/YY"', 'placeholder="MM/YY"')
    js = '''<script>
{
  const CAT = %s, T = %s, LANG = '%s';
  const $ = id => document.getElementById(id);
  const fmt = (n, cur) => cur === 'TRY' || !cur ? new Intl.NumberFormat(LANG === 'tr' ? 'tr-TR' : 'en-GB', {minimumFractionDigits: n %% 1 ? 2 : 0, maximumFractionDigits: 2}).format(n) + ' TL' : new Intl.NumberFormat(LANG === 'tr' ? 'tr-TR' : 'en-GB', {style:'currency', currency:cur, maximumFractionDigits:2}).format(n);
  const Q = new URLSearchParams(location.search), BT = Q.get('b');
  let p = CAT.find(c => c.id === Q.get('p') && typeof c.price === 'number' && c.price > 0);
  const anyP = CAT.find(c => c.id === Q.get('p'));
  const legal = (el, prog) => { if (prog && prog.type === 'uyelik') { el.innerHTML = T.consent_m; return; } const CT = prog && prog.type === 'kamp' ? 'kamp' : 'atolye'; el.innerHTML = T.consent.replace('{c}', CT + '-sozlesmesi').replace('{cn}', T.cn[CT]); };
  const refundLine = prog => {
    if (!prog || !prog.start) return;
    const DAYS = 45, st = new Date(prog.start + 'T00:00:00+03:00'), last = new Date(st.getTime() - DAYS * 864e5);
    const ok = Date.now() <= last.getTime() + 864e5 - 1;
    const ds = last.toLocaleDateString(LANG === 'tr' ? 'tr-TR' : 'en-GB', {day:'numeric', month:'long', year:'numeric', timeZone:'Europe/Istanbul'});
    $('s-refund').textContent = ok ? T.refund_ok.replace('{d}', ds) : T.refund_no.replace('{n}', DAYS);
    $('s-refund').classList.toggle('no', !ok);
  };
  let METHOD = null;
  const r2 = n => Math.round(n * 100) / 100;
  const RATES = [0, 0, 0, 3, 5, 5, 5, 8, 10, 10, 14, 14, 14];
  const RATE = n => p ? (RATES[n] || 0) : 0;
  const instN = () => +(($('inst') && $('inst').value) || 1);
  const FINAL = () => METHOD === 'bank' ? r2(TOTAL * 0.95) : r2(TOTAL * (1 + RATE(instN()) / 100));
  let APP = null, READ = false, CODE = null, BASE = null, TOTAL = null, VATR = null, CUR = 'TRY';
  const vatLine = () => { if (VATR) { const TOTAL_ = TOTAL; { const TOTAL = FINAL(); const net = TOTAL / (1 + VATR / 100); $('s-vat').textContent = T.vat.replace('{net}', fmt(Math.round(net * 100) / 100, CUR)).replace('{r}', VATR).replace('{v}', fmt(Math.round((TOTAL - net) * 100) / 100, CUR)); } } };
  const showTotal = () => {
    const F = FINAL(), n = instN(), r = METHOD === 'bank' ? 0 : RATE(n);
    $('s-total').textContent = fmt(F, CUR); $('s-old').textContent = (CODE || METHOD === 'bank') && F !== BASE ? fmt(BASE, CUR) : ''; vatLine();
    $('s-line').textContent = METHOD === 'bank' ? T.pm.bank_disc + ': −' + fmt(r2(TOTAL - F), CUR) : (n > 1 ? (r ? T.pm.inst_fee.replace('{r}', r) + ': +' + fmt(r2(F - TOTAL), CUR) + ' · ' : '') + T.pm.inst_line.replace('{n}', n).replace('{m}', fmt(r2(F / n), CUR)) : '');
    if ($('b-amt').textContent) $('b-amt').textContent = fmt(r2(TOTAL * 0.95), CUR) + ($('s-vat').textContent ? ' (' + T.vat_in + ')' : '');
    const FREE = !!p && METHOD !== 'bank' && F === 0; $('card-fs').hidden = FREE; $('free-note').hidden = !FREE; if (FREE) { $('inst-wrap').hidden = true; $('s-line').textContent = ''; } else if (p && p.max > 1 && METHOD !== 'bank') $('inst-wrap').hidden = false;
    if (p && !$('pay-form').hidden) $('paybtn').textContent = FREE ? T.free_btn : LANG === 'tr' ? fmt(F, CUR) + ' ' + T.pay : T.pay + ' ' + fmt(F, CUR);
  };
  const dmsg = (t, ok) => { $('d-msg').textContent = t || ''; $('d-msg').className = 'dmsg' + (ok ? ' ok' : t ? ' no' : ''); };
  const clearCode = () => { CODE = null; TOTAL = BASE; $('d-apply').textContent = T.dc.apply; $('d-in').disabled = false; $('d-in').value = ''; dmsg(''); showTotal(); };
  const initCode = (prog, base, cur, vat) => {
    BASE = TOTAL = base; CUR = cur || 'TRY'; VATR = vat || null; $('dcode').hidden = false;
    $('d-open').addEventListener('click', () => { const o = $('d-row').hidden; $('d-row').hidden = !o; $('d-open').setAttribute('aria-expanded', o); if (o) $('d-in').focus(); });
    $('d-in').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('d-apply').click(); } });
    $('d-apply').addEventListener('click', async () => {
      if (CODE) { clearCode(); return; }
      const code = $('d-in').value.trim(); if (!code) { $('d-in').focus(); return; }
      $('d-apply').disabled = true; dmsg(T.dc.checking);
      let r = null;
      try { const res = await fetch('/api/discount', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({b: BT || undefined, program: prog.id, pair: PAIR || undefined, code, email: BT ? undefined : $('f-email').value.trim(), phone: BT ? undefined : $('f-phone').value.trim(), name: BT ? undefined : $('f-name').value.trim()})}); r = await res.json(); } catch {}
      $('d-apply').disabled = false;
      if (!r) { dmsg(T.dc.e.network); return; }
      if (!r.ok) { dmsg(T.dc.e[r.reason] || T.dc.e.invalid); return; }
      CODE = r.code; TOTAL = r.total; $('d-in').value = r.code; $('d-in').disabled = true; $('d-apply').textContent = T.dc.rm;
      dmsg(T.dc.ok.replace('{c}', r.code) + ' · −' + fmt(r.discount, CUR), true); showTotal();
    });
  };
  let PAIR = null, PROG = null, SPLIT = null, LOCK = false;
  const reprice = () => { if (!PROG) return; BASE = TOTAL = PAIR ? (SPLIT ? r2(PROG.pair / 2) : PROG.pair) : PROG.price; showTotal(); };
  const setPair = on => {
    if (!PROG || LOCK || on === PAIR) return; PAIR = on;
    document.querySelectorAll('.ptb:not(.psb)').forEach(b => b.setAttribute('aria-checked', String((b.dataset.pair === '1') === on)));
    $('pair-fs').hidden = !on; $('m-ptype').textContent = '';
    if (BT) { $('psplit').hidden = !on; $('psplit').style.display = on ? '' : 'none'; if (on && SPLIT === null) setTimeout(() => $('psplit').scrollIntoView({behavior: 'smooth', block: 'center'}), 60); }
    if (CODE) clearCode();
    reprice();
  };
  const setSplit = on => {
    if (LOCK || on === SPLIT) return; SPLIT = on;
    document.querySelectorAll('.psb').forEach(b => b.setAttribute('aria-checked', String((b.dataset.split === '1') === on)));
    $('m-psplit').textContent = ''; $('pt-note').textContent = on ? T.pt.note_split : T.pt.note_app;
    if (CODE) clearCode(); $('dcode').hidden = !!on;
    reprice();
  };
  const initPair = (prog, lock) => {
    if (!prog || !(prog.pair > 0)) return; PROG = prog;
    if (BT) { $('pt-note').textContent = T.pt.note_app; $('p-email-l').textContent = T.pt.email_app; $('p-name-w').hidden = true; $('p-phone-w').hidden = true; $('p-email-w').className = 'fld full'; }
    $('ptype').hidden = false;
    $('pt-s1').textContent = fmt(prog.price, prog.cur);
    $('pt-s2').textContent = fmt(prog.pair, prog.cur) + ' · ' + T.pt.each.replace('{m}', fmt(r2(prog.pair / 2), prog.cur));
    document.querySelectorAll('.ptb:not(.psb)').forEach(b => b.addEventListener('click', () => setPair(b.dataset.pair === '1')));
    if (BT) {
      $('ptype').after($('psplit')); $('psplit').style.marginTop = '14px'; $('psplit').style.display = 'none';
      $('ps-s0').textContent = fmt(prog.pair, prog.cur);
      $('ps-s1').textContent = T.pt.split_s.replace('{m}', fmt(r2(prog.pair / 2), prog.cur));
      document.querySelectorAll('.psb').forEach(b => b.addEventListener('click', () => setSplit(b.dataset.split === '1')));
    }
    ['p-name', 'p-email', 'p-phone'].forEach(id => $(id).addEventListener('input', () => pmsg(id.replace('-', '_'), '')));
    if (lock) {
      // Arkadaşı kendi payını ödedi: yalnızca Birlikte Gel payı ödenebilir.
      PAIR = true; SPLIT = true; LOCK = true;
      document.querySelectorAll('.ptb:not(.psb)').forEach(b => { const on = b.dataset.pair === '1'; b.setAttribute('aria-checked', String(on)); if (!on) b.hidden = true; });
      $('pair-fs').hidden = false; $('psplit').hidden = true; $('psplit').style.display = 'none'; $('p-email-w').hidden = true; $('dcode').hidden = true;
      $('pt-note').textContent = T.pt.locked.replace('{n}', lock.partner || '').replace('{m}', fmt(lock.share, prog.cur));
      reprice();
    }
  };
  const pairChoice = () => {
    if (!PROG || LOCK) return false;
    if (PAIR === null) { $('m-ptype').textContent = T.pt.choose; $('ptype').scrollIntoView({behavior: 'smooth', block: 'center'}); return true; }
    if (PAIR && BT && SPLIT === null) { $('m-psplit').textContent = T.pt.choose_who; $('psplit').scrollIntoView({behavior: 'smooth', block: 'center'}); return true; }
    return false;
  };
  const pmsg = (k, msg) => { const id = ['p_same', 'p_noapp', 'p_pending', 'p_paid'].includes(k) ? 'p_email' : k; const el = $(id.replace('_', '-')); if (el) el.setAttribute('aria-invalid', !!msg); $('m-' + id).textContent = msg || ''; };
  const partner = () => PAIR ? {name: $('p-name').value.trim(), email: $('p-email').value.trim(), phone: $('p-phone').value.trim()} : undefined;
  // Fatura bilgileri (e-Arşiv / e-Fatura)
  let INVT = 'ind';
  const tcOk = v => { if (!/^[1-9][0-9]{10}$/.test(v)) return false; const d = [...v].map(Number); return ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) %% 10 === d[9] && d.slice(0, 10).reduce((a, x) => a + x, 0) %% 10 === d[10]; };
  const vknOk = v => { if (!/^[0-9]{10}$/.test(v)) return false; const d = [...v].map(Number); let s = 0; for (let i = 0; i < 9; i++) { const t = (d[i] + 9 - i) %% 10; let q = (t * Math.pow(2, 9 - i)) %% 9; if (t !== 0 && q === 0) q = 9; s += q; } return (10 - (s %% 10)) %% 10 === d[9]; };
  const INVX = __INVX__;
  const UL = (() => { if (LANG !== 'en') return LANG; let l = new URLSearchParams(location.search).get('l') || '';
    try { const r = document.referrer && new URL(document.referrer); if (!l && r && r.origin === location.origin) { const m = r.pathname.match(/^\/(de|ru|fr|es|it|el|en)\//); if (m) l = m[1]; } } catch (e) {}
    try { if (l) sessionStorage.setItem('invlang', l); else l = sessionStorage.getItem('invlang') || ''; } catch (e) {}
    return INVX[l] ? l : 'en'; })();
  if (INVX[UL]) { const X = INVX[UL], fs = $('inv-fs'); T.inv = X.err; fs.lang = UL;
    fs.querySelector('legend').textContent = X.h; fs.querySelector('.memnote').textContent = X.note; fs.querySelector('.invr summary span').textContent = X.rq;
    fs.querySelector('.invr ul').innerHTML = X.rule.map(r => '<li>' + r + '</li>').join(''); fs.querySelector('.invt').setAttribute('aria-label', X.h);
    fs.querySelectorAll('.invb').forEach(b => { b.textContent = X[b.dataset.t]; });
    [['name','name'],['tckn','tckn'],['title','title'],['vkn','vkn'],['office','office'],['addr','addr'],['city','city'],['dist','dist'],['country','country']].forEach(([id, k]) => { const lb = fs.querySelector('label[for=i-' + id + ']'); if (lb) lb.textContent = X[k]; });
    $('h-i_name').textContent = X.name_h; $('i-foreign').nextElementSibling.textContent = X.foreign; }
  const CC = 'TR AF AX AL DZ AS AD AO AI AQ AG AR AM AW AU AT AZ BS BH BD BB BY BE BZ BJ BM BT BO BQ BA BW BV BR IO BN BG BF BI CV KH CM CA KY CF TD CL CN CX CC CO KM CG CD CK CR CI HR CU CW CY CZ DK DJ DM DO EC EG SV GQ ER EE SZ ET FK FO FJ FI FR GF PF TF GA GM GE DE GH GI GR GL GD GP GU GT GG GN GW GY HT HM VA HN HK HU IS IN ID IR IQ IE IM IL IT JM JP JE JO KZ KE KI KP KR XK KW KG LA LV LB LS LR LY LI LT LU MO MG MW MY MV ML MT MH MQ MR MU YT MX FM MD MC MN ME MS MA MZ MM NA NR NP NL NC NZ NI NE NG NU NF MK MP NO OM PK PW PS PA PG PY PE PH PN PL PT PR QA RE RO RU RW BL SH KN LC MF PM VC WS SM ST SA SN RS SC SL SG SX SK SI SB SO ZA GS SS ES LK SD SR SJ SE CH SY TW TJ TZ TH TL TG TK TO TT TN TM TC TV UG UA AE GB US UM UY UZ VU VE VN VG VI WF EH YE ZM ZW'.split(' ');
  const dn = l => { try { return new Intl.DisplayNames([l], {type: 'region'}); } catch (e) { return null; } };
  const DNL = dn(UL), DNT = dn('tr');
  const cName = (d, c) => { try { return (d && d.of(c)) || c; } catch (e) { return c; } };
  (() => { const sel = $('i-country'), rest = CC.slice(1).map(c => [c, cName(DNL, c)]).sort((a, b) => a[1].localeCompare(b[1], UL));
    sel.options[0].textContent = cName(DNL, 'TR'); rest.forEach(([c, n]) => { const o = document.createElement('option'); o.value = c; o.textContent = n; sel.appendChild(o); }); sel.value = 'TR'; })();
  const setInvT = t => { INVT = t; document.querySelectorAll('.invb').forEach(b => b.setAttribute('aria-checked', String(b.dataset.t === t))); document.querySelectorAll('[data-inv]').forEach(el => { el.hidden = el.dataset.inv !== t; }); };
  document.querySelectorAll('.invb').forEach(b => b.addEventListener('click', () => setInvT(b.dataset.t)));
  let INVN = false; $('i-name').addEventListener('input', () => { INVN = true; }); $('f-name').addEventListener('input', () => { if (!INVN) $('i-name').value = $('f-name').value; });
  ['i-tckn', 'i-vkn'].forEach(id => $(id).addEventListener('input', e => { e.target.value = e.target.value.replace(/\\D/g, '').slice(0, 11); }));
  $('i-foreign').addEventListener('change', e => { $('i-tckn').disabled = e.target.checked; if (e.target.checked) { $('i-tckn').value = ''; imsg('i_tckn', ''); } });
  const imsg = (k, msg) => { const el = $(k.replace('_', '-')); if (el) el.setAttribute('aria-invalid', !!msg); const m = $('m-' + k); if (m) m.textContent = msg || ''; };
  ['i-name','i-tckn','i-title','i-vkn','i-office','i-addr','i-city','i-dist'].forEach(id => $(id).addEventListener('input', () => imsg(id.replace('-', '_'), '')));
  const invData = fallbackName => {
    const g = id => $(id).value.trim();
    const v = {type: INVT, address: g('i-addr'), district: g('i-dist'), city: g('i-city'), country: $('i-country').value === 'TR' ? 'Türkiye' : cName(DNT, $('i-country').value), countryCode: $('i-country').value};
    if (INVT === 'ind') { v.name = g('i-name') || fallbackName || ''; v.foreign = $('i-foreign').checked; v.tckn = v.foreign ? '' : g('i-tckn'); }
    else { v.title = g('i-title'); v.vkn = g('i-vkn'); v.office = g('i-office'); }
    return v;
  };
  const invErrs = v => {
    const e = {}, E = T.inv;
    if (v.type === 'ind') { if ((v.name || '').length < 3) e.i_name = E.name; if (!v.foreign && !tcOk(v.tckn)) e.i_tckn = E.tckn; }
    else { if (v.title.length < 2) e.i_title = E.title; if (!(vknOk(v.vkn) || tcOk(v.vkn))) e.i_vkn = E.vkn; if (v.office.length < 2) e.i_office = E.office; }
    if (v.address.length < 8) e.i_addr = E.addr; if (v.countryCode === 'TR' && v.district.length < 2) e.i_dist = E.dist; if (v.city.length < 2) e.i_city = E.city; if (v.country.length < 2) e.i_country = E.country;
    return e;
  };
  const showInvErrs = e => { ['i_name','i_tckn','i_title','i_vkn','i_office','i_addr','i_dist','i_city','i_country'].forEach(k => imsg(k, e[k])); const f = Object.keys(e)[0]; if (f) { $(f.replace('_', '-')).focus(); return true; } return false; };
  const partnerErrs = payer => {
    const e = {}; if (!PAIR || LOCK) return e; const v = partner();
    if (!BT && v.name.length < 3) e.p_name = T.pt.err.p_name;
    if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v.email)) e.p_email = T.pt.err.p_email; else if (payer && v.email.toLowerCase() === payer.toLowerCase()) e.p_email = T.pt.err.p_same;
    if (!BT && v.phone.replace(/\\D/g, '').length < 7) e.p_phone = T.pt.err.p_phone;
    return e;
  };
  const showPErrs = e => { ['p_name', 'p_email', 'p_phone'].forEach(k => pmsg(k, e[k])); const f = Object.keys(e)[0]; if (f) { $(f.replace('_', '-')).focus(); return true; } return false; };
  let MINOR = false;
  const gcSet = (on, child) => { MINOR = on; $('gc-fs').hidden = !on; $('gc-t').textContent = T.gc.ok.replace('{n}', child ? ' (' + child + ')' : ''); };
  const gmsg = (k, msg) => { const id = {gc_name:'gc-name', g_name:'dg-name', g_relation:'dg-rel', g_phone:'dg-phone', g_email:'dg-email', gc_ok:'gc-ok'}[k]; if ($(id)) $(id).setAttribute('aria-invalid', !!msg); if ($('m-' + k)) $('m-' + k).textContent = msg || ''; };
  ['gc-name', 'dg-name', 'dg-phone', 'dg-email'].forEach(id => $(id).addEventListener('input', () => gmsg({'gc-name':'gc_name','dg-name':'g_name','dg-phone':'g_phone','dg-email':'g_email'}[id], '')));
  $('dg-rel').addEventListener('change', () => gmsg('g_relation', '')); $('gc-ok').addEventListener('change', () => gmsg('gc_ok', ''));
  const gcData = () => {
    if (!MINOR) return {};
    if (APP) return {guardianConsent: $('gc-ok').checked, guardianName: $('gc-name').value.trim()};
    const g = {name: $('dg-name').value.trim(), relation: $('dg-rel').value, phone: $('dg-phone').value.trim(), email: $('dg-email').value.trim()};
    return {minor: true, guardian: g, guardianConsent: $('gc-ok').checked, guardianName: g.name};
  };
  const gcErrs = () => {
    const e = {}; if (!MINOR) return e; const d = gcData();
    if (APP) { if (d.guardianName.length < 3) e.gc_name = T.gc.err.gc_name; }
    else {
      if (d.guardian.name.length < 3) e.g_name = T.gc.err.g_name;
      if (!d.guardian.relation) e.g_relation = T.gc.err.g_relation;
      if (d.guardian.phone.replace(/\\D/g, '').length < 7) e.g_phone = T.gc.err.g_phone;
      if (d.guardian.email && !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(d.guardian.email)) e.g_email = T.gc.err.g_email;
    }
    if (!d.guardianConsent) e.gc_ok = T.gc.err.gc_ok;
    return e;
  };
  const showGcErrs = e => { ['gc_name', 'g_name', 'g_relation', 'g_phone', 'g_email', 'gc_ok'].forEach(k => gmsg(k, e[k])); const f = Object.keys(e)[0]; if (f) { const id = {gc_name:'gc-name', g_name:'dg-name', g_relation:'dg-rel', g_phone:'dg-phone', g_email:'dg-email', gc_ok:'gc-ok'}[f]; $(id).focus(); return true; } return false; };
  const gcServer = err => { if (err === 'g_consent') return showGcErrs({gc_ok: T.gc.err.gc_ok}); if (err && err.startsWith('g_')) return showGcErrs({[err]: T.gc.err[err]}); return false; };
  const codeFail = reason => { clearCode(); $('d-row').hidden = false; dmsg(T.dc.e[reason] || T.dc.e.invalid); $('d-in').focus(); };
  const gate = (prog) => {
    const CT = prog && prog.type === 'uyelik' ? 'uyelik' : prog && prog.type === 'kamp' ? 'kamp' : 'atolye';
    $('ctbox').innerHTML = $('ct-' + CT).innerHTML;
    const boxes = [$('b-consent'), $('f-consent')];
    boxes.forEach(c => { c.disabled = true; c.checked = false; });
    const check = () => {
      const b = $('ctbox');
      if (!READ && b.scrollTop + b.clientHeight >= b.scrollHeight - 12) {
        READ = true; boxes.forEach(c => c.disabled = false);
        $('ct-state').textContent = T.ct_done; $('ct-state').classList.add('ok');
      }
    };
    $('ctbox').addEventListener('scroll', check); check();
  };
  if (BT) {
    (async () => {
      let d = null;
      try { const r = await fetch('/api/application?b=' + encodeURIComponent(BT)); if (r.ok) d = await r.json(); } catch {}
      if (!d) { $('pay-empty').hidden = false; $('empty-msg').textContent = T.badlink; return; }
      APP = d;
      const prog = CAT.find(c => c.id === d.programId) || {};
      $('pay-wrap').hidden = false;
      $('s-title').textContent = (d.title && d.title[LANG]) || prog.t || '';
      $('s-date').textContent = (d.date && d.date[LANG]) || prog.d || '';
      const amt = typeof d.price === 'number' ? fmt(d.price, d.currency) : ((d.priceText && d.priceText[LANG]) || '');
      $('s-total').textContent = amt; refundLine(prog);
      if (typeof d.price === 'number' && d.net) $('s-vat').textContent = T.vat.replace('{net}', fmt(d.net, d.currency)).replace('{r}', d.vat).replace('{v}', fmt(d.price - d.net, d.currency));
      $('b-hello').textContent = T.hello.replace('{n}', d.name.split(' ')[0]);
      window.HELLO_NAME = d.name; if (!$('i-name').value) $('i-name').value = d.name;
      if (typeof d.price === 'number' && d.price > 0 && ['approved'].includes(d.status)) { initCode({id: d.programId}, d.price, d.currency, d.net ? d.vat : null); initPair(prog, d.pairSplit); }
      if (d.minor && d.status === 'approved') { gcSet(true, d.name); $('gc-name').value = d.guardianName || ''; }
      $('b-hello').hidden = false; $('bank').hidden = false; legal($('b-consent-t'), prog); gate(prog);
      if (d.iban) {
        $('b-name').textContent = d.ibanName; $('b-iban').textContent = d.iban.replace(/\\s+/g, '').replace(/(.{4})/g, '$1 ').trim();
        if (d.bank) $('b-bank').textContent = d.bank; else $('b-bank-row').hidden = true;
        $('b-ref').textContent = (d.desc || '') + ' – ' + d.id; $('b-amt').textContent = amt + ($('s-vat').textContent ? ' (' + T.vat_in + ')' : '');
      } else { document.querySelector('.ibanbox').hidden = true; $('b-done').hidden = true; document.querySelector('.bank .consent').hidden = true; $('b-state').hidden = false; $('b-state').textContent = T.noiban; }
      const setState = st => {
        if (st === 'payment_reported') { $('b-done').hidden = true; $('b-state').hidden = false; $('b-state').textContent = T.bank_reported; }
        if (st === 'paid') { $('b-done').hidden = true; document.querySelector('.ibanbox').hidden = true; document.querySelector('.bnote').hidden = true; document.querySelector('.qr').hidden = true; document.querySelector('.bank .consent').hidden = true; $('b-state').hidden = false; $('b-state').textContent = T.bank_paid; $('pay-form').hidden = true; $('card-h').hidden = true; }
      };
      setState(d.status);
      document.querySelectorAll('.copy').forEach(b => b.addEventListener('click', async () => {
        try { await navigator.clipboard.writeText($(b.dataset.copy).textContent.replace(/\\s+/g, b.dataset.copy === 'b-iban' ? '' : ' ')); b.textContent = T.copied; setTimeout(() => b.textContent = T.copy, 1600); } catch {}
      }));
      $('b-consent').addEventListener('change', () => { $('m-bconsent').textContent = ''; });
      $('b-done').addEventListener('click', async () => {
        if (!READ) { $('m-bconsent').textContent = T.ct_need; $('ctbox').focus(); return; }
        if (pairChoice()) return;
        if (showPErrs(partnerErrs())) return;
        if (showGcErrs(gcErrs())) return;
        const inv = invData(window.HELLO_NAME || '');
        if (showInvErrs(invErrs(inv))) return;
        if (!$('b-consent').checked) { $('m-bconsent').textContent = T.bconsent; $('b-consent').focus(); return; }
        $('b-done').disabled = true;
        try { const r = await fetch('/api/application', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({inv, b: BT, code: CODE || undefined, method: 'bank', consent: true, media: $('b-media').checked, pair: PAIR || undefined, split: (PAIR && SPLIT) || undefined, partner: partner(), ...gcData()})}); const j = await r.json(); if (j.error === 'pair_split') { $('b-done').disabled = false; showAlert(T.pt.psplit); return; } if (j.error && j.error.startsWith('inv_')) { $('b-done').disabled = false; const k = j.error.slice(4); showInvErrs({['i_' + k]: T.inv[k]}); return; } if (gcServer(j.error)) { $('b-done').disabled = false; return; } if (j.error === 'code') { $('b-done').disabled = false; codeFail(j.reason); return; } if (j.error && j.error.startsWith('p_')) { $('b-done').disabled = false; showPErrs({[['p_same','p_noapp','p_pending','p_paid'].includes(j.error) ? 'p_email' : j.error]: T.pt.err[j.error]}); return; } if (j.error === 'pair') { $('b-done').disabled = false; $('m-bconsent').textContent = T.pt.err.pair; return; } setState(j.status || 'payment_reported'); }
        catch { $('b-done').disabled = false; }
      });
      if (d.card && d.status === 'approved' && typeof prog.price === 'number') {
        p = prog; $('you-fs').hidden = true; CARD();
        const setM = m => {
          METHOD = m; document.querySelectorAll('.pmb').forEach(b => b.setAttribute('aria-checked', String(b.dataset.m === m)));
          $('bank').hidden = m !== 'bank'; $('pay-form').hidden = m !== 'card'; $('inst-wrap').hidden = m !== 'card' || p.max < 2;
          if (m === 'card') $('pay-form').insertBefore($('ctwrap'), $('f-consent').closest('label')); else $('bank').insertBefore($('ctwrap'), $('b-consent').closest('label'));
          if (m === 'card') $('pay-form').insertBefore($('inv-fs'), $('free-note')); else $('bank').insertBefore($('inv-fs'), $('ctwrap'));
          showTotal();
        };
        $('paym').hidden = false; document.querySelectorAll('.pmb').forEach(b => b.addEventListener('click', () => setM(b.dataset.m))); setM('card');
      }
      else if (d.status === 'approved' && typeof d.price === 'number') { METHOD = 'bank'; $('bank').insertBefore($('inv-fs'), $('ctwrap')); $('pay-form').hidden = true; document.querySelector('.pay-sum .sec').hidden = true; showTotal(); }
      else { $('pay-form').hidden = true; document.querySelector('.pay-sum .sec').hidden = true; }
    })();
  } else if (!p) {
    $('pay-empty').hidden = false;
    if (anyP) $('wa-link').href = 'https://wa.me/905304808292?text=' + encodeURIComponent(LANG === 'tr' ? anyP.t + T.regmsg : "I'd like to register for " + anyP.t);
  } else {
    $('pay-wrap').hidden = false;
    $('s-title').textContent = p.t; $('s-date').textContent = p.d; $('s-total').textContent = fmt(p.price, p.cur);
    initCode(p, p.price, p.cur, null); initPair(p); $('pay-form').insertBefore($('pair-fs'), $('mem-fs'));
    refundLine(p);
    $('pay-form').insertBefore($('ctwrap'), $('f-consent').closest('label')); gate(p);
    CARD();
  }
  function CARD() {
    legal($('consent-t'), p); const form0 = $('pay-form');
    const MEM = p.type === 'uyelik';
    if (!MEM && !APP) { $('d-minor-w').hidden = false; $('gc-note').textContent = T.gc.note_d; $('gc-name-w').hidden = true; form0.insertBefore($('gc-fs'), $('f-consent').closest('label')); $('d-minor').addEventListener('change', () => { gcSet($('d-minor').checked, ''); $('dg-fields').hidden = !$('d-minor').checked; }); }
    if (MEM) { $('mem-fs').hidden = false; $('minor-p').hidden = true; $('mkt-t').innerHTML = T.mkt_m; $('m-minor').addEventListener('change', () => { $('m-guard-w').hidden = !$('m-minor').checked; }); }
    const tcOk = v => { if (!/^[1-9][0-9]{10}$/.test(v)) return false; const d = v.split('').map(Number); const o = d[0]+d[2]+d[4]+d[6]+d[8], e = d[1]+d[3]+d[5]+d[7]; return (o * 7 - e) %% 10 === d[9] && d.slice(0, 10).reduce((a, b) => a + b, 0) %% 10 === d[10]; };
    const idOk = v => /^[0-9]{11}$/.test(v) ? tcOk(v) : /^[A-Z0-9]{6,20}$/i.test(v);
    if (TOTAL == null) { BASE = TOTAL = p.price; CUR = p.cur; }
    $('paybtn').textContent = LANG === 'tr' ? fmt(TOTAL, CUR) + ' ' + T.pay : T.pay + ' ' + fmt(TOTAL, CUR);
    if (p.max > 1) {
      $('inst-wrap').hidden = false;
      const lab = () => Array.from({length: p.max}, (_, i) => i + 1).map(n => { const r = RATE(n); return `<option value="${n}">${n === 1 ? T.pm.o1 : T.pm.on.replace('{n}', n) + ' · ' + (r ? T.pm.plus.replace('{r}', r) : T.pm.free)}</option>`; }).join('');
      const cur = instN(); $('inst').innerHTML = lab(); $('inst').value = String(Math.min(cur, p.max));
      if (!$('inst').dataset.b) { $('inst').dataset.b = 1; $('inst').addEventListener('change', showTotal); }
    }
    const digits = s => s.replace(/\\D/g, '');
    $('c-no').addEventListener('input', e => { e.target.value = digits(e.target.value).slice(0, 19).replace(/(.{4})/g, '$1 ').trim(); });
    $('c-exp').addEventListener('input', e => { let d = digits(e.target.value).slice(0, 4); if (d.length > 2) d = d.slice(0, 2) + '/' + d.slice(2); e.target.value = d; });
    $('c-cvv').addEventListener('input', e => { e.target.value = digits(e.target.value).slice(0, 4); });
    const luhn = n => { let s = 0, alt = false; for (let i = n.length - 1; i >= 0; i--) { let d = +n[i]; if (alt) { d *= 2; if (d > 9) d -= 9; } s += d; alt = !alt; } return s %% 10 === 0; };
    const fields = {name:'f-name', email:'f-email', phone:'f-phone', idno:'m-idno-i', address:'m-addr-i', guardian:'m-guard-i', holder:'c-holder', cardno:'c-no', exp:'c-exp', cvv:'c-cvv'};
    const setErr = (k, msg) => { const el = $(fields[k] || 'f-consent'); if (el) el.setAttribute('aria-invalid', !!msg); $('m-' + k).textContent = msg || ''; };
    Object.entries(fields).forEach(([k, id]) => $(id).addEventListener('input', () => setErr(k, '')));
    $('f-consent').addEventListener('change', () => setErr('consent', ''));
    const showAlert = msg => { const a = $('alert'); a.textContent = msg; a.hidden = !msg; if (msg) a.scrollIntoView({block:'center', behavior:'smooth'}); };
    const form = $('pay-form'), btn = $('paybtn');
    form.addEventListener('submit', async e => {
      e.preventDefault(); showAlert('');
      const v = {name:$('f-name').value.trim(), email:$('f-email').value.trim(), phone:$('f-phone').value.trim(), holder:$('c-holder').value.trim(),
        cardno:digits($('c-no').value), exp:$('c-exp').value.trim(), cvv:$('c-cvv').value.trim()};
      const errs = {};
      if (!APP) {
      if (v.name.length < 3) errs.name = T.err.name;
      if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v.email)) errs.email = T.err.email;
      if (digits(v.phone).length < 7) errs.phone = T.err.phone;
      }
      const mem = MEM ? {idno: $('m-idno-i').value.replace(/\\s+/g, '').toUpperCase(), address: $('m-addr-i').value.trim(), minor: $('m-minor').checked, guardian: $('m-guard-i').value.trim()} : null;
      if (MEM) { if (!idOk(mem.idno)) errs.idno = T.err.idno; if (mem.address.length < 10) errs.address = T.err.address; if (mem.minor && mem.guardian.length < 3) errs.guardian = T.err.guardian; }
      const FREE = FINAL() === 0;
      if (!FREE) {
      if (v.holder.length < 3) errs.holder = T.err.holder;
      if (v.cardno.length < 13 || v.cardno.length > 19 || !luhn(v.cardno)) errs.cardno = T.err.cardno;
      const m = /^(\\d{2})\\/(\\d{2})$/.exec(v.exp);
      if (!m || +m[1] < 1 || +m[1] > 12) errs.exp = T.err.exp;
      else { const now = new Date(), y = 2000 + +m[2]; if (y < now.getFullYear() || (y === now.getFullYear() && +m[1] < now.getMonth() + 1)) errs.exp = T.err.expired; }
      if (!/^\\d{3,4}$/.test(v.cvv)) errs.cvv = T.err.cvv;
      }
      if (!READ) errs.consent = T.ct_need; else if (!$('f-consent').checked) errs.consent = T.err.consent;
      if (pairChoice()) return;
      const perr = partnerErrs(APP ? '' : v.email);
      ['name','email','phone','idno','address','guardian','holder','cardno','exp','cvv','consent'].forEach(k => setErr(k, errs[k]));
      const first = Object.keys(errs)[0];
      if (first && ['name','email','phone','idno','address','guardian'].includes(first)) { $(fields[first]).focus(); showPErrs(perr); return; }
      if (showPErrs(perr)) return;
      if (showGcErrs(gcErrs())) return;
      const inv = invData(APP ? (window.HELLO_NAME || '') : v.name);
      if (showInvErrs(invErrs(inv))) return;
      if (first) { ($(fields[first]) || $('f-consent')).focus(); return; }
      btn.disabled = true; btn.textContent = T.paying;
      try {
        // Kart bilgileri bu isteğe EKLENMEZ; yalnızca kişi ve program bilgisi gider.
        const r = await fetch('/api/pay-start', {method:'POST', headers:{'Content-Type':'application/json'},
          body: JSON.stringify({inv, b: BT || undefined, program:p.id, name:v.name, email:v.email, phone:v.phone, lang:LANG, consent:true, marketing:$('f-mkt').checked, media:$('f-media').checked, installment:+($('inst').value || 1), code: CODE || undefined, member: mem || undefined, pair: PAIR || undefined, split: (PAIR && SPLIT) || undefined, partner: partner(), ...gcData()})});
        const d = await r.json().catch(() => ({error: r.status === 404 ? 'not_configured' : 'gateway'}));
        if (d.error === 'code') { btn.disabled = false; codeFail(d.reason); showTotal(); return; }
        if (d.error && d.error.startsWith('p_')) { btn.disabled = false; showTotal(); showPErrs({[['p_same','p_noapp','p_pending','p_paid'].includes(d.error) ? 'p_email' : d.error]: T.pt.err[d.error]}); return; }
        if (d.error === 'pair') { btn.disabled = false; showTotal(); showAlert(T.pt.err.pair); return; }
        if (d.error === 'pair_split') { btn.disabled = false; showTotal(); showAlert(T.pt.psplit); return; }
        if (gcServer(d.error)) { btn.disabled = false; showTotal(); return; }
        if (r.ok && d.free && d.redirect) { location.href = d.redirect; return; }
        if (d.error && d.error.startsWith('inv_')) { btn.disabled = false; showTotal(); const k = d.error.slice(4); showInvErrs({['i_' + k]: T.inv[k]}); return; }
        if (!r.ok || !d.sessionId) throw new Error(d.error || 'gateway');
        // Kart bilgileri doğrudan Tosla'ya gönderilir.
        const f = document.createElement('form'); f.method = 'POST'; f.action = d.gateway; f.style.display = 'none';
        const add = (n, val) => { const i = document.createElement('input'); i.type = 'hidden'; i.name = n; i.value = val; f.appendChild(i); };
        add('ThreeDSessionId', d.sessionId); add('CardHolderName', v.holder); add('CardNo', v.cardno); add('ExpireDate', v.exp); add('Cvv', v.cvv);
        document.body.appendChild(f); f.submit();
      } catch (err) {
        const k = err && err.message in T.err ? err.message : (err instanceof TypeError ? 'network' : 'gateway');
        showAlert(T.err[k]); btn.disabled = false; showTotal();
      }
    });
    addEventListener('pageshow', ev => { if (ev.persisted) { btn.disabled = false; showTotal(); } });
  }
}
</script>''' % (json.dumps(cat, ensure_ascii=False), json.dumps(dict(vat=x['vat'], vat_in=x['vat_in'], ct_need=x['ct_need'], ct_done=x['ct_done'], hello=x['hello'], copy=x['copy'], copied=x['copied'], bank_reported=x['bank_reported'], bank_paid=x['bank_paid'], badlink=x['badlink'], noiban=x['noiban'], bconsent=x['bconsent'], err=x['err'], pay=x['pay'], paying=x['paying'], free_btn=x['free_btn'], single=x['single'], x=x['x'], regmsg=x['regmsg'], consent=x['consent'].format(p=root, c='{c}', cn='{cn}'), cn=x['cn'], refund_ok=x['refund_ok'], refund_no=x['refund_no'], pm=dict(bank_disc=x['bank_disc'], inst_fee=x['inst_fee'], inst_line=x['inst_line'], o1=x['inst_opt1'], on=x['inst_optn'], free=x['inst_free'], plus=x['inst_plus']), gc=dict(ok=x['gc_ok'], note_d=x['gc_note_d'], err=x['gc_err']), inv=x['inv']['err'], pt=dict(each=x['pt_each'], err=x['pt_err'], note_app=x['pt_note_app'], email_app=x['pt_email_app'], split_s=x['pt_split_s'], note_split=x['pt_note_split'], locked=x['pt_locked'], choose=x['pt_choose'], choose_who=x['pt_choose_who'], psplit=x['pt_psplit']), dc=x['dc'], consent_m=x['consent_m'].format(p=root), mkt_m=x['mkt_m']), ensure_ascii=False), lang)
    return shell(lang, prefix, lang_href, x['title'], CSS, body, js, noindex=True)


A = {
 'tr': dict(title='Başvuru — NO Tiyatro', kick='International Stage Lab.', h1='Başvuru formu',
   lede='Başvurunuzu inceleyip en kısa sürede size dönüş yapacağız. Başvurunuz onaylanınca ödeme bağlantınız e-posta ve WhatsApp ile gelecek.',
   who='Bu formu kim dolduruyor?', who_self='Katılımcının kendisiyim', who_g='Katılımcının velisi / yasal temsilcisiyim',
   psec='Katılımcı bilgileri', psec_g='Aşağıdaki alanlara katılımcının (çocuğunuzun) bilgilerini yazın. Sizin bilgilerinizi bir sonraki bölümde alacağız.',
   gsec='Veli / yasal temsilci bilgileri', gsec_note='Katılımcı programın başladığı tarihte 18 yaşından küçük olacak. Başvuruyla ilgili tüm yazışmaları ve ödeme bağlantısını veliye göndeririz; katılım sözleşmesini ödeme aşamasında veli onaylar.', gsec_self='18 yaşından küçük olduğunuz için velinizin bilgileri gerekiyor. Ödeme bağlantısı velinizin e-postasına gider ve sözleşmeyi veliniz onaylar.',
   g_name='Velinin adı soyadı', g_rel='Yakınlığı', g_rels=[('anne','Anne'),('baba','Baba'),('vasi','Yasal vasi'),('diger','Diğer yasal temsilci')], g_phone='Velinin telefonu (WhatsApp)', g_email='Velinin e-postası',
   kvkk_g='Katılımcının velisi / yasal temsilcisi olarak (ya da velimin bilgisi ve onayıyla) kişisel verilerin <a href="{r}yasal/kvkk/" target="_blank">KVKK Aydınlatma Metni</a> kapsamında başvurunun değerlendirilmesi için işlenmesini kabul ediyorum.',
   prog='Başvurmak istediğiniz programlar', prog_hint='Birden fazla program seçebilirsiniz; her biri ayrı değerlendirilir.', name='Ad soyad', birth='Doğum tarihi', email='E-posta', phone='Telefon (WhatsApp)', ig='Instagram kullanıcı adı', opt='isteğe bağlı', city='Yaşadığı şehir',
   eng='İngilizce seviyesi', student='Aktif öğrenci mi?', yes='Evet', no='Hayır', school='Okuduğu ya da mezun olduğu okul / bölüm', last='Katıldığı eğitim programları veya atölyeler', cv='CV', cv_hint='PDF ya da Word, en fazla 4 MB.', cv_btn='Dosya seç', cv_none='Dosya seçilmedi', cv_up='Yükleniyor…', cv_ok='Yüklendi', cv_rm='Kaldır', why='Bu programa neden katılmak istiyor?', track='Kampta hangi atölyeye katılmak istiyorsunuz?', track_hint='Oyunculuk, yönetmenlik ve yazarlık atölyeleri kampta aynı anda yürür. Her katılımcı yalnızca bir atölyeye katılır; kamp boyunca seçtiğiniz atölyede çalışırsınız.',
   kvkk='Kişisel verilerimin <a href="{r}yasal/kvkk/" target="_blank">KVKK Aydınlatma Metni</a> kapsamında başvurumun değerlendirilmesi için işlenmesini kabul ediyorum.',
   mkt='<b>İsteğe bağlı:</b> Gelecekteki atölye ve kamplar hakkında bilgilendirme almak istiyorum.', wa='Başvurumun ve ödememin durumuyla ilgili bildirimleri WhatsApp’tan da almak istiyorum.', hon='Size nasıl hitap edelim?', hon_m='Bey', hon_f='Hanım', hon_n='Yalnızca adımla', g_hon='Veliye nasıl hitap edelim?', send='Başvuruyu gönder', sending='Gönderiliyor…',
   ok_h='Başvurunuz bize ulaştı.', ok_p='Teşekkür ederiz! Başvurunuzu inceleyip en kısa sürede e-posta ve WhatsApp üzerinden dönüş yapacağız.', dup_s='daha önce başvuru yapılmış',
   dup_h='Bu programa daha önce başvuru yapılmış.', dup_p='Aynı programa ikinci kez başvuru alınmıyor. Önceki başvuru ({id}) kayıtlı; sonucunu e-posta ve WhatsApp ile bildireceğiz. Başka bir programa başvurmak isterseniz formu yeniden doldurabilirsiniz.',
   fallback='Başvuru sistemine şu an ulaşılamıyor. Başvurunuzu bu formdan da yapabilirsiniz:', fallback_btn='Başvuru formunu aç', home='Ana sayfa',
   levels=['A1 (Başlangıç)','A2 (Temel)','B1 (Orta)','B2 (Orta üstü)','C1 (İleri)','C2 (Anadile yakın)'],
   err=dict(full='Seçtiğiniz programlardan birinin kontenjanı doldu. Lütfen seçiminizi güncelleyin.', full_tag='Kontenjan doldu', few_tag='Son yerler', cv_type='Lütfen PDF ya da Word dosyası yükleyin.', cv_big='Dosya 4 MB’tan büyük olamaz.', cv_fail='CV yüklenemedi, lütfen tekrar deneyin.', program='En az bir program seçin.', g_name='Velinin adını ve soyadını yazın.', g_relation='Yakınlık derecesini seçin.', g_phone='Velinin telefon numarasını yazın.', g_email='Velinin geçerli e-posta adresini yazın.', who='Formu kimin doldurduğunu seçin.', name='Katılımcının adını ve soyadını yazın.', birth='Doğum tarihini seçin.', email='Geçerli bir e-posta adresi yazın.', phone='Telefon numarasını yazın.', city='Şehri yazın.', english='İngilizce seviyesini seçin.', student='Bir seçenek işaretleyin.', school='Okulu ya da bölümü yazın.', why='Birkaç cümleyle neden katılmak istediğini anlatın.', track='Kampta katılmak istediğiniz atölyeyi seçin.', kvkk='Devam etmek için KVKK onayı gerekiyor.', gateway='Bir sorun oluştu. Lütfen tekrar deneyin.')),
 'en': dict(title='Application — NO Tiyatro', kick='International Stage Lab.', h1='Application form',
   lede='We will review your application and get back to you as soon as possible. Once approved, your payment link will arrive by email and WhatsApp.',
   who='Who is filling in this form?', who_self='I am the participant', who_g='I am the participant’s parent / legal guardian',
   psec='Participant details', psec_g='Enter the participant’s (your child’s) details below. We will ask for your details in the next section.',
   gsec='Parent / legal guardian details', gsec_note='The participant will be under 18 on the programme start date. We send all correspondence and the payment link to the parent or guardian, who accepts the participation agreement at the payment step.', gsec_self='As you are under 18, we need your parent or guardian’s details. The payment link goes to their email and they accept the agreement.',
   g_name='Parent / guardian full name', g_rel='Relationship', g_rels=[('anne','Mother'),('baba','Father'),('vasi','Legal guardian'),('diger','Other legal representative')], g_phone='Parent / guardian phone (WhatsApp)', g_email='Parent / guardian email',
   kvkk_g='As the participant’s parent / legal guardian (or with my guardian’s knowledge and consent), I agree to the personal data being processed to assess this application, as described in the <a href="{r}en/legal/kvkk/" target="_blank">Privacy Notice (KVKK)</a>.',
   prog='Programmes you are applying for', prog_hint='You can choose more than one; each is reviewed separately.', name='Full name', birth='Date of birth', email='Email', phone='Phone (WhatsApp)', ig='Instagram username', opt='optional', city='City you live in',
   eng='Your English level', student='Are you currently a student?', yes='Yes', no='No', school='School / department you attend or graduated from', last='Training programmes or workshops you have attended', cv='CV', cv_hint='PDF or Word, up to 4 MB.', cv_btn='Choose file', cv_none='No file chosen', cv_up='Uploading…', cv_ok='Uploaded', cv_rm='Remove', why='Why do you want to join this programme?', track='Which workshop would you like to join at the camp?', track_hint='Acting, directing and playwriting workshops run at the same time at the camp. Each participant joins one workshop only and works in it for the whole camp.',
   kvkk='I agree to my personal data being processed to assess my application, as described in the <a href="{r}en/legal/kvkk/" target="_blank">Privacy Notice (KVKK)</a>.',
   mkt='<b>Optional:</b> I would like to receive information about future workshops and camps.', wa='I would also like to receive updates about my application and payment on WhatsApp.', hon='How should we address you?', hon_m='Mr', hon_f='Ms', hon_n='Just my name', g_hon='How should we address the parent or guardian?', send='Submit application', sending='Sending…',
   ok_h='We have received your application.', ok_p='Thank you, {n}! We will review your application and get back to you by email and WhatsApp soon.', dup_s='already applied',
   dup_h='You have already applied for this programme.', dup_p='We do not accept a second application for the same programme. Your earlier application ({id}) is on file, and we will let you know the outcome by email and WhatsApp. To apply for a different programme, you can fill in the form again.',
   fallback='The application system cannot be reached right now. You can also apply using this form:', fallback_btn='Open the application form', home='Home',
   levels=['A1 (Beginner)','A2 (Elementary)','B1 (Intermediate)','B2 (Upper intermediate)','C1 (Advanced)','C2 (Near native)'],
   err=dict(full='One of the programmes you selected is now full. Please update your selection.', full_tag='Fully booked', few_tag='Last places', cv_type='Please upload a PDF or Word file.', cv_big='The file must be 4 MB or smaller.', cv_fail='The CV could not be uploaded. Please try again.', program='Please choose at least one programme.', g_name='Enter the parent / guardian’s full name.', g_relation='Select the relationship.', g_phone='Enter the parent / guardian’s phone number.', g_email='Enter a valid email for the parent / guardian.', who='Choose who is filling in the form.', name='Please enter your full name.', birth='Please select your date of birth.', email='Please enter a valid email address.', phone='Please enter your phone number.', city='Please enter your city.', english='Please select your English level.', student='Please choose an option.', school='Please enter your school or department.', why='Tell us in a few sentences why you want to join.', track='Please choose the workshop you would like to join at the camp.', kvkk='Please accept the privacy notice to continue.', gateway='Something went wrong. Please try again.')),
}
GFORM = 'https://docs.google.com/forms/d/14PzXPCxvlBrst-hDBj_JiiL5kZgiGx2zQC-7AHUgRWA/viewform'

def apply_page(lang):
    x = A[lang]; root = '../' if lang == 'tr' else '../../'
    lang_href = '../en/apply/' if lang == 'tr' else '../../basvuru/'
    progs = [p for p in CAT if p.get('open', True) and p.get('type') != 'uyelik']  # üyelik kartları başvurusuz, doğrudan satın alınır
    tracks = ''.join(f'<div class="fld full trackbox" data-for="{p["id"]}" hidden><span class="lbl2" id="l-tr-{p["id"]}">{x["track"]} <small>· {p["title"][lang]}</small></span><p class="hint">{x["track_hint"]}</p><div class="radios wrapr" role="radiogroup" aria-labelledby="l-tr-{p["id"]}" tabindex="-1" id="a-track">' + ''.join(f'<label><input type="radio" name="track-{p["id"]}" value="{t["id"]}"> {t[lang]}</label>' for t in p['tracks']) + '</div><div class="msg" id="m-track"></div></div>' for p in progs if p.get('tracks'))
    opts = ''.join(f'<label class="pchk"><input type="checkbox" name="prog" value="{p["id"]}" data-start="{p.get("start") or ""}"><span><b>{p["title"][lang]}</b><small>{p["date"][lang]}</small></span></label>' for p in progs)
    lv = ''.join(f'<option value="{l[:2]}">{l}</option>' for l in x['levels'])
    grel = ''.join(f'<option value="{k}">{v}</option>' for k, v in x['g_rels'])
    body = f"""<section class="band" aria-labelledby="h-ap">
  <div class="wrap">
    <p class="kick2">{x['kick']}</p>
    <h1 id="h-ap">{x['h1']}</h1>
    <p class="lede" style="margin:16px 0 30px">{x['lede']}</p>
    <div class="res" id="done" hidden></div>
    <form class="pay-form apform" id="apform" novalidate>
      <p class="pay-alert" id="alert" role="alert" hidden></p>
      <div class="fgrid">
        <div class="fld full"><span class="lbl2" id="l-prog">{x['prog']}</span><p class="hint">{x['prog_hint']}</p><div class="plist2" id="a-program" role="group" aria-labelledby="l-prog" tabindex="-1">{opts}</div><div class="msg" id="m-program"></div></div>{tracks}
        <div class="fld full whobox"><span class="lbl2" id="l-who">{x['who']}</span><div class="radios wrapr" role="radiogroup" aria-labelledby="l-who"><label><input type="radio" name="who" value="self"> {x['who_self']}</label><label><input type="radio" name="who" value="guardian"> {x['who_g']}</label></div><div class="msg" id="m-who"></div></div>
        <div class="fld full"><h2 class="fsec">{x['psec']}</h2><p class="hint" id="psec-g" hidden>{x['psec_g']}</p></div>
        <div class="fld full"><label for="a-name">{x['name']}</label><input id="a-name" autocomplete="name"><div class="msg" id="m-name"></div></div>
        <div class="fld full"><span class="lbl2" id="l-hon">{x['hon']} <small>({x['opt']})</small></span><div class="radios wrapr" role="radiogroup" aria-labelledby="l-hon"><label><input type="radio" name="hon" value="Hanım"> {x['hon_f']}</label><label><input type="radio" name="hon" value="Bey"> {x['hon_m']}</label><label><input type="radio" name="hon" value=""> {x['hon_n']}</label></div></div>
        <div class="fld half-m"><label for="a-birth">{x['birth']}</label><input id="a-birth" type="date" min="1940-01-01" max="2015-12-31"><div class="msg" id="m-birth"></div></div>
        <div class="fld half-m"><label for="a-city">{x['city']}</label><input id="a-city" autocomplete="address-level2"><div class="msg" id="m-city"></div></div>
        <div class="fld half-m"><label for="a-email">{x['email']} <small class="ifminor" hidden>({x['opt']})</small></label><input id="a-email" type="email" autocomplete="email" inputmode="email"><div class="msg" id="m-email"></div></div>
        <div class="fld half-m"><label for="a-phone">{x['phone']} <small class="ifminor" hidden>({x['opt']})</small></label><input id="a-phone" type="tel" autocomplete="tel" inputmode="tel"><div class="msg" id="m-phone"></div></div>
        <div class="fld half-m"><label for="a-ig">{x['ig']} <small>({x['opt']})</small></label><input id="a-ig" autocomplete="off" placeholder="@"></div>
        <div class="fld half-m"><label for="a-english">{x['eng']}</label><select id="a-english"><option value=""></option>{lv}</select><div class="msg" id="m-english"></div></div>
        <div class="fld full"><span class="lbl2" id="l-student">{x['student']}</span><div class="radios" role="radiogroup" aria-labelledby="l-student"><label><input type="radio" name="student" value="yes"> {x['yes']}</label><label><input type="radio" name="student" value="no"> {x['no']}</label></div><div class="msg" id="m-student"></div></div>
        <div class="fld full"><label for="a-school">{x['school']}</label><input id="a-school"><div class="msg" id="m-school"></div></div>
        <div class="fld full"><label for="a-last">{x['last']} <small>({x['opt']})</small></label><textarea id="a-last" rows="3"></textarea></div>
        <div class="fld full"><span class="lbl2">{x['cv']} <small>({x['opt']})</small></span><div class="cvbox"><label class="btn ghost cvbtn" for="a-cv">{x['cv_btn']}</label><input type="file" id="a-cv" accept=".pdf,.doc,.docx,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document" class="sr"><span id="cv-name" class="cvname">{x['cv_none']}</span><button type="button" id="cv-rm" class="copy" hidden>{x['cv_rm']}</button></div><p class="hint" style="margin-top:6px">{x['cv_hint']}</p><div class="msg" id="m-cv"></div></div>
        <div class="fld full"><label for="a-why">{x['why']}</label><textarea id="a-why" rows="5"></textarea><div class="msg" id="m-why"></div></div>
        <div class="fld full gsec" id="g-sec" hidden><h2 class="fsec">{x['gsec']}</h2><p class="hint" id="g-note">{x['gsec_note']}</p>
          <div class="fgrid">
            <div class="fld half-m"><label for="g-name">{x['g_name']}</label><input id="g-name" autocomplete="off" maxlength="100"><div class="msg" id="m-g_name"></div></div>
            <div class="fld full"><span class="lbl2" id="l-ghon">{x['g_hon']} <small>({x['opt']})</small></span><div class="radios wrapr" role="radiogroup" aria-labelledby="l-ghon"><label><input type="radio" name="ghon" value="Hanım"> {x['hon_f']}</label><label><input type="radio" name="ghon" value="Bey"> {x['hon_m']}</label><label><input type="radio" name="ghon" value=""> {x['hon_n']}</label></div></div>
            <div class="fld half-m"><label for="g-rel">{x['g_rel']}</label><select id="g-rel"><option value=""></option>{grel}</select><div class="msg" id="m-g_relation"></div></div>
            <div class="fld half-m"><label for="g-phone">{x['g_phone']}</label><input id="g-phone" type="tel" inputmode="tel" autocomplete="off" maxlength="25"><div class="msg" id="m-g_phone"></div></div>
            <div class="fld half-m"><label for="g-email">{x['g_email']}</label><input id="g-email" type="email" inputmode="email" autocomplete="off" maxlength="120"><div class="msg" id="m-g_email"></div></div>
          </div>
        </div>
        <input type="text" id="a-website" name="no_fill_hp" tabindex="-1" autocomplete="new-password" data-lpignore="true" data-1p-ignore style="position:absolute;left:-9999px" aria-hidden="true">
      </div>
      <label class="consent" style="margin-top:18px"><input type="checkbox" id="a-kvkk"><span id="kvkk-t" data-g="{x['kvkk_g'].format(r=root).replace('"','&quot;')}">{x['kvkk'].format(r=root)}</span></label>
      <div class="msg" id="m-kvkk" style="color:var(--red);font-weight:700;font-size:13px;margin:-12px 0 14px"></div>
      <label class="consent"><input type="checkbox" id="a-wa" checked><span>{x['wa']}</span></label>
      <label class="consent"><input type="checkbox" id="a-mkt"><span>{x['mkt']}</span></label>
      <button class="btn paybtn" id="a-send" type="submit">{x['send']}</button>
    </form>
  </div>
</section>"""
    js = """<script>
{
  const X = %s, LANG = '%s', GFORM = '%s';
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const pre = new URLSearchParams(location.search).get('p');
  document.querySelectorAll('input[name=prog]').forEach(c => { if (c.value === pre) c.checked = true; });
  fetch('/api/status').then(r => r.ok ? r.json() : {}).then(st => document.querySelectorAll('input[name=prog]').forEach(c => {
    const v = (st[c.value] || {}).state; if (v !== 'full' && v !== 'closed' && v !== 'few') return;
    const sm = c.closest('.pchk').querySelector('small'); const t = document.createElement('em'); t.className = 'ptag ' + v;
    t.textContent = v === 'few' ? X.err.few_tag : X.err.full_tag; sm.after(t);
    if (v !== 'few') { c.checked = false; c.disabled = true; c.closest('.pchk').classList.add('off'); }
  })).catch(() => {});
  const T0 = Date.now();
  const KV0 = $('kvkk-t').innerHTML, KVG = $('kvkk-t').dataset.g;
  const ageAt = (b, d) => { const m = /^(\\d{4})-(\\d{2})-(\\d{2})$/.exec(b || ''); if (!m) return null; const t = d ? new Date(d + 'T12:00:00Z') : new Date(); let a = t.getUTCFullYear() - +m[1]; if (t.getUTCMonth() + 1 < +m[2] || (t.getUTCMonth() + 1 === +m[2] && t.getUTCDate() < +m[3])) a--; return a; };
  const who = () => (document.querySelector('input[name=who]:checked') || {}).value || '';
  const isMinor = () => { const st = [...document.querySelectorAll('input[name=prog]:checked')].map(c => c.dataset.start).filter(Boolean).sort()[0]; const a = ageAt($('a-birth').value, st); return a !== null && a < 18; };
  const syncMinor = () => {
    const m = isMinor(), g = who() === 'guardian';
    $('psec-g').hidden = !g; $('g-sec').hidden = !m;
    $('g-note').textContent = g ? X.gsec_note : X.gsec_self;
    document.querySelectorAll('.ifminor').forEach(e => e.hidden = !m);
    $('kvkk-t').innerHTML = m ? KVG : KV0;
  };
  $('a-birth').addEventListener('change', syncMinor); $('a-birth').addEventListener('input', syncMinor);
  document.querySelectorAll('input[name=who]').forEach(r => r.addEventListener('change', () => { setErr('who', ''); syncMinor(); }));
  document.querySelectorAll('input[name=prog]').forEach(c => c.addEventListener('change', syncMinor));
  ['g-name','g-rel','g-phone','g-email'].forEach(id => $(id).addEventListener(id === 'g-rel' ? 'change' : 'input', () => { const k = {'g-name':'g_name','g-rel':'g_relation','g-phone':'g_phone','g-email':'g_email'}[id]; $(id).setAttribute('aria-invalid', false); $('m-' + k).textContent = ''; }));
  const picked = () => [...document.querySelectorAll('input[name=prog]:checked')].map(c => c.value);
  // Kamp atölyesi seçimi: yalnızca seçenekli bir program (ör. ISC Winter) seçiliyken görünür ve zorunludur
  const syncTracks = () => { const pk = picked(); document.querySelectorAll('.trackbox').forEach(b => { b.hidden = !pk.includes(b.dataset.for); }); };
  document.querySelectorAll('input[name=prog]').forEach(c => c.addEventListener('change', syncTracks)); syncTracks();
  document.querySelectorAll('.trackbox input').forEach(r => r.addEventListener('change', () => setErr('track', '')));
  const F = {who:'a-who-x', g_name:'g-name', g_relation:'g-rel', g_phone:'g-phone', g_email:'g-email', program:'a-program', track:'a-track', name:'a-name', birth:'a-birth', city:'a-city', email:'a-email', phone:'a-phone', english:'a-english', school:'a-school', why:'a-why', kvkk:'a-kvkk'};
  const setErr = (k, m) => { const el = $(F[k]); if (el) el.setAttribute('aria-invalid', !!m); $('m-' + k).textContent = m || ''; };
  Object.entries(F).filter(([k]) => k !== 'program' && k !== 'who' && k !== 'track' && !k.startsWith('g_')).forEach(([k, id]) => $(id).addEventListener(id === 'a-kvkk' ? 'change' : 'input', () => setErr(k, '')));
  document.querySelectorAll('input[name=prog]').forEach(c => c.addEventListener('change', () => setErr('program', '')));
  document.querySelectorAll('input[name=student]').forEach(r => r.addEventListener('change', () => setErr('student', '')));
  let CV = null, CVBUSY = null;
  const cvIn = $('a-cv'), cvName = $('cv-name'), cvRm = $('cv-rm');
  const cvReset = () => { CV = null; cvIn.value = ''; cvName.textContent = X.cv_none; cvRm.hidden = true; };
  cvIn.addEventListener('change', () => {
    const f = cvIn.files[0]; $('m-cv').textContent = ''; if (!f) return cvReset();
    if (!/\\.(pdf|docx?)$/i.test(f.name)) { $('m-cv').textContent = X.err.cv_type; return cvReset(); }
    if (f.size > 4 * 1024 * 1024) { $('m-cv').textContent = X.err.cv_big; return cvReset(); }
    cvName.textContent = f.name + ' · ' + X.cv_up; CV = null;
    CVBUSY = fetch('/api/cv', {method:'POST', headers:{'Content-Type':'application/octet-stream', 'X-File-Name': encodeURIComponent(f.name)}, body: f})
      .then(async r => { const d = await r.json().catch(() => ({})); if (!r.ok) throw new Error(d.error || 'fail'); CV = {key: d.key, name: f.name}; cvName.textContent = f.name + ' · ' + X.cv_ok; cvRm.hidden = false; })
      .catch(e => { $('m-cv').textContent = e.message === 'type' ? X.err.cv_type : e.message === 'too_big' ? X.err.cv_big : X.err.cv_fail; cvReset(); })
      .finally(() => { CVBUSY = null; });
  });
  cvRm.addEventListener('click', cvReset);
  const alertBox = m => { $('alert').innerHTML = m; $('alert').hidden = !m; if (m) $('alert').scrollIntoView({block:'center', behavior:'smooth'}); };
  $('apform').addEventListener('submit', async e => {
    e.preventDefault(); alertBox('');
    const st = document.querySelector('input[name=student]:checked');
    const v = {programs:picked(), name:$('a-name').value.trim(), birth:$('a-birth').value, city:$('a-city').value.trim(), email:$('a-email').value.trim(), phone:$('a-phone').value.trim(),
      instagram:$('a-ig').value.trim(), english:$('a-english').value, student: st ? st.value : '', school:$('a-school').value.trim(), last:$('a-last').value.trim(), why:$('a-why').value.trim(), hon: (document.querySelector('input[name=hon]:checked') || {}).value || ''};
    const er = {};
    if (!v.programs.length) er.program = X.err.program;
    v.tracks = {}; document.querySelectorAll('.trackbox:not([hidden])').forEach(b => { const c = b.querySelector('input:checked'); if (c) v.tracks[b.dataset.for] = c.value; else er.track = X.err.track; });
    if (v.name.length < 3) er.name = X.err.name;
    if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(v.birth)) er.birth = X.err.birth;
    if (v.city.length < 2) er.city = X.err.city;
    const minor = isMinor();
    if (!who()) er.who = X.err.who;
    if (minor ? (v.email && !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v.email)) : !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(v.email)) er.email = X.err.email;
    if (minor ? (v.phone && v.phone.replace(/\\D/g, '').length < 7) : v.phone.replace(/\\D/g, '').length < 7) er.phone = X.err.phone;
    const gv = {name: $('g-name').value.trim(), relation: $('g-rel').value, phone: $('g-phone').value.trim(), email: $('g-email').value.trim(), hon: (document.querySelector('input[name=ghon]:checked') || {}).value || ''};
    if (minor) {
      if (gv.name.length < 3) er.g_name = X.err.g_name;
      if (!gv.relation) er.g_relation = X.err.g_relation;
      if (gv.phone.replace(/\\D/g, '').length < 7) er.g_phone = X.err.g_phone;
      if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(gv.email)) er.g_email = X.err.g_email;
    }
    if (!v.english) er.english = X.err.english;
    if (!v.student) er.student = X.err.student;
    if (v.school.length < 2) er.school = X.err.school;
    if (v.why.length < 10) er.why = X.err.why;
    if (!$('a-kvkk').checked) er.kvkk = X.err.kvkk;
    ['who','program','track','name','birth','city','email','phone','english','student','school','why','g_name','g_relation','g_phone','g_email','kvkk'].forEach(k => setErr(k, er[k]));
    const first = ['program','track','who','name','birth','city','email','phone','english','student','school','why','g_name','g_relation','g_phone','g_email','kvkk'].find(k => er[k]);
    if (first) { (first === 'student' ? document.querySelector('input[name=student]') : first === 'who' ? document.querySelector('input[name=who]') : first === 'program' ? document.querySelector('input[name=prog]') : first === 'track' ? document.querySelector('.trackbox:not([hidden]) input') : $(F[first])).focus(); return; }
    v.filledBy = who(); if (minor) v.guardian = gv;
    const btn = $('a-send'), label = btn.textContent; btn.disabled = true; btn.textContent = X.sending;
    try {
      if (CVBUSY) await CVBUSY;
      if (CV) { v.cv = CV.key; v.cvName = CV.name; }
      const r = await fetch('/api/apply', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({...v, lang:LANG, kvkk:true, marketing:$('a-mkt').checked, waOptIn:$('a-wa').checked, website:$('a-website').value, t: Date.now() - T0, land: (() => { try { return JSON.parse(sessionStorage.getItem('no-land') || 'null'); } catch (_) { return null; } })(), ref: new URLSearchParams(location.search).get('ref') || ''})});
      if (r.status === 404 || r.status >= 500) throw new TypeError('down');
      const d = await r.json();
      if (!r.ok) { const k = d.error in X.err ? d.error : 'gateway'; if (k.startsWith('g_')) syncMinor(); if (k in F || k === 'student') { setErr(k, X.err[k]); } else alertBox(esc(X.err[k])); btn.disabled = false; btn.textContent = label; return; }
      $('apform').hidden = true; document.querySelector('.lede').hidden = true;
      $('done').hidden = false;
      try { window.noTrack && noTrack('apply', {dup: (d.applications || []).every(x => x.duplicate)}); } catch (_) {}
      $('done').innerHTML = `<div class="ic ok"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5 9-10"/></svg></div>${(d.applications || []).every(a => a.duplicate) ? `<h2>${esc(X.dup_h)}</h2><p class="lede" style="margin:14px 0 18px">${esc(X.dup_p.replace('{id}', d.applications.map(a => a.id).join(', ')))}</p>` : `<h2>${esc(X.ok_h)}</h2><p class="lede" style="margin:14px 0 18px">${esc(X.ok_p.replace('{n}', v.name.split(' ')[0]))}</p>`}<ul class="aplist">${(d.applications || []).map(a => `<li><b>${esc(a.program)}</b> · ${esc(a.id)}${a.duplicate ? ' <small>(' + esc(X.dup_s) + ')</small>' : ''}</li>`).join('')}</ul><a class="btn solid" href="../">${esc(X.home)}</a>`;
      $('done').scrollIntoView({block:'start', behavior:'smooth'});
    } catch {
      alertBox(esc(X.fallback) + ` <a href="${GFORM}" target="_blank" rel="noopener" style="color:inherit">${esc(X.fallback_btn)}</a>`);
      btn.disabled = false; btn.textContent = label;
    }
  });
}
</script>""" % (json.dumps({k: x[k] for k in ['err','sending','ok_h','ok_p','dup_s','dup_h','dup_p','fallback','fallback_btn','home','cv_none','cv_up','cv_ok','gsec_note','gsec_self']}, ensure_ascii=False), lang, GFORM)
    css = CSS + '.apform{max-width:820px}.hint{font-size:13px;color:#666;margin:-4px 0 10px}.cvbox{display:flex;gap:12px;align-items:center;flex-wrap:wrap}.fld label.cvbtn{display:inline-flex;align-items:center;margin:0;cursor:pointer;min-height:44px}.cvname{font-weight:600;color:#444;overflow-wrap:anywhere}.fld input.sr{position:absolute;width:1px;height:1px;min-height:0;padding:0;border:0;opacity:0;overflow:hidden;clip:rect(0 0 0 0)}.cvbox:focus-within .cvbtn{outline:3px solid var(--red);outline-offset:2px}.copy{border:1.5px solid #000;background:#fff;border-radius:999px;padding:4px 12px;font:800 12px Urbanist,system-ui,sans-serif;cursor:pointer}.plist2{display:grid;gap:8px}.pchk{display:flex;gap:12px;align-items:flex-start;border:1.5px solid #ccc;border-radius:12px;padding:12px 14px;cursor:pointer}.pchk:has(input:checked){border-color:#000;background:#F6F4EA}.pchk input{width:20px;height:20px;margin-top:2px;accent-color:#000;flex:0 0 20px}.pchk span{display:grid;gap:2px}.pchk small{color:#666;font-weight:600}.pchk.off{opacity:.55;cursor:not-allowed}.ptag{justify-self:start;font-style:normal;font-size:12px;font-weight:800;padding:2px 9px;border-radius:999px;margin-top:4px;background:#fde9e6;color:#9b2a18}.ptag.few{background:#fff1d6;color:#8a5300}.fld .pchk{display:flex;font-size:15px;font-weight:600;margin:0}.fld .pchk input,.fld .radios input{width:20px;height:20px;min-height:0;padding:0;border-radius:4px;flex:0 0 20px}.fld .pchk b{font-weight:800}.aplist{margin:0 0 20px;padding-left:20px;line-height:1.8}.apform textarea{width:100%;box-sizing:border-box;border:1.5px solid #bdbdbd;border-radius:12px;padding:12px 14px;font:600 16px Urbanist,system-ui,sans-serif;resize:vertical}.apform textarea:focus{outline:none;border-color:#000;box-shadow:0 0 0 3px rgba(228,69,47,.25)}.lbl2{display:block;font-size:14px;font-weight:800;margin-bottom:8px}.radios{display:flex;gap:22px}.radios label{display:flex;gap:8px;align-items:center;font-weight:700;cursor:pointer}.radios input{width:20px;height:20px;accent-color:#000}.fld small{font-weight:600;color:#777}.apform .paybtn{margin-top:6px}.fsec{font-size:22px;margin:18px 0 0}.gsec{background:#F6F4EA;border-radius:16px;padding:6px 18px 4px}.trackbox{position:relative;background:#E9FAF8;border:2.5px solid #55D8CA;border-left-width:10px;border-radius:16px;padding:18px 18px 12px;margin:6px 0 4px;box-shadow:4px 4px 0 #55D8CA}.trackbox .lbl2{font-size:17px;font-weight:800;color:#000}.trackbox .lbl2 small{font-weight:600;color:#1d7f74}.trackbox .hint{color:#155e56;margin-top:4px}.trackbox .radios label{background:#fff;border:1.5px solid #55D8CA;border-radius:999px;padding:8px 16px;font-weight:700;cursor:pointer}.trackbox .radios label:has(input:checked){background:#55D8CA;color:#000;border-color:#1d7f74}.trackbox .radios input{accent-color:#1d7f74}.gsec .fsec{margin-top:10px}.wrapr{flex-wrap:wrap;gap:10px 22px}.whobox{border:2px solid var(--red);border-radius:16px;padding:14px 16px;background:#fdf0ee}.whobox .lbl2{color:var(--red);font-size:16px}.whobox .radios{display:grid;gap:8px}.whobox .radios label{color:var(--red);font-weight:800;border:1.5px solid var(--red);border-radius:12px;padding:10px 12px;background:#fff}.whobox .radios label:has(input:checked){background:var(--red);color:#fff}.whobox .radios input{accent-color:#fff}'
    return shell(lang, '../', lang_href, x['title'], css, body, js)

R = {
 'tr': dict(title='Ödeme sonucu — NO Tiyatro',
   ok_h='Ödemen alındı, kaydın tamam.', ok_p='Teşekkürler! Kayıt bilgilerini ve programın detaylarını e-posta ve WhatsApp üzerinden göndereceğiz. Sorun olursa sipariş numaranla bize yazabilirsin.',
   fail_h='Ödeme tamamlanamadı.', fail_p='Kartından ücret çekilmedi. Kart bilgilerini kontrol edip tekrar deneyebilir ya da WhatsApp\'tan bize yazabilirsin.',
   err_h='Ödemenin sonucunu doğrulayamadık.', err_p='Kartından çekim yapıldıysa merak etme, kontrol edip sana dönüş yapacağız. Sipariş numaranla WhatsApp\'tan yazabilirsin.',
   shop_h='Ödemen alındı, siparişin hazırlanıyor.', shop_p='Teşekkürler! Sipariş özetini e-postana gönderdik. Kargo ya da teslim bilgisi için seninle iletişime geçeceğiz.', shop_b='Hediyelere dön',
   gift_h='Ödemen alındı, hediye çekin hazır.', gift_p='Teşekkürler! Hediye çekini ve kodunu e-postana gönderdik; alıcının e-postasını yazdıysan çek ona da gitti. Birkaç dakika içinde gelmezse gereksiz klasörüne bak ya da sipariş numaranla bize yaz.', gift_b='Bir hediye daha gönder', gifth='../../hediye/',
   ord='Sipariş no', home='Ana sayfaya dön', ws='Tüm atölyeler', wsh='atolyeler/', retry='Tekrar dene', wa='WhatsApp\'tan yaz'),
 'en': dict(title='Payment result — NO Tiyatro',
   ok_h='Payment received — you’re registered.', ok_p='Thank you! We’ll send your registration details and the programme information by email and WhatsApp. If anything comes up, message us with your order number.',
   fail_h='The payment didn’t go through.', fail_p='Your card was not charged. Check your card details and try again, or message us on WhatsApp.',
   err_h='We couldn’t confirm the payment result.', err_p='If your card was charged, don’t worry — we’ll check and get back to you. Message us on WhatsApp with your order number.',
   shop_h='Payment received — your order is being prepared.', shop_p='Thank you! We’ve emailed you an order summary and will contact you about delivery or collection.', shop_b='Back to gifts',
   gift_h='Payment received — your gift voucher is ready.', gift_p='Thank you! We’ve emailed you the voucher and its code; if you entered the recipient’s email, it has gone to them too. If nothing arrives within a few minutes, check your spam folder or message us with your order number.', gift_b='Send another gift', gifth='../../gift/',
   ord='Order no', home='Back to home', ws='All workshops', wsh='workshops/', retry='Try again', wa='Message us on WhatsApp'),
}

def result_page(lang):
    x = R[lang]
    prefix = '../../'
    lang_href = '../../en/payment/result/' if lang == 'tr' else '../../../odeme/sonuc/'
    body = f'''<section class="band" aria-live="polite">
  <div class="wrap"><div class="res" id="res"></div></div>
</section>'''
    js = '''<script>
{
  const X = %s, q = new URLSearchParams(location.search), st = q.get('status'), ord = (q.get('order') || '').replace(/[^A-Za-z0-9-]/g, ''), prog = (q.get('p') || '').replace(/[^a-z0-9-]/g, '');
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const k = st === 'ok' ? 'ok' : st === 'fail' ? 'fail' : 'err', shop = /^SH/.test(ord);
  if (shop && k === 'ok') { X.ok_h = X.shop_h; X.ok_p = X.shop_p; X.ws = X.shop_b; X.wsh = '#hediyeler'; }
  const gift = /^GF/.test(ord); if (gift && k === 'ok') { X.ok_h = X.gift_h; X.ok_p = X.gift_p; }
  const icon = k === 'ok' ? '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5 9-10"/></svg>'
                          : '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="3"><path d="M12 7v6M12 17h.01"/></svg>';
  const wa = 'https://wa.me/905304808292?text=' + encodeURIComponent((X.ord + ': ' + (ord || '-')));
  if (k === 'ok') { try { window.noTrack && noTrack('purchase', {transaction_id: ord, kind: shop ? 'shop' : gift ? 'gift' : 'program'}); } catch (_) {} }
  document.getElementById('res').innerHTML = `<div class="ic ${k === 'ok' ? 'ok' : 'no'}">${icon}</div><h1>${esc(X[k + '_h'])}</h1><p class="lede" style="margin:14px 0 18px">${esc(X[k + '_p'])}</p>`
    + (ord ? `<p class="ord">${esc(X.ord)}: ${esc(ord)}</p><br>` : '')
    + (k === 'fail' && (prog || gift) ? `<a class="btn solid" href="${gift ? X.gifth : '../?p=' + encodeURIComponent(prog)}">${esc(X.retry)}</a>` : '')
    + (k === 'ok' ? `<a class="btn solid" href="%s">${esc(X.home)}</a>` + (gift ? `<a class="btn ghost" href="${X.gifth}">${esc(X.gift_b)}</a>` : `<a class="btn ghost" href="%s${X.wsh}">${esc(X.ws)}</a>`)
                  : `<a class="btn ${k === 'fail' ? 'ghost' : 'solid'}" href="${wa}" target="_blank" rel="noopener">${esc(X.wa)}</a>`);
}
</script>''' % (json.dumps(x, ensure_ascii=False), '../../' if lang == 'tr' else '../../', '../../')
    return shell(lang, prefix, lang_href, x['title'], CSS, body, js, noindex=True)

ADMIN_CSS = CSS + '''
.adm-login{max-width:420px;margin-top:24px}
.adm-login .btn{margin-top:14px;cursor:pointer}
.adm-bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:24px 0 16px}
.adm-bar select,.adm-bar input{min-height:42px;border:1.5px solid #bdbdbd;border-radius:10px;padding:0 12px;font:600 14px Urbanist,system-ui,sans-serif}
.adm-bar .btn{cursor:pointer}
.adm-stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px}
.adm-stats div{background:#F6F4EA;border-radius:14px;padding:12px 16px;font-size:13px;font-weight:700}
.adm-stats b{display:block;font-size:22px;font-weight:900}
.tblw{overflow-x:auto;border:1px solid rgba(0,0,0,.15);border-radius:14px}
table.adm{border-collapse:collapse;width:100%;min-width:900px;font-size:14px}
table.adm th,table.adm td{text-align:left;padding:11px 12px;border-bottom:1px solid rgba(0,0,0,.1);vertical-align:top}
table.adm th{background:#fafafa;font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.st{display:inline-block;border-radius:999px;padding:2px 10px;font-weight:800;font-size:12px}
.st.paid{background:#e7f4ea;color:#16632b}.st.pending{background:#f1f1f1;color:#555}.st.failed,.st.hash_error{background:#fde9e6;color:#9b2a18}
'''

def admin_page():
    body = """<section class="band">
  <div class="wrap">
    <p class="kick2">Yönetim</p>
    <h1>Başvurular ve ödemeler</h1>
    <form class="adm-login fld" id="login">
      <label for="pw">Yönetim şifresi</label>
      <input id="pw" type="password" autocomplete="current-password" required>
      <p class="pay-alert" id="lerr" hidden></p>
      <button class="btn solid" type="submit">Giriş yap</button>
    </form>
    <div id="panel" hidden>
      <div class="tabs adm-tabs" role="tablist">
        <button class="tab" role="tab" data-v="apps" aria-selected="true">Başvurular <span class="n" id="n-apps"></span></button>
        <button class="tab" role="tab" data-v="orders" aria-selected="false">Kartlı ödemeler <span class="n" id="n-orders"></span></button>
        <button class="tab" role="tab" data-v="bank" aria-selected="false">Havale ile ödenenler <span class="n" id="n-bank"></span></button>
        <button class="tab" role="tab" data-v="gifts" aria-selected="false">Hediyeler <span class="n" id="n-gifts"></span></button>
        <button class="tab" role="tab" data-v="cap" aria-selected="false">Programlar</button>
        <button class="tab" role="tab" data-v="src" aria-selected="false">Kaynak raporu</button>
        <button class="tab" role="tab" data-v="codes" aria-selected="false">İndirim kodları</button>
        <button class="tab" role="tab" data-v="subs" aria-selected="false">Bülten listesi <span class="n" id="n-subs"></span></button>
        <button class="tab" role="tab" data-v="wa" aria-selected="false">WhatsApp <span class="n" id="n-wa"></span></button>
      </div>
      <div id="v-apps">
        <div class="adm-bar">
          <select id="ast" aria-label="Durum"><option value="">Tüm başvurular (ödenenler hariç)</option><option value="pending">Yeni başvuru</option><option value="approved">Onaylandı · ödeme bekleniyor</option><option value="overdue">24 saati geçti · hatırlatılacaklar</option><option value="payment_reported">Ödeme bildirildi</option><option value="paid">Ödendi</option><option value="rejected">Reddedildi</option></select>
          <select id="apr" aria-label="Program"><option value="">Tüm programlar</option></select>
          <input id="aq" type="search" placeholder="İsim, e-posta, telefon, başvuru no" aria-label="Ara">
          <button class="btn ghost" id="acsv" type="button">CSV indir</button>
          <button class="btn ghost" id="reload" type="button">Yenile</button>
          <button class="btn ghost" id="out" type="button">Çıkış</button>
        </div>
        <div class="adm-stats" id="astats"></div>
        <div id="alist" class="alist"></div>
      </div>
      <div id="v-cap" hidden>
        <p class="caphelp">Sitedeki etiket kendiliğinden değişir: ödenen + onaylanıp ödeme bekleyen başvurular ve buraya yazdığın "site dışı kayıt" sayısı kontenjandan düşülür. Kalan yer kontenjanın %20'sinin altına inince <b>Son yerler</b>, hiç yer kalmayınca <b>Kontenjan doldu</b> yazar ve başvuru formu o program için kapanır. İstersen durumu elle de sabitleyebilirsin.</p>
        <p class="caphelp"><b>Fiyat:</b> KDV hariç yaz; KDV eklenip ödeme sayfasında tahsil edilir ve sitedeki “Ücret” satırı 8 dilde kendiliğinden güncellenir. Onaylanmış ama henüz ödenmemiş başvurular da yeni fiyatı öder. Kutuyu boşaltırsan ilk fiyata döner. Birlikte Gel’e 0 yazarsan o program için iki kişilik kayıt kapanır. <b>Kayıtların kapanacağı zaman</b> gelince başvuru formu ve sitedeki buton kendiliğinden kapanır. Program tarihini değiştirmek için bana yaz: tarih 8 dildeki metinlerde ve sözleşmelerde geçiyor.</p>
        <div id="caplist" class="caplist"></div>
      </div>
      <div id="v-src" hidden>
        <div class="adm-bar"><select id="srcdays" aria-label="Dönem"><option value="7">Son 7 gün</option><option value="30" selected>Son 30 gün</option><option value="90">Son 90 gün</option><option value="365">Son 1 yıl</option></select><button type="button" id="srcref" class="btn solid">Yenile</button></div>
        <div id="srcbox"><p class="caphelp">Yükleniyor…</p></div>
      </div>
      <div id="v-codes" hidden>
        <p class="caphelp">Ödeme sayfasındaki "İndirim kodun var mı?" alanında kullanılır. İndirim sunucuda hesaplanır; kartla ödemede tutar Tosla'ya indirimli gider, havalede beklenen tutar sana gelen bildirim e-postasında yazar. Kullanım, ödeme tamamlanınca (havalede bildirimle) sayılır.</p>
        <form class="codef" id="codef">
          <label>Kod<input name="code" required maxlength="24" placeholder="YENIYIL27" autocomplete="off" style="text-transform:uppercase"></label>
          <label>İndirim türü<select name="type"><option value="percent">Yüzde (%)</option><option value="amount">Tutar (TL)</option></select></label>
          <label>Değer<input name="value" type="number" min="1" step="any" required placeholder="15"></label>
          <label>Başlangıç<input name="from" type="date"></label>
          <label>Bitiş<input name="until" type="date"></label>
          <label>Toplam kullanım limiti<input name="maxUses" type="number" min="0" placeholder="0 = sınırsız"></label>
          <label class="chk"><input name="onePerPerson" type="checkbox"> Kişi başı 1 kez</label>
          <label class="wide">Sadece bu kişiler kullanabilir <small>(isteğe bağlı · her satıra bir ad soyad, e-posta ya da telefon; boş bırakırsan herkes kullanabilir)</small><textarea name="allow" rows="4" placeholder="Ayşe Yılmaz&#10;ornek@mail.com&#10;0555 123 45 67"></textarea></label>
          <label class="wide">Not (yalnızca sen görürsün)<input name="note" maxlength="120" placeholder="ör. Stage Pass üyeleri"></label>
          <fieldset class="wide"><legend>Geçerli programlar <small>(hiçbiri seçilmezse tümü)</small></legend><div id="codeprogs" class="codeprogs"></div></fieldset>
          <div class="wide"><button class="btn solid" type="submit">Kodu kaydet</button> <button class="btn ghost" type="button" id="codegen">Rastgele kod üret</button> <span id="codemsg" class="codemsg"></span></div>
        </form>
        <div id="codelist" class="caplist"></div>
      </div>
      <div id="v-wa" hidden>
        <div class="wa-top"><p class="caphelp" id="wa-help">Müşterilerin NO Tiyatro numarasına yazdığı mesajlar burada. Asistan tüm sohbetlere siteden bildiği bilgilerle kendisi cevap verir. İade soru ve taleplerinde kararı sana bırakır, sohbeti “İade talebi” olarak işaretler ve hello@notiyatro.com adresine e-posta gönderir. Sen panelden ya da telefondaki WhatsApp Business uygulamasından yazınca asistan o sohbette 1 saat susar, ikiniz aynı anda cevap vermezsiniz.</p>
          <div class="wa-tr"><button class="btn ghost" type="button" id="wa-setup" hidden>Bağlantıyı kur</button><label class="wa-sw"><input type="checkbox" id="wa-bot"> <span>Asistan açık</span></label></div></div>
        <p class="pay-alert" id="wa-warn" hidden></p>
        <details class="wa-teach"><summary>Asistana öğret</summary>
          <p class="caphelp">Buraya yazdığın her şeyi asistan doğru bilgi olarak kullanır: kurallar, sık sorulan sorular, müşteriye göndermesini istediğin şablonlar. Program, tarih ve fiyat bilgilerini buraya yazma; onları siteden kendisi okur. Bilet paylaşım şablonunu dolduran ya da “biletler bitti” yazan kişinin sohbeti işaretlenir ve hello@notiyatro.com adresine e-posta gider.</p>
          <textarea id="wa-teach" rows="14" maxlength="8000"></textarea>
          <div><button class="btn solid" type="button" id="wa-teach-save">Kaydet</button> <span id="wa-teach-msg" class="codemsg"></span></div>
        </details>
        <div class="wa-box">
          <div class="wa-list"><input id="wa-q" type="search" placeholder="İsim ya da numara ara" aria-label="Sohbet ara"><div id="wa-chats"></div></div>
          <div class="wa-conv" id="wa-conv"><p class="wa-empty">Soldan bir sohbet seç.</p></div>
        </div>
      </div>
      <div id="v-subs" hidden>
        <p class="caphelp">Yalnızca izin vermiş kişiler: sitedeki bülten formundan kaydolup e-postasını onaylayanlar, başvuru formunda bilgilendirme izni verenler ve ödeme sırasında izin kutusunu işaretleyenler. Abonelikten çıkanlar otomatik düşer. CSV'yi bülten aracına (Brevo, Mailchimp vb.) ve İYS'ye yükleyebilirsin.</p>
        <div class="adm-bar"><button class="btn solid" id="soct" type="button">EmailOctopus’a aktar</button><button class="btn ghost" id="scsv" type="button">Bülten listesini indir (CSV)</button><span id="soctmsg" class="codemsg"></span></div>
        <div class="adm-invite" style="margin:18px 0;padding:16px;border:1px dashed #DC7781;border-radius:12px"><b>Tek seferlik izin maili</b><p class="caphelp" style="margin:6px 0 10px">Claude'un hazırladığı alıcı listesini (CSV: email,ad) seç ve gönder. Her adrese yalnızca bir kez gider; zaten abone olanlar atlanır.</p><input type="file" id="invfile" accept=".csv,text/csv"> <button class="btn solid" id="invsend" type="button" disabled>İzin mailini gönder</button> <span id="invmsg" class="codemsg"></span></div>
        <div class="adm-stats" id="sstats"></div>
        <div class="tblw"><table class="adm"><thead><tr><th>E-posta</th><th>Ad</th><th>Dil</th><th>Kaynak</th><th>İzin tarihi</th></tr></thead><tbody id="srows"></tbody></table></div>
      </div>
      <div id="v-orders" hidden>
        <div class="adm-stats" id="stats"></div>
        <div class="tblw"><table class="adm"><thead><tr><th>Tarih</th><th>Sipariş no</th><th id="othp">Program</th><th>Ad soyad</th><th>E-posta</th><th>Telefon</th><th>Tutar</th><th>Durum</th><th></th></tr></thead><tbody id="rows"></tbody></table></div>
        <p style="font-size:13px;color:#666;margin-top:14px">Kartla yapılan ödemelerin banka tarafındaki kesin kaydı Tosla İşim panelindedir. İptal ve iadeyi oradan yaparsın.</p>
      </div>
    </div>
  </div>
</section>"""
    js = r"""<script>
{
  const $ = id => document.getElementById(id);
  const AST = {pending:'Yeni başvuru', approved:'Onaylandı · ödeme bekleniyor', payment_reported:'Ödeme bildirildi', paid:'Ödendi', rejected:'Reddedildi'};
  let ORD_MODE = 'orders';
  const isGift = o => o.type === 'gift' || o.type === 'shop';
  const OST = {paid:'Ödendi', pending:'Bekliyor', awaiting_payment:'Hediye · ödeme bekliyor', failed:'Başarısız', hash_error:'Doğrulanamadı'};
  const ENG = {A1:'A1', A2:'A2', B1:'B1', B2:'B2', C1:'C1', C2:'C2'};
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const money = (n, c) => new Intl.NumberFormat('tr-TR', {style:'currency', currency:c || 'TRY'}).format(n);
  const dt = s => s ? new Date(s).toLocaleString('tr-TR', {day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit'}) : '';
  const age = b => { if (!b) return ''; const d = new Date(b), n = new Date(); let a = n.getFullYear() - d.getFullYear(); if (n < new Date(n.getFullYear(), d.getMonth(), d.getDate())) a--; return a; };
  const phoneWa = p => { let d = String(p || '').replace(/\D/g, ''); if (d.startsWith('0')) d = '90' + d.slice(1); if (d.length === 10 && d.startsWith('5')) d = '90' + d; return d; };
  let pw = ''; try { pw = sessionStorage.getItem('no_adm') || ''; } catch {}
  let APPS = [], ORDERS = [], MAIL = false;
  let WA_DENIED = false, WA_PROBED = false;
  const api = (u, o = {}) => fetch(u, {...o, headers:{...(o.headers || {}), Authorization:'Bearer ' + pw, 'Content-Type':'application/json'}});
  async function load() {
    const [ra, ro] = await Promise.all([api('/api/admin/applications').catch(() => null), api('/api/admin/orders').catch(() => null)]);
    if (!ra || !ra.ok) {
      try { sessionStorage.removeItem('no_adm'); } catch {}
      $('panel').hidden = true; $('login').hidden = false;
      if (pw) { $('lerr').textContent = ra && ra.status === 401 ? 'Şifre yanlış.' : ra && ra.status === 429 ? 'Çok fazla hatalı deneme. 15 dakika sonra tekrar dene.' : 'Sunucuya ulaşılamadı.'; $('lerr').hidden = false; }
      return;
    }
    const a = await ra.json(); APPS = a.applications || []; MAIL = a.mail;
    if (!WA_PROBED) { WA_PROBED = true; loadWa(true); }
    ORDERS = ro && ro.ok ? ((await ro.json()).orders || []) : [];
    $('login').hidden = true; $('panel').hidden = false;
    const progs = [...new Set(APPS.map(o => o.program))];
    const cur = $('apr').value;
    $('apr').innerHTML = '<option value="">Tüm programlar</option>' + progs.map(p => `<option${p === cur ? ' selected' : ''}>${esc(p)}</option>`).join('');
    renderApps(); renderOrders();
  }
  let APP_MODE = 'apps';
  // Kartla ödenmiş sipariş (appId bağlı) varsa, başvuru panelden elle "Ödendi" yapılmış olsa da kart ödemesidir.
  const cardOrder = o => ORDERS.find(x => x.appId === o.id && x.status === 'paid' && (x.installment != null || x.bankCode || x.mdStatus));
  const isBank = o => o.status === 'paid' && !['card', 'gift', 'pair', 'transfer'].includes(o.paidBy) && !cardOrder(o);
  const filtered = () => { const s = APP_MODE === 'bank' ? '' : $('ast').value, p = $('apr').value, q = $('aq').value.toLowerCase();
    return APPS.filter(o => (APP_MODE === 'bank' ? isBank(o) : (s ? (s === 'overdue' ? overdue(o) : o.status === s) : (q || o.status !== 'paid'))) && (!p || o.program === p) && (!q || [o.name, o.email, o.phone, o.id, o.city].join(' ').toLowerCase().includes(q))); };
  function waLink(o) {
    const msg = o.lang === 'en'
      ? `Hi ${o.name.split(' ')[0]}, your application for ${o.program} has been approved! You can complete your registration and see the payment details here: ${o.payLink}`
      : `Merhaba ${o.name.split(' ')[0]}, ${o.program} başvurun onaylandı! Kaydını tamamlamak için ödeme bilgilerine buradan ulaşabilirsin: ${o.payLink}`;
    return 'https://wa.me/' + phoneWa(o.phone) + '?text=' + encodeURIComponent(msg);
  }
  // Onaydan 24 saat geçti, ödeme yok: hatırlatma düğmesi çıkar.
  const overdue = (o) => o.status === 'approved' && o.payLink && o.approvedAt && Date.now() - Date.parse(o.approvedAt) > 24 * 3600e3;
  function card(o) {
    const acts = [];
    if (o.status === 'pending') acts.push(`<button class="btn solid" data-act="approve" data-id="${o.id}">Onayla</button>`, `<button class="btn ghost" data-act="reject" data-id="${o.id}">Reddet</button>`);
    if (o.status === 'approved' || o.status === 'payment_reported') acts.push(`<button class="btn solid" data-act="paid" data-id="${o.id}">Ödendi olarak işaretle</button>`);
    if ((o.status === 'approved' || o.status === 'payment_reported' || o.status === 'pending') && APPS.some(x => x.id !== o.id && x.programId === o.programId && x.status === 'paid' && !x.partnerAppId && !x.pairWith)) acts.push(`<button class="btn ghost" data-pairpaid="${o.id}">Birlikte Gel · ücretini arkadaşı ödedi</button>`);
    acts.push(`<button class="btn ghost" data-evidence="${o.id}">Delil dosyası</button>`);
    if (['pending', 'approved', 'payment_reported'].includes(o.status)) acts.push(`<button class="btn ghost" data-transfer="${o.id}">Önceki kayıttan aktar (ödenmiş)</button>`);
    if (o.payLink && o.status !== 'paid' && o.status !== 'rejected') acts.push(`<a class="btn ghost" href="${waLink(o)}" target="_blank" rel="noopener">Ödeme linkini WhatsApp'tan gönder</a>`, `<button class="btn ghost" data-copy="${esc(o.payLink)}">Linki kopyala</button>`);
    if (o.cv) acts.push(`<button class="btn ghost" data-cv="${esc(o.cv)}">CV'yi aç${o.cvName ? ' · ' + esc(o.cvName) : ''}</button>`);
    if (overdue(o)) {
      const last = (o.reminders || []).slice(-1)[0];
      const lastTxt = last ? ' · son hatırlatma ' + new Date(last.at).toLocaleString('tr-TR', {day:'2-digit', month:'2-digit', hour:'2-digit', minute:'2-digit'}) : '';
      const hk = o.guardian && o.guardian.name ? o.guardian.hon : o.hon;
      const nm = esc((o.guardian && o.guardian.name ? o.guardian.name : o.name).split(' ')[0]);
      if (o.lang === 'en' || hk !== undefined) acts.push(`<button class="btn solid red" data-remind="${esc(hk || '')}" data-id="${o.id}">Ödeme hatırlatması gönder · ${nm}${o.lang !== 'en' && hk ? ' ' + esc(hk) : ''}</button>${lastTxt ? `<small class="remind-note">${esc(lastTxt.slice(3))}</small>` : ''}`);
      else acts.push(`<button class="btn solid red" data-remind="Bey" data-id="${o.id}">Hatırlat · ${nm} Bey</button>`, `<button class="btn solid red" data-remind="Hanım" data-id="${o.id}">Hatırlat · ${nm} Hanım</button>${lastTxt ? `<small class="remind-note">${esc(lastTxt.slice(3))}</small>` : ''}`);
    }
    if (o.status === 'rejected' || o.status === 'approved') acts.push(`<button class="btn ghost" data-act="pending" data-id="${o.id}">Geri al</button>`);
    acts.push(`<button class="btn ghost del" data-del="${esc(o.id)}">Sil</button>`);
    const REL = {anne:'Anne', baba:'Baba', vasi:'Yasal vasi', diger:'Diğer yasal temsilci'};
    const payer = o.pairWith ? APPS.find(x => x.id === o.pairWith) : null;
    const pairRows = o.pair && o.partner ? [['Birlikte Gel · 2. katılımcı', `<b>${esc(o.partner.name || '')}</b>${o.partner.email ? ' · <a href="mailto:' + esc(o.partner.email) + '">' + esc(o.partner.email) + '</a>' : ''}${o.partner.phone ? ' · <a href="https://wa.me/' + phoneWa(o.partner.phone) + '" target="_blank" rel="noopener">' + esc(o.partner.phone) + '</a>' : ''}${o.partnerAppId ? ' · başvuru ' + esc(o.partnerAppId) : ''}`, true]]
      : o.pairWith ? [['Birlikte Gel', `Ödemeyi <b>${esc(payer ? payer.name : '')}</b> ikisi adına yaptı${payer ? ' (' + (payer.paidBy === 'card' ? 'kartla' : 'havaleyle') + ')' : ''} · başvuru ${esc(o.pairWith)}`, true]] : [];
    const ckind = o.programId && /^isc-/.test(o.programId) ? 'Kamp Katılım Sözleşmesi' : 'Atölye Katılım Sözleşmesi';
    const ordAcc = (() => { const od = ORDERS.find(x => x.appId === o.id && x.acceptance && x.acceptance.at); return od ? { ...(od.consent || {}), at: od.acceptance.at, ip: od.acceptance.ip, name: (od.consent && od.consent.name) || od.name, by: (od.consent && od.consent.by) || 'participant', via: 'order', orderId: od.orderId, ua: od.acceptance.ua } : null; })();
    if (!(o.consent && o.consent.at) && ordAcc) o = { ...o, consent: ordAcc };
    const consentRow = o.consent && o.consent.at ? [['Sözleşme onayı', `<b style="color:#1d7f4e">✓ ${ckind} ve Ön Bilgilendirme Formu onaylandı</b> · ${esc(dt(o.consent.at))} · ${o.consent.by === 'guardian' ? 'veli: ' : ''}${esc(o.consent.name || '')} · IP ${esc(o.consent.ip || '-')}${o.consent.ua ? ` · ${/iPhone|iPad/.test(o.consent.ua) ? 'iPhone/iPad' : /Android/.test(o.consent.ua) ? 'Android' : /Windows/.test(o.consent.ua) ? 'Windows' : /Mac OS/.test(o.consent.ua) ? 'Mac' : 'tarayıcı'}` : ''}${o.consent.orderId ? ` · ödeme sayfasında (sipariş ${esc(o.consent.orderId)})` : o.paidBy === 'card' ? ' · kartlı ödemede' : o.status === 'payment_reported' || (o.status === 'paid' && !['card','pair','gift'].includes(o.paidBy)) ? ' · havale bildiriminde' : ''}`, true]]
      : (o.pairWith || o.paidBy === 'transfer') ? [['Sözleşme onayı', `<b style="color:#7a5600">Henüz kendi onayı yok</b> · ${o.paidBy === 'transfer' ? 'Önceki kayıttan yeni tarihe aktarıldı; güncel sözleşmeyi onaylaması gerekiyor.' : 'Ücreti Birlikte Gel ile arkadaşı ödedi; sözleşmeyi kendisinin de onaylaması gerekiyor.'}${(o.consentRequests || []).length ? ` Onay bağlantısı gönderildi: ${esc(dt(o.consentRequests[o.consentRequests.length - 1].at))}${o.consentRequests[o.consentRequests.length - 1].mail ? '' : ' (e-posta gitmedi)'}.` : ' Onay bağlantısı henüz gönderilmedi.'} <button class="btn ghost" data-consentreq="${o.id}" style="margin-left:6px;padding:4px 12px;font-size:12px">Sözleşme onayı iste</button>`, true]]
      : ['paid', 'payment_reported'].includes(o.status) ? [['Sözleşme onayı', '<b style="color:#E4452F">Kayıt yok</b> · Bu ödeme panelden elle işaretlendi ya da onay kaydı tutulmadan önce yapıldı. Gerekirse sözleşmeyi e-postayla onaylatın.', true]] : [];
    const mediaOk = typeof o.media === 'boolean' ? o.media : (o.consent && typeof o.consent.media === 'boolean' ? o.consent.media : null);
    const mediaRow = mediaOk === null ? [] : [['Tanıtım görüntü izni', mediaOk ? '<b style="color:#1d7f4e">✓ Var</b>' : '<b style="color:#E4452F">Yok</b> · Görüntüsü tanıtımda (Instagram, reklam) kullanılmamalı', true]];
    const info = [...consentRow, ...mediaRow, ...pairRows, ...(o.trackLabel ? [['Kamp atölyesi', `<b style="color:#E4452F">${esc(o.trackLabel)}</b>`, true]] : []), ...(o.hon ? [['Hitap', esc(o.name.split(' ')[0] + ' ' + o.hon)]] : []), ...(o.guardian && o.guardian.hon ? [['Veliye hitap', esc(o.guardian.name.split(' ')[0] + ' ' + o.guardian.hon)]] : []), ...(o.guardian ? [['Veli / yasal temsilci', `<b>${esc(o.guardian.name)}</b> · ${esc(REL[o.guardian.relation] || o.guardian.relation || '')} · <a href="https://wa.me/${phoneWa(o.guardian.phone)}" target="_blank" rel="noopener">${esc(o.guardian.phone)}</a> · <a href="mailto:${esc(o.guardian.email)}">${esc(o.guardian.email)}</a>${o.filledBy === 'guardian' ? ' <small>(formu veli doldurdu)</small>' : ' <small>(formu katılımcı doldurdu)</small>'}`, true]] : []), ['Doğum tarihi', o.birth ? `${o.birth} (${age(o.birth)} yaş)` : ''], ['Şehir', o.city], [o.guardian ? 'E-posta (veli · yazışma)' : 'E-posta', `<a href="mailto:${esc(o.email)}">${esc(o.email)}</a>`, true], ...(o.participantEmail || o.participantPhone ? [['Katılımcının kendi iletişimi', esc([o.participantEmail, o.participantPhone].filter(Boolean).join(' · '))]] : []), [o.guardian ? 'Telefon (veli)' : 'Telefon', `<a href="https://wa.me/${phoneWa(o.phone)}" target="_blank" rel="noopener">${esc(o.phone)}</a>`, true], ['Instagram', o.instagram], ['İngilizce', o.english], ['Öğrenci', o.student === 'yes' ? 'Evet' : o.student === 'no' ? 'Hayır' : ''], ['Okul / bölüm', o.school], ['Katıldığı eğitimler', o.last], ['Bilgilendirme izni', o.marketing ? 'Evet' : 'Hayır']]
      .concat([['Uyarı', o.suspect ? 'Otomatik bot kontrolüne takıldı (gizli alan dolu ya da çok hızlı gönderim). Gerçek biri olabilir, kontrol et.' : '']])
      .concat([['Fatura bilgileri', o.invoice ? (o.invoice.type === 'corp' ? `Kurumsal · ${esc(o.invoice.title)} · VKN ${esc(o.invoice.vkn)} · ${esc(o.invoice.office)} VD` : `Bireysel · ${esc(o.invoice.name)} · ${o.invoice.foreign ? 'yabancı uyruklu' : 'TCKN ' + esc(o.invoice.tckn)}`) + ` · ${esc(o.invoice.address)}, ${esc(o.invoice.district)}/${esc(o.invoice.city)}, ${esc(o.invoice.country)}` : '']])
      .concat([['İndirim kodu', o.code ? `${o.code} · −${o.discount} TL` : ''], o.paidBy === 'card' || o.paidBy === 'transfer' ? ['Ödenen tutar', o.amountDue ? `${o.amountDue} TL${o.paidBy === 'card' ? ' · kartla' : ''}${o.paymentNote ? ' · ' + esc(o.paymentNote) : ''}` : ''] : ['Beklenen havale tutarı', o.amountDue ? `${o.amountDue} TL${o.bankDiscount ? ' (%5 havale indirimi dahil)' : ''}${o.paymentNote ? ' · ' + esc(o.paymentNote) : ''}` : '']])
      .filter(r => r[1]).map(r => `<div><dt>${r[0]}</dt><dd>${r[2] ? r[1] : esc(r[1])}</dd></div>`).join('');
    const hist = (o.history || []).map(h => `${dt(h.at)} · ${AST[h.status] || h.status}${h.by === 'card' ? ' (kartla)' : ''}`).join('<br>');
    return `<details class="acard"${o.status === 'pending' ? ' open' : ''}><summary><span class="st ${o.status}">${AST[o.status] || o.status}</span><b>${esc(o.name)}${o.pair && o.partner && o.partner.name ? ' <span class="pairb">+ ' + esc(o.partner.name) + '</span>' : ''}${o.pairWith && !o.pairSplit ? ' <span class="pairb">Birlikte Gel · ' + esc(payer ? payer.name : 'eşli kayıt') + ' ödedi</span>' : ''}${(() => { const mate = APPS.find(x => x.id === (o.pairSplit ? o.partnerAppId : o.pairSplitWith)); const mn = mate ? esc(mate.name) : 'eşi'; if (o.pairSplit) return ' <span class="pairb">Birlikte Gel · kendi payını ödedi · ' + (o.pairSplitDone ? mn + ' de ödedi' : mate && mate.status === 'cancelled' ? '<b style="color:var(--red)">' + mn + ' ödemedi, karar senin</b>' : mn + ' bekleniyor') + '</span>'; if (o.pairSplitWith) return ' <span class="pairb">Birlikte Gel · ' + mn + ' kendi payını ödedi · ' + (o.status === 'cancelled' ? '<b style="color:var(--red)">bu kişi ödemedi, karar senin</b>' : 'bu kişinin payı bekleniyor') + '</span>'; return ''; })()}</b><span class="ap">${esc(o.program)}${o.trackLabel ? ' · ' + esc(o.trackLabel) : ''}</span><span class="ad">${dt(o.createdAt)} · ${esc(o.id)}</span></summary>
      <div class="abody"><dl class="ainfo">${info}</dl><div class="awhy"><h4>Neden katılmak istiyor?</h4><p>${esc(o.why)}</p>${(o.mails || []).length ? `<p class="small">Gönderilen e-postalar: ${o.mails.map(m => ({approve:'onay', reject:'ret', paid:'kayıt kesinleşti'}[m.type] || m.type) + ' (' + dt(m.at) + ')').join(', ')}</p>` : ''}<p class="small">${hist}</p></div></div>
      <div class="aacts">${acts.join('')}</div></details>`;
  }
  function renderApps() {
    const list = filtered(); const c = s => APPS.filter(o => o.status === s).length;
    $('n-apps').textContent = c('pending') || '';
    $('n-bank').textContent = APPS.filter(isBank).length || ''; $('ast').hidden = APP_MODE === 'bank';
    if (APP_MODE === 'bank') { const B = APPS.filter(isBank), sum = B.reduce((t, o) => t + (Number(o.amountDue) || 0), 0), miss = B.filter(o => !(Number(o.amountDue) > 0)).length;
      const ppl = B.reduce((t, o) => t + (o.pair ? 2 : 1), 0);
      $('astats').innerHTML = `<div><b>${B.length}</b>havale ödemesi</div><div><b>${ppl}</b>kişi (Birlikte Gel 2 kişi sayılır)</div><div><b>${money(sum, 'TRY')}</b>havale tahsilatı</div>` + (miss ? `<div><b>${miss}</b>tutarı kayıtlı değil (panelden elle ödendi)</div>` : '');
      $('alist').innerHTML = list.flatMap(o => [o, ...APPS.filter(x => x.pairWith === o.id)]).map(card).join('') || '<p>Havale ile ödenmiş başvuru yok.</p>'; return; }
    $('astats').innerHTML = [['pending','Yeni'],['approved','Ödeme bekleniyor'],['payment_reported','Ödeme bildirildi'],['paid','Ödendi'],['rejected','Reddedildi']].map(([k, l]) => `<div><b>${c(k)}</b>${l}</div>`).join('') + (MAIL ? '<div class="okm">Otomatik e-posta açık · hello@notiyatro.com</div>' : '<div class="warn">Otomatik e-posta henüz kurulmadı: onaydan sonra linki WhatsApp\'tan gönder.</div>');
    $('alist').innerHTML = list.map(card).join('') || '<p>Başvuru yok.</p>';
  }
  function renderOrders() {
    // Site dışında (Tosla ödeme linkiyle) kartla ödenip panelde "kartla" işaretlenen başvurular da listede görünür.
    const EXT = ORD_MODE === 'gifts' ? [] : APPS.filter(a => a.paidBy === 'card' && a.status === 'paid' && !ORDERS.some(o => o.appId === a.id))
      .map(a => ({ orderId: 'Tosla link · ' + a.id, appId: a.id, program: a.program, name: a.name, email: a.email, phone: a.phone, amount: Number(a.amountDue) || 0, currency: 'TRY', status: 'paid', createdAt: a.paidAt || a.createdAt, ext: true, note: a.paymentNote || '' }));
    const LIST = [...ORDERS.filter(o => ORD_MODE === 'gifts' ? isGift(o) : !isGift(o)), ...EXT].sort((x, y) => String(y.createdAt || '').localeCompare(String(x.createdAt || '')));
    $('n-gifts').textContent = ORDERS.filter(isGift).length || '';
    $('othp').textContent = ORD_MODE === 'gifts' ? 'Ürün · teslimat' : 'Program';
    const paid = LIST.filter(o => o.status === 'paid'); const sums = {}; paid.forEach(o => { sums[o.currency] = (sums[o.currency] || 0) + o.amount; });
    $('n-orders').textContent = ORDERS.filter(o => !isGift(o)).length || '';
    $('stats').innerHTML = `<div><b>${paid.length}</b>${ORD_MODE === 'gifts' ? 'ödenen hediye siparişi' : 'kartla ödenen'}</div>` + Object.entries(sums).map(([c, v]) => `<div><b>${money(v, c)}</b>tahsilat</div>`).join('');
    const invL = i => (i.type === 'corp' ? `Kurumsal · ${i.title} · VKN ${i.vkn} · ${i.office} VD` : `Bireysel · ${i.name} · ${i.foreign ? 'yabancı uyruklu' : 'TCKN ' + i.tckn}`) + ` · ${i.address}, ${i.district}/${i.city}, ${i.country}`;
    $('rows').innerHTML = LIST.map(o => `<tr><td>${esc(dt(o.createdAt))}</td><td>${esc(o.orderId)}${o.env === 'test' ? ' <small>(test)</small>' : ''}</td><td>${esc(o.program)}${o.minor && o.guardian ? `<br><small><b>18 yaş altı · veli:</b> ${esc(o.guardian.name)} · ${esc(o.guardian.phone)}${o.consent && o.consent.by === 'guardian' ? ' · sözleşmeyi veli onayladı' : ''}</small>` : ''}${o.partner ? `<br><small><b>2. katılımcı:</b> ${esc(o.partner.name)} · ${esc(o.partner.phone)} · ${esc(o.partner.email)}</small>` : ''}${o.member ? `<br><small>Kimlik: ${esc(o.member.idno)} · ${esc(o.member.address)}${o.member.guardian ? ' · Veli: ' + esc(o.member.guardian) : ''}</small>` : ''}${o.invoice ? `<br><small><b>Fatura:</b> ${esc(invL(o.invoice))}</small>` : ''}${o.acceptance ? `<br><small>Sözleşme onayı: ${esc(dt(o.acceptance.at))} · IP ${esc(o.acceptance.ip || '-')}</small>` : ''}${o.ext ? `<br><small><b>Site dışı ödeme (panelden işlendi):</b> ${esc(o.note)}</small>` : ''}</td><td>${esc(o.name)}</td><td>${esc(o.email)}</td><td>${esc(o.phone)}</td><td>${esc(money(o.amount, o.currency))}${o.code ? `<br><small>${esc(o.code)} · −${esc(money(o.discount, o.currency))}</small>` : ''}</td><td><span class="st ${esc(o.status)}">${esc(OST[o.status] || o.status)}</span>${o.needsCheck ? `<br><small class="warn">Kontrol et: ${esc(o.checkReason || 'banka sonucu gelmedi')} · Tosla panelinden bak</small>` : ''}${o.bankMessage && o.status !== 'paid' ? `<br><small>Banka: ${esc(o.bankMessage)}${o.bankCode ? ' (' + esc(o.bankCode) + ')' : ''}</small>` : ''}</td><td>${o.ext ? '<small>Başvurular sekmesinden yönetilir</small>' : ''}${o.ext ? '' : o.status !== 'paid' && o.status !== 'awaiting_payment' ? `<button class="btn solid" data-opaid="${esc(o.orderId)}" style="padding:6px 14px;font-size:13px;white-space:nowrap;margin-bottom:6px">Ödendi yap</button><br>` : ''}${o.ext ? '' : `<button class="btn ghost del" data-odel="${esc(o.orderId)}">Sil</button>`}</td></tr>`).join('') || `<tr><td colspan="9">${ORD_MODE === 'gifts' ? 'Hediye siparişi yok.' : 'Kartlı ödeme yok.'}</td></tr>`;
  }
  $('rows').addEventListener('click', async e => {
    const pb = e.target.closest('[data-opaid]');
    if (pb) {
      const o = ORDERS.find(x => x.orderId === pb.dataset.opaid); if (!o) return;
      if (!confirm(`${o.orderId} · ${o.name} · ${money(o.amount, o.currency)}\n\nTosla İşim panelinde bu tutarın çekildiğini gördün mü? Sipariş "Ödendi" olacak ve müşteriye normal ödeme onay e-postası gidecek (başvuru varsa "kaydın kesinleşti" maili).`)) return;
      pb.disabled = true;
      const r = await api('/api/admin/orders', {method:'POST', body: JSON.stringify({id: o.orderId, action: 'markPaid', confirm: true})}).catch(() => null);
      if (!r || !r.ok) { alert('İşlem yapılamadı, tekrar dene.'); pb.disabled = false; return; }
      load(); return;
    }
    const del = e.target.closest('[data-odel]'); if (!del) return;
    const o = ORDERS.find(x => x.orderId === del.dataset.odel); if (!o) return;
    const extra = o.type === 'gift' && o.giftCode ? `\nBu siparişin ürettiği ${o.giftCode} hediye kodu kullanılmadıysa silinir, kullanıldıysa kapatılır.` : '';
    if (!confirm(`${o.orderId} · ${o.name} · ${money(o.amount, o.currency)} kaydı kalıcı olarak silinsin mi?\n\nKullanılan indirim kodu geri alınır; bağlı başvuru varsa "Onaylandı"ya döner.${extra}\nBu yalnızca sitedeki kaydı siler: gerçek bir kart çekimi varsa iadeyi Tosla İşim panelinden yapmalısın. Bu işlem geri alınamaz.`)) return;
    del.disabled = true;
    const r = await api('/api/admin/orders', {method:'POST', body: JSON.stringify({id: o.orderId, action: 'delete', confirm: true})}).catch(() => null);
    if (!r || (!r.ok && r.status !== 404)) { alert('Silinemedi, tekrar dene.'); del.disabled = false; return; }
    load();
  });
  $('alist').addEventListener('click', async e => {
    const ev = e.target.closest('[data-evidence]');
    if (ev) { const w = window.open('', '_blank'); if (w) w.document.write('<p style="font:14px Arial;padding:20px">Delil dosyası hazırlanıyor…</p>');
      const r = await api('/api/admin/evidence?id=' + encodeURIComponent(ev.dataset.evidence)).catch(() => null);
      if (!r || !r.ok) { if (w) w.close(); alert('Delil dosyası hazırlanamadı.'); return; }
      const h = await r.text(); if (w) { w.document.open(); w.document.write(h); w.document.close(); } else { const u = URL.createObjectURL(new Blob([h], { type: 'text/html' })); location.href = u; } return; }
    const tf = e.target.closest('[data-transfer]');
    if (tf) { const ap = APPS.find(x => x.id === tf.dataset.transfer); if (!confirm(`${ap ? ap.name : ''} önceki kayıttan yeni tarihe aktarılsın mı?\n\nBaşvuru "Ödendi" olur (ödeme önceden yapılmış sayılır, havale listesine girmez). Kişiye "Kaydın yeni tarihe aktarıldı, onaylandı" e-postası gider; sözleşme onayı yoksa e-postada güncel sözleşmeyi onaylama bağlantısı da olur.`)) return;
      tf.disabled = true; const r = await api('/api/admin/applications', {method:'POST', body: JSON.stringify({id: tf.dataset.transfer, action: 'transfer'})}).catch(() => null);
      if (!r || !r.ok) { alert(r && r.status === 409 ? 'Bu kayıt zaten ödenmiş görünüyor.' : 'İşlem yapılamadı, tekrar dene.'); tf.disabled = false; return; }
      const d = await r.json(); APPS = APPS.map(x => x.id === d.application.id ? d.application : x); renderApps(); alert('Kayıt aktarıldı ve "Ödendi" yapıldı.' + (d.mailed ? ' Onay e-postası gönderildi' + (d.consentAsked ? ', içinde sözleşme onay bağlantısı var.' : '.') : ' E-posta gönderilemedi.') + (d.wa ? ' WhatsApp bildirimi de gönderildi.' : ' WhatsApp bildirimi gitmedi (izin yok ya da numara yok).')); return; }
    const cr = e.target.closest('[data-consentreq]');
    if (cr) { cr.disabled = true; const r = await api('/api/admin/applications', {method:'POST', body: JSON.stringify({id: cr.dataset.consentreq, action: 'consentRequest'})}).catch(() => null);
      if (!r || !r.ok) { alert(r && r.status === 409 ? 'Bu kişi sözleşmeyi zaten onaylamış.' : 'E-posta gönderilemedi, tekrar dene.'); cr.disabled = false; return; }
      const d = await r.json(); APPS = APPS.map(x => x.id === d.application.id ? d.application : x); renderApps(); alert('Sözleşme onay bağlantısı e-postayla gönderildi.'); return; }
    const pp = e.target.closest('[data-pairpaid]');
    if (pp) {
      const o = APPS.find(x => x.id === pp.dataset.pairpaid); if (!o) return;
      const C = APPS.filter(x => x.id !== o.id && x.programId === o.programId && x.status === 'paid' && !x.partnerAppId && !x.pairWith);
      const pick = C.length === 1 ? (confirm(`${o.name} için ücreti ${C[0].name} mi ödedi?\n\n${o.name} "Ödendi" olacak, ${C[0].name} ile Birlikte Gel olarak eşleşecek ve ${o.name} kişisine "kaydın kesinleşti" bildirimi gidecek.`) ? C[0] : null)
        : (() => { const n = parseInt(prompt(`${o.name} için ücreti kim ödedi? Numarasını yaz:\n\n` + C.map((x, i) => `${i + 1}. ${x.name} · ${x.email}`).join('\n')), 10); return C[n - 1] || null; })();
      if (!pick) return;
      pp.disabled = true;
      const r = await api('/api/admin/applications', {method:'POST', body: JSON.stringify({id: o.id, action: 'pairPaid', payerId: pick.id})}).catch(() => null);
      if (!r || !r.ok) { alert('Eşleştirme yapılamadı, tekrar dene.'); pp.disabled = false; return; }
      const d = await r.json(); APPS = APPS.map(x => x.id === d.application.id ? d.application : x.id === d.payer.id ? { ...d.payer, payLink: x.payLink } : x); renderApps();
      alert(`${o.name} ödendi olarak işaretlendi ve ${pick.name} ile Birlikte Gel olarak eşleşti.` + (d.wa ? ' WhatsApp bildirimi gönderildi.' : '') + (d.mailed ? ' E-posta gönderildi.' : '') + (d.consentAsked ? ' Sözleşme onay bağlantısı da e-postayla gönderildi.' : ''));
      return;
    }
    const cvb = e.target.closest('[data-cv]');
    if (cvb) {
      const w = window.open('', '_blank');
      const r = await api('/api/admin/cv?key=' + encodeURIComponent(cvb.dataset.cv)).catch(() => null);
      if (!r || !r.ok) { if (w) w.close(); alert('CV açılamadı.'); return; }
      const url = URL.createObjectURL(await r.blob()); if (w) w.location = url; else location.href = url; return;
    }
    const cp = e.target.closest('[data-copy]');
    if (cp) { try { await navigator.clipboard.writeText(cp.dataset.copy); cp.textContent = 'Kopyalandı'; setTimeout(() => cp.textContent = 'Linki kopyala', 1500); } catch {} return; }
    const del = e.target.closest('[data-del]');
    if (del) {
      const o = APPS.find(x => x.id === del.dataset.del); if (!o) return;
      if (!confirm(`${o.name} · ${o.program} başvurusu kalıcı olarak silinsin mi?\n\nBağlı kartlı ödeme kaydı, ödeme linki ve CV de silinir; kullanılan indirim kodu geri alınır, kontenjan açılır. Kişiye e-posta gitmez. Bu işlem geri alınamaz.`)) return;
      del.disabled = true;
      const r = await api('/api/admin/applications', {method:'POST', body: JSON.stringify({id: o.id, action: 'delete', confirm: true})}).catch(() => null);
      const d = r ? await r.json().catch(() => ({})) : {};
      if (!r || !r.ok) { alert(r && r.status === 404 ? 'Bu başvuru zaten silinmiş.' : 'Silinemedi, tekrar dene.'); del.disabled = false; if (r && r.status === 404) { APPS = APPS.filter(x => x.id !== o.id); renderApps(); } return; }
      APPS = APPS.filter(x => x.id !== o.id); renderApps();
      if ((d.done || []).some(t => t.startsWith('ödeme'))) load();
      return;
    }
    const rb = e.target.closest('[data-remind]');
    if (rb) {
      const o = APPS.find(x => x.id === rb.dataset.id); if (!o) return;
      const who = (o.guardian && o.guardian.name ? o.guardian.name : o.name).split(' ')[0] + (rb.dataset.remind ? ' ' + rb.dataset.remind : '');
      if (!confirm(who + ' kişisine nazik bir ödeme hatırlatması e-posta' + ' ve WhatsApp ile gönderilsin mi?')) return;
      rb.disabled = true;
      const r = await api('/api/admin/applications', {method:'POST', body: JSON.stringify({id: o.id, action: 'remind', hon: rb.dataset.remind})}).catch(() => null);
      const d = r ? await r.json().catch(() => ({})) : {};
      if (!r || !r.ok) { alert('Hatırlatma gönderilemedi, tekrar dene.'); rb.disabled = false; return; }
      APPS = APPS.map(x => x.id === d.application.id ? d.application : x); renderApps();
      alert('Hatırlatma gönderildi: ' + [d.mailed ? 'e-posta ✓' : 'e-posta gönderilemedi', d.wa ? 'WhatsApp ✓' : 'WhatsApp gönderilemedi (şablon henüz onaylanmamış olabilir ya da kişi WhatsApp bildirimi istemiyor)'].join(' · '));
      return;
    }
    const b = e.target.closest('[data-act]'); if (!b) return;
    const act = b.dataset.act;
    if (act === 'reject' && !confirm(MAIL ? 'Başvuru reddedilecek ve kişiye nazik bir bilgilendirme e-postası gidecek. Devam edilsin mi?' : 'Bu başvuruyu reddetmek istediğine emin misin?')) return;
    if (act === 'paid' && !confirm('Ödemenin hesaba geçtiğini kontrol ettin mi? Kayıt "Ödendi" olarak işaretlenecek' + (MAIL ? ' ve kişiye "kaydın kesinleşti" e-postası gidecek.' : '.'))) return;
    b.disabled = true;
    const r = await api('/api/admin/applications', {method:'POST', body: JSON.stringify({id: b.dataset.id, action: act})}).catch(() => null);
    if (!r || !r.ok) { alert('İşlem yapılamadı, tekrar dene.'); b.disabled = false; return; }
    const d = await r.json(); APPS = APPS.map(o => o.id === d.application.id ? d.application : o); renderApps();
    if (act === 'approve') {
      const o = d.application;
      const via = [d.mailed ? 'e-postayla (' + o.email + ')' : '', d.wa ? 'WhatsApp\'tan' : ''].filter(Boolean).join(' ve ');
      if (d.wa) alert('Onaylandı. Ödeme linki ' + via + ' otomatik olarak gönderildi.');
      else if (confirm('Onaylandı.' + (d.mailed ? ' Ödeme linki ' + via + ' gönderildi.' : ' E-posta gönderilemedi.') + ' Kişi WhatsApp bildirimlerine izin vermediği için WhatsApp mesajı otomatik gitmedi. Ödeme linkini kendi WhatsApp\'ından göndermek ister misin?')) window.open(waLink(o), '_blank', 'noopener');
    }
  });
  document.querySelectorAll('.adm-tabs .tab').forEach(t => t.addEventListener('click', () => {
    document.querySelectorAll('.adm-tabs .tab').forEach(x => x.setAttribute('aria-selected', x === t));
    $('v-apps').hidden = t.dataset.v !== 'apps' && t.dataset.v !== 'bank'; if (t.dataset.v === 'apps' || t.dataset.v === 'bank') { APP_MODE = t.dataset.v; renderApps(); } $('v-orders').hidden = t.dataset.v !== 'orders' && t.dataset.v !== 'gifts'; if (t.dataset.v === 'orders' || t.dataset.v === 'gifts') { ORD_MODE = t.dataset.v; renderOrders(); } $('v-cap').hidden = t.dataset.v !== 'cap'; $('v-codes').hidden = t.dataset.v !== 'codes'; $('v-subs').hidden = t.dataset.v !== 'subs'; $('v-wa').hidden = t.dataset.v !== 'wa'; WA_ON = t.dataset.v === 'wa'; if (WA_ON) loadWa(); if (t.dataset.v === 'cap') loadCap(); if (t.dataset.v === 'codes') loadCodes(); if (t.dataset.v === 'subs') loadSubs();
    $('v-src').hidden = t.dataset.v !== 'src'; if (t.dataset.v === 'src') loadSrc();
  }));

  // ---- WhatsApp gelen kutusu
  let WA_ON = false, WA_CHATS = [], WA_CUR = null, WA_T = null;
  const waTime = (iso) => { if (!iso) return ''; const d = new Date(iso), n = new Date(); return d.toDateString() === n.toDateString() ? d.toLocaleTimeString('tr-TR', {hour:'2-digit', minute:'2-digit'}) : d.toLocaleDateString('tr-TR', {day:'numeric', month:'short'}) + ' ' + d.toLocaleTimeString('tr-TR', {hour:'2-digit', minute:'2-digit'}); };
  const WHO = {customer:'', bot:'Asistan', panel:'Panel', phone:'Telefon', system:'Bildirim'};
  const fmt = (t) => esc(t).replace(/\*([^*\n]+)\*/g, '<b>$1</b>').replace(/(https?:\/\/[^\s<'"]+)/g, (u) => `<a target="_blank" rel="noopener" href='${u}'>${u}</a>`).replace(/\n/g, '<br>');
  async function loadWa(quiet) {
    if (WA_DENIED) return;
    const r = await api('/api/admin/wa').catch(() => null);
    // Ekip şifresiyle girildiyse WhatsApp sekmesi tamamen gizlenir (sunucu da 403 döner).
    if (r && r.status === 403) { const tb = document.querySelector('.tab[data-v="wa"]'); if (tb) tb.remove(); $('v-wa').hidden = true; WA_ON = false; WA_DENIED = true; return; }
    if (!r || !r.ok) { if (!quiet) $('wa-chats').innerHTML = '<p class="wa-empty">Yüklenemedi.</p>'; return; }
    const d = await r.json(); WA_CHATS = d.chats || [];
    $('wa-bot').checked = d.config.botEnabled !== false;
    if (typeof d.teach === 'string' && document.activeElement !== $('wa-teach') && !$('wa-teach').dataset.dirty) $('wa-teach').value = d.teach;
    const warn = [];
    if (!d.ready.wa) warn.push('WhatsApp bağlantısı henüz kurulmadı (Netlify\'da WA_360_KEY eksik).');
    if (!d.ready.bot) warn.push('Asistan kapalı: Netlify\'da ANTHROPIC_API_KEY eksik.');
    if (d.ready.wa && d.ready.via360 && !d.config.webhookAt) warn.push('360dialog anahtarı tanımlı. Mesajların buraya gelmesi için aşağıdaki “Bağlantıyı kur” düğmesine bir kez bas.');
    const dg = (d.diag || []).filter((x) => x.step !== 'replied').slice(-1)[0];
    const okLast = (d.diag || []).slice(-1)[0];
    if (dg && okLast && okLast.step !== 'replied' && Date.now() - Date.parse(dg.at) < 6 * 3600e3) warn.push('Asistanın son durumu (' + new Date(dg.at).toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit' }) + '): ' + dg.step + ' · ' + dg.info);
    $('wa-warn').hidden = !warn.length; $('wa-warn').textContent = warn.join(' ');
    $('wa-setup').hidden = !(d.ready.via360);
    $('wa-setup').textContent = d.config.webhookAt ? 'Bağlantıyı yenile' : 'Bağlantıyı kur';
    const un = WA_CHATS.reduce((n, c) => n + (c.unread ? 1 : 0), 0); $('n-wa').textContent = un || '';
    renderWaList();
    if (WA_CUR) openWa(WA_CUR, true);
    clearTimeout(WA_T); WA_T = setTimeout(() => { if (WA_ON) loadWa(true); }, 15000);
  }
  function renderWaList() {
    const q = $('wa-q').value.toLowerCase();
    const L = WA_CHATS.filter(c => !q || (c.name + ' ' + c.waid).toLowerCase().includes(q));
    $('wa-chats').innerHTML = L.length ? L.map(c => `<button type="button" class="wa-it${c.waid === WA_CUR ? ' on' : ''}" data-wa="${c.waid}"><span class="wa-n">${esc(c.name || '+' + c.waid)}${c.handoff ? ' <i class="wa-tag">İade talebi</i>' : ''}${c.ticket === 'new' ? ' <i class="wa-tag">Bilet paylaşımı</i>' : c.ticket === 'done' ? ' <i class="wa-tag">Biletler bitti</i>' : ''}</span><span class="wa-t">${waTime(c.lastAt)}</span><span class="wa-l">${c.lastDir === 'out' ? '↪ ' : ''}${esc(c.lastText || '')}</span>${c.unread ? `<b class="wa-u">${c.unread}</b>` : ''}</button>`).join('') : '<p class="wa-empty">Henüz mesaj yok.</p>';
  }
  async function openWa(id, quiet) {
    WA_CUR = id;
    const r = await api('/api/admin/wa?id=' + id).catch(() => null);
    if (!r || !r.ok) return;
    const c = (await r.json()).chat;
    const box = $('wa-conv'), atBottom = !quiet || box.scrollHeight - box.scrollTop - box.clientHeight < 80;
    const keep = quiet && $('wa-txt') ? $('wa-txt').value : '';
    const state = c.botOff ? 'Asistan bu sohbette kapalı' : c.paused ? 'Asistan ' + waTime(c.pausedUntil) + ' saatine kadar susuyor' : 'Asistan bu sohbette açık';
    const last = c.msgs[c.msgs.length - 1] || {};
    const sig = [c.waid, c.msgs.length, last.at, last.status, state, c.window, c.handoff, c.ticket, c.optOut, c.botOff].join('|');
    if (quiet && box.dataset.sig === sig && $('wa-txt')) return;
    box.dataset.sig = sig;
    box.innerHTML = `<div class="wa-h"><div><b>${esc(c.name || '+' + c.waid)}</b> <a href="https://wa.me/${c.waid}" target="_blank" rel="noopener">+${c.waid}</a>${c.optOut ? ' <i class="wa-tag">Bildirim istemiyor</i>' : ''}<br><small>${state}</small></div><div class="wa-acts">${c.paused ? '<button class="btn ghost" data-wa-act="resume">Asistanı şimdi devam ettir</button>' : ''}${c.handoff ? '<button class="btn ghost" data-wa-act="resume">İade talebi işaretini kaldır</button>' : ''}${c.ticket ? '<button class="btn ghost" data-wa-act="ticket">Bilet işaretini kaldır</button>' : ''}<button class="btn ghost" data-wa-act="bot">${c.botOff ? 'Asistanı aç' : 'Asistanı kapat'}</button><button class="btn ghost" data-wa-act="delete">Sil</button></div></div>
      <div class="wa-msgs">${c.msgs.map(m => `<div class="wa-m ${m.dir}${m.by === 'bot' ? ' bot' : ''}"><div>${fmt(m.text)}</div><small>${WHO[m.by] ? WHO[m.by] + ' · ' : ''}${waTime(m.at)}${m.dir === 'out' && m.status ? ' · ' + ({sent:'gönderildi', delivered:'iletildi', read:'okundu', failed:'iletilemedi'}[m.status] || '') : ''}</small></div>`).join('')}</div>
      ${c.window ? `<form class="wa-f" id="wa-f"><textarea id="wa-txt" rows="2" placeholder="Mesaj yaz… (gönderince asistan 1 saat susar)" required></textarea><button class="btn solid" type="submit">Gönder</button></form>` : '<p class="wa-closed">Müşterinin son mesajının üzerinden 24 saat geçti. WhatsApp kuralları gereği artık serbest mesaj gönderilemiyor; müşteri yeniden yazınca buradan cevap verebilirsin ya da telefondaki uygulamadan arayabilirsin.</p>'}`;
    if (keep && $('wa-txt')) $('wa-txt').value = keep;
    const ms = box.querySelector('.wa-msgs'); if (ms && atBottom) ms.scrollTop = ms.scrollHeight;
    const it = WA_CHATS.find(x => x.waid === id); if (it && it.unread) { it.unread = 0; renderWaList(); $('n-wa').textContent = WA_CHATS.filter(x => x.unread).length || ''; }
    document.querySelectorAll('.wa-it').forEach(b => b.classList.toggle('on', b.dataset.wa === id));
  }
  $('wa-teach').addEventListener('input', () => { $('wa-teach').dataset.dirty = '1'; });
  $('wa-teach-save').addEventListener('click', async e => {
    e.target.disabled = true;
    const r = await api('/api/admin/wa', {method:'POST', body: JSON.stringify({action:'teach', teach: $('wa-teach').value})}).catch(() => null);
    e.target.disabled = false;
    if (r && r.ok) { delete $('wa-teach').dataset.dirty; $('wa-teach-msg').textContent = 'Kaydedildi. Asistan bir sonraki mesajdan itibaren bunu kullanır.'; }
    else $('wa-teach-msg').textContent = 'Kaydedilemedi, tekrar dene.';
  });
  $('wa-setup').addEventListener('click', async e => {
    e.target.disabled = true;
    const r = await api('/api/admin/wa', {method:'POST', body: JSON.stringify({action:'setup'})}).catch(() => null);
    e.target.disabled = false;
    const d = r ? await r.json().catch(() => ({})) : {};
    alert(r && r.ok ? 'Bağlantı kuruldu. Artık NO Tiyatro numarasına gelen mesajlar burada görünecek.' : 'Bağlantı kurulamadı. ' + (d.detail || ''));
    loadWa(true);
  });
  $('wa-chats').addEventListener('click', e => { const b = e.target.closest('[data-wa]'); if (b) openWa(b.dataset.wa); });
  $('wa-q').addEventListener('input', renderWaList);
  $('wa-bot').addEventListener('change', async e => {
    if (!e.target.checked && !confirm('Asistanı tüm sohbetlerde kapatmak istiyor musun? Mesajlar yine burada görünmeye devam eder.')) { e.target.checked = true; return; }
    await api('/api/admin/wa', {method:'POST', body: JSON.stringify({action:'config', botEnabled: e.target.checked})});
  });
  $('wa-conv').addEventListener('submit', async e => {
    if (e.target.id !== 'wa-f') return; e.preventDefault();
    const t = $('wa-txt').value.trim(); if (!t) return;
    const btn = e.target.querySelector('button'); btn.disabled = true;
    const r = await api('/api/admin/wa', {method:'POST', body: JSON.stringify({action:'send', id: WA_CUR, text: t})}).catch(() => null);
    btn.disabled = false;
    if (!r || !r.ok) { const d = r ? await r.json().catch(() => ({})) : {}; alert(d.error === 'window_closed' ? '24 saatlik mesaj süresi dolmuş; müşteri yeniden yazınca cevap verebilirsin.' : 'Gönderilemedi. ' + (d.detail || '')); return; }
    $('wa-txt').value = ''; openWa(WA_CUR); loadWa(true);
  });
  $('wa-conv').addEventListener('click', async e => {
    const b = e.target.closest('[data-wa-act]'); if (!b) return;
    const a = b.dataset.waAct, c = WA_CHATS.find(x => x.waid === WA_CUR) || {};
    if (a === 'delete' && !confirm('Bu sohbet panelden kalıcı olarak silinsin mi? (Müşterinin telefonundaki mesajlar silinmez.)')) return;
    const body = a === 'bot' ? {action:'bot', id: WA_CUR, off: !c.botOff} : {action: a, id: WA_CUR, confirm: true};
    await api('/api/admin/wa', {method:'POST', body: JSON.stringify(body)});
    if (a === 'delete') { WA_CUR = null; $('wa-conv').innerHTML = '<p class="wa-empty">Soldan bir sohbet seç.</p>'; }
    loadWa(true);
  });
  const CST = {open:'Kayıtlar devam ediyor', few:'Son yerler', full:'Kontenjan doldu', closed:'Kayıtlar kapandı'};
  const MODE = {auto:'Otomatik', pre:'Ön kayıt açık', open:'Kayıtlar devam ediyor', few:'Son yerler', full:'Kontenjan doldu', closed:'Kayıtlar kapandı'};
  async function loadCap(d) {
    if (!d) { const r = await api('/api/admin/status').catch(() => null); if (!r || !r.ok) { $('caplist').innerHTML = '<p>Yüklenemedi.</p>'; return; } d = await r.json(); }
    $('caplist').innerHTML = d.programs.map(p => `<form class="capc" data-id="${esc(p.id)}">
      <div class="caph"><b>${esc(p.title)}</b><span class="cst ${p.state}">${CST[p.state]}${p.left != null ? ' · ' + p.left + ' yer' : ''}</span></div>
      <p class="capn">${p.cap ? `${p.taken} / ${p.cap} dolu` : 'Kontenjan girilmedi'} · ${p.paid} ödendi · ${p.held} ödeme bekliyor · ${p.offline} site dışı</p>
      <div class="capf"><label>Toplam kontenjan<input name="capacity" type="number" min="0" value="${p.cap || 0}"></label>
      <label>Site dışı kayıt<input name="offline" type="number" min="0" value="${p.offline || 0}"></label>
      <label>Sitede görünen durum<select name="mode">${Object.entries(MODE).map(([k, l]) => `<option value="${k}"${k === p.mode ? ' selected' : ''}>${l}</option>`).join('')}</select></label>
      <label>Kayıtların kapanacağı zaman<input name="closeAt" type="datetime-local" class="wide" value="${p.closeAt ? esc(p.closeAt.slice(0, 16)) : ''}"></label></div>
      ${p.editable ? `<div class="capf capp"><label>Fiyat (KDV hariç, TL)<input name="net" inputmode="numeric" value="${p.net ?? ''}" placeholder="${p.base.net ?? ''}"></label>
      <label>Birlikte Gel · 2 kişi (KDV hariç)<input name="pairNet" inputmode="numeric" value="${p.pairNet ?? (p.base.pairNet ? 0 : '')}" placeholder="${p.base.pairNet ?? ''}"></label>
      <label>Taksit (en fazla)<select name="maxInstallment">${[1,2,3,6,9,12].map(n => `<option value="${n}"${n === p.maxInstallment ? ' selected' : ''}>${n === 1 ? 'Tek çekim' : n + ' taksit'}</option>`).join('')}</select></label>
      <span class="capv">${p.price ? `Ödeme sayfasında: <b>${tlx(p.price)}</b> (KDV %${p.vat} dahil)${p.pair ? ` · Birlikte Gel: <b>${tlx(p.pair)}</b>` : ' · Birlikte Gel kapalı'}` : 'Fiyat girilmedi: ödeme sayfası açılmaz'}${p.base.net != null && p.net !== p.base.net ? ` · <i>ilk fiyat ${tlx(p.base.net)} + KDV</i>` : ''}</span></div>` : '<p class="capn">Bu programın fiyatı üyelik sayfasında metin olarak yazılı; değiştirmek için bana yaz.</p>'}
      <div class="capf"><button class="btn solid" type="submit">Kaydet</button>${p.closeAt ? `<span class="capv">Kayıtlar ${esc(new Date(p.closeAt).toLocaleString('tr-TR', {dateStyle:'long', timeStyle:'short', timeZone:'Europe/Istanbul'}))}’de kapanır</span>` : ''}</div></form>`).join('');
  }
  const tlx = n => Number(n).toLocaleString('tr-TR') + ' TL';
  $('caplist').addEventListener('submit', async e => {
    e.preventDefault(); const f = e.target, b = f.querySelector('button[type=submit]');
    const body = {id: f.dataset.id, capacity: f.capacity.value, offline: f.offline.value, mode: f.mode.value, closeAt: f.closeAt.value};
    if (f.net) { body.net = f.net.value.trim(); body.pairNet = f.pairNet.value.trim(); body.maxInstallment = f.maxInstallment.value; }
    if (f.net && body.net && f.net.defaultValue !== body.net && !confirm(`Fiyat ${tlx(body.net.replace(/\D/g, ''))} + KDV olacak. Sitede ve ödeme sayfasında hemen geçerli olur; onaylanıp henüz ödeme yapmamış kişiler de yeni fiyatı öder. Devam edilsin mi?`)) return;
    b.disabled = true; b.textContent = 'Kaydediliyor';
    const r = await api('/api/admin/status', {method:'POST', body: JSON.stringify(body)}).catch(() => null);
    if (!r || !r.ok) { const er = r ? await r.json().catch(() => ({})) : {}; alert(er.error === 'net' ? 'Fiyat en az 100 TL olmalı.' : er.error === 'pair' ? 'Birlikte Gel fiyatı iki kişilik tek kayıttan fazla olamaz.' : 'Kaydedilemedi.'); b.disabled = false; b.textContent = 'Kaydet'; return; }
    loadCap(await r.json());
  });
  const SRCN = {'google-ads':'Google reklamı', google:'Google arama', instagram:'Instagram', facebook:'Facebook', whatsapp:'WhatsApp', direct:'Doğrudan / link', youtube:'YouTube', linkedin:'LinkedIn', x:'X (Twitter)', bing:'Bing', yandex:'Yandex', tiktok:'TikTok', unknown:'Bilinmiyor (eski kayıt)'};
  const srcName = s => SRCN[s] || s;
  async function loadSrc() {
    $('srcbox').innerHTML = '<p class="caphelp">Yükleniyor…</p>';
    const r = await api('/api/admin/sources?days=' + $('srcdays').value).catch(() => null);
    if (!r || !r.ok) { $('srcbox').innerHTML = '<p class="caphelp">Yüklenemedi.</p>'; return; }
    const d = await r.json(), pct = (a, b) => b ? Math.round(a * 100 / b) + '%' : '–';
    const sum = d.sources.reduce((t, x) => ({apps: t.apps + x.apps, paid: t.paid + x.paid, rev: t.rev + x.revenue}), {apps: 0, paid: 0, rev: 0});
    $('srcbox').innerHTML = `<div class="srck"><div><b>${sum.apps}</b>başvuru</div><div><b>${sum.paid}</b>ödeme</div><div><b>${tlx(Math.round(sum.rev))}</b>ciro</div></div>
      <table class="srct"><thead><tr><th>Kaynak</th><th>Ziyaretçi</th><th>Başvuru</th><th>Ziyaretçiden başvuruya</th><th>Onaylanan</th><th>Ödenen</th><th>Ciro</th></tr></thead><tbody>
      ${d.sources.map(x => `<tr><td><b>${esc(srcName(x.source))}</b></td><td>${x.source === 'unknown' ? '–' : x.visitors}</td><td>${x.apps}</td><td>${x.source === 'unknown' ? '–' : pct(x.apps, x.visitors)}</td><td>${x.approved}</td><td>${x.paid}</td><td>${x.revenue ? tlx(Math.round(x.revenue)) : '–'}</td></tr>`).join('') || '<tr><td colspan="7">Bu dönemde veri yok.</td></tr>'}</tbody></table>
      ${d.programs.length ? `<h3 class="srch">Program bazında</h3><table class="srct"><thead><tr><th>Kaynak</th><th>Program</th><th>Başvuru</th><th>Ödenen</th></tr></thead><tbody>${d.programs.map(x => `<tr><td>${esc(srcName(x.source))}</td><td>${esc(x.program)}</td><td>${x.apps}</td><td>${x.paid}</td></tr>`).join('')}</tbody></table>` : ''}
      ${d.campaigns.length ? `<h3 class="srch">Kampanyalar (utm_campaign)</h3><p class="caphelp">${d.campaigns.map(([k, n]) => `${esc(k)}: <b>${n}</b>`).join(' · ')}</p>` : ''}
      ${d.refs.length ? `<h3 class="srch">Site içi yönlendirmeler</h3><p class="caphelp">${d.refs.map(([k, n]) => `${esc(k === 'bgpop' ? 'Birlikte Gel pop-up’ı' : k)}: <b>${n}</b>`).join(' · ')}</p>` : ''}
      <p class="caphelp">Kaynak, kişinin siteye ilk girdiği sayfanın nereden açıldığına göre belirlenir (aynı ziyaret içinde). Kaynak takibi 13 Aralık 2026’da başladı; daha önceki başvurular “Bilinmiyor” görünür. Ziyaretçi sayıları en fazla son 90 günü kapsar. Ciroya kartla ve havaleyle alınan ödemeler girer.</p>`;
  }
  $('srcdays').addEventListener('change', loadSrc); $('srcref').addEventListener('click', loadSrc);
  let CPROGS = [], CODES = [];
  const day = s => s ? s.split('-').reverse().join('.') : '';
  let SUBS = [];
  async function loadSubs() {
    const r = await api('/api/admin/subscribers').catch(() => null);
    if (!r || !r.ok) { $('srows').innerHTML = '<tr><td colspan="5">Yüklenemedi.</td></tr>'; return; }
    const d = await r.json(); SUBS = d.list || []; $('n-subs').textContent = SUBS.length;
    if (!d.octopus) $('soctmsg').textContent = 'EmailOctopus bağlı değil: Netlify’da EMAILOCTOPUS_API_KEY ve EMAILOCTOPUS_LIST_ID girilmeli.';
    $('sstats').innerHTML = `<div><b>${d.stats.total}</b>gönderime hazır kişi</div><div><b>${d.stats.confirmed}</b>bülten formundan onaylı</div><div><b>${d.stats.pending}</b>onay bekleyen</div><div><b>${d.stats.unsubscribed}</b>abonelikten çıkan</div>`;
    $('srows').innerHTML = SUBS.map(x => `<tr><td>${esc(x.email)}</td><td>${esc(x.name)}</td><td>${esc((x.lang || '').toUpperCase())}</td><td>${esc(x.sources.join(', '))}</td><td>${esc(x.consentAt ? dt(x.consentAt) : '')}</td></tr>`).join('') || '<tr><td colspan="5">Henüz kimse yok.</td></tr>';
  }
  $('soct').addEventListener('click', async () => {
    const btn = $('soct'), msg = $('soctmsg'); btn.disabled = true; let off = 0, tot = {added: 0, exists: 0, errors: 0};
    try {
      while (off !== null) {
        msg.textContent = 'Aktarılıyor…';
        const r = await api('/api/admin/subscribers', {method: 'POST', body: JSON.stringify({offset: off})});
        const d = await r.json().catch(() => ({}));
        if (!r.ok) { msg.textContent = d.error === 'octopus_not_configured' ? 'EmailOctopus bağlı değil: Netlify’da EMAILOCTOPUS_API_KEY ve EMAILOCTOPUS_LIST_ID girilmeli.' : 'Aktarım başarısız.'; break; }
        tot.added += d.added; tot.exists += d.exists; tot.errors += d.errors; off = d.next;
        msg.textContent = `${tot.added} yeni kişi eklendi · ${tot.exists} zaten listede` + (tot.errors ? ` · ${tot.errors} hata` : '');
      }
    } finally { btn.disabled = false; }
  });
  let INV = [];
  $('invfile').addEventListener('change', async e => {
    const f = e.target.files[0]; if (!f) return;
    const lines = (await f.text()).replace(/^\ufeff/, '').split(/\r?\n/).filter(Boolean);
    INV = lines.slice(1).map(l => { const c = l.split(','); return {email: (c[0] || '').trim(), name: (c[1] || '').trim()}; }).filter(x => x.email.includes('@'));
    $('invmsg').textContent = INV.length + ' kişi hazır.'; $('invsend').disabled = !INV.length;
  });
  $('invsend').addEventListener('click', async () => {
    if (!confirm(INV.length + ' kişiye izin maili gönderilsin mi?')) return;
    const btn = $('invsend'), msg = $('invmsg'); btn.disabled = true; const t = {sent: 0, skipped: 0, invalid: 0, failed: 0};
    for (let i = 0; i < INV.length; i += 8) {
      const r = await api('/api/admin/invite', {method: 'POST', body: JSON.stringify({recipients: INV.slice(i, i + 8)})}).catch(() => null);
      const d = r ? await r.json().catch(() => ({})) : {};
      if (!r || !r.ok) { msg.textContent = d.error === 'mail_not_configured' ? 'E-posta ayarı yok (SMTP).' : 'Gönderim durdu, tekrar basabilirsin; gidenlere yeniden gitmez.'; btn.disabled = false; return; }
      for (const k in t) t[k] += d[k] || 0;
      msg.textContent = `Gönderildi: ${t.sent} · atlandı: ${t.skipped}` + (t.failed ? ` · hata: ${t.failed}` : '') + ` (${Math.min(i + 8, INV.length)}/${INV.length})`;
    }
    msg.textContent += ' · Bitti.';
  });
  $('scsv').addEventListener('click', () => {
    const csv = ['email;ad;dil;kaynak;izin_tarihi'].concat(SUBS.map(x => [x.email, x.name, x.lang, x.sources.join(', '), x.consentAt].map(v => '"' + String(v ?? '').replace(/"/g, '""') + '"').join(';'))).join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + csv], {type:'text/csv'})); a.download = 'notiyatro-bulten-listesi.csv'; a.click();
  });
  async function loadCodes(d) {
    if (!d) { const r = await api('/api/admin/codes').catch(() => null); if (!r || !r.ok) { $('codelist').innerHTML = '<p>Yüklenemedi.</p>'; return; } d = await r.json(); }
    CPROGS = d.programs; CODES = d.codes;
    if (!$('codeprogs').children.length) $('codeprogs').innerHTML = CPROGS.map(p => `<label class="chk"><input type="checkbox" value="${esc(p.id)}"> ${esc(p.title)}</label>`).join('');
    const pt = id => (CPROGS.find(p => p.id === id) || {title: id}).title;
    $('codelist').innerHTML = CODES.map(c => `<div class="capc codec${c.active ? '' : ' off'}">
      <div class="caph"><b class="cc">${esc(c.code)}</b><span class="cst ${c.active ? 'open' : 'closed'}">${c.active ? 'Aktif' : 'Kapalı'}</span></div>
      <p class="capn"><b>${c.type === 'gift' ? 'Hediye çeki · bakiye ' + esc(c.balance) + ' / ' + esc(c.value) + ' TL' : (c.type === 'amount' ? esc(c.value) + ' TL' : '%' + esc(c.value)) + ' indirim'}</b> · ${c.programs && c.programs.length ? c.programs.map(pt).map(esc).join(', ') : 'Tüm programlar'}${c.from || c.until ? ' · ' + (c.from ? day(c.from) : '…') + ' – ' + (c.until ? day(c.until) : '…') : ''}<br>Kullanım: <b>${c.uses || 0}${c.maxUses ? ' / ' + c.maxUses : ''}</b>${c.onePerPerson ? ' · kişi başı 1 kez' : ''}${c.allowCount ? ' · <b>kişiye özel: ' + c.allowCount + ' kişi</b>' : ''}${c.note ? ' · ' + esc(c.note) : ''}</p>
      <div class="capf"><button class="btn ghost" data-cact="edit" data-code="${esc(c.code)}">Düzenle</button><button class="btn ghost" data-cact="toggle" data-code="${esc(c.code)}">${c.active ? 'Kapat' : 'Aç'}</button><button class="btn ghost" data-cact="copy" data-code="${esc(c.code)}">Kopyala</button><button class="btn ghost" data-cact="delete" data-code="${esc(c.code)}">Sil</button></div></div>`).join('') || '<p>Henüz kod yok.</p>';
  }
  $('codegen').addEventListener('click', () => { const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; let k = ''; for (let i = 0; i < 8; i++) k += A[Math.floor(Math.random() * A.length)]; $('codef').code.value = 'NO-' + k; });
  $('codef').addEventListener('submit', async e => {
    e.preventDefault(); const f = e.target, b = f.querySelector('button[type=submit]');
    const body = {code: f.code.value, type: f.type.value, value: f.value.value, from: f.from.value, until: f.until.value, maxUses: f.maxUses.value, onePerPerson: f.onePerPerson.checked, note: f.note.value, allow: f.allow.value,
      programs: [...$('codeprogs').querySelectorAll('input:checked')].map(i => i.value), isNew: !f.dataset.edit};
    if (body.type === 'percent' && +body.value > 99) { $('codemsg').textContent = 'Yüzde en fazla 99 olabilir.'; return; }
    b.disabled = true;
    const r = await api('/api/admin/codes', {method:'POST', body: JSON.stringify(body)}).catch(() => null);
    b.disabled = false;
    if (!r || !r.ok) { const j = r ? await r.json().catch(() => ({})) : {}; $('codemsg').textContent = j.error === 'exists' ? 'Bu kod zaten var. Düzenlemek için listeden "Düzenle"ye bas.' : 'Kaydedilemedi.'; return; }
    f.reset(); delete f.dataset.edit; f.code.readOnly = false; $('codeprogs').querySelectorAll('input').forEach(i => i.checked = false);
    $('codemsg').textContent = 'Kaydedildi.'; setTimeout(() => $('codemsg').textContent = '', 2500); loadCodes(await r.json());
  });
  $('codelist').addEventListener('click', async e => {
    const b = e.target.closest('[data-cact]'); if (!b) return; const code = b.dataset.code, act = b.dataset.cact;
    if (act === 'copy') { try { await navigator.clipboard.writeText(code); b.textContent = 'Kopyalandı'; setTimeout(() => b.textContent = 'Kopyala', 1500); } catch {} return; }
    if (act === 'edit') { const c = CODES.find(x => x.code === code), f = $('codef'); if (!c) return; f.dataset.edit = '1'; f.code.value = c.code; f.code.readOnly = true; f.type.value = c.type; f.value.value = c.value; f.from.value = c.from || ''; f.until.value = c.until || ''; f.maxUses.value = c.maxUses || ''; f.onePerPerson.checked = !!c.onePerPerson; f.note.value = c.note || ''; f.allow.value = (c.allow || []).join('\n');
      $('codeprogs').querySelectorAll('input').forEach(i => i.checked = (c.programs || []).includes(i.value)); f.scrollIntoView({behavior:'smooth', block:'start'}); return; }
    if (act === 'delete' && !confirm(code + ' kodu silinsin mi? Kullanım geçmişi de silinir. Sadece kapatmak istersen "Kapat"ı kullan.')) return;
    const r = await api('/api/admin/codes', {method:'POST', body: JSON.stringify({code, action: act})}).catch(() => null);
    if (!r || !r.ok) { alert('İşlem yapılamadı.'); return; } loadCodes(await r.json());
  });
  $('login').addEventListener('submit', e => { e.preventDefault(); pw = $('pw').value; try { sessionStorage.setItem('no_adm', pw); } catch {} $('lerr').hidden = true; load(); });
  ['ast', 'apr'].forEach(id => $(id).addEventListener('change', renderApps)); $('aq').addEventListener('input', renderApps);
  $('reload').addEventListener('click', load);
  $('out').addEventListener('click', () => { pw = ''; try { sessionStorage.removeItem('no_adm'); } catch {} APPS = []; ORDERS = []; $('panel').hidden = true; $('login').hidden = false; $('pw').value = ''; });
  $('acsv').addEventListener('click', () => {
    const cols = ['createdAt','id','status','program','trackLabel','name','birth','city','email','phone','instagram','english','student','school','last','why','cvName','marketing','approvedAt','paidAt'];
    const csv = [cols.join(';')].concat(filtered().map(o => cols.map(c => '"' + String(o[c] ?? '').replace(/"/g, '""').replace(/\r?\n/g, ' ') + '"').join(';'))).join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['﻿' + csv], {type:'text/csv'})); a.download = 'notiyatro-basvurular.csv'; a.click();
  });
  if (pw) load();
  setInterval(() => { if (!$('panel').hidden && document.visibilityState === 'visible') load(); }, 60000);
}
</script>"""
    css = ADMIN_CSS + """
.codef{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:12px;align-items:end;border:1.5px solid #000;border-radius:16px;padding:18px;margin:0 0 18px;background:#fff}
.codef label{display:grid;gap:4px;font-size:12px;font-weight:800;color:#555}
.codef textarea{font:600 14px Urbanist,system-ui,sans-serif;padding:8px 10px;border:1.5px solid #bbb;border-radius:10px;resize:vertical}
.codef input:not([type=checkbox]),.codef select{font:600 15px Urbanist,system-ui,sans-serif;padding:8px 10px;border:1.5px solid #bbb;border-radius:10px;min-width:0}
.codef .wide{grid-column:1/-1}.codef fieldset{border:0;padding:0;margin:0}.codef legend{font-size:12px;font-weight:800;color:#555;margin-bottom:6px}
.codef .chk,.codeprogs .chk{display:flex;gap:8px;align-items:center;font-size:14px;font-weight:600;color:#000}
.codeprogs{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px}
.codemsg{font-size:13px;font-weight:700;margin-left:8px}
.codec .cc{font-family:ui-monospace,Menlo,monospace;font-size:17px;letter-spacing:.05em}.codec.off{opacity:.6}
.wa-top{display:flex;gap:16px;align-items:flex-start;justify-content:space-between;flex-wrap:wrap}.wa-tr{display:flex;gap:14px;align-items:center;flex-wrap:wrap}.wa-sw{display:flex;gap:8px;align-items:center;font-weight:800;margin:18px 0;white-space:nowrap}.wa-sw input{width:20px;height:20px;accent-color:var(--red)}
.btn.red{background:var(--red);border-color:var(--red);color:#fff}.remind-note{align-self:center;font-size:12px;color:#777}
.wa-teach{margin:0 0 16px;border:2px solid #000;border-radius:16px;padding:12px 16px;background:#fff}.wa-teach summary{font-weight:800;cursor:pointer}.wa-teach textarea{width:100%;box-sizing:border-box;font:inherit;font-size:15px;padding:12px;border:1.5px solid #bbb;border-radius:12px;margin:8px 0}
.wa-box{display:grid;grid-template-columns:320px 1fr;border:2px solid #000;border-radius:16px;overflow:hidden;height:min(72vh,720px);background:#fff}
.wa-list{border-right:2px solid #000;display:flex;flex-direction:column;min-height:0}.wa-list input{margin:10px;padding:10px 12px;border:1.5px solid #ccc;border-radius:10px;font:inherit}
#wa-chats{overflow-y:auto;flex:1}.wa-it{display:grid;grid-template-columns:1fr auto;gap:2px 8px;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid #eee;padding:12px 14px;cursor:pointer;font:inherit;position:relative}
.wa-it:hover{background:#F3EFD8}.wa-it.on{background:#E0DBBA}.wa-n{font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.wa-t{font-size:12px;color:#666}.wa-l{grid-column:1/-1;font-size:13px;color:#555;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding-right:28px}
.wa-u{position:absolute;right:12px;bottom:12px;background:var(--red);color:#fff;border-radius:999px;font-size:12px;min-width:20px;height:20px;display:grid;place-items:center;padding:0 6px}
.wa-tag{font-style:normal;font-size:11px;font-weight:800;background:var(--red);color:#fff;border-radius:999px;padding:2px 8px;vertical-align:middle}
.wa-conv{display:flex;flex-direction:column;min-height:0}.wa-empty{color:#666;padding:24px;margin:0}
.wa-h{display:flex;justify-content:space-between;gap:12px;align-items:center;flex-wrap:wrap;padding:12px 16px;border-bottom:2px solid #000;background:#F3EFD8}.wa-h small{color:#555}.wa-h a{color:#000}.wa-acts{display:flex;gap:6px;flex-wrap:wrap}.wa-acts .btn{padding:6px 12px;font-size:13px}
.wa-msgs{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:8px;background:#F3EFD8 linear-gradient(#F3EFD8,#efe9cc)}
.wa-m{max-width:78%;padding:9px 12px;border-radius:14px;background:#fff;line-height:1.45;font-size:15px;box-shadow:0 1px 0 rgba(0,0,0,.08);word-wrap:break-word}.wa-m small{display:block;font-size:11px;color:#777;margin-top:4px}
.wa-m.in{align-self:flex-start;border-bottom-left-radius:4px}.wa-m.out{align-self:flex-end;background:#000;color:#F3EFD8;border-bottom-right-radius:4px}.wa-m.out small{color:#bbb}.wa-m.out a{color:#F3EFD8}.wa-m.out.bot{background:#E4452F;color:#fff}.wa-m.out.bot small{color:#ffe1dc}
.wa-f{display:flex;gap:8px;padding:10px;border-top:2px solid #000}.wa-f textarea{flex:1;resize:vertical;border:1.5px solid #ccc;border-radius:10px;padding:10px;font:inherit}.wa-closed{margin:0;padding:12px 16px;border-top:2px solid #000;font-size:14px;color:#444;background:#fff}
@media(max-width:800px){.wa-box{grid-template-columns:1fr;height:auto}.wa-list{border-right:0;border-bottom:2px solid #000;max-height:280px}.wa-conv{height:70vh}}
.caphelp{font-size:14px;color:#444;line-height:1.55;max-width:760px;margin:18px 0}
.caplist{display:grid;gap:12px}
.capc{border:1.5px solid #ddd;border-radius:14px;padding:16px 18px;background:#fff}
.caph{display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:space-between}
.cst{font-size:12px;font-weight:800;padding:3px 10px;border-radius:999px;background:#e7f4ea;color:#16632b}.cst.few{background:#fff1d6;color:#8a5300}.cst.full{background:#fde9e6;color:#9b2a18}.cst.closed{background:#eee;color:#555}
.capn{font-size:13px;color:#666;margin:6px 0 12px}
.capf{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end}
.capf label{display:grid;gap:4px;font-size:12px;font-weight:800;color:#555}
.capf input,.capf select{font:600 15px Urbanist,system-ui,sans-serif;padding:8px 10px;border:1.5px solid #bbb;border-radius:10px;min-width:0;width:130px}
.capf select{width:auto}
.capf+.capf{margin-top:12px}.capf input.wide{width:210px}.capp{padding-top:12px;border-top:1px dashed #ddd}.capv{font-size:13px;color:#555;align-self:center}
.srck{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}.srck div{border:1.5px solid #ddd;border-radius:14px;padding:12px 18px;background:#fff;font-size:13px;color:#666;min-width:120px}.srck b{display:block;font-size:24px;color:#000}
.srct{width:100%;border-collapse:collapse;background:#fff;border:1.5px solid #ddd;border-radius:14px;overflow:hidden;font-size:14px}.srct th,.srct td{text-align:left;padding:10px 12px;border-bottom:1px solid #eee}.srct th{font-size:12px;color:#555;background:#faf8ef}
.srch{font-size:16px;margin:22px 0 8px}
@media(max-width:700px){.srct{display:block;overflow-x:auto;white-space:nowrap}}
.adm-tabs{display:flex;gap:6px;border-bottom:2px solid #000;margin:28px 0 0;overflow-x:auto;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.adm-tabs::-webkit-scrollbar{display:none}
.langs{display:none!important}
.btn.del{color:#b3261e;border-color:#e3b0ab}.btn.del:hover{background:#fdecea}.adm td .btn.del{padding:6px 14px;font-size:13px;white-space:nowrap}
@media(max-width:700px){.adm-tabs{flex-wrap:wrap;overflow:visible;gap:2px 0}.adm-tabs .tab{font-size:15px;padding:9px 11px}}
.adm-tabs .tab{flex:0 0 auto;white-space:nowrap;line-height:1.2;appearance:none;background:none;border:0;font:800 17px Urbanist,system-ui,sans-serif;padding:12px 16px;cursor:pointer;color:#666;border-bottom:4px solid transparent;margin-bottom:-2px}
.adm-tabs .tab[aria-selected=true]{color:#000;border-bottom-color:var(--red)}
.adm-tabs .n{display:inline-grid;place-items:center;min-width:22px;height:22px;border-radius:999px;background:var(--red);color:#fff;font-size:12px;margin-left:6px;padding:0 6px}
.adm-tabs .n:empty{display:none}
.adm-stats .warn{background:#fff4d6;color:#7a5600;font-weight:700}.adm-stats .okm{background:#e7f4ea;color:#16632b;font-weight:700}
.alist{display:grid;gap:12px}
.acard{border:1.5px solid rgba(0,0,0,.15);border-radius:16px;padding:0;background:#fff}
.acard summary{list-style:none;cursor:pointer;display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:16px 18px}
.acard summary::-webkit-details-marker{display:none}
.acard summary b{font-size:17px}.acard .ap{color:#333;font-weight:600}.acard .ad{margin-left:auto;color:#777;font-size:13px}
.abody{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:24px;padding:0 18px 8px}
.ainfo{margin:0;display:grid;gap:8px}.ainfo div{display:grid;grid-template-columns:140px 1fr;gap:10px}.ainfo dt{font-size:13px;font-weight:800;color:#666}.ainfo dd{margin:0;overflow-wrap:anywhere}
.awhy h4{margin:0 0 6px;font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:#666}.awhy p{margin:0 0 10px;line-height:1.55;white-space:pre-line}.awhy .small{font-size:13px;color:#777}
.aacts{display:flex;gap:8px;flex-wrap:wrap;padding:12px 18px 18px;border-top:1px solid rgba(0,0,0,.08)}
.aacts .btn{min-height:40px;font-size:14px;cursor:pointer;white-space:normal}
.pairb{display:inline-block;margin-left:6px;padding:2px 9px;border-radius:999px;background:#E4452F;color:#fff;font-size:12px;font-weight:700;vertical-align:middle}.st.approved{background:#fff4d6;color:#7a5600}.st.payment_reported{background:#e4efff;color:#1a4fa0}.st.rejected{background:#eee;color:#777}
@media(max-width:760px){.abody{grid-template-columns:1fr}.ainfo div{grid-template-columns:110px 1fr}.acard .ad{margin-left:0;width:100%}}
"""
    return shell('tr', '../', '../en/', 'Yönetim — NO Tiyatro', css, body, js, noindex=True)

from legal_text import PAGES as LEGAL
LEGAL_CSS = '''
.lg{max-width:780px}
.lg h1{margin-bottom:10px}
.lg .lg-meta{color:#555;font-weight:700;margin:0 0 26px}
.lg h2{font-size:20px;margin:30px 0 10px}
.lg p,.lg li{line-height:1.65;font-size:16px}
.lg ul{padding-left:22px}
.lg a{color:inherit;font-weight:700}
.lg-firm{display:grid;gap:8px;margin:0;background:#F6F4EA;border-radius:16px;padding:18px 20px}
.lg-firm div{display:grid;grid-template-columns:170px 1fr;gap:12px}
.lg-firm dt{font-weight:800;font-size:14px}.lg-firm dd{margin:0}
.lg-nav{display:flex;gap:8px;flex-wrap:wrap;margin:34px 0 0}
.lg-nav a{border:1.5px solid #000;border-radius:999px;padding:8px 14px;font-size:14px;text-decoration:none}
.lg-nav a[aria-current=page]{background:#000;color:#fff}
.lg-date{color:#666;font-size:14px;margin-top:30px}
@media(max-width:560px){.lg-firm div{grid-template-columns:1fr;gap:2px}}
'''
def legal_page(slug):
    title, fn = LEGAL[slug]
    nav = ''.join(f'<a href="../{k}/"' + (' aria-current="page"' if k == slug else '') + f'>{v[0]}</a>' for k, v in LEGAL.items())
    body = f'<section class="band"><div class="wrap lg"><p class="kick2">NO Tiyatro · Yasal</p><h1>{title}</h1>{fn()}<p class="lg-date">Son güncelleme: 10 Aralık 2026</p><nav class="lg-nav" aria-label="Yasal metinler">{nav}</nav></div></section>'
    return shell('tr', '../../', '../../en/', f'{title} — NO Tiyatro', LEGAL_CSS, body, '')

out = {
  'odeme/index.html': pay_page('tr').replace('__INVX__', '{}'),
  'en/payment/index.html': pay_page('en').replace('__INVX__', __import__('json').dumps(__import__('inv_i18n').INV, ensure_ascii=False)),
  'odeme/sonuc/index.html': result_page('tr'),
  'en/payment/result/index.html': result_page('en'),
  'yonetim/index.html': admin_page(),
  'basvuru/index.html': apply_page('tr'),
  'en/apply/index.html': apply_page('en'),
}
from gift_page import gift_page as _gp
_ns = re.search(r'<symbol id="nstar" viewBox="([^"]+)"[^>]*>(.*?)</symbol>', open(f'{ROOT}/index.html').read(), re.S)
_nstar = f'<svg viewBox="{_ns.group(1)}" aria-hidden="true">{_ns.group(2)}</svg>'
out['hediye/index.html'] = _gp('tr', shell, CSS, LOCK, _nstar)
out['en/gift/index.html'] = _gp('en', shell, CSS, LOCK, _nstar)
for k in LEGAL: out[f'yasal/{k}/index.html'] = legal_page(k)
_items = ''.join(f'<li><a href="{k}/">{v[0]}</a></li>' for k, v in LEGAL.items())
out['yasal/index.html'] = shell('tr', '../', '../en/', 'Sözleşmeler ve yasal metinler — NO Tiyatro', LEGAL_CSS + '.lg-list{list-style:none;padding:0;display:grid;gap:10px;margin:26px 0}.lg-list a{display:block;border:1.5px solid #000;border-radius:16px;padding:18px 20px;font-size:18px;text-decoration:none}.lg-list a:hover{background:#F6F4EA}',
  f'<section class="band"><div class="wrap lg"><p class="kick2">NO Tiyatro · Yasal</p><h1>Sözleşmeler ve yasal metinler</h1><p>notiyatro.com üzerinden yapılan atölye ve kamp kayıtlarında geçerli mesafeli hizmet sözleşmeleri, Hediyeler bölümündeki ürün siparişlerinde geçerli mesafeli satış sözleşmesi, ön bilgilendirme formları, iptal, cayma ve iade koşulları ile kişisel verilerin korunmasına ilişkin metinler.</p><ul class="lg-list">{_items}</ul>{__import__("legal_text").SELLER}</div></section>', '')
# Üyelik sözleşmesinin e-posta kopyası için şablonlar (Netlify fonksiyonu doldurur).
import hashlib as _hl
from legal_i18n import core as _lcore
_PH = dict(name='%%name%%', idno='%%idno%%', address='%%address%%', phone='%%phone%%', email='%%email%%', tier='%%tier%%', start='%%start%%', guardian='%%guardian%%')
_abs = lambda h, base: h.replace('href="../', 'href="https://notiyatro.com' + base)
_ct = {'tr': _abs(__import__('legal_text').membership(_PH), '/yasal/'), 'en': _abs(_lcore.membership('en', _PH), '/en/legal/')}
_ct['version'] = _hl.sha256((_ct['tr'] + _ct['en']).encode()).hexdigest()[:16]
open(f'{ROOT}/netlify/functions/lib/contracts.mjs', 'w').write('// make_payment.py tarafından üretilir; elle düzenleme.\nexport const MEMBERSHIP = ' + json.dumps(_ct, ensure_ascii=False) + ';\n')
for path, html in out.items():
    full = f'{ROOT}/{path}'; os.makedirs(os.path.dirname(full), exist_ok=True); open(full, 'w').write(html)
print('pages ok; priced programmes:', PAID or 'none')
