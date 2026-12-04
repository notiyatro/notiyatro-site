# Siyah kanvas tam körüklü çanta (35×40×10 cm, 70 cm örgü sap) fotogerçekçi mockup üretici.
# Tasarımlar (canta-*-tasarim.jpg, #151515 zemin) çanta ön yüzüne kumaş dokusu ve ışıkla basılır.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates

S = 2000                     # çıktı boyutu
CM = 21                      # piksel / cm
PEAK = int(31 * CM)          # sap tepesinin çanta ağzından yüksekliği (70 cm sap, tepede birleşir)
rng = np.random.default_rng(11)

def noise(shape, sigma, amp):
    n = gaussian_filter(rng.standard_normal(shape), sigma)
    return n / (np.abs(n).max() + 1e-9) * amp

def canvas_texture(h, w):
    y, x = np.mgrid[0:h, 0:w]
    weave = (np.sin(x * 2.1) * np.sin(y * 2.1)) * .5 + .5          # ince dokuma
    grain = gaussian_filter(rng.standard_normal((h, w)), .7)
    t = .55 * weave + .45 * (grain / np.abs(grain).max() * .5 + .5)
    return (t - t.mean())

def build(design_path, out_sm, out_lg, bgcol=(233, 227, 205), raw=None, flat=False):
    W, H = 35 * CM, 40 * CM                      # 910 × 1040 ön panel
    G = 10 * CM                                  # körük derinliği
    x0, y0 = (S - W) // 2 + 30, 900              # panel sol üst
    img = np.zeros((S, S, 3), np.float32)

    # --- zemin: sıcak krem, yumuşak vinyet
    yy, xx = np.mgrid[0:S, 0:S]
    r = np.hypot((xx - S * .48) / S, (yy - S * .45) / S)
    base = np.array(bgcol, np.float32)
    img[:] = base if flat else base * (1.04 - .28 * r[..., None] ** 1.6)
    if not flat: img += noise((S, S), 3, 3)[..., None]

    # --- gölge (çantanın altı ve sağı)
    sh = np.zeros((S, S), np.float32)
    ImageDraw.Draw(im := Image.fromarray(sh, 'F')).polygon(
        [(x0 + 10, y0 + H - 30), (x0 + W + G * .55, y0 + H - 70), (x0 + W + G * .55 + 60, y0 + H + 40), (x0 - 20, y0 + H + 60)], fill=1)
    ImageDraw.Draw(im).rectangle([x0 + 40, y0 + 40, x0 + W + G * .55 + 30, y0 + H + 20], fill=.55)
    sh = gaussian_filter(np.array(im), 38)
    img *= (1 - .42 * np.clip(sh, 0, 1))[..., None]

    # --- maske yardımcıları
    def poly_mask(pts, blur=.8):
        m = Image.new('F', (S, S), 0); ImageDraw.Draw(m).polygon(pts, fill=1)
        return gaussian_filter(np.array(m), blur)

    tex = canvas_texture(S, S)
    folds = noise((S, S), 60, 1) + noise((S, S), 18, .35) + gaussian_filter(np.repeat(rng.standard_normal((1, S)), S, 0), (0, 45)) * 7 * np.clip(1 - (yy - 900) / 1100, .2, 1)
    black = np.array([24, 24, 26], np.float32)

    # --- arka sap (öndekinin arkasında, biraz kaydırılmış)
    def strap(ax, ay, pxp, pyp, width, bow):
        t = np.linspace(0, 1, 120)
        mx, my = (ax + pxp) / 2 + bow, (ay + pyp) / 2
        cxs = (1 - t) ** 2 * ax + 2 * (1 - t) * t * mx + t ** 2 * pxp
        cys = (1 - t) ** 2 * ay + 2 * (1 - t) * t * my + t ** 2 * pyp
        wv = width * (1 - .45 * t ** 1.5)
        dxs, dys = np.gradient(cxs), np.gradient(cys)
        n = np.hypot(dxs, dys); nx, ny = -dys / n, dxs / n
        outer = list(zip(cxs + nx * wv / 2, cys + ny * wv / 2))
        inner = list(zip(cxs - nx * wv / 2, cys - ny * wv / 2))[::-1]
        return outer + inner, (cxs, cys, nx, ny, wv)

    def handle(a1, a2, ay, pxp, pyp, width, col, shade):
        m = Image.new('F', (S, S), 0); d = ImageDraw.Draw(m)
        ribs = Image.new('F', (S, S), 0); dr = ImageDraw.Draw(ribs)
        for ax, bow in ((a1, -40), (a2, 40)):
            poly, (cxs, cys, nx, ny, wv) = strap(ax, ay, pxp, pyp, width, bow)
            d.polygon(poly, fill=1)
            for off in (-.28, .28):
                dr.line(list(zip(cxs + nx * wv * off, cys + ny * wv * off)), fill=1, width=2)
        r = width * .32
        d.ellipse([pxp - r, pyp - r * 1.3, pxp + r, pyp + r], fill=1)
        a = gaussian_filter(np.array(m), .9)
        ribs = gaussian_filter(np.array(ribs), .8)
        colr = np.ones((S, S, 3), np.float32) * col
        light = np.clip(.95 + .15 * (xx - pxp) / -300, .75, 1.1)
        colr *= ((light + .10 * tex) * shade * (1 - .3 * ribs))[..., None]
        return a, colr

    PX, PY = x0 + W * .52, y0 - PEAK
    hb_a, hb_c = handle(x0 + W * .30, x0 + W * .66, y0 + 6, PX + 6, PY + 8, 3 * CM, black, .66)
    img = img * (1 - hb_a[..., None]) + hb_c * hb_a[..., None]

    # --- iç kısım (ağız açıklığından görünen arka panel içi)
    inner = poly_mask([(x0 + 8, y0 + 4), (x0 + W - 8, y0 + 4), (x0 + W + G * .5, y0 - 26), (x0 + G * .5, y0 - 26)])
    img = img * (1 - inner[..., None]) + (black * .55)[None, None] * inner[..., None]

    # --- sağ körük (yan yüz)
    gus = poly_mask([(x0 + W, y0), (x0 + W + G * .5, y0 - 26), (x0 + W + G * .55, y0 + H - 40), (x0 + W, y0 + H)])
    gcol = black * (0.70 + .06 * folds)[..., None] * (1 + .10 * tex)[..., None]
    gcol *= np.clip(1 - .25 * (xx - x0 - W) / G, .6, 1)[..., None]
    img = img * (1 - gus[..., None]) + gcol * gus[..., None]
    # körük ortasındaki katlanma çizgisi
    fold = Image.new('F', (S, S), 0)
    ImageDraw.Draw(fold).line([(x0 + W + G * .26, y0 - 10), (x0 + W + G * .28, y0 + H * .55), (x0 + W + G * .2, y0 + H - 30)], fill=1, width=5)
    img *= (1 - .35 * gaussian_filter(np.array(fold), 4) * gus)[..., None]

    # --- ön panel
    front = poly_mask([(x0, y0), (x0 + W, y0), (x0 + W, y0 + H), (x0, y0 + H)])
    light = 1.12 - .26 * (xx - x0) / W - .08 * (yy - y0) / H + .10 * np.exp(-((xx - x0 - W * .18) / (W * .25)) ** 2)
    fcol = black[None, None] * (light + .09 * folds + .09 * tex)[..., None]

    # tasarım baskısı
    des = Image.open(design_path).convert('RGB')
    _d = np.asarray(des).astype(np.int16); _m = np.abs(_d - 21).max(-1) > 18
    _ys, _xs = np.where(_m); pad = 20
    des = des.crop((max(0, _xs.min() - pad), max(0, _ys.min() - pad), min(des.width, _xs.max() + pad), min(des.height, _ys.max() + pad)))
    pw = int(29.5 * CM)
    ph = int(des.height * pw / des.width)
    if ph > int(30 * CM):
        ph = int(30 * CM); pw = int(des.width * ph / des.height)
    des = np.asarray(des.resize((pw, ph), Image.LANCZOS)).astype(np.float32)
    bg = np.array([21, 21, 21], np.float32)
    alpha = np.clip((np.abs(des - bg).max(-1) - 6) / 40, 0, 1)
    alpha = gaussian_filter(alpha, .6)
    px, py = x0 + (W - pw) // 2, y0 + int(5 * CM) + (int(32 * CM) - ph) // 2
    lay = np.zeros((S, S, 3), np.float32); la = np.zeros((S, S), np.float32)
    lay[py:py + ph, px:px + pw] = des; la[py:py + ph, px:px + pw] = alpha
    # kumaş kıvrımlarıyla hafif bükülme
    dy = gaussian_filter(rng.standard_normal((S, S)), 40) * 120
    dx = gaussian_filter(rng.standard_normal((S, S)), 40) * 120
    coords = [np.clip(yy + dy, 0, S - 1), np.clip(xx + dx, 0, S - 1)]
    la = map_coordinates(la, coords, order=1)
    lay = np.stack([map_coordinates(lay[..., c], coords, order=1) for c in range(3)], -1)
    ink = lay * (light * .92 + .08 + .10 * folds + .16 * tex)[..., None] * .96   # mürekkep dokuyu ve ışığı alır
    fcol = fcol * (1 - la[..., None] * .97) + ink * la[..., None] * .97
    img = img * (1 - front[..., None]) + fcol * front[..., None]

    # üst kıvırma dikişi (2.5 cm), yan ve alt dikiş gölgesi
    hem = np.zeros((S, S), np.float32)
    for i in range(0, W - 20, 14):
        hem[y0 + int(2.5 * CM): y0 + int(2.5 * CM) + 2, x0 + 10 + i: x0 + 10 + i + 8] = 1
    img = img * (1 - .25 * hem[..., None] * front[..., None]) + np.array([60, 60, 62]) * .25 * hem[..., None] * front[..., None]
    edge = np.clip(gaussian_filter(front, 6) - .5, 0, .5) * 2
    img *= (0.82 + .18 * edge)[..., None] * front[..., None] + (1 - front[..., None])

    # --- ön sap
    hf_a, hf_c = handle(x0 + W * .24, x0 + W * .80, y0 + 3 * CM, PX, PY, 3 * CM, black, 1.0)
    # sap uçları panelin üstüne dikili (kare + çarpı dikiş)
    img = img * (1 - hf_a[..., None]) + hf_c * hf_a[..., None]
    st = Image.new('F', (S, S), 0); d = ImageDraw.Draw(st)
    for cx in (x0 + W * .24, x0 + W * .80):
        a, b = cx - 3 * CM / 2 + 6, y0 + 8
        d.rectangle([a, b, a + 3 * CM - 12, b + 3 * CM - 12], outline=1, width=3)
        d.line([a, b, a + 3 * CM - 12, b + 3 * CM - 12], fill=1, width=3)
        d.line([a + 3 * CM - 12, b, a, b + 3 * CM - 12], fill=1, width=3)
        st_rect = [cx - 3 * CM / 2, y0 - 10, cx + 3 * CM / 2, y0 + 3 * CM]
        m2 = Image.new('F', (S, S), 0); ImageDraw.Draw(m2).rectangle(st_rect, fill=1)
        m2 = gaussian_filter(np.array(m2), .8)
        img = img * (1 - m2[..., None]) + (black[None, None] * (1.0 + .12 * tex)[..., None]) * m2[..., None]
    stv = gaussian_filter(np.array(st), .7)
    img = img * (1 - .5 * stv[..., None]) + np.array([70, 70, 72]) * .5 * stv[..., None]

    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if raw:
        out.save(raw); return
    out = out.crop((150, 150, S - 150, S - 150))          # 1700 kare
    out.save(out_lg, quality=90, optimize=True, progressive=True)
    out.resize((800, 800), Image.LANCZOS).save(out_sm, quality=86, optimize=True, progressive=True)

if __name__ == '__main__':
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/notiyatro/img/shop'
    outd = sys.argv[2] if len(sys.argv) > 2 else d
    for k in ['vanya', 'romeo', 'yara', 'godot']:
        build(f'{d}/canta-{k}-tasarim.jpg', f'{outd}/canta-{k}.jpg', f'{outd}/canta-{k}-lg.jpg')
        print(k)
