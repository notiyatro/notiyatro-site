# WhatsApp asistanının bilgi kaynağı: sıradaki atölye/kamplar, fiyatlar ve sitedeki bağlantılar.
# Çıktı: notiyatro/data/wa_kb.json (yayına çıkmaz; yalnızca Netlify fonksiyonu okur).
import json, os
ROOT = '/home/claude/notiyatro'
SITE = 'https://notiyatro.com'

src = open('/home/claude/build/make_workshops.py').read()
ns = {}
exec(src[:src.index('MON={')], ns)
items = ns['items']
P = {p['id']: p for p in json.load(open(f'{ROOT}/data/programs.json'))['programs']}
SOON_NET = {'guildhall-2027-02': 22000, 'glass-2027-03': 8000, 'globe-ankara-2027-08': 30000}

def tl(n): return f'{n:,}'.replace(',', '.') + ' TL + KDV'

progs = []
for it in items:
    if it['s'] != 'up':
        continue
    pid = it.get('pid')
    p = P.get(pid or '')
    if p:
        price = (p.get('priceText') or {}).get('tr') or (tl(p['net']) if p.get('net') else '')
        pair = tl(p['pairNet']) if p.get('pairNet') else ''
        state = 'Kayıtlar açık' if p.get('open') is not False else 'Kayıtlar kapalı'
    else:
        price = tl(SOON_NET[pid]) if pid in SOON_NET else ''
        pair = ''
        state = it.get('soon_tr') or 'Kayıtlar yakında açılacak'
    page = f'{SITE}/program/{pid}/' if pid and os.path.isdir(f'{ROOT}/program/{pid}') else f"{SITE}/{'kamplar' if it['type'] == 'kamp' else 'atolyeler'}/"
    progs.append(dict(
        id=pid, tur='Kamp' if it['type'] == 'kamp' else 'Atölye', baslik=it['t_tr'], tarih=it['d_tr'], yer=it['place_tr'],
        egitmenler=it.get('tut', ''), aciklama=it['p_tr'], ucret=price, birlikte_gel_iki_kisi=pair, durum=state,
        sayfa=page, basvuru=f'{SITE}/basvuru/?p={pid}' if p and p.get('open') is not False else ''))

passes = [dict(id=k, baslik=(v.get('title') or {}).get('tr', k), ucret=(v.get('priceText') or {}).get('tr', ''))
          for k, v in P.items() if v.get('type') == 'uyelik']

kb = dict(programs=progs, passes=passes, links=dict(
    atolyeler=f'{SITE}/atolyeler/', kamplar=f'{SITE}/kamplar/', basvuru=f'{SITE}/basvuru/',
    yurt_disi=f'{SITE}/yurt-disi-egitim/', uyelik=f'{SITE}/uyelik/', hediye=f'{SITE}/hediye/',
    destek=f'{SITE}/destek/', kvkk=f'{SITE}/yasal/kvkk/', oyunculuk_egitimi=f'{SITE}/oyunculuk-egitimi/'))
os.makedirs(f'{ROOT}/data', exist_ok=True)
json.dump(kb, open(f'{ROOT}/data/wa_kb.json', 'w'), ensure_ascii=False, indent=1)
print('wa_kb:', len(progs), 'program')
