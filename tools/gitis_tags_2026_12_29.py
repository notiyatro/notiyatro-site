# GITIS kartı/sayfası etiketleri: yaş etiketi kalkar, "Oyunculuk" + "Stanislavski Tekniği" (Serkan, 29.12.2026). 8 dil.
import pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
M={ # eski ilk iki etiket -> yeni iki etiket
 ('Stanislavski','12–17 yaş · 18+'):('Oyunculuk','Stanislavski Tekniği'),
 ('Stanislavski','Ages 12–17 · 18+'):('Acting','Stanislavski Technique'),
 ('Stanislawski','12–17 Jahre · 18+'):('Schauspiel','Stanislawski-Methode'),
 ('Станиславский','12–17 лет · 18+'):('Актёрское мастерство','Система Станиславского'),
 ('Stanislavski','12–17 ans · 18+'):('Jeu d’acteur','Méthode Stanislavski'),
 ('Stanislavski','12–17 años · 18+'):('Actuación','Técnica Stanislavski'),
 ('Stanislavskij','12–17 anni · 18+'):('Recitazione','Tecnica Stanislavskij'),
 ('Στανισλάφσκι','12–17 ετών · 18+'):('Υποκριτική','Τεχνική Στανισλάφσκι'),
}
nj=np_=0
for f in ROOT.rglob('*.html'):
    s=f.read_text(encoding='utf-8'); o=s
    def fix(m):
        t=m.group(0)
        for (a,b),(x,y) in M.items(): t=t.replace(f'"tags": ["{a}", "{b}",',f'"tags": ["{x}", "{y}",')
        return t
    s=re.sub(r'"pid": "gitis-2027-02"[^}]*?"tags": \[[^\]]*\]',fix,s)
    if 'gitis-2027-02' in f.as_posix():
        for (a,b),(x,y) in M.items():
            s=s.replace(f'<span class="tag">{a}</span><span class="tag">{b}</span>',f'<span class="tag">{x}</span><span class="tag">{y}</span>')
    if s!=o:
        f.write_text(s,encoding='utf-8'); nj+=1
print('files',nj)
# Ana sayfa vb. JS listeleri (tek tırnaklı)
n=0
for f in ROOT.rglob('*.html'):
    s=f.read_text(encoding='utf-8'); o=s
    def fix2(m):
        t=m.group(0)
        for (a,b),(x,y) in M.items(): t=t.replace(f"tags:['{a}','{b}',",f"tags:['{x}','{y}',")
        return t
    s=re.sub(r"id:'gitis-2027-02'[^}]*?tags:\[[^\]]*\]",fix2,s)
    if s!=o: f.write_text(s,encoding='utf-8'); n+=1
print('js files',n)
