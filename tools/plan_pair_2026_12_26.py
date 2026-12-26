# Parçalı ödeme + Birlikte Gel (herkes kendi payını öder): ödeme sayfası (TR/EN) seçici mantığı ve notları.
import pathlib, re
R = pathlib.Path('/home/claude/notiyatro-site')
NOTE = {
 'odeme/index.html': ('"note":"Parçalı ödemede indirim kodu, Birlikte Gel, taksit ve havale indirimi uygulanmaz.', '"note":"Parçalı ödemede indirim kodu, taksit ve havale indirimi uygulanmaz. Birlikte Gel’de parçalı ödeme “herkes kendi payını öder” seçeneğiyle yapılır: her biriniz kayıtta 7.000 TL öder, kalan payını kendisi parçalı öder.'),
 'en/payment/index.html': ('"note":"No discount codes, Come Together, card instalments or bank transfer discount apply to instalment payments.', '"note":"No discount codes, card instalments or bank transfer discount apply to instalment payments. With Come Together, instalments work with the “each pays their own share” option: each of you pays 7,000 TL at registration and pays the rest of their own share in instalments.'),
}
NEW = """if (d.plan && d.plan.open && !d.plan.active) {
          const b0 = () => document.querySelector('.psb[data-split="0"]'), b1 = () => document.querySelector('.psb[data-split="1"]');
          const sync = () => { if (b0()) b0().style.display = PLAN ? 'none' : ''; if (PLAN && PAIR && SPLIT !== true && b1()) b1().click(); if (PLAN) $('dcode').hidden = true; showTotal(); };
          const setPl = on => { PLAN = on; document.querySelectorAll('.plb').forEach(b => b.setAttribute('aria-checked', String((b.dataset.pl === '1') === on)));
            if (on && CODE) clearCode(); $('dcode').hidden = on || LOCK || !!(PAIR && SPLIT); $('pl-note').hidden = !on;
            $('pl-note').textContent = PLT.note.replace(/\\{d\\}/g, plD(d.plan.due)).replace('{p}', d.plan.feePct); sync(); };
          window.planVis = () => { const ok = METHOD === 'card'; $('planm').hidden = !ok; if (!ok && PLAN) setPl(false); };
          document.querySelectorAll('.plb').forEach(b => b.addEventListener('click', () => setPl(b.dataset.pl === '1')));
          document.addEventListener('click', e => { if (PLAN && e.target.closest && e.target.closest('.ptb')) setTimeout(sync, 0); });
          document.querySelector('.paycol').insertBefore($('planm'), $('paym').nextSibling);
        }
        """
for f, (a, b) in NOTE.items():
    p = R / f; s = p.read_text()
    if 'const sync = () => { if (b0())' in s: print('skip', f); continue
    assert s.count(a) == 1, f; s = s.replace(a, b)
    m = re.search(r"if \(d\.plan && d\.plan\.open && !d\.plan\.active && !d\.pairSplit\) \{.*?\n        \}\n        (?=\$\('paym'\)\.hidden = false;)", s, re.S)
    assert m, f; s = s[:m.start()] + NEW + s[m.end():]
    p.write_text(s); print('ok', f)
