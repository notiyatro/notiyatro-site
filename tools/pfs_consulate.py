import sys,re
from pathlib import Path
SUP={'tr':'Çek Cumhuriyeti İstanbul Başkonsolosluğu’nun desteğiyle',
'en':'With the support of the Consulate General of the Czech Republic in Istanbul',
'de':'Mit Unterstützung des Generalkonsulats der Tschechischen Republik in Istanbul',
'ru':'При поддержке Генерального консульства Чешской Республики в Стамбуле',
'fr':'Avec le soutien du Consulat général de la République tchèque à Istanbul',
'es':'Con el apoyo del Consulado General de la República Checa en Estambul',
'it':'Con il sostegno del Consolato Generale della Repubblica Ceca a Istanbul',
'el':'Με την υποστήριξη του Γενικού Προξενείου της Τσεχικής Δημοκρατίας στην Κωνσταντινούπολη'}
CSS='.pgsup{display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:700;margin:0 0 18px;padding:7px 14px;border:1.5px solid currentColor;border-radius:999px}'
root=Path(sys.argv[1])
for l in SUP:
    p=root/(('' if l=='tr' else l+'/')+'program/pfs-2027-01/index.html')
    s=p.read_text()
    if 'class="pgsup"' in s: print('skip',l); continue
    n=s.count('</p>\n        <p class="pglead">')
    assert n==1,(l,n)
    s=s.replace('</p>\n        <p class="pglead">','</p>\n        <p class="pgsup">'+SUP[l]+'</p>\n        <p class="pglead">',1)
    assert s.count('.pgwhen{')>=1
    s=s.replace('.pgwhen{',CSS+'.pgwhen{',1)
    p.write_text(s); print('ok',l)
