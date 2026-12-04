# プロフィール効果(Profile Effect)の画像と、エモート・服のサムネ(撮った画像の仕上げ)を作る。
#  出力は renders/ の fx_*.png(568x672 = 本家の効果タイル 142x168 の4倍)と、サムネ th_*.png(256x256 透明)
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'renders')
W, H = 568, 672
SS = 2     # 描画は2倍で描いて縮める


def grad(c0, c1, w=W * SS, h=H * SS, center=None):
    """縦のグラデ(c0 上 → c1 下)に、中央が明るい放射のにじみ"""
    im = Image.new('RGB', (w, h))
    px = im.load()
    for y in range(h):
        t = y / (h - 1)
        c = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return im.convert('RGBA')


def glow(im, xy, r, col, alpha=200):
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((xy[0] - r, xy[1] - r, xy[0] + r, xy[1] + r), fill=col + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.55))
    im.alpha_composite(layer)


def sparkle(d, x, y, r, col):
    pts = []
    for k in range(8):
        a = k * math.pi / 4
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    d.polygon(pts, fill=col)


def finish(im, name):
    im = im.resize((W, H), Image.LANCZOS).convert('RGBA')
    im.save(os.path.join(R, name))


def flame_tongue(size, x0, base, hgt, wid, curl, tilt=0.0):
    """炎のひとすじ(先がとがったしずく形)のマスク。curl: 先が横へ曲がる量"""
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    L, Rr = [], []
    n = 90
    for i in range(n + 1):
        t = i / n
        y = base - hgt * t
        half = wid * ((1 - t) ** 0.9) * min(1.0, (t / 0.10) ** 0.5)
        cxx = x0 + curl * math.sin(t * math.pi * 1.35) * (0.4 + t) * 0.55 + tilt * t
        L.append((cxx - half, y))
        Rr.append((cxx + half, y))
    d.polygon(L + Rr[::-1], fill=255)
    return m.filter(ImageFilter.GaussianBlur(2.4 * SS))


def flames():
    w, h = W * SS, H * SS
    im = grad((12, 5, 30), (40, 12, 84), w, h)
    cx, base = w // 2, int(h * 0.87)
    glow(im, (cx, int(h * 0.64)), 330 * SS // 2 * 2, (150, 60, 255), 140)
    glow(im, (cx, base), 230 * SS, (255, 110, 230), 120)
    random.seed(4)
    # (中心のずれ, 高さ, 幅, 曲がり)  奥のものから描く
    T = [(-150, 0.52, 0.95, -34), (152, 0.58, 0.95, 38), (-74, 0.80, 1.05, -30), (80, 0.86, 1.05, 34), (0, 1.0, 1.2, 18)]
    stops = [(78, 30, 190), (104, 44, 214), (140, 66, 240), (178, 84, 248), (214, 100, 244), (250, 140, 236), (255, 190, 244), (255, 232, 252), (255, 255, 255)]
    N = len(stops)
    for dx, hh, ww, curl in T:
        for k, col in enumerate(stops):
            f = 1.0 - k / N * 0.82
            m = flame_tongue((w, h), cx + dx * SS, base, 0.66 * H * SS * hh * (0.3 + 0.7 * f ** 1.2), 60 * SS * ww * (0.1 + 0.9 * f ** 1.7), curl * SS)
            im.paste(Image.new('RGBA', (w, h), col + (255,)), (0, 0), m)
    glow(im, (cx, base - 40 * SS), 170 * SS, (255, 240, 255), 150)
    d = ImageDraw.Draw(im)
    for _ in range(46):
        t = random.random()
        x = cx + random.gauss(0, 200 * SS * (1 - t * 0.3))
        y = base - 330 * SS - t * 640 * SS
        r = random.choice((3, 4, 5, 7)) * SS * (1 - t * 0.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 215, 252, int(240 * (1 - t * 0.6))))
    finish(im, 'fx_flames.png')


