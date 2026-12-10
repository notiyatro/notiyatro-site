# Yasal metinlerin sürüm parmak izleri ve arşivi (sözleşme onayının delili için).
# Her yasal sayfanın <main> metni (boşluklar sadeleştirilmiş) SHA-256 ile özetlenir. Çıktılar:
#   data/legal-versions.json  → { slug: { lang: { hash, path, at } } }  (sunucu her onaya bu sürümü yazar)
#   yasal/arsiv/<slug>/<lang>-<hash12>.html → onaylanan metnin o günkü tam kopyası. Arşiv dosyaları ASLA silinmez.
# build.sh'ta optimize_html'den sonra, check_site'tan önce çalışır.
import hashlib, html, json, pathlib, re, datetime
ROOT = pathlib.Path('/home/claude/notiyatro')
LANGS = ['tr', 'en', 'de', 'ru', 'fr', 'es', 'it', 'el']
SLUGS = sorted(p.name for p in (ROOT / 'yasal').iterdir() if p.is_dir() and (p / 'index.html').exists() and p.name != 'arsiv')

def page_path(slug, lang):
    return ROOT / ('yasal' if lang == 'tr' else f'{lang}/legal') / slug / 'index.html'

def url(slug, lang):
    return f"/yasal/{slug}/" if lang == 'tr' else f"/{lang}/legal/{slug}/"

def text_of(src):
    m = re.search(r'<main[^>]*>(.*?)</main>', src, re.S)
    body = m.group(1) if m else src
    body = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', body, flags=re.S)
    body = re.sub(r'<[^>]+>', ' ', body)
    return re.sub(r'\s+', ' ', html.unescape(body)).strip()

def main():
    vf = ROOT / 'data/legal-versions.json'
    old = json.loads(vf.read_text()) if vf.exists() else {}
    out, now, n_new = {}, datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 0
    for slug in SLUGS:
        for lang in LANGS:
            pp = page_path(slug, lang)
            if not pp.exists():
                continue
            src = pp.read_text()
            h = hashlib.sha256(text_of(src).encode('utf-8')).hexdigest()
            arch = ROOT / 'yasal/arsiv' / slug / f'{lang}-{h[:12]}.html'
            prev = (old.get(slug) or {}).get(lang) or {}
            if not arch.exists():
                arch.parent.mkdir(parents=True, exist_ok=True)
                snap = src.replace('<head>', f'<head><base href="{url(slug, lang)}"><meta name="robots" content="noindex, nofollow">', 1)
                note = f'<p style="background:#FFF4E5;border:1px solid #E4452F;padding:10px 14px;font:14px Arial">Arşiv kopyası · SHA-256 {h} · {now} tarihinde arşivlendi</p>'
                snap = re.sub(r'(<main[^>]*>)', r'\1' + note, snap, count=1)
                arch.write_text(snap)
                n_new += 1
            out.setdefault(slug, {})[lang] = {'hash': h, 'path': f'/yasal/arsiv/{slug}/{lang}-{h[:12]}.html', 'at': prev.get('at') if prev.get('hash') == h else now}
    vf.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
    print(f'legal versions: {sum(len(v) for v in out.values())} metin, {n_new} yeni arşiv')

if __name__ == '__main__':
    main()
