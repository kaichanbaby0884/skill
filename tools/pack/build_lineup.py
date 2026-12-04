# 12人の勢ぞろい画像(正方形 2160x2160)。上から Deep Sea / Samurai / Sweets を 4 人ずつ。背景は自作。
import math, os, statistics
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'renders')
S = 2160
K = S / 451                      # 見本の画像(451px)の座標を、そのまま拡大して使う

# ---- 背景: 上は深海の青、中は赤、下は紫へなめらかに移る。それぞれの段にうすい柄
stops = [(0.00, (22, 84, 112)), (0.26, (12, 40, 62)), (0.45, (70, 14, 18)), (0.66, (52, 10, 16)), (0.82, (60, 20, 52)), (1.00, (34, 24, 52))]
col = Image.new('RGB', (1, S))
for y in range(S):
    t = y / (S - 1)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            col.putpixel((0, y), tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3)))
            break
bg = col.resize((S, S)).convert('RGBA')


def layer(draw_fn, top, bottom, fade):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(im))
    mask = Image.new('L', (1, S))
    for y in range(S):
        v = min(1, max(0, (y - top) / fade), max(0, (bottom - y) / fade)) if top > 0 else min(1, max(0, (bottom - y) / fade))
        mask.putpixel((0, y), int(255 * v))
    a = Image.composite(im.getchannel('A'), Image.new('L', (S, S), 0), mask.resize((S, S)))
    im.putalpha(a)
    bg.alpha_composite(im)


def bubbles(d):
    for j in range(8):
        for i in range(12):
            x, y = i * 200 + (100 if j % 2 else 0), j * 150 + 40
            d.ellipse([x - 52, y - 52, x + 52, y + 52], outline=(150, 230, 255, 46), width=9)
            d.ellipse([x + 70, y + 40, x + 98, y + 68], outline=(150, 230, 255, 34), width=5)


def waves(d):
    for j in range(24):
        y = 620 + j * 105
        for i in range(-1, 12):
            x = i * 220 + (110 if j % 2 else 0)
            for r in (108, 72, 36):
                d.arc([x - r, y - r, x + r, y + r], 180, 360, fill=(255, 190, 120, 30), width=8)


def dots(d):
    for j in range(12):
        for i in range(18):
            x, y = i * 130 + (65 if j % 2 else 0), 1420 + j * 105
            d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(255, 175, 215, 34))


layer(bubbles, 0, 800, 330)
layer(waves, 600, 1630, 300)
layer(dots, 1400, S + 400, 300)
# まわりを少し暗く
vig = Image.new('L', (S, S), 0)
ImageDraw.Draw(vig).ellipse([-260, -260, S + 260, S + 260], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(220))
bg = Image.composite(bg, Image.alpha_composite(bg, Image.new('RGBA', (S, S), (0, 0, 0, 120))), vig)

# ---- キャラ: 全員同じ縮尺。足の位置を段ごとにそろえる
ROWS = [(['diver', 'jelly', 'octo', 'lantern'], [107, 181, 257, 342], 143),
        (['musha', 'tomoe', 'kage', 'ronin'], [110, 181, 256, 340], 295),
        (['mille', 'berry', 'choco', 'soda'], [105, 181, 262, 343], 429)]
ims = {c: Image.open(os.path.join(R, 'ch_%s.png' % c)).convert('RGBA') for row, _, _ in ROWS for c in row}
boxes = {c: im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox() for c, im in ims.items()}
scale = 124 * K / statistics.median(b[3] - b[1] for b in boxes.values())
for row, xs, foot in ROWS:
    for c, x in zip(row, xs):
        im, b = ims[c], boxes[c]
        cx = im.width / 2
        half = max(cx - b[0], b[2] - cx) + 4
        part = im.crop((int(cx - half), b[1] - 4, int(cx + half), b[3] + 4))
        part = part.resize((round(part.width * scale), round(part.height * scale)), Image.LANCZOS)
        pad = 16
        canvas = Image.new('RGBA', (part.width + pad * 2, part.height + pad * 2), (0, 0, 0, 0))
        canvas.alpha_composite(part, (pad, pad))
        alpha = canvas.getchannel('A').point(lambda v: 255 if v > 40 else 0)
        rim = Image.new('RGBA', canvas.size, (255, 255, 255, 0))
        rim.putalpha(alpha.filter(ImageFilter.MaxFilter(7)))
        shadow = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        shadow.putalpha(rim.getchannel('A').point(lambda v: v * 120 // 255))
        px, py = round(x * K - canvas.width / 2), round(foot * K - canvas.height + pad)
        bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(9)), (px, py + 14))
        rim.alpha_composite(canvas)
        bg.alpha_composite(rim, (px, py))
out = os.path.join(HERE, 'lineup_12.png')
bg.convert('RGB').save(out)
print(out, os.path.getsize(out))
