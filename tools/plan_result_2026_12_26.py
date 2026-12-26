# Ödeme sonuç sayfası: parçalı ödemede (pl=1) "kaydın tamam" yerine kalan tutarı ve e-postadaki bağlantıyı anlatır.
import pathlib
R = pathlib.Path('/home/claude/notiyatro-site')
M = {'odeme/sonuc/index.html': ('Ödemen alındı, teşekkürler!', 'Ödenen ve kalan tutarı e-postana gönderdik. Kalan tutarı e-postadaki “Ödeme yap” butonundan, son güne kadar dilediğin tutarlarda ödeyebilirsin. Tüm ödemeler tamamlandığında kaydın kesinleşir.'),
     'en/payment/result/index.html': ('Payment received, thank you!', 'We have emailed you the amount paid and the remaining balance. You can pay the rest in amounts of your choice before the deadline using the “Make a payment” button in that email. Your registration is confirmed once all payments are complete.')}
for f, (h, p) in M.items():
    q = R / f; s = q.read_text()
    a = "const gift = /^GF/.test(ord); if (gift && k === 'ok') { X.ok_h = X.gift_h; X.ok_p = X.gift_p; }"
    if 'q.get(\'pl\')' in s: print('skip', f); continue
    assert s.count(a) == 1, f
    s = s.replace(a, a + f" if (q.get('pl') === '1' && k === 'ok') {{ X.ok_h = {h!r}; X.ok_p = {p!r}; }}".replace("'", "'"))
    q.write_text(s); print('ok', f)
