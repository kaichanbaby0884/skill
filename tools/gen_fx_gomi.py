# GomiPass 用: プロフィール効果の画像(くさい・きたない系)と、オーラの画像、エモートのサムネを作る。gen_fx.py / gen_fx_mega.py の道具を使う。
import math, os, random
from PIL import Image, ImageDraw
import gen_fx as G
from gen_fx import W, H, SS, grad, glow, sparkle, finish, thumb

R = G.R


def blob(d, x, y, r, col):
    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    d.ellipse((x - r * 1.5, y - r * 0.3, x + r * 0.2, y + r * 0.9), fill=col)
    d.ellipse((x - r * 0.3, y - r * 1.1, x + r * 1.2, y + r * 0.3), fill=col)


def fly(d, x, y, r):
    d.ellipse((x - r * 0.5, y - r * 0.35, x + r * 0.5, y + r * 0.35), fill=(15, 15, 15, 255))
    d.ellipse((x - r * 1.1, y - r * 0.9, x - r * 0.1, y - r * 0.1), fill=(235, 240, 245, 200))
    d.ellipse((x + r * 0.1, y - r * 0.9, x + r * 1.1, y - r * 0.1), fill=(235, 240, 245, 200))


def bubble(d, x, y, r, col):
    d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=max(2, int(r * 0.18)))
    d.ellipse((x - r * 0.5, y - r * 0.6, x - r * 0.2, y - r * 0.3), fill=(255, 255, 255, 200))


def peel(d, x, y, r, col):
    d.arc((x - r, y - r, x + r, y + r), 20, 200, fill=col, width=max(3, int(r * 0.35)))
    d.arc((x - r * 0.6, y - r * 0.6, x + r * 0.6, y + r * 0.6), 200, 340, fill=col, width=max(3, int(r * 0.3)))


def scene(name, c0, c1, glows, seed, shape, cols, n=40, size=(10, 14, 20, 26)):
    random.seed(seed)
    w, h = W * SS, H * SS
    im = grad(c0, c1, w, h)
    for (fx, fy, r, col, a) in glows:
        glow(im, (int(w * fx), int(h * fy)), r * SS, col, a)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = random.randint(20, W - 20) * SS, random.randint(20, H - 20) * SS
        r = random.choice(size) * SS
        c = random.choice(cols)
        if shape == 'blob':
            blob(d, x, y, r, c + (random.randint(120, 210),))
        elif shape == 'fly':
            fly(d, x, y, r * 0.7)
        elif shape == 'bubble':
            bubble(d, x, y, r, c + (230,))
        elif shape == 'peel':
            peel(d, x, y, r, c + (240,))
        elif shape == 'dot':
            d.ellipse((x - r * 0.35, y - r * 0.35, x + r * 0.35, y + r * 0.35), fill=c + (random.randint(120, 230),))
    finish(im, name)


GR = [(120, 160, 40), (150, 175, 60), (90, 120, 30), (170, 185, 90)]
if __name__ == '__main__':
    # 有料の効果(2つ)と無料の効果(6つ)
    scene('fx_g_fly.png', (28, 32, 14), (62, 70, 26), [(0.5, 0.5, 260, (150, 170, 50), 90)], 31, 'fly', [(0, 0, 0)], 34, (10, 14, 18, 24))
    scene('fx_g_sewage.png', (30, 36, 12), (86, 78, 26), [(0.5, 0.9, 300, (170, 140, 50), 130), (0.5, 0.3, 200, (110, 130, 40), 90)], 32, 'bubble', [(190, 200, 110), (160, 180, 80)], 30)
    scene('fx_g_mold.png', (22, 40, 22), (36, 70, 36), [(0.4, 0.4, 240, (100, 190, 110), 100)], 33, 'dot', [(190, 230, 170), (120, 190, 120), (230, 240, 200)], 90)
    scene('fx_g_puddle.png', (52, 44, 24), (96, 84, 40), [(0.5, 0.8, 280, (170, 150, 80), 110)], 34, 'bubble', [(210, 195, 120), (170, 150, 80)], 22)
    scene('fx_g_slime.png', (18, 56, 24), (50, 110, 40), [(0.5, 0.5, 280, (150, 230, 90), 120)], 35, 'blob', [(140, 220, 80), (100, 190, 70), (190, 240, 120)], 30)
    scene('fx_g_rotten.png', (40, 24, 14), (84, 48, 24), [(0.5, 0.7, 260, (160, 100, 40), 110)], 36, 'blob', [(120, 70, 30), (160, 100, 40), (90, 50, 20)], 28)
    scene('fx_g_fog.png', (50, 56, 44), (110, 120, 90), [(0.3, 0.5, 200, (200, 215, 160), 80), (0.7, 0.35, 200, (210, 220, 170), 80), (0.5, 0.85, 230, (190, 205, 150), 80)], 37, 'dot', [(240, 245, 220)], 24)
    scene('fx_g_peel.png', (60, 50, 16), (120, 100, 30), [(0.5, 0.6, 260, (230, 200, 80), 110)], 38, 'peel', [(235, 205, 70), (210, 175, 50), (250, 230, 120)], 22, (18, 24, 30))
    # オーラ: ビューアで撮ったオーラ(灰色の人形+煙+ハエ)を、くすんだ緑の背景に載せる
    im = Image.open(os.path.join(R, 'aura_gomi.png')).convert('RGBA')
    bb = im.getchannel('A').getbbox()
    w, h = W * SS, H * SS
    bg = grad((34, 44, 14), (70, 84, 26), w, h)
    glow(bg, (w // 2, int(h * .55)), 300 * SS, (140, 170, 50), 120)
    c = im.crop(bb)
    k = min(w * 0.95 / c.width, h * 0.85 / c.height)
    c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
    bg.alpha_composite(c, ((w - c.width) // 2, (h - c.height) // 2))
    bg.resize((W, H), Image.LANCZOS).save(os.path.join(R, 'fx_g_aura.png'))
    for a, b in [('em_squat.png', 'th_em_squat.png'), ('em_fan.png', 'th_em_fan.png'), ('em_faint.png', 'th_em_faint.png')]:
        thumb(a, b, 256, 0.06)
    print('ok')
