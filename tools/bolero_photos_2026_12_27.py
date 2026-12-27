# BOLERO X: Serkan'ın gönderdiği 4 fotoğraf (27.12.2026). Kapak = stüdyo çalışması; bilgi alanının altında galeri (Moraitis düzeni). 8 dil.
import pathlib, re
R = pathlib.Path('/home/claude/notiyatro-site')
A = {'tr': ('BOLERO X sahnede', 'BOLERO X çalışmasından'), 'en': ('BOLERO X on stage', 'BOLERO X in rehearsal'), 'de': ('BOLERO X auf der Bühne', 'BOLERO X in der Probe'),
     'ru': ('BOLERO X на сцене', 'BOLERO X на репетиции'), 'fr': ('BOLERO X sur scène', 'BOLERO X en répétition'), 'es': ('BOLERO X en escena', 'BOLERO X en ensayo'),
     'it': ('BOLERO X in scena', 'BOLERO X in prova'), 'el': ('BOLERO X στη σκηνή', 'BOLERO X σε πρόβα')}
ORDER = [('2', 1), ('1', 0), ('4', 1), ('3', 0)]
for l, (st, rh) in A.items():
    p = R / ('' if l == 'tr' else l + '/') / 'program/bolero-2027-02/index.html'; s = p.read_text()
    if 'class="igal side"' in s: continue
    g = '<div class="igal side">' + ''.join(f'<button type="button" class="igimg" data-full="img/p/bolero-{k}.jpg" aria-label="{(st, rh)[r]}"><img decoding="async" src="img/p/bolero-{k}-t.jpg" alt="{(st, rh)[r]}" loading="lazy" width="480" height="360"></button>' for k, r in ORDER) + '</div>'
    i = s.find('</section>', s.find('<section class="gtut"')) + len('</section>')
    s = s[:i] + g + s[i:]
    p.write_text(s); print('ok', l)
