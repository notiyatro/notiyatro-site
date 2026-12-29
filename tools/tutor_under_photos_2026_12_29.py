# KURAL (Serkan, 29.12.2026): bilgi ekranında eğitmen kartları (gtut) her zaman eğitmen fotoğraflarının hemen altında,
# tarih/ücret bilgilerinin (ifacts) üstünde durur. Tüm program sayfaları, tüm diller.
import pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
pat=re.compile(r'(<div class="iteam">(?:(?!</div><dl).)*</div>)(<dl class="ifacts">.*?</dl>)(<section class="gtut"[^>]*>.*?</section>)',re.S)
n=0
for f in ROOT.rglob('index.html'):
    if '/program/' not in f.as_posix(): continue
    s=f.read_text(encoding='utf-8')
    s2,k=pat.subn(lambda m:m.group(1)+m.group(3)+m.group(2),s)
    if k: f.write_text(s2,encoding='utf-8'); n+=1
print('files',n)
