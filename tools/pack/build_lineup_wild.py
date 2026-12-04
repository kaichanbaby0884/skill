# Mythic Beasts の4人の勢ぞろい画像(3840x2160)。夜空の背景に、同じ縮尺で4人。動くパーツは止めた1コマ。
import os, statistics
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'renders')
W, Hh = 3840, 2160
ORDER = ['drake', 'phoenix', 'unicorn', 'ghost']

# 背景: 上は夜の紺、下はあかね色。星と月かげのようなうす い輪
stops = [(0.0, (18, 22, 62)), (0.5, (66, 40, 110)), (0.8, (150, 70, 96)), (1.0, (222, 118, 84))]
col = Image.new('RGB', (1, Hh))
for y in range(Hh):
    t = y / (Hh - 1)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            col.putpixel((0, y), tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3)))
            break
bg = col.resize((W, Hh)).convert('RGBA')
deco = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
d = ImageDraw.Draw(deco)
for r, a in ((900, 18), (700, 22), (500, 26)):
    d.ellipse([W // 2 - r, 1500 - r, W // 2 + r, 1500 + r], outline=(255, 214, 150, a), width=10)
import random
random.seed(7)
for _ in range(190):
    x, y, s = random.randrange(W), random.randrange(int(Hh * 0.75)), random.choice((4, 5, 7, 9))
    al = random.randrange(70, 200)
    d.rectangle([x - s, y - 1, x + s, y + 1], fill=(255, 240, 200, al)); d.rectangle([x - 1, y - s, x + 1, y + s], fill=(255, 240, 200, al))
bg.alpha_composite(deco.filter(ImageFilter.GaussianBlur(1.2)))
vig = Image.new('L', (W, Hh), 0)
ImageDraw.Draw(vig).ellipse([-500, -400, W + 500, Hh + 400], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(260))
bg = Image.composite(bg, Image.alpha_composite(bg, Image.new('RGBA', (W, Hh), (0, 0, 0, 110))), vig)

ims = {c: Image.open(os.path.join(R, 'ch_%s.png' % c)).convert('RGBA') for c in ORDER}
boxes = {c: im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox() for c, im in ims.items()}
scale = 1500 / statistics.median(b[3] - b[1] for b in boxes.values())
xs = [560, 1400, 2440, 3280]
for c, x in zip(ORDER, xs):
    im, b = ims[c], boxes[c]
    cx = im.width / 2
    half = max(cx - b[0], b[2] - cx) + 4
    part = im.crop((int(cx - half), b[1] - 4, int(cx + half), b[3] + 4))
    part = part.resize((round(part.width * scale), round(part.height * scale)), Image.LANCZOS)
    pad = 40
    canvas = Image.new('RGBA', (part.width + pad * 2, part.height + pad * 2), (0, 0, 0, 0))
    canvas.alpha_composite(part, (pad, pad))
    alpha = canvas.getchannel('A').point(lambda v: 255 if v > 40 else 0)
    rim = Image.new('RGBA', canvas.size, (255, 255, 255, 0))
    rim.putalpha(alpha.filter(ImageFilter.MaxFilter(15)))
    shadow = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    shadow.putalpha(rim.getchannel('A').point(lambda v: v * 120 // 255))
    px, py = round(x - canvas.width / 2), round(1920 - canvas.height + pad)
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(20)), (px, py + 30))
    rim.alpha_composite(canvas)
    bg.alpha_composite(rim, (px, py))
out = os.path.join(HERE, 'lineup_mythic.png')
bg.convert('RGB').save(out)
print(out, os.path.getsize(out))