def starlight():
    im = grad((8, 10, 38), (26, 20, 76))
    random.seed(5)
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y = random.randint(0, W) * SS, random.randint(0, H) * SS
        r = random.choice((2, 2, 3, 4)) * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill=(210, 220, 255, random.randint(110, 230)))
    glow(im, (W * SS // 2, int(H * SS * 0.48)), 250 * SS, (255, 200, 70), 140)
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy, R0 = W * SS // 2, int(H * SS * 0.48), 190 * SS
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = R0 if k % 2 == 0 else R0 * 0.46
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=(255, 205, 70, 255), outline=(255, 244, 190, 255))
    pts2 = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = R0 * 0.62 if k % 2 == 0 else R0 * 0.3
        pts2.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts2, fill=(255, 240, 170, 255))
    im.alpha_composite(layer)
    d = ImageDraw.Draw(im)
    for (x, y, r, c) in [(110, 120, 40, (61, 224, 208)), (470, 150, 30, (255, 200, 70)), (130, 520, 32, (255, 79, 184)), (460, 540, 44, (61, 224, 208)), (90, 330, 22, (255, 255, 255)), (500, 340, 26, (255, 255, 255))]:
        sparkle(d, x * SS, y * SS, r * SS, c + (255,))
    finish(im, 'fx_starlight.png')


def nebula():
    im = grad((10, 8, 30), (20, 12, 52))
    random.seed(8)
    for col, n, rmin, rmax in [((90, 50, 210), 9, 90, 190), ((200, 70, 220), 7, 70, 150), ((60, 140, 255), 6, 60, 130), ((255, 160, 230), 4, 40, 90)]:
        for _ in range(n):
            x, y = random.randint(60, W - 60) * SS, random.randint(120, H - 120) * SS
            glow(im, (x, y), random.randint(rmin, rmax) * SS, col, random.randint(90, 170))
    d = ImageDraw.Draw(im)
    for _ in range(110):
        x, y = random.randint(0, W) * SS, random.randint(0, H) * SS
        r = random.choice((1.5, 2, 2, 3, 4)) * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, random.randint(130, 255)))
    for (x, y, r) in [(150, 150, 34), (440, 470, 40), (400, 170, 26)]:
        sparkle(d, x * SS, y * SS, r * SS, (255, 255, 255, 255))
    finish(im, 'fx_nebula.png')


def ember():
    im = grad((30, 8, 8), (90, 26, 12))
    random.seed(11)
    glow(im, (W * SS // 2, int(H * SS * 0.95)), 330 * SS, (255, 120, 30), 170)
    d = ImageDraw.Draw(im)
    for _ in range(90):
        x = random.randint(20, W - 20) * SS
        y = int((H - (random.random() ** 1.6) * H * 0.95) * SS)
        r = random.choice((3, 4, 5, 6, 8)) * SS
        t = 1 - y / (H * SS)
        col = (255, int(200 - 90 * t), int(60 + 20 * t), random.randint(150, 255))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    finish(im, 'fx_ember.png')


def smoke():
    im = grad((26, 22, 40), (58, 50, 78))
    random.seed(14)
    for _ in range(16):
        x, y = random.randint(40, W - 40) * SS, random.randint(120, H - 40) * SS
        glow(im, (x, y), random.randint(70, 150) * SS, (190, 180, 215), random.randint(40, 90))
    for _ in range(7):
        x, y = random.randint(80, W - 80) * SS, random.randint(200, H - 100) * SS
        glow(im, (x, y), random.randint(40, 80) * SS, (255, 255, 255), random.randint(40, 80))
    finish(im, 'fx_smoke.png')


def thumb(src, dst, size=256, pad=0.06):
    im = Image.open(os.path.join(R, src)).convert('RGBA')
    bb = im.getchannel('A').getbbox()
    im = im.crop(bb)
    s = max(im.size)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    sq.alpha_composite(im, ((s - im.width) // 2, (s - im.height) // 2))
    k = int(s * pad)
    out = Image.new('RGBA', (s + 2 * k, s + 2 * k), (0, 0, 0, 0))
    out.alpha_composite(sq, (k, k))
    out.resize((size, size), Image.LANCZOS).save(os.path.join(R, dst))


if __name__ == '__main__':
    for f in (flames, starlight, nebula, ember, smoke):
        f()
    for a, b in [('em_roar.png', 'th_em_roar.png'), ('em_fire.png', 'th_em_fire.png'), ('em_claw2.png', 'th_em_claw.png'),
                 ('th_h_legs.png', 'th_h1.png'), ('th_h_shoes.png', 'th_h2.png'), ('th_h_hat.png', 'th_h3.png'), ('th_h_final.png', 'th_h4.png')]:
        thumb(a, b, 256, 0.06)
    print('ok')
