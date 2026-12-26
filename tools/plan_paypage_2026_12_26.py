# ISC Winter parçalı ödeme seçeneği: ödeme sayfası (TR/EN). Yalnızca onaylı başvuru + kredi kartı + tek kişi.
import pathlib
R = pathlib.Path('/home/claude/notiyatro-site')
L = {
 'odeme/index.html': dict(
   h='Ödeme planı', one='Tek seferde', one_s='Tutarın tamamı', part='Parçalı ödeme', part_s='Kayıtta 7.000 TL',
   T='{"line":"Bugün {f} · kalan {r} tutarı {d} saat 23.59\\u2019a kadar dilediğin tutarlarda (her ödeme en az {m}) kartla ödersin.","note":"Parçalı ödemede indirim kodu, Birlikte Gel, taksit ve havale indirimi uygulanmaz. Kalan tutarı her seferinde kendin belirleyerek ödersin; ödeme bağlantısı e-postana gelir. {d} saat 23.59\\u2019a kadar tamamlanmazsa kaydın iptal edilir; ödediğin tutardan program bedelinin %{p}\\u2019u hizmet bedeli olarak düşülür, kalanı kişiye özel kredi kodu olarak verilir (Kamp Katılım Sözleşmesi, madde 4.1.3).","err":"Parçalı ödeme şu an bu kayıt için kullanılamıyor.","loc":"tr-TR"}'),
 'en/payment/index.html': dict(
   h='Payment plan', one='Pay in full', one_s='The full amount', part='Pay in instalments', part_s='7,000 TL now',
   T='{"line":"Today {f} · pay the remaining {r} by card in amounts of your choice (minimum {m} each) by {d}, 23:59 (Turkey time).","note":"No discount codes, Come Together, card instalments or bank transfer discount apply to instalment payments. You choose the amount each time; the payment link is sent to your email. If the full amount is not paid by {d}, 23:59, your registration is cancelled; {p}% of the programme fee is deducted from the amount paid as a service fee and the rest is issued as a personal credit code (Camp Participation Agreement, clause 4.1.3).","err":"Instalment payment is not available for this registration right now.","loc":"en-GB"}'),
}
CSS = '<style id="plan-css">.planm[hidden],.plnote[hidden]{display:none!important}.planm{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:-10px 0 10px}.planm .pm-h{grid-column:1/-1}.plb{appearance:none;-webkit-appearance:none;color:#111;text-align:left;border:1.5px solid #bbb;background:#fff;border-radius:16px;padding:14px 16px;cursor:pointer;font:inherit;display:grid;gap:3px}.plb small{font-size:13px;color:#555;font-weight:700}.plb[aria-checked=true]{border-color:#000;box-shadow:inset 0 0 0 1.5px #000}.plnote{grid-column:1/-1;margin:2px 0 16px;font-size:13.5px;line-height:1.5;color:#333}</style>'
for f, t in L.items():
    p = R / f; s = p.read_text()
    if 'id="planm"' in s: print('skip', f); continue
    def rep(a, b):
        global s
        assert s.count(a) == 1, (f, a[:50]); s = s.replace(a, b)
    rep('      <fieldset id="gc-fs" class="pairfs" hidden>', f'      <div class="planm" id="planm" hidden role="radiogroup" aria-labelledby="pl-h"><p class="pm-h" id="pl-h">{t["h"]}</p><button type="button" class="plb" role="radio" aria-checked="true" data-pl="0"><b>{t["one"]}</b><small>{t["one_s"]}</small></button><button type="button" class="plb" role="radio" aria-checked="false" data-pl="1"><b>{t["part"]}</b><small>{t["part_s"]}</small></button><p class="plnote" id="pl-note" hidden></p></div>\n      <fieldset id="gc-fs" class="pairfs" hidden>')
    rep("const FINAL = () => METHOD === 'bank'", f"const PLT = {t['T']}; let PLAN = false;\n  const plF = n => new Intl.NumberFormat(PLT.loc, {{maximumFractionDigits: 2}}).format(n) + ' TL';\n  const plD = d => new Date(d + 'T12:00:00+03:00').toLocaleDateString(PLT.loc, {{day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Europe/Istanbul'}});\n  const FINAL = () => PLAN && APP && APP.plan ? APP.plan.first : METHOD === 'bank'")
    rep("const FREE = !!p && METHOD !== 'bank' && F === 0;", "if (PLAN && APP && APP.plan) { const P = APP.plan; $('s-line').textContent = PLT.line.replace('{f}', plF(P.first)).replace('{r}', plF(BASE - P.first)).replace('{d}', plD(P.due)).replace('{m}', plF(P.min)); $('s-old').textContent = ''; }\n    const FREE = !!p && METHOD !== 'bank' && F === 0;")
    rep("else if (p && p.max > 1 && METHOD !== 'bank') $('inst-wrap').hidden = false;", "else if (p && p.max > 1 && METHOD !== 'bank') $('inst-wrap').hidden = !!PLAN;")
    rep("METHOD = m; document.querySelectorAll('.pmb')", "METHOD = m; if (window.planVis) window.planVis(); document.querySelectorAll('.pmb')")
    rep("$('paym').hidden = false; document.querySelectorAll('.pmb')", """if (d.plan && d.plan.open && !d.plan.active && !d.pairSplit) {
          const setPl = on => { PLAN = on; document.querySelectorAll('.plb').forEach(b => b.setAttribute('aria-checked', String((b.dataset.pl === '1') === on)));
            if (on) { if (CODE) clearCode(); const s1 = document.querySelector('.ptb[data-pair="0"]'); if (PAIR !== false && s1) s1.click(); }
            $('dcode').hidden = on; $('ptype').style.display = on ? 'none' : ''; $('pl-note').hidden = !on;
            $('pl-note').textContent = PLT.note.replace(/\\{d\\}/g, plD(d.plan.due)).replace('{p}', d.plan.feePct); showTotal(); };
          window.planVis = () => { const ok = METHOD === 'card'; $('planm').hidden = !ok; if (!ok && PLAN) setPl(false); };
          document.querySelectorAll('.plb').forEach(b => b.addEventListener('click', () => setPl(b.dataset.pl === '1')));
          $('paycol') ; document.querySelector('.paycol').insertBefore($('planm'), $('paym').nextSibling);
        }
        $('paym').hidden = false; document.querySelectorAll('.pmb')""")
    rep("installment:+($('inst').value || 1), code: CODE || undefined", "installment: PLAN ? 1 : +($('inst').value || 1), plan: PLAN ? 'parcali' : undefined, code: CODE || undefined")
    rep("if (d.error === 'pair_split') { btn.disabled = false; showTotal(); showAlert(T.pt.psplit); return; }", "if (d.error === 'pair_split') { btn.disabled = false; showTotal(); showAlert(T.pt.psplit); return; }\n        if (d.error === 'plan' || d.error === 'plan_closed') { btn.disabled = false; showTotal(); showAlert(PLT.err); return; }")
    s = s.replace('</head>', CSS + '</head>', 1)
    p.write_text(s); print('ok', f)
