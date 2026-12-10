# Yasal metinlerin geçmiş sürümleri (git geçmişinden): parmak izi kaydı başlamadan önce verilen onaylar için,
# onay anında yürürlükte olan metni belirler ve arşive alır.
# Çıktı: data/legal-history.json → { slug: { lang: [ { hash, from, path, commit } ... ] } } (from = yayın zamanı, eskiden yeniye)
# Arşiv: yasal/arsiv/<slug>/<lang>-<hash12>.html (make_legal_versions.py ile aynı biçim; dosyalar silinmez)
# Elle ya da build.sh'tan çalışır; notiyatro-site deposunun git geçmişini okur.
import json, pathlib, subprocess, re
from make_legal_versions import text_of, url, LANGS, ROOT
import hashlib
REPO = pathlib.Path('/home/claude/notiyatro-site')

def git(*a):
    return subprocess.run(['git', '-C', str(REPO), *a], capture_output=True, text=True, check=True).stdout

def rel(slug, lang):
    return f'yasal/{slug}/index.html' if lang == 'tr' else f'{lang}/legal/{slug}/index.html'

def main():
    slugs = sorted(p.name for p in (ROOT / 'yasal').iterdir() if p.is_dir() and p.name != 'arsiv' and (p / 'index.html').exists())
    hist, n_new = {}, 0
    for slug in slugs:
        for lang in LANGS:
            path = rel(slug, lang)
            log = git('log', '--reverse', '--format=%H %cI', '--', path).split('\n')
            seq = []
            for line in filter(None, log):
                sha, when = line.split(' ', 1)
                try:
                    src = git('show', f'{sha}:{path}')
                except subprocess.CalledProcessError:
                    continue
                h = hashlib.sha256(text_of(src).encode('utf-8')).hexdigest()
                if seq and seq[-1]['hash'] == h:
                    continue
                arch = ROOT / 'yasal/arsiv' / slug / f'{lang}-{h[:12]}.html'
                if not arch.exists():
                    arch.parent.mkdir(parents=True, exist_ok=True)
                    snap = src.replace('<head>', f'<head><base href="{url(slug, lang)}"><meta name="robots" content="noindex, nofollow">', 1)
                    note = f'<p style="background:#FFF4E5;border:1px solid #E4452F;padding:10px 14px;font:14px Arial">Arşiv kopyası · SHA-256 {h} · {when} tarihinde yayımlanan sürüm (git {sha[:10]})</p>'
                    arch.write_text(re.sub(r'(<main[^>]*>)', r'\1' + note, snap, count=1))
                    n_new += 1
                seq.append({'hash': h, 'from': when, 'path': f'/yasal/arsiv/{slug}/{lang}-{h[:12]}.html', 'commit': sha[:10]})
            if seq:
                hist.setdefault(slug, {})[lang] = seq
    (ROOT / 'data/legal-history.json').write_text(json.dumps(hist, ensure_ascii=False, indent=1) + '\n')
    print(f'legal history: {sum(len(s) for d in hist.values() for s in d.values())} sürüm, {n_new} yeni arşiv')

if __name__ == '__main__':
    main()
