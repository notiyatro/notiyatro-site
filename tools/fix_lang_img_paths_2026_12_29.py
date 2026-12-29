# Dil sayfalarında (<base href="/en/"> vb.) "img/..." yolları /en/img/ olarak çözülüyordu; "../img/" yapılır (29.12.2026).
import pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
n=0
for l in 'en de ru fr es it el'.split():
    for f in (ROOT/l).rglob('*.html'):
        s=f.read_text(encoding='utf-8')
        s2=re.sub(r'((?:src|data-full|srcset|href)=")img/',r'\1../img/',s)
        if s2!=s: f.write_text(s2,encoding='utf-8'); n+=1
print('files',n)
