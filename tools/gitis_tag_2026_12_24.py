# 24.12.2026 (Serkan): GITIS'in "ilk kez" etiketi diğer atölyelerle aynı yazılır ve onlar gibi sona gelir.
import re, os
from pathlib import Path
ROOT = Path(os.environ.get('NO_ROOT') or '/home/claude/notiyatro-site')
M = {  # dil: (eski, yeni, ikinci etiket, yaş etiketi)
 'tr': ('Türkiye’de ilk kez', 'İlk kez Türkiye’de', 'Stanislavski', '12–17 yaş · 18+'),
 'en': ('First time in Türkiye', 'First time in Türkiye', 'Stanislavski', 'Ages 12–17 · 18+'),
 'de': ('Zum ersten Mal in der Türkei', 'Erstmals in der Türkei', 'Stanislawski', '12–17 Jahre · 18+'),
 'ru': ('Впервые в Турции', 'Впервые в Турции', 'Станиславский', '12–17 лет · 18+'),
 'fr': ('Pour la première fois en Turquie', 'Première fois en Turquie', 'Stanislavski', '12–17 ans · 18+'),
 'es': ('Por primera vez en Turquía', 'Por primera vez en Turquía', 'Stanislavski', '12–17 años · 18+'),
 'it': ('Per la prima volta in Turchia', 'Per la prima volta in Turchia', 'Stanislavskij', '12–17 anni · 18+'),
 'el': ('Για πρώτη φορά στην Τουρκία', 'Πρώτη φορά στην Τουρκία', 'Στανισλάφσκι', '12–17 ετών · 18+')}
n = 0
files = [p for p in ROOT.rglob('*') if p.suffix in ('.html', '.json', '.py') and '.git' not in p.parts and 'node_modules' not in p.parts and p.name != 'gitis_tag_2026_12_24.py']
for f in files:
    try: s = f.read_text()
    except Exception: continue
    if 'Stanisla' not in s and 'Станисл' not in s and 'Στανισ' not in s: continue
    o = s
    for l, (a, b, t2, age) in M.items():
        q = lambda x: re.escape(x)
        # JS ve Python: ['a','t2','age'] / JSON: ["a", "t2", "age"]
        s = re.sub(r"(['\"])" + q(a) + r"\1(\s*,\s*)(['\"])" + q(t2) + r"\3(\s*,\s*)(['\"])" + q(age) + r"\5",
                   lambda m: f"{m.group(3)}{t2}{m.group(3)}{m.group(2)}{m.group(5)}{age}{m.group(5)}{m.group(4)}{m.group(1)}{b}{m.group(1)}", s)
        # HTML etiketleri
        s = s.replace(f'<span class="tag f">{a}</span><span class="tag">{t2}</span><span class="tag">{age}</span>',
                      f'<span class="tag">{t2}</span><span class="tag">{age}</span><span class="tag">{b}</span>')
    if s != o: f.write_text(s); n += 1
print('files', n)
