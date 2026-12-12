# Son düzeltme geçişi: diğer adımlardan kalan dil sızıntılarını temizler (Aralık 2026 dil denetimi).
import glob
ROOT = '/home/claude/notiyatro'
FIX = {'it': [('#pass">Membership<', '#pass">Iscrizione<')]}
n = 0
for l, pairs in FIX.items():
    for f in glob.glob(f'{ROOT}/{l}/**/index.html', recursive=True):
        s = open(f).read(); t = s
        for a, b in pairs: t = t.replace(a, b)
        if t != s: open(f, 'w').write(t); n += 1
print('i18n fix', n)
