# "İsimler yakında duyurulacak" cümlelerini eğitmen adlarıyla değiştirir (8 dil, arşiv hariç).
import pathlib
R=pathlib.Path('/home/claude/notiyatro-site')
M={
"GITIS International’dan iki uzman eğitmen. İsimler yakında duyurulacak.":"GITIS International’dan iki uzman eğitmen: Anna Trifonova (12–17 yaş grubu) ve Mikhail Chumachenko (18+ grubu).",
"Two expert tutors from GITIS International. Names to be announced soon.":"Two expert tutors from GITIS International: Anna Trifonova (ages 12–17 group) and Mikhail Chumachenko (18+ group).",
"Zwei erfahrene Dozenten von GITIS International. Die Namen werden in Kürze bekanntgegeben.":"Zwei erfahrene Dozenten von GITIS International: Anna Trifonova (Gruppe 12–17 Jahre) und Mikhail Chumachenko (Gruppe 18+).",
"Два опытных педагога GITIS International. Имена будут объявлены в ближайшее время.":"Два опытных педагога GITIS International: Анна Трифонова (группа 12–17 лет) и Михаил Чумаченко (группа 18+).",
"Deux formateurs expérimentés de GITIS International. Les noms seront annoncés prochainement.":"Deux formateurs expérimentés de GITIS International : Anna Trifonova (groupe 12–17 ans) et Mikhail Chumachenko (groupe 18+).",
"Dos docentes expertos de GITIS International. Los nombres se anunciarán pronto.":"Dos docentes expertos de GITIS International: Anna Trifonova (grupo de 12–17 años) y Mikhail Chumachenko (grupo 18+).",
"Due docenti esperti di GITIS International. I nomi saranno annunciati a breve.":"Due docenti esperti di GITIS International: Anna Trifonova (gruppo 12–17 anni) e Mikhail Chumachenko (gruppo 18+).",
"Δύο έμπειροι εκπαιδευτές του GITIS International. Τα ονόματα θα ανακοινωθούν σύντομα.":"Δύο έμπειροι εκπαιδευτές του GITIS International: Anna Trifonova (ομάδα 12–17 ετών) και Mikhail Chumachenko (ομάδα 18+).",
}
n=0
for p in R.rglob('*'):
    if not p.is_file() or '.git' in p.parts or 'arsiv' in p.parts or p.suffix not in ('.html','.json','.py','.mjs','.js','.md','.txt') or p.name.startswith('gitis_tutor_names'): continue
    try: s=p.read_text()
    except Exception: continue
    t=s
    for a,b in M.items(): t=t.replace(a,b)
    if t!=s: p.write_text(t); n+=1; print(p.relative_to(R))
print(n)
