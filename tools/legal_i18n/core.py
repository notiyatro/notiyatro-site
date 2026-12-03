import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from legal_text import RETURN_ADDR
LANGS = ('en','de','ru','fr','es','it','el')
SLUGS = ('atolye-sozlesmesi','kamp-sozlesmesi','on-bilgilendirme','mesafeli-satis-sozlesmesi','urun-on-bilgilendirme','kvkk')
def mod(lg): return importlib.import_module('legal_i18n.' + lg)
def seller(lg):
    m = mod(lg); L = m.SELLER_L
    v = ('NO Yapım ve Organizasyon Limited Şirketi', m.ADDR, 'Beyoğlu / 6311925259', '0631192525900001',
         '<a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a>', '+90 530 480 82 92')
    return '<dl class="lg-firm">\n' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>\n' for a, b in zip(L, v)) + '</dl>'
def fill(lg, s, kind=None):
    m = mod(lg)
    s = s.replace('{SELLER}', seller(lg)).replace('{RETURN_ADDR}', RETURN_ADDR).replace('{days}', '45')
    if kind: s = s.replace('{ev}', m.UI['ev'][kind]).replace('{Ev}', m.UI['Ev'][kind])
    return s
def body(lg, slug):
    m = mod(lg)
    if slug == 'atolye-sozlesmesi': return fill(lg, m.CONTRACT, 'atolye')
    if slug == 'kamp-sozlesmesi': return fill(lg, m.CONTRACT, 'kamp')
    return fill(lg, {'on-bilgilendirme': m.PREINFO, 'mesafeli-satis-sozlesmesi': m.SALES_CONTRACT,
                     'urun-on-bilgilendirme': m.PRODUCT_PREINFO, 'kvkk': m.KVKK}[slug])
