# 22 Aralık 2026 (Serkan'ın kararı): kendi isteğiyle 45 gün veya daha önce yapılan iptallerde iadeden %10 hizmet bedeli düşülür.
# Kapsam dışı: 14 günlük cayma hakkı süresi (kanun gereği kesintisiz) ve Organizasyon kaynaklı değişiklik/erteleme/iptal (madde 3 ve 4.5).
# Yalnızca 22.12.2026 ve sonrasında yapılan kayıtlara uygulanır; önceki kayıtlar kayıt tarihindeki sürüme tabidir (arşiv: /yasal/arsiv/).
# Atölye ve kamp sözleşmeleri (8 dil), ön bilgilendirme formu (8 dil) ve ödeme sayfası (TR/EN) HTML'ini yerinde günceller.
# Yeniden çalıştırmak güvenlidir (idempotent). Sonra: make_legal_versions.py (yeni sürüm parmak izi + arşiv).
import pathlib, re, sys
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/notiyatro-site')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']

# 1) Sözleşme 4.1: tam iade maddesi
FULL = {
 'tr': ('<li>Etkinlik başlangıç tarihinden 45 gün veya daha önce yapılan iptallerde, ödenmiş katılım bedelinin tamamı iade edilir.</li>',
        '<li>Etkinlik başlangıç tarihinden 45 gün veya daha önce yapılan iptallerde, ödenmiş katılım bedelinden %10 hizmet bedeli düşülerek kalan tutar iade edilir. Hizmet bedeli; başvurunun değerlendirilmesi, kayıt ve ödeme işlemleri ile katılımcı için kontenjan ayrılması karşılığıdır. Bu kesinti, 4.0. maddedeki cayma hakkı süresi içinde yapılan cayma bildirimlerine ve 3. madde ile 4.5. maddede düzenlenen, Organizasyondan kaynaklanan değişiklik, erteleme ve iptallere uygulanmaz. Bu hüküm 22 Aralık 2026 ve sonrasında yapılan kayıtlara uygulanır; daha önceki kayıtlarda kayıt tarihindeki sözleşme hükümleri geçerlidir.</li>'),
 'en': ('<li>For cancellations made 45 days or more before the start date of the event, the full participation fee paid is refunded.</li>',
        '<li>For cancellations made 45 days or more before the start date of the event, the participation fee paid is refunded after deduction of a 10% service fee. The service fee covers the assessment of the application, registration and payment processing, and reserving a place for the participant. This deduction does not apply to withdrawals made within the withdrawal period in clause 4.0, or to changes, postponements and cancellations caused by the Organiser under clauses 3 and 4.5. This provision applies to registrations made on or after 22 December 2026; earlier registrations remain subject to the contract in force on their registration date.</li>'),
 'de': ('<li>Bei Stornierungen 45 Tage oder mehr vor Beginn der Veranstaltung wird die gezahlte Teilnahmegebühr vollständig erstattet.</li>',
        '<li>Bei Stornierungen 45 Tage oder mehr vor Beginn der Veranstaltung wird die gezahlte Teilnahmegebühr abzüglich einer Servicegebühr von 10 % erstattet. Die Servicegebühr deckt die Prüfung der Bewerbung, die Bearbeitung von Anmeldung und Zahlung sowie die Reservierung des Platzes für die teilnehmende Person ab. Dieser Abzug gilt nicht für Widerrufe innerhalb der Widerrufsfrist nach Ziffer 4.0 und nicht für vom Veranstalter verursachte Änderungen, Verschiebungen und Absagen nach Ziffer 3 und 4.5. Diese Bestimmung gilt für Anmeldungen ab dem 22. Dezember 2026; für frühere Anmeldungen gilt der am Anmeldetag gültige Vertrag.</li>'),
 'ru': ('<li>При отмене за 45 дней и более до даты начала мероприятия внесённая сумма возвращается полностью.</li>',
        '<li>При отмене за 45 дней и более до даты начала мероприятия внесённая сумма возвращается за вычетом сервисного сбора в размере 10 %. Сервисный сбор покрывает рассмотрение заявки, оформление регистрации и оплаты, а также бронирование места для участника. Этот вычет не применяется к отказу в течение срока, указанного в пункте 4.0, а также к изменениям, переносам и отменам по инициативе Организатора согласно пунктам 3 и 4.5. Это положение применяется к регистрациям, сделанным 22 декабря 2026 г. и позднее; к более ранним регистрациям применяется договор, действовавший на дату регистрации.</li>'),
 'fr': ('<li>Pour toute annulation effectuée 45 jours ou plus avant la date de début de l’événement, l’intégralité du prix payé est remboursée.</li>',
        '<li>Pour toute annulation effectuée 45 jours ou plus avant la date de début de l’événement, le prix payé est remboursé déduction faite de frais de service de 10 %. Ces frais couvrent l’examen de la candidature, le traitement de l’inscription et du paiement ainsi que la réservation de la place du participant. Cette déduction ne s’applique ni aux rétractations exercées pendant le délai prévu à l’article 4.0, ni aux modifications, reports et annulations du fait de l’Organisateur prévus aux articles 3 et 4.5. Cette disposition s’applique aux inscriptions effectuées à partir du 22 décembre 2026 ; les inscriptions antérieures restent régies par le contrat en vigueur à leur date d’inscription.</li>'),
 'es': ('<li>En las cancelaciones realizadas 45 días o más antes de la fecha de inicio del evento, se reembolsa íntegramente el precio pagado.</li>',
        '<li>En las cancelaciones realizadas 45 días o más antes de la fecha de inicio del evento, se reembolsa el precio pagado descontando una tarifa de servicio del 10 %. La tarifa de servicio cubre la evaluación de la solicitud, la gestión de la inscripción y del pago y la reserva de la plaza del participante. Este descuento no se aplica al desistimiento ejercido dentro del plazo de la cláusula 4.0 ni a los cambios, aplazamientos y cancelaciones causados por la Organización según las cláusulas 3 y 4.5. Esta disposición se aplica a las inscripciones realizadas a partir del 22 de diciembre de 2026; las inscripciones anteriores se rigen por el contrato vigente en su fecha de inscripción.</li>'),
 'it': ('<li>Per gli annullamenti effettuati 45 giorni o più prima della data di inizio dell’evento, la quota versata viene rimborsata integralmente.</li>',
        '<li>Per gli annullamenti effettuati 45 giorni o più prima della data di inizio dell’evento, la quota versata viene rimborsata al netto di una commissione di servizio del 10 %. La commissione copre la valutazione della candidatura, la gestione dell’iscrizione e del pagamento e la riserva del posto per il partecipante. La trattenuta non si applica al recesso esercitato entro il termine di cui al punto 4.0, né a modifiche, rinvii e annullamenti dovuti all’Organizzazione ai sensi dei punti 3 e 4.5. La presente disposizione si applica alle iscrizioni effettuate dal 22 dicembre 2026; le iscrizioni precedenti restano soggette al contratto in vigore alla data di iscrizione.</li>'),
 'el': ('<li>Για ακυρώσεις 45 ή περισσότερες ημέρες πριν από την ημερομηνία έναρξης της εκδήλωσης, το καταβληθέν ποσό επιστρέφεται ολόκληρο.</li>',
        '<li>Για ακυρώσεις 45 ή περισσότερες ημέρες πριν από την ημερομηνία έναρξης της εκδήλωσης, το καταβληθέν ποσό επιστρέφεται αφού αφαιρεθεί τέλος υπηρεσίας 10 %. Το τέλος υπηρεσίας καλύπτει την αξιολόγηση της αίτησης, τη διεκπεραίωση της εγγραφής και της πληρωμής και την κράτηση θέσης για τον συμμετέχοντα. Η κράτηση αυτή δεν εφαρμόζεται στην υπαναχώρηση εντός της προθεσμίας του όρου 4.0 ούτε σε αλλαγές, αναβολές και ακυρώσεις που οφείλονται στον Διοργανωτή σύμφωνα με τους όρους 3 και 4.5. Η διάταξη ισχύει για εγγραφές από τις 22 Δεκεμβρίου 2026· για προγενέστερες εγγραφές ισχύει η σύμβαση που ίσχυε κατά την ημερομηνία εγγραφής.</li>'),
}
# 2) Sözleşme başlığının altındaki özet satırı
META = {
 'tr': ('<b>programdan 45 gün öncesine kadar</b>', '<b>programdan 45 gün öncesine kadar (%10 hizmet bedeli düşülür)</b>'),
 'en': ('<b>up to 45 days before the programme</b>', '<b>up to 45 days before the programme (less a 10% service fee)</b>'),
 'de': ('<b>bis 45 Tage vor Programmbeginn</b>', '<b>bis 45 Tage vor Programmbeginn (abzüglich 10 % Servicegebühr)</b>'),
 'ru': ('<b>не позднее чем за 45 дней до начала программы</b>', '<b>не позднее чем за 45 дней до начала программы (за вычетом сервисного сбора 10 %)</b>'),
 'fr': ('<b>jusqu’à 45 jours avant le programme</b>', '<b>jusqu’à 45 jours avant le programme (moins 10 % de frais de service)</b>'),
 'es': ('<b>hasta 45 días antes del programa</b>', '<b>hasta 45 días antes del programa (menos una tarifa de servicio del 10 %)</b>'),
 'it': ('<b>fino a 45 giorni prima del programma</b>', '<b>fino a 45 giorni prima del programma (meno una commissione di servizio del 10 %)</b>'),
 'el': ('<b>έως 45 ημέρες πριν από το πρόγραμμα</b>', '<b>έως 45 ημέρες πριν από το πρόγραμμα (μείον τέλος υπηρεσίας 10 %)</b>'),
}
UPD = {
 'tr': ('Son güncelleme: 10 Aralık 2026', 'Son güncelleme: 22 Aralık 2026'),
 'en': ('Last updated: 10 December 2026', 'Last updated: 22 December 2026'),
 'de': ('Zuletzt aktualisiert: 10. Dezember 2026', 'Zuletzt aktualisiert: 22. Dezember 2026'),
 'ru': ('Последнее обновление: 10 декабря 2026 г.', 'Последнее обновление: 22 декабря 2026 г.'),
 'fr': ('Dernière mise à jour : 10 décembre 2026', 'Dernière mise à jour : 22 décembre 2026'),
 'es': ('Última actualización: 10 de diciembre de 2026', 'Última actualización: 22 de diciembre de 2026'),
 'it': ('Ultimo aggiornamento: 10 dicembre 2026', 'Ultimo aggiornamento: 22 dicembre 2026'),
 'el': ('Τελευταία ενημέρωση: 10 Δεκεμβρίου 2026', 'Τελευταία ενημέρωση: 22 Δεκεμβρίου 2026'),
}
# 3) Ön bilgilendirme formu: "tamamı iade edilir" cümlesi (cümle başı her dilde dosyadan bulunur)
PRE_ADD = {
 'tr': ' 22 Aralık 2026 ve sonrasındaki kayıtlarda 45 gün veya daha önce yapılan iptallerdeki iadeden %10 hizmet bedeli (başvuru değerlendirmesi, kayıt ve ödeme işlemleri, kontenjan ayırma) düşülür; 14 günlük cayma hakkı süresinde ve Organizasyon kaynaklı iptallerde kesinti yapılmaz.',
 'en': ' For registrations made on or after 22 December 2026, a 10% service fee (application assessment, registration and payment processing, reserving the place) is deducted from refunds for cancellations made 45 days or more before the start; no deduction is made within the 14-day withdrawal period or for cancellations caused by the Organiser.',
 'de': ' Bei Anmeldungen ab dem 22. Dezember 2026 wird von Erstattungen bei Stornierung 45 Tage oder mehr vor Beginn eine Servicegebühr von 10 % (Prüfung der Bewerbung, Bearbeitung von Anmeldung und Zahlung, Platzreservierung) abgezogen; innerhalb der 14-tägigen Widerrufsfrist und bei vom Veranstalter verursachten Absagen erfolgt kein Abzug.',
 'ru': ' Для регистраций, сделанных 22 декабря 2026 г. и позднее, из возврата при отмене за 45 и более дней до начала удерживается сервисный сбор 10 % (рассмотрение заявки, оформление регистрации и оплаты, бронирование места); в течение 14-дневного срока отказа и при отмене по инициативе Организатора удержание не производится.',
 'fr': ' Pour les inscriptions effectuées à partir du 22 décembre 2026, des frais de service de 10 % (examen de la candidature, traitement de l’inscription et du paiement, réservation de la place) sont déduits du remboursement des annulations effectuées 45 jours ou plus avant le début ; aucune déduction n’est faite pendant le délai de rétractation de 14 jours ni en cas d’annulation du fait de l’Organisateur.',
 'es': ' En las inscripciones realizadas a partir del 22 de diciembre de 2026, del reembolso de las cancelaciones realizadas 45 días o más antes del inicio se descuenta una tarifa de servicio del 10 % (evaluación de la solicitud, gestión de la inscripción y del pago, reserva de la plaza); no se descuenta nada dentro del plazo de desistimiento de 14 días ni en cancelaciones causadas por la Organización.',
 'it': ' Per le iscrizioni effettuate dal 22 dicembre 2026, dal rimborso degli annullamenti effettuati 45 giorni o più prima dell’inizio viene trattenuta una commissione di servizio del 10 % (valutazione della candidatura, gestione dell’iscrizione e del pagamento, riserva del posto); nessuna trattenuta entro il termine di recesso di 14 giorni né per annullamenti dovuti all’Organizzazione.',
 'el': ' Για εγγραφές από τις 22 Δεκεμβρίου 2026, από την επιστροφή για ακυρώσεις 45 ή περισσότερες ημέρες πριν από την έναρξη αφαιρείται τέλος υπηρεσίας 10 % (αξιολόγηση αίτησης, διεκπεραίωση εγγραφής και πληρωμής, κράτηση θέσης)· δεν γίνεται κράτηση εντός της 14ήμερης προθεσμίας υπαναχώρησης ούτε σε ακυρώσεις που οφείλονται στον Διοργανωτή.',
}
# 4) Ödeme sayfası (TR/EN)
PAY = {
 'odeme/index.html': [
   ('"refund_ok": "{d} tarihine kadar iptal edersen ücretin tamamı iade edilir."',
    '"refund_ok": "Kayıttan sonraki 14 gün içinde cayarsan ücretin tamamı iade edilir. {d} tarihine kadar iptal edersen %10 hizmet bedeli düşülerek kalanı iade edilir."'),
   ("Programa 45 günden az kala yapılan iptallerde ve kişisel nedenlerle katılamamam halinde iade yapılmayacağını biliyorum.",
    "Programa 45 gün veya daha fazla kala yapılan iptallerde iadeden %10 hizmet bedeli düşüleceğini; 45 günden az kala yapılan iptallerde ve kişisel nedenlerle katılamamam halinde iade yapılmayacağını biliyorum."),
 ],
 'en/payment/index.html': [
   ('"refund_ok": "Cancel by {d} for a full refund."',
    '"refund_ok": "Withdraw within 14 days of booking for a full refund. Cancel by {d} and we refund the fee less a 10% service fee."'),
   ("I understand that no refund is given for cancellations made less than 45 days before the programme or if I cannot attend for personal reasons;",
    "I understand that a 10% service fee is deducted from refunds for cancellations made 45 days or more before the programme, and that no refund is given for cancellations made less than 45 days before the programme or if I cannot attend for personal reasons;"),
 ],
}

