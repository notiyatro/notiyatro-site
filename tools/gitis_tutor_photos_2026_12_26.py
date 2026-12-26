# GITIS eğitmen fotoğrafları: diğer programlarla aynı yer (iside > iteam, img/p/*.jpg 600x800). Fotoğrafı olanlar eklenir.
import pathlib,re
R=pathlib.Path('/home/claude/notiyatro-site')
P=[('anna-trifonova','Anna Trifonova','Анна Трифонова'),('mikhail-chumachenko','Mikhail Chumachenko','Михаил Чумаченко')]
for l in ['','en/','de/','ru/','fr/','es/','it/','el/']:
    p=R/f'{l}program/gitis-2027-02/index.html'; s=p.read_text()
    s=re.sub(r'<img class="gph"[^>]*>','',s)
    s=re.sub(r'\.gtut article\{display:grid.*?\.gtut \.gph\{width:64px;height:64px\}\}','',s,flags=re.S)
    s=re.sub(r'<div class="iteam">.*?</div>(?=<dl class="ifacts">)','',s,flags=re.S)
    btn=''.join(f'<button type="button" class="igimg itut" data-full="img/p/{k}.jpg" aria-label="{ru if l=="ru/" else en}"><img decoding="async" src="img/p/{k}.jpg" alt="{ru if l=="ru/" else en}" loading="lazy" width="600" height="800"><span><b>{ru if l=="ru/" else en}</b></span></button>' for k,en,ru in P if (R/f'img/p/{k}.jpg').exists())
    if btn:
        a='<div class="iside"><dl class="ifacts">'; assert s.count(a)==1
        s=s.replace(a,f'<div class="iside"><div class="iteam">{btn}</div><dl class="ifacts">')
    p.write_text(s); print('ok',l or 'tr')
