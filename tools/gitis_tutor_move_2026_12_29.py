# GITIS: eğitmen açıklamaları (gtut) bilgi ekranında fotoğrafların hemen altına (Serkan, 29.12.2026). Tüm diller.
import pathlib,re
ROOT=pathlib.Path(__file__).resolve().parent.parent
pat=re.compile(r'(<div class="iteam">(?:(?!</div><dl).)*?anna-trifonova(?:(?!</div><dl).)*</div>)(<dl class="ifacts">.*?</dl>)(<section class="gtut"[^>]*>.*?</section>)',re.S)
n=0
for f in ROOT.rglob('*.html'):
    s=f.read_text(encoding='utf-8')
    if 'anna-trifonova' not in s or 'class="gtut"' not in s: continue
    s2,k=pat.subn(lambda m:m.group(1)+m.group(3)+m.group(2),s)
    if k: f.write_text(s2,encoding='utf-8'); n+=1; print(f.relative_to(ROOT),k)
print('files',n)