def rep(s, a, b, where):
    if b in s: return s, 0
    assert a in s, f'bulunamadı: {where}: {a[:70]}'
    return s.replace(a, b, 1), 1

def main():
    n = 0
    for l in LANGS:
        for slug in ('atolye-sozlesmesi', 'kamp-sozlesmesi'):
            p = ROOT / ('yasal' if l == 'tr' else f'{l}/legal') / slug / 'index.html'
            s = p.read_text(encoding='utf-8')
            for a, b in (FULL[l], META[l], UPD[l]):
                s, k = rep(s, a, b, f'{l}/{slug}'); n += k
            p.write_text(s, encoding='utf-8')
        p = ROOT / ('yasal' if l == 'tr' else f'{l}/legal') / 'on-bilgilendirme' / 'index.html'
        s = p.read_text(encoding='utf-8')
        if PRE_ADD[l].strip() not in s:
            m = re.search(r'(<li><b>[^<]*</b>[^<]*\b45\b[^<]*?[.!。])(\s*[^<]*</li>)', s)
            assert m, f'ön bilgilendirme: {l}'
            s = s[:m.end(1)] + PRE_ADD[l] + s[m.end(1):]; n += 1
            p.write_text(s, encoding='utf-8')
    for rel, pairs in PAY.items():
        p = ROOT / rel; s = p.read_text(encoding='utf-8')
        for a, b in pairs:
            s, k = rep(s, a, b, rel); n += k
        p.write_text(s, encoding='utf-8')
    print('legal fee patch:', n, 'değişiklik')

if __name__ == '__main__':
    main()
