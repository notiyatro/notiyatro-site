#!/bin/sh
# Tüm siteyi baştan üretir. Sıra önemli.
set -e
cd /home/claude/build
# TR ana sayfa hem kaynak hem çıktı: önceki derlemede iletişim sayfasına çevrilen menü bağlantısını kaynak hâline döndür
# (make_en.py ve make_about.py "#iletisim" arar; make_contact.py derlemenin sonunda yeniden çevirir).
sed -i 's|href="/iletisim/"|href="#iletisim"|g; s|href="/produksiyonlar/"|href="#oyunlar"|g' /home/claude/notiyatro/index.html
python3 make_payment.py --patch
python3 make_en.py
python3 make_workshops.py && python3 make_wa_kb.py && python3 /home/claude/notiyatro/notiyatro-site/tools/wa_kb_details.py && node /home/claude/notiyatro-site/tools/wa_kb_pages.mjs
python3 make_payment.py
python3 make_lang.py
python3 inject_icons.py
python3 seo.py
node make_programs.mjs
python3 pfs_consulate.py /home/claude/notiyatro  # Çek Başkonsolosluğu desteği (15.12.2026)
node make_landing.mjs
python3 make_membership.py
python3 make_support.py
python3 make_about.py
python3 make_abroad.py && python3 make_abroad_c.py
python3 make_legal.py
# python3 make_popup.py  (Birlikte Gel pop-up kaldırıldı, 14.12.2026)
python3 make_wheel.py
python3 make_newsletter.py
python3 fix_links.py
python3 landing_links.py
python3 make_home_extras.py
python3 make_feature.py
python3 -c "import make_about as m; print('about nav/footer', m.footer())"
python3 make_checkout.py
python3 make_vajra.py
python3 make_contact.py
python3 make_productions.py
python3 make_consent.py
python3 make_consent_open.py
python3 make_analytics.py
python3 make_admin2.py
python3 make_admin_auth.py
python3 make_refunds.py
python3 make_progov.py
node make_noprompt.mjs
python3 i18n_fix.py
python3 optimize_html.py
python3 make_kvkk_wheel.py
python3 make_legal_versions.py
python3 check_site.py
