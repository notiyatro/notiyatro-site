# GITIS etiketlerinin başına "Resmî İş Birliği" (Serkan, 29.12.2026). 8 dil; Frantic'teki etiketle aynı.
import pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
L={'Oyunculuk':'Resmî İş Birliği','Acting':'Official partnership','Schauspiel':'Offizielle Partnerschaft','Актёрское мастерство':'Официальное партнёрство','Jeu d’acteur':'Partenariat officiel','Actuación':'Colaboración oficial','Recitazione':'Partnership ufficiale','Υποκριτική':'Επίσημη συνεργασία'}
n=0
for f in ROOT.rglob('*.html'):
    s=f.read_text(encoding='utf-8'); o=s
    def j(m):
        t=m.group(0)
        for a,x in L.items(): t=t.replace(f'"tags": ["{a}",',f'"tags": ["{x}", "{a}",').replace(f"tags:['{a}',",f"tags:['{x}','{a}',")
        return t
    s=re.sub(r'"pid": "gitis-2027-02"[^}]*?"tags": \[[^\]]*\]',j,s)
    s=re.sub(r"id:'gitis-2027-02'[^}]*?tags:\[[^\]]*\]",j,s)
    if 'gitis-2027-02' in f.as_posix():
        for a,x in L.items(): s=s.replace(f'<span class="stb" data-st="gitis-2027-02" hidden></span><span class="tag">{a}</span>',f'<span class="stb" data-st="gitis-2027-02" hidden></span><span class="tag f">{x}</span><span class="tag">{a}</span>')
    if s!=o: f.write_text(s,encoding='utf-8'); n+=1
print('files',n)
