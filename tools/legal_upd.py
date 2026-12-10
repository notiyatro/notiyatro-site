# Aralık 2026 sözleşme güncellemesini (cayma hakkı, görüntü izni, sorumluluk, delil, kamp kuralları, KVKK, hediye çeki)
# TR ve 7 dildeki metinlere uygular. Kaynak metinler legal_text.py ve legal_i18n/*.py'de durur; bu modül derleme sırasında
# ilgili maddeleri numarasına göre değiştirir ve yeni bölümleri ekler. Metinler: legal_upd_*.py
import re
from legal_upd_tr_en import U as _a
from legal_upd_de_fr import U as _b
from legal_upd_es_it import U as _c
from legal_upd_ru_el import U as _d
U = {**_a, **_b, **_c, **_d}
UPDATED = {'tr': 'Son güncelleme: 10 Aralık 2026', 'en': 'Last updated: 10 December 2026', 'de': 'Zuletzt aktualisiert: 10. Dezember 2026',
           'ru': 'Последнее обновление: 10 декабря 2026 г.', 'fr': 'Dernière mise à jour : 10 décembre 2026', 'es': 'Última actualización: 10 de diciembre de 2026',
           'it': 'Ultimo aggiornamento: 10 dicembre 2026', 'el': 'Τελευταία ενημέρωση: 10 Δεκεμβρίου 2026'}

def _sub_p(s, num, new):
    pat = re.compile(r'<p>' + re.escape(num) + r'\..*?</p>', re.S)
    assert pat.search(s), num
    return pat.sub(lambda m: new, s, count=1)

def contract(lang, s, kind):
    u = U[lang]
    s = _sub_p(s, '3.4', u['C34'])
    s = _sub_p(s, '4.0', u['C40'])
    i = s.index('<p>4.1.'); a = s.index('<ul>', i); b = s.index('</ul>', a)
    lis = re.findall(r'<li>.*?</li>', s[a:b], re.S)
    assert len(lis) == 3, lis
    ul = '<ul>' + lis[0] + '\n' + lis[1] + '\n' + u['C41C'].replace('{days}', '45') + '</ul>'
    s = s[:a] + ul + s[b + 5:]
    s = _sub_p(s, '4.6', u['C46'])
    s = _sub_p(s, '5.2', u['C52'])
    m = re.search(r'<p>5\.3\..*?</p>', s, re.S); s = s[:m.end()] + '\n' + u['C54'] + s[m.end():]
    a = s.index('<h2>6.'); b = s.index('<h2>7.'); s = s[:a] + u['C6'] + '\n' + s[b:]
    s = s.rstrip() + '\n' + u['CEND'] + ('\n' + u['CAMP'] if kind == 'kamp' else '') + '\n'
    return s

def preinfo(lang, s):
    a = s.index('id="iptal"'); a = s.index('<ul>', a); b = s.index('</ul>', a) + 5
    return s[:a] + U[lang]['PRE'] + s[b:]

def kvkk(lang, s):
    a = s.index('<ul>'); b = s.index('</ul>', a) + 5
    s = s[:a] + U[lang]['KDATA'] + s[b:]
    i = s.rindex('<h2>')
    return s[:i] + U[lang]['KADD'] + '\n' + s[i:]

def gift(lang, seller):
    return U[lang]['GIFT'].replace('{SELLER}', seller)
