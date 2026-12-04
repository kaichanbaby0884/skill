# MegaPass 用: プロフィール効果の画像(イースター × 赤)と、エモートのサムネを作る。gen_fx.py(UltraPass)の道具を使う。
import math, os, random
from PIL import Image, ImageDraw
import gen_fx as G
from gen_fx import W, H, SS, grad, glow, sparkle, finish, thumb


def egg(d, x, y, r, col, band):
    pts = []
    for k in range(40):
        a = k / 40 * 2 * math.pi
        sq = 1.18 if math.sin(a) > 0 else 0.92
        pts.append((x + math.cos(a) * r * 0.82, y - math.sin(a) * r * sq))
    d.polygon(pts, fill=col)
    d.rectangle((x - r * 0.8, y - r * 0.12, x + r * 0.8, y + r * 0.2), fill=band)


def petal(d, x, y, r, col, rot):
    pts = []
    for k in range(24):
        a = k / 24 * 2 * math.pi
        rx, ry = r, r * 0.55
        px, py = math.cos(a) * rx * (0.5 + 0.5 * (math.cos(a) > 0)), math.sin(a) * ry
        pts.append((x + px * math.cos(rot) - py * math.sin(rot), y + px * math.sin(rot) + py * math.cos(rot)))
    d.polygon(pts, fill=col)


def clover(d, x, y, r, col):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        d.ellipse((x + dx * r * 0.55 - r * 0.55, y + dy * r * 0.55 - r * 0.55, x + dx * r * 0.55 + r * 0.55, y + dy * r * 0.55 + r * 0.55), fill=col)
    d.line((x, y, x + r * 0.5, y + r * 1.6), fill=col, width=int(r * 0.25))


def drop(d, x, y, r, col):
    d.polygon([(x, y - r * 1.5), (x + r * 0.8, y + r * 0.2), (x, y + r), (x - r * 0.8, y + r * 0.2)], fill=col)
    d.ellipse((x - r * 0.8, y - r * 0.4, x + r * 0.8, y + r * 1.2), fill=col)


def butterfly(d, x, y, r, c1, c2):
    for sx in (-1, 1):
        d.ellipse((x + sx * r * 0.1 - (0 if sx > 0 else r), y - r * 0.9, x + sx * r * 0.1 + (r if sx > 0 else 0), y + r * 0.1), fill=c1)
        d.ellipse((x + sx * r * 0.1 - (0 if sx > 0 else r * 0.7), y - r * 0.1, x + sx * r * 0.1 + (r * 0.7 if sx > 0 else 0), y + r * 0.8), fill=c2)
    d.rectangle((x - r * 0.07, y - r * 0.7, x + r * 0.07, y + r * 0.7), fill=(60, 30, 40, 255))


def scene(name, c0, c1, glows, seed, shape, cols, n=60, extra=None):
    random.seed(seed)
    w, h = W * SS, H * SS
    im = grad(c0, c1, w, h)
    for (fx, fy, r, col, a) in glows:
        glow(im, (int(w * fx), int(h * fy)), r * SS, col, a)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = random.randint(20, W - 20) * SS, random.randint(20, H - 20) * SS
        r = random.choice((9, 12, 16, 22, 28)) * SS
        c = random.choice(cols)
        if shape == 'egg':
            egg(d, x, y, r, c + (255,), random.choice(cols) + (255,))
        elif shape == 'petal':
            petal(d, x, y, r, c + (235,), random.random() * 6.28)
        elif shape == 'clover':
            clover(d, x, y, r * 0.8, c + (240,))
        elif shape == 'drop':
            drop(d, x, y, r * 0.7, c + (210,))
        elif shape == 'bfly':
            butterfly(d, x, y, r, c + (240,), random.choice(cols) + (240,))
        elif shape == 'dot':
            d.ellipse((x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4), fill=c + (random.randint(90, 220),))
    if extra:
        extra(im, d)
    finish(im, name)


def spark_extra(im, d):
    for (x, y, r) in [(120, 130, 38), (460, 160, 28), (110, 540, 30), (470, 520, 42), (90, 340, 20), (500, 350, 24)]:
        sparkle(d, x * SS, y * SS, r * SS, (255, 255, 255, 255))


RED = [(238, 59, 68), (255, 143, 176), (255, 211, 77), (255, 243, 214), (127, 224, 181)]
if __name__ == '__main__':
    scene('fx_confetti.png', (60, 8, 16), (120, 20, 34), [(0.5, 0.55, 300, (255, 70, 80), 150), (0.5, 0.95, 260, (255, 150, 90), 110)], 21, 'egg', RED, 46)
    scene('fx_blossom.png', (90, 20, 50), (170, 50, 90), [(0.5, 0.4, 320, (255, 160, 190), 150), (0.3, 0.8, 200, (255, 230, 200), 100)], 22, 'petal', [(255, 183, 205), (255, 143, 176), (255, 236, 240), (238, 59, 68)], 52, spark_extra)
    scene('fx_rose.png', (30, 6, 28), (84, 14, 52), [(0.3, 0.3, 230, (238, 59, 68), 150), (0.7, 0.55, 250, (255, 80, 170), 150), (0.5, 0.9, 200, (255, 150, 100), 120)], 23, 'dot', [(255, 255, 255), (255, 200, 220), (255, 230, 150)], 110, spark_extra)
    scene('fx_clover.png', (10, 40, 24), (22, 88, 48), [(0.5, 0.5, 280, (120, 230, 150), 120)], 24, 'clover', [(127, 224, 181), (70, 190, 110), (190, 245, 160), (40, 150, 80)], 34)
    scene('fx_pastel.png', (120, 150, 210), (230, 170, 210), [(0.3, 0.3, 240, (255, 255, 255), 120), (0.75, 0.7, 240, (255, 211, 230), 140), (0.5, 0.9, 220, (255, 243, 190), 120)], 25, 'dot', [(255, 255, 255), (255, 243, 214), (255, 200, 230)], 70, spark_extra)
    scene('fx_dew.png', (14, 50, 70), (30, 100, 120), [(0.5, 0.4, 280, (120, 230, 240), 110)], 26, 'drop', [(160, 240, 250), (210, 250, 255), (110, 210, 230)], 36)
    scene('fx_sunrise.png', (230, 120, 90), (255, 215, 130), [(0.5, 1.0, 380, (255, 245, 190), 200), (0.5, 0.7, 250, (255, 160, 100), 120)], 27, 'dot', [(255, 255, 255), (255, 243, 190)], 60, spark_extra)
    scene('fx_mist.png', (46, 30, 40), (96, 70, 84), [(0.3, 0.5, 190, (230, 190, 205), 80), (0.7, 0.3, 190, (230, 200, 215), 80), (0.5, 0.8, 220, (255, 230, 235), 70)], 28, 'dot', [(255, 235, 240)], 30)
    scene('fx_butterfly.png', (20, 56, 70), (44, 110, 110), [(0.5, 0.5, 280, (255, 220, 120), 80)], 29, 'bfly', [(255, 143, 176), (255, 211, 77), (238, 59, 68), (255, 243, 214)], 16)
    for a, b in [('em_hop.png', 'th_em_hop.png'), ('em_toss.png', 'th_em_toss.png'), ('em_wob.png', 'th_em_wob.png')]:
        thumb(a, b, 256, 0.06)
    print('ok')
