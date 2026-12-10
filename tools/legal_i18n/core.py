import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from legal_text import RETURN_ADDR
LANGS = ('en','de','ru','fr','es','it','el')
SLUGS = ('atolye-sozlesmesi','kamp-sozlesmesi','on-bilgilendirme','mesafeli-satis-sozlesmesi','urun-on-bilgilendirme','hediye-ceki','kvkk','uyelik-sozlesmesi')
import legal_upd as _upd
def mod(lg):
    m = importlib.import_module('legal_i18n.' + lg)
    m.TITLES.setdefault('hediye-ceki', _upd.U[lg]['GT'])
    m.UI['updated'] = _upd.UPDATED[lg]
    return m
def seller(lg):
    m = mod(lg); L = m.SELLER_L
    v = ('NO Yapım ve Organizasyon Limited Şirketi', m.ADDR, 'Beyoğlu / 6311925259', '0631192525900001',
         '<a href="mailto:hello@notiyatro.com">hello@notiyatro.com</a>', '+90 530 480 82 92')
    return '<dl class="lg-firm">\n' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>\n' for a, b in zip(L, v)) + '</dl>'
def fill(lg, s, kind=None):
    m = mod(lg)
    s = s.replace('{SELLER}', seller(lg)).replace('{RETURN_ADDR}', RETURN_ADDR).replace('{days}', '45')
    s = s.replace('{CAMP_ONE}', (('\n' + m.CAMP_ONE) if kind == 'kamp' else '') + ('\n' + m.PAIR.replace('{N}', '2.5' if kind == 'kamp' else '2.4') if kind in ('kamp', 'atolye') else ''))
    if kind: s = s.replace('{ev}', m.UI['ev'][kind]).replace('{Ev}', m.UI['Ev'][kind])
    return s
def membership(lg, mb=None):
    m = mod(lg); g = lambda k: (mb or {}).get(k) or m.M_BLANK
    s = m.MEMBERSHIP.replace('{SELLER}', seller(lg))
    for k in ('name', 'idno', 'address', 'phone', 'email'): s = s.replace('{M_' + k + '}', g(k))
    s = s.replace('{M_guardian}', f'<div><dt>{m.M_GUARD}</dt><dd>{mb["guardian"]}</dd></div>' if mb and mb.get('guardian') else '')
    return s.replace('{M_tier}', (mb or {}).get('tier') or m.M_TIER).replace('{M_start}', (mb or {}).get('start') or m.M_START)
def body(lg, slug):
    m = mod(lg)
    if slug == 'uyelik-sozlesmesi': return membership(lg)
    if slug == 'atolye-sozlesmesi': return _upd.contract(lg, fill(lg, m.CONTRACT, 'atolye'), 'atolye')
    if slug == 'kamp-sozlesmesi': return _upd.contract(lg, fill(lg, m.CONTRACT, 'kamp'), 'kamp')
    if slug == 'on-bilgilendirme': return _upd.preinfo(lg, fill(lg, m.PREINFO))
    if slug == 'kvkk': return _upd.kvkk(lg, fill(lg, m.KVKK))
    if slug == 'hediye-ceki': return _upd.gift(lg, seller(lg))
    return fill(lg, {'mesafeli-satis-sozlesmesi': m.SALES_CONTRACT, 'urun-on-bilgilendirme': m.PRODUCT_PREINFO}[slug])
