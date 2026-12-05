# 動くパーツ付きの新スキンパック Mythic Beasts(Ember / Ignis / Stella / Wisp、各1キャラ1つ動くパーツ)の部品をビューアに足す。絵はすべて箱と色から自作。
import base64, io, json, math, os, re
from PIL import Image
from partslib import Pal, Mesh, rot, hexrgb

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('SRC') or os.path.join(HERE, '..', 'rank-skinviewer', 'skinviewer_ranks.html')
OUT = os.environ.get('OUT') or os.path.join(HERE, '..', 'rank-skinviewer', 'skinviewer_mythic.html')
s = open(SRC, encoding='utf-8').read()


def B(x0, y0, z0, x1, y1, z1, c, rz=0, piv=None):
    return (x0, y0, z0, x1, y1, z1, c, rz, piv)


def LR(fn):            # 左右対称
    return [fn(1), fn(-1)]


def cap(y0, y1, c, hw=5.0):          # 頭の上にかぶせる板
    return B(-hw, y0, -hw, hw, y1, hw, c)


# ---------------------------------------------------------------- 塗る道具: アトラスのマスの画素を、モデル上の 3D 位置に直して色を決める
MESHES = {m['n']: m for m in json.JSONDecoder().raw_decode(s[s.index('"MESHES":[') + 9:])[0]}
CENTER = {'BodyMesh': 2.0, 'ArmLeftMesh': -1.0, 'ArmRightMesh': 1.0}


def tris(name):
    """三角形ごとに (画素の座標3点, 3D の3点(px), 法線の軸と向き)。頂点は面の順に並んでいないので idx と nrm を使う"""
    m = MESHES[name]
    pos, uv, nrm, idx = m['pos'], m['uv'], m['nrm'], m['idx']
    dx = next((v for k, v in CENTER.items() if name.startswith(k)), 0.0)
    for t in range(0, len(idx), 3):
        v = idx[t:t + 3]
        P3 = [(pos[i * 3] * 16 + dx, pos[i * 3 + 1] * 16, pos[i * 3 + 2] * 16) for i in v]
        T = [(uv[i * 2] * 64, uv[i * 2 + 1] * 64) for i in v]
        n = nrm[v[0] * 3:v[0] * 3 + 3]
        k = max(range(3), key=lambda a: abs(n[a]))
        yield T, P3, (k, 1 if n[k] > 0 else -1)


def paint(meshes, fn):
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    px = img.load()
    for name in meshes:
        for T, P3, n in tris(name):
            (x0, y0), (x1, y1), (x2, y2) = T
            det = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(det) < 1e-6:
                continue
            for i in range(int(min(x0, x1, x2)), min(64, int(max(x0, x1, x2)) + 1)):
                for j in range(int(min(y0, y1, y2)), min(64, int(max(y0, y1, y2)) + 1)):
                    du, dv = i + 0.5 - x0, j + 0.5 - y0
                    a_ = (du * (y2 - y0) - dv * (x2 - x0)) / det
                    b_ = (dv * (x1 - x0) - du * (y1 - y0)) / det
                    if a_ < -1e-6 or b_ < -1e-6 or a_ + b_ > 1 + 1e-6:
                        continue
                    x, y, z = (P3[0][q] + a_ * (P3[1][q] - P3[0][q]) + b_ * (P3[2][q] - P3[0][q]) for q in range(3))
                    c = fn(name, n, x, y, z, i, j, 0, 0)
                    if c:
                        px[i, j] = hexrgb(c) + (255,)
    return img


def shade(c, k):
    return '#%02x%02x%02x' % tuple(max(0, min(255, int(v * k))) for v in hexrgb(c))


def noise(*a):
    h = 0
    for v in a:
        h = (h * 131 + int(v * 7) + 977) & 0xffff
    return (h % 5) - 2


# ---- 髪(頭の外側の箱。x,z ±4.75 / y -6.25..9.25、顔は +z)
def hair_fn(h):
    def edge(x):
        f = h['fringe']
        ax = abs(x)
        if f == 'hime':          # 姫カット(Cherry風): ぱっつんの前髪を眉の上でまっすぐ切り、顔のわきの毛は頬まで長く落とす
            return 1.0 if ax > 3.3 else 5.9
        if f == 'part':          # 真ん中分けのカーテンバング: 分け目から左右へ流れ、毛先がぎざぎざ
            return 8.4 - min(max(ax - 0.5, 0.0), 2.8) * 0.62 + (0.8 if int(ax * 1.7) % 2 else 0.0)
        if f == 'swoop':
            return 6.8 - (x + 4.75) * 0.28 + (0 if x < 1 else 1.2)
        if f == 'bangs':
            return 5.6 + (0.7 if int((x + 5) * 1.2) % 3 == 0 else 0)
        if f == 'curls':
            return 6.2 + (1.0 if int((x + 5) * 0.9) % 2 else 0)
        if f == 'spikes':
            return 5.6 + abs(((x + 5) % 2.4) - 1.2) * 1.4
        if f == 'short':
            return 7.4 if ax < 3.2 else 6.2
        if f == 'split':
            return 4.6 + max(0, 2.8 - ax * 0.9) + (2.0 if ax < 1.2 else 0)
        return 5.2 + (noise(x, 3) * 0.7)                                                   # ragged

    def fn(name, n, x, y, z, i, j, w, hgt):
        k, sign = n
        if k == 1 and sign < 0:
            return None
        if k == 1:
            on = True
        elif k == 2 and sign > 0:
            on = y >= edge(x) or (abs(x) > 4.3 and y >= h['side'] + noise(x) * 0.4)
        elif k == 2:
            on = y >= h['back'] + noise(x, 1) * 0.5
        else:
            low = h['side'] if z > 1.6 else max(h['back'], h['side'] - 1.5)
            on = y >= low + noise(z, 2) * 0.5 and not (z > 4.0 and y < h['side'])
        if not on:
            return None
        along = x if k == 2 else z if k == 0 else x
        base = h['col']
        if h['fringe'] in ('part', 'hime'):    # 毛束のすじ(縦のしま)とつやの帯
            st = int(abs(along) * 1.6) % 3
            k_ = (1.0, 0.94, 1.05)[st]
            if k == 2 and sign > 0 and y > 8.1:
                k_ *= 0.9
            if 6.2 < y < 7.0 and k != 1 and sign > 0:
                return h['light'] if st == 2 else shade(base, k_)
            return shade(base, k_ * (0.9 if y < h['back'] + 1.2 else 1.0))
        return shade(base, 0.9 if y < h['back'] + 1.2 else 1.0)
    return fn


# ---- 目と眉: 公式と同じ作り(白と、上が色・下が黒の四角だけ)
def eye_img(style, col):
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))

    def box(x0, y0, x1, y1, c):
        img.paste(Image.new('RGBA', (x1 - x0, y1 - y0), hexrgb(c) + (255,)), (x0, y0))
    W, K = '#ffffff', '#000000'
    if style == 'angel':       # 12x10 の目: 太い上まつげ、大きな虹彩(上が濃く下が明るいグラデ)、瞳、ハイライト2つ、下まぶたの影
        X, Y = 49, 2
        box(X, Y, X + 12, Y + 10, W)
        box(X, Y + 8, X + 12, Y + 10, '#e6ecfa')               # 下まぶた側のうす影
        box(X + 3, Y + 1, X + 9, Y + 9, shade(col, 0.55))      # 虹彩(濃い縁)
        box(X + 3, Y + 3, X + 9, Y + 6, shade(col, 0.85))
        box(X + 3, Y + 6, X + 9, Y + 9, '#a9dcff')
        box(X + 4, Y + 3, X + 8, Y + 7, col)
        box(X + 5, Y + 4, X + 7, Y + 7, '#14264a')               # 瞳
        box(X + 3, Y + 2, X + 5, Y + 4, W)                       # ハイライト(大)
        box(X + 7, Y + 6, X + 8, Y + 7, W)                       # ハイライト(小)
        box(X, Y, X + 12, Y + 1, '#2a2f55')                      # 上まつげ(太い線)
        box(X, Y + 1, X + 2, Y + 2, '#2a2f55'); box(X + 10, Y + 1, X + 12, Y + 2, '#2a2f55')   # 目じりのはね
        box(X + 11, Y - 1 if Y > 0 else Y, X + 12, Y, '#2a2f55')
    elif style == 'basic':                     # 公式 eyes_0 と同じ並び
        box(49, 2, 55, 7, col); box(49, 7, 55, 12, K); box(55, 2, 61, 12, W)
    elif style == 'center':                  # 白・瞳・白
        box(49, 2, 61, 10, W); box(53, 2, 57, 6, col); box(53, 6, 57, 10, K)
    else:                                    # low: 背の低い目
        box(49, 4, 55, 7, col); box(49, 7, 55, 10, K); box(55, 4, 61, 10, W)
    return img


def brow_img(col):
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    for y in (2, 6):                          # 左右の眉は、公式と同じ 2 行に分かれている(公式どおりの太さ1pxの直線)
        img.paste(Image.new('RGBA', (14, 1), hexrgb(col) + (255,)), (31, y))
    return img


def choco_fn(name, n, x, y, z, i, j, w, h):
    """肌の代わり: 溝で区切られた四角。左上は明るく、右下は暗い(板チョコの面取り)"""
    u = z if n[0] == 0 else x
    v = z if n[0] == 1 else y
    a, b = ((u + 30) % 3.0) / 3.0, ((v + 30) % 3.0) / 3.0
    if a < 0.12 or b < 0.12:
        return '#3a1a08'
    if b > 0.76 or a < 0.3:
        return '#a8663a'
    if b < 0.34 or a > 0.82:
        return '#52270f'
    return '#7a4020'


# ---- 服(胴と腕)
def top_fn(kind, base, accent, third, skin_arm=False):
    def fn(name, n, x, y, z, i, j, w, h):
        torso, front = name == 'BodyMesh', n == (2, 1)
        if not torso and not name.startswith('Arm'):
            return None
        arm_low = name in ('ArmLeftMesh', 'ArmRightMesh_1')                       # 手首から先
        mid = name in ('ArmLeftMesh_1', 'ArmRightMesh')
        if arm_low:
            return None
        col = base
        if kind == 'wrapper':                                    # 胴の下半分だけ包み紙。腕と上は透明(チョコの肌が見える)
            if not torso or y > 6.4:
                return None
            return accent if y > 5.2 or y < 0.8 else third if 2.4 < y < 3.8 else base
        if kind == 'ninja':
            if torso and front and abs(x - (y - 5.0) * 0.45) < 0.6 and y > 3.4:
                return third
            if torso and 1.4 < y < 3.2 or mid and y < -5.2:
                return accent
            return base
        if kind == 'chef':
            if mid:
                return accent if y < -5.4 else col
            if torso and front:
                if y > 9.4 and abs(x) < 1.6 - (11 - y) * 0.4:
                    return third
                if abs(abs(x) - 1.3) < 0.5 and y < 8.6 and int(y) % 2 == 0:
                    return accent
                if y < 2.0:
                    return accent
        elif kind == 'dots':
            if (int(x + 20) % 3 == 0 and int(y + 20) % 3 == 0):
                return accent
            if torso and y > 9.2 or mid and y < -5.6:
                return third
        elif kind == 'drip':
            if torso and y > 7.2 + noise(x * 0.8) * 0.8 or not torso and not mid and y > -0.5:
                return accent if (int(x * 1.3 + y * 2.1 + z) % 7) else third
        elif kind == 'jersey':
            if torso and 4.0 < y < 6.0:
                return third
            if torso and (6.0 <= y < 6.7 or 3.3 < y <= 4.0) or mid and -6.2 < y < -5.2:
                return accent
        elif kind == 'suit':
            if torso and (2.0 < y < 3.4):
                return third
            if torso and front and (abs(abs(x) - 2.4) < 0.5 or (abs(x) < 1.4 and 5.4 < y < 8.2)):
                return accent
            if mid and y < -5.2:
                return third
        elif kind == 'waves':
            if int((y + 20) / 2.2) % 2 == 0 and y < 8:
                return accent
            if torso and y > 9.6:
                return third
        elif kind == 'sailor':
            if torso and y > 7.4 and (abs(x) > (y - 7.4) * -1 + 3.0 or n == (2, -1)):
                return accent
            if torso and front and abs(x) < 0.9 and 4.4 < y < 7.6:
                return third
            if torso and int(y) % 3 == 0 and y < 4:
                return accent
        elif kind == 'scales':
            if int((y + 20) / 1.5) % 4 == 0:
                return accent
            if torso and front and abs(x) < 0.5 and int(y) % 3 == 1:
                return third
        elif kind == 'armor':
            if int((y + 20) / 1.4) != int((y + 20.35) / 1.4):
                return third
            if int((y + 20) / 1.4) % 4 == 0:
                return accent
            if torso and front and abs(x) < 1.6 and 6.2 < y < 9.0 and abs(x) + abs(y - 7.6) < 1.7:
                return accent
        elif kind in ('kimono', 'haori'):
            if torso and front:
                v = abs(x - (y - 5.0) * 0.45) if y > 3.4 else 9
                if y > 3.4 and abs(x) < max(0, (y - 5.0) * 0.5):
                    return third if kind == 'haori' else '#fff6e8'
                if v < 0.55:
                    return accent
            if torso and 1.2 < y < 3.4:
                return third
            if torso and y <= 1.2:
                return accent
            if mid and y < -5.0:
                return accent
            if kind == 'haori' and int((x + 20) * 1.0) % 3 == 0 and y < 3:
                return shade(base, 0.8)
        return col
    return fn


def legs_fn(kind, base, accent):
    def fn(name, n, x, y, z, i, j, w, h):
        if name == 'BodyMesh':
            return shade(accent if y > 0.8 else base, 1.0) if y < 1.4 else None
        if not name.startswith('Leg'):
            return None
        col = base
        if kind == 'hakama':
            return shade(base, 0.78) if int((x + z + 20) * 1.0) % 2 == 0 else col
        if name in ('LegLeftMesh_2', 'LegRightMesh'):
            return col
        if kind == 'stripe' and int((y + 20) / 1.5) % 2:
            return accent
        if kind == 'plates' and int((y + 20) / 1.6) != int((y + 20.35) / 1.6):
            return accent
        if kind in ('waves', 'scales') and int((y + 20) / 2.0) % 3 == 0:
            return accent
        if kind == 'solid' and name.endswith('Mesh') and n[0] == 0:
            return accent
        return col
    return fn


def shoes_fn(base, accent, tall):
    def fn(name, n, x, y, z, i, j, w, h):
        if name in ('LegLeftMesh_2', 'LegRightMesh'):
            if n == (1, -1):
                return shade(base, 0.55)
            return accent if y > -9.4 or y < -11.6 else base
        if tall and name in ('LegLeftMesh', 'LegRightMesh_1'):
            return accent if y > -6.7 else base
        return None
    return fn


# ---------------------------------------------------------------- アトラスの空きセルへ
ATLAS_RE = re.search(r'ATLAS_B64="([^"]+)"', s)
atl = Image.open(io.BytesIO(base64.b64decode(ATLAS_RE.group(1)))).convert('RGBA')
CELLS = json.JSONDecoder().raw_decode(s[s.index('"CELLS":') + 8:])[0]
used = {tuple(v) for v in CELLS.values()}
for m in re.finditer(r'Object\.assign\(CELLS,(\{[^}]*\})\)', s):
    used |= {tuple(v) for v in json.loads(m.group(1)).values()}
N = atl.width // 64
NEW = {}


def put(newid, img):
    for y in range(N - 2, -1, -1):
        for x in range(N - 2, -1, -1):
            if (x, y) not in used and atl.crop((x * 64, y * 64, x * 64 + 64, y * 64 + 64)).getchannel('A').getbbox() is None:
                used.add((x, y))
                atl.paste(img, (x * 64, y * 64))
                NEW[newid] = [x, y]
                return
    raise SystemExit('空きセルなし')


LEGS = ['LegLeftMesh', 'LegRightMesh', 'LegLeftMesh_1', 'LegRightMesh_1', 'LegLeftMesh_2', 'LegRightMesh_2']
ARMS = ['ArmLeftMesh', 'ArmLeftMesh_1', 'ArmLeftMesh_2', 'ArmRightMesh', 'ArmRightMesh_1', 'ArmRightMesh_2']

# ================================================================ 動くパーツ(Mythic Beasts)
# 動き: G(段, 箱…)。段は外側から順に掛かる。piv=軸(px)、rot=振れ幅(度)、bias=ふだんの傾き(度)、pos=上下左右の振れ(px)、
#       scl=のびちぢみ、per=1周の秒数、ph=ずれ(0〜1)、shape=sin / flap(ゆっくり開いてすばやく閉じる)/ twitch(ときどきぴくっ)
def G(stages, *boxes):
    return ('G', stages if isinstance(stages, list) else [stages], list(boxes))


def ST(piv, rot=(0, 0, 0), per=2.0, ph=0.0, shape='sin', bias=(0, 0, 0), pos=(0, 0, 0), scl=(0, 0, 0)):
    return dict(piv=list(piv), rot=list(rot), per=per, ph=ph, shape=shape, bias=list(bias), pos=list(pos), scl=list(scl))


HAT = {}
BACK = {}
HANDS = {}

# ---- Ember(Little Dragon): 角は止まり、背中の翼がゆっくり羽ばたく
GR, GR2, OR, OR2, CR = '#2f7a46', '#235c35', '#ef8a3c', '#c9602a', '#f6d98a'
HAT['drake'] = [cap(8.9, 9.8, GR2, 4.85), B(-1.0, 9.8, -2.6, 1.0, 11.4, -0.6, GR)]
for sx in (-1, 1):
    HAT['drake'] += [B(sx * 2.2, 8.8, -0.6, sx * 4.2, 11.0, 1.4, CR), B(sx * 2.4, 10.8, -1.5, sx * 4.0, 13.0, 0.3, CR), B(sx * 2.6, 12.6, -2.5, sx * 3.6, 14.6, -0.8, '#e0b85a')]
HAT['drake'] += [B(-0.8, 9.8 + 0.0, -3.4 + 0.0, 0.8, 11.0, -2.0, GR2), B(-0.7, 9.8, 0.0, 0.7, 10.8, 1.4, GR2)]
BACK['drake'] = [B(-0.8, 1.0, -2.8, 0.8, 9.6, -2.0, GR2)] + [B(-0.7, 1.4 + k * 2.5, -3.5, 0.7, 2.6 + k * 2.5, -2.7, GR) for k in range(4)]
# 翼は、骨(上腕→ひじ→手首→3本の指)+指のあいだの膜(先がギザギザ)。背中に立てて広げ、肩を軸に「前後」へ振る(上下ではない)
def wing_side(sx):
    P = lambda x, y: (sx * x, y)
    def bone(p0, ang, ln, th, c, z0=-3.95, z1=-2.55):        # p0 から ang 度の向きにのびる細い箱
        x, y = p0
        return B(sx * x, y - th / 2, z0, sx * (x + ln), y + th / 2, z1, c, sx * ang, (sx * x, y, 0))
    def tip(p0, ang, ln):
        a = math.radians(ang); return (p0[0] + ln * math.cos(a), p0[1] + ln * math.sin(a))
    sh = (1.2, 9.2); el = tip(sh, 40, 7.5); wr = tip(el, -8, 8.5)
    f1 = tip(wr, -30, 9.5); f2 = tip(wr, -62, 11.5); f3 = tip(wr, -96, 12.0)
    mid = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    poly = [sh, el, wr, f1, mid(f1, f2, 0.45), mid(wr, mid(f1, f2, 0.5), 0.55), f2, mid(f2, f3, 0.45), mid(wr, mid(f2, f3, 0.5), 0.5), f3, (6.0, 1.6), (1.2, 2.2)]
    poly = [(x, y) for x, y in poly]
    def inside(x, y):
        c = False
        for i in range(len(poly)):
            (x0, y0), (x1, y1) = poly[i], poly[i - 1]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
        return c
    inner, outer = [], []
    for yy in range(0, 15):
        run = None
        for xx in range(0, 26):
            ok = inside(xx + 0.5, yy + 0.5)
            if ok and run is None:
                run = xx
            if (not ok or xx == 25) and run is not None:
                end = xx if not ok else xx + 1
                col = OR2 if (yy < 4 or (yy + run) % 7 == 0) else OR
                for lo, hi, dst in ((run, min(end, 11), inner), (max(run, 11), end, outer)):
                    if hi > lo:
                        dst.append(B(sx * lo, yy, -3.55, sx * hi, yy + 1, -3.05, col))
                run = None
    bones_in = [bone(sh, 40, 7.5, 1.3, GR), bone(el, -8, 3.6, 1.2, GR)]
    bones_out = [bone((el[0] + 3.5, el[1] - 0.5), -8, 5.2, 1.2, GR), B(sx * (wr[0] - 0.9), wr[1] - 1.0, -4.1, sx * (wr[0] + 0.9), wr[1] + 1.0, -2.4, GR2),
                 bone(wr, -30, 9.5, 0.9, GR2), bone(wr, -62, 11.5, 0.9, GR2), bone(wr, -96, 12.0, 0.9, GR2),
                 B(sx * (f1[0] - 0.5), f1[1] - 0.5, -3.9, sx * (f1[0] + 0.9), f1[1] + 0.9, -2.6, CR), B(sx * (f2[0] - 0.5), f2[1] - 0.5, -3.9, sx * (f2[0] + 0.9), f2[1] + 0.6, -2.6, CR)]
    base = ST((sx * 1.2, 9.2, -3.2), rot=(0, sx * 24, 0), bias=(0, sx * 24, 0), per=3.2, shape='flap')
    outr = ST((sx * 12.0, 12.0, -3.2), rot=(0, sx * 12, 0), bias=(0, sx * 6, 0), per=3.2, ph=0.07, shape='flap')
    return [G(base, *(inner + bones_in)), G([base, outr], *(outer + bones_out))]


BACK['drake'] += wing_side(1) + wing_side(-1)

# ---- Ignis(Phoenix): 背中の羽は止まり、頭の炎の冠がゆらめく
HAT['phoenix'] = [cap(8.7, 9.7, '#f2c53a', 4.95), B(-0.8, 9.0, 4.95, 0.8, 10.0, 5.25, '#d83a2a')]
# 炎は先細りの4段。すき間なく重ねて、上ほど明るく透ける(#rrggbbaa)。根もとの揺れ+先の遅れで、しなって見える
# 炎は「ひとかたまり」: 根もと(広い2段)+中央とまわり6つの山を積んで、しずく形の1つの炎にする。
# 本物の炎の動き(参考: 炎は上昇する熱いガスで、その場にとどまったまま形が変わる。先端の舌が伸びては、ちぎれる。
#   根もとがいちばん明るく、先ほど暗く薄い。ゆれは速くて小さい)に合わせる:
#   ・全体は動かさない(横にゆらさない)。根もと〜中段は静か、高さだけ少しちらつく
#   ・先端の舌だけが、山ごとにずれて素早く伸び縮みする(縮むと、ちぎれて消えたように見える)
FY = 9.7
LOBES = [(0.0, 0.0, 14.5), (-2.9, 0.0, 10.0), (2.9, 0.5, 11.5), (0.2, 2.9, 7.0), (-0.4, -2.9, 10.5), (-1.6, 1.8, 7.5), (1.6, -1.7, 9.0)]       # (x, z, 山の高さ)
FLO = ['#ff5a18', '#ff7a1c', '#ff8f22', '#ffa42ae6', '#ffb84ad0', '#ffcc66b4']       # 外側の山: 赤橙→橙(先は透ける)
FLI = ['#ffd23c', '#ffdc50', '#ffe05a', '#ffe670e6', '#ffd85ad2', '#ffc84ab8']       # 中央の芯: 黄→白っぽい黄(いちばん明るい)
low = [B(-4.0, FY, -4.0, 4.0, FY + 2.0, 4.0, FLO[0]), B(-3.2, FY + 2.0, -3.2, 3.2, FY + 4.0, 3.2, FLO[1]), B(-1.8, FY + 0.5, -1.8, 1.8, FY + 4.0, 1.8, FLI[0])]
mid = []
tops = []
for li, (cx, cz, H) in enumerate(LOBES):
    w = 2.3 if li == 0 else 1.6
    y = FY + 4.0
    split = FY + 4.0 + (H - 4.0) * 0.5
    t = []
    while y < FY + H:
        ty = min(FY + H, y + 2.2)
        col = (FLI if li == 0 else FLO)[min(5, 2 + int((y - FY - 4.0) / max(1.0, H - 4.0) * 3.99))]
        (mid if y < split else t).append(B(cx - w, y, cz - w, cx + w, ty, cz + w, col))
        w = max(0.8, w - 0.5); y = ty
    tops.append((cx, cz, split, t))
base_flick = ST((0, FY, 0), scl=(0, 0.05, 0), per=0.76, shape='flap')
HAT['phoenix'] += low + [G([base_flick], *mid)]
for li, (cx, cz, split, t) in enumerate(tops):
    tipf = ST((cx, split, cz), rot=(0, 0, 3 if li % 2 else -3), scl=(0, 0.3, 0), per=0.38 if li % 2 else 0.76, ph=li * 0.27, shape='flap')
    HAT['phoenix'].append(G([base_flick, tipf], *t))
BACK['phoenix'] = [B(-4.3, 8.4, -2.4, 4.3, 10.6, -2.0, '#d9331c')]
for rz, c1, c2, ln in ((-28, '#d9331c', '#ff8a1f', 11.0), (-12, '#ff8a1f', '#ffe070', 13.0), (0, '#d9331c', '#ff8a1f', 14.5), (12, '#ff8a1f', '#ffe070', 13.0), (28, '#d9331c', '#ff8a1f', 11.0)):
    BACK['phoenix'] += [B(-1.0, 2.0 - ln * 0.6, -3.6, 1.0, 2.0, -2.5, c1, rz, (0, 2.0, 0)), B(-0.7, 2.0 - ln, -3.7, 0.7, 2.0 - ln * 0.6, -2.6, c2, rz, (0, 2.0, 0))]

# ---- Stella(Unicorn): 角は止まり、背中のたてがみが波のようにゆれる
HAT['unicorn'] = [cap(8.9, 9.6, '#fff6ff', 4.8), B(-1.1, 9.6, 0.6, 1.1, 11.6, 2.8, '#fff6ff'), B(-0.9, 11.6, 0.8, 0.9, 13.2, 2.6, '#ffc4de'), B(-0.7, 13.2, 1.0, 0.7, 14.8, 2.4, '#fff6ff'),
                  B(-0.5, 14.8, 1.2, 0.5, 16.2, 2.2, '#ffc4de'), B(-0.3, 16.2, 1.4, 0.3, 17.4, 2.0, '#f6d35a')]
for sx in (-1, 1):
    HAT['unicorn'] += [B(sx * 2.4, 9.4, -2.2, sx * 4.2, 12.4, -0.8, '#fff6ff', sx * 14, (sx * 3.3, 9.4, 0)), B(sx * 2.9, 9.6, -1.9, sx * 3.7, 11.6, -1.1, '#ffb0d0', sx * 14, (sx * 3.3, 9.4, 0))]
MANE = ['#f78fb8', '#c79af5', '#7fd6f2', '#8ee6b6']
BACK['unicorn'] = [B(-4.4, 10.4, -2.4, 4.4, 12.0, -1.6, '#f78fb8')]
for i, (x, c) in enumerate(zip((-3.0, -1.0, 1.0, 3.0), MANE)):
    stages = []
    for k in range(3):
        stages.append(ST((x, 11.2 - 4.0 * k, -2.5), rot=(3, 0, 5), per=2.6, ph=0.1 * k + 0.07 * i, bias=(0, 0, 0)))
        BACK['unicorn'].append(G(list(stages), B(x - 1.0, 11.2 - 4.0 * (k + 1) - (0.0 if k < 2 else 1.2), -4.6 - 2.6 * k, x + 1.0, 11.2 - 4.0 * k + 0.5, -2.3 - 2.6 * k, c if k != 1 else shade(c, 0.9))))

# ---- Wisp(Ghost): 帽子は止まり、背中の竿からさげたランタンがふわふわゆれる
HAT['ghost'] = [cap(8.9, 10.2, '#e9ecff', 5.1), B(-3.6, 10.2, -3.6, 3.6, 11.8, 3.6, '#e9ecff'), B(-2.2, 11.8, -2.2, 2.2, 13.4, 2.2, '#dfe3fb'), B(-0.9, 13.4, -2.6, 0.9, 15.0, -0.8, '#e9ecff'),
                B(-3.9, 8.9, 4.2, -2.6, 10.0, 5.2, '#b9c0ea'), B(2.6, 8.9, 4.2, 3.9, 10.0, 5.2, '#b9c0ea')]
PL, LF = '#5a4a6a', '#4a3f5e'
BACK['ghost'] = [B(1.6, -1.0, -3.7, 2.8, 10.2, -2.7, PL), B(1.6, 9.0, -6.2, 2.8, 10.2, -2.7, PL), B(1.6, 9.0, -6.2, 2.8, 21.4, -5.2, PL), B(1.6, 20.2, -6.2, 8.4, 21.4, -5.2, PL),
                 B(1.2, 4.0, -4.0, 3.2, 5.0, -2.4, LF), B(-4.0, 8.4, -2.4, 4.0, 9.6, -2.0, '#e9ecff')]
DZ = -2.5
BACK['ghost'].append(G(ST((7.6, 20.2, -5.7), rot=(7, 0, 11), per=2.4, pos=(0, 0.7, 0)),
                       B(7.2, 17.6, -3.5 + DZ, 8.0, 20.2, -2.9 + DZ, '#8b84a0'), B(5.8, 16.4, -4.7 + DZ, 9.4, 17.6, -1.7 + DZ, LF), B(6.2, 12.0, -4.3 + DZ, 9.0, 16.4, -2.1 + DZ, '#ffd861'),
                       B(6.9, 13.2, -3.7 + DZ, 8.3, 15.4, -2.7 + DZ, '#fff3b0'), B(5.8, 11.0, -4.7 + DZ, 9.4, 12.0, -1.7 + DZ, LF), B(6.1, 12.0, -4.4 + DZ, 6.5, 16.4, -2.0 + DZ, LF),
                       B(8.7, 12.0, -4.4 + DZ, 9.1, 16.4, -2.0 + DZ, LF)))

# ---------------------------------------------------------------- キャラの定義(肌が公式のキャラ: Ignis, Stella。Ember と Wisp の肌は専用)
def C(key, name, skin, hair, eyes, top, legs, shoes):
    return dict(key=key, name=name, skin=skin, hair=hair, eyes=eyes, top=top, legs=legs, shoes=shoes)


def H(col, light, fringe, side=3.0, back=1.0, brow=None):
    return dict(col=col, light=light, fringe=fringe, side=side, back=back, brow=brow or col)


# ---- Seraph(Angel): Infernal(悪魔)の反対の天使。光の輪がふわふわ上下しながら回り、羽の翼がゆっくり前後にはばたく(Mythic)
WH, IV, GD, GL, SKY, BL = '#ffffff', '#eaf2ff', '#ffd84a', '#fff2a8', '#bcd8ff', '#4aa8ff'
CRM, GD2 = '#fff3d0', '#d9a82a'
# 頭: 金の額飾り+青い宝石、こめかみの小さな羽飾り
HAT['angel'] = [cap(8.9, 9.6, '#f2d46c', 4.8), B(-4.4, 9.6, 3.3, 4.4, 10.8, 4.6, GD), B(-1.0, 9.0, 4.6, 1.0, 11.4, 5.0, GD2), B(-0.55, 9.6, 5.0, 0.55, 10.8, 5.4, BL)]
# 光の輪: ふわふわ上下しながら、ゆっくり回る(1周 3.6 秒、上下は 1.8 秒)
bob_st = ST((0, 13.2, 0), pos=(0, 1.1, 0), rot=(2.0, 0, 2.0), per=1.8, shape='sin')
spin_st = ST((0, 13.2, 0), rot=(0, 360, 0), per=3.6, shape='spin')
ring = [B(-4.6, 12.6, -4.6, 4.6, 13.8, -3.2, GD), B(-4.6, 12.6, 3.2, 4.6, 13.8, 4.6, GD), B(-4.6, 12.6, -3.2, -3.2, 13.8, 3.2, GD), B(3.2, 12.6, -3.2, 4.6, 13.8, 3.2, GD),
        B(-4.6, 13.8, -4.6, 4.6, 14.2, -3.2, GL), B(-4.6, 13.8, 3.2, 4.6, 14.2, 4.6, GL), B(-4.6, 13.8, -3.2, -3.2, 14.2, 3.2, GL), B(3.2, 13.8, -3.2, 4.6, 14.2, 3.2, GL),
        B(-0.8, 12.4, 4.6, 0.8, 14.4, 5.0, BL), B(-0.8, 12.4, -5.0, 0.8, 14.4, -4.6, BL), B(4.6, 12.4, -0.8, 5.0, 14.4, 0.8, BL), B(-5.0, 12.4, -0.8, -4.6, 14.4, 0.8, BL)]
HAT['angel'].append(G([bob_st, spin_st, ST((0, 0, 0), rot=(0.7, 0, 0), per=1.8, ph=0.1, shape='glow')], *ring))

# ---- 長い髪(Cherry の姫カット風の横髪+Rin のふんわり量のある後ろ髪)。毛束ごとに根もとを軸にゆらゆら流れる(位相をずらして波打つ)
HC, HL, HD = '#f2d46c', '#fff0a8', '#dcb44e'


def chain(px, pz, ytop, ybot, n, mk, ph, amp, per=3.2, lag=0.08):
    """Bloxd のケープのように、上から下へ波が伝わってなめらかにしなる布/髪。
    n 個の節(上から順)が、それぞれ自分の継ぎ目を軸に少しずつ曲がる。節 j は j 番目までの全部の曲がりを重ねて受けるので、先ほど大きく振れ、位相が少しずつ遅れて波が伝わる。"""
    out = []
    stages = []
    h = (ytop - ybot) / n
    for j in range(n):
        ya, yb = ytop - j * h, ytop - (j + 1) * h
        stages.append(ST((px, ya, pz), rot=amp, per=per, ph=ph - j * lag, shape='sin'))
        out.append(G(list(stages), *mk(j, ya, yb + (-0.15 if j < n - 1 else 0.0))))
    return out


def lock(x0, x1, ytop, ybot, z0, z1, ph, sway=(5.0, 0.0, 2.5), per=3.0, taper=True):
    """なめらかな1枚の髪/房(縞にしない)。根もとは濃い金、毛先に向かって明るく、先は細くとがる。節ごとに曲がる(chain)。"""
    n = max(4, int((ytop - ybot) / 1.5))

    def mk(j, ya, yb):
        t = j / (n - 1)
        c = HC if t < 0.55 else (HM if t < 0.85 else HL)
        ins = 0.0 if (not taper or j < n - 2) else (0.35 if j == n - 2 else 0.8)
        return [B(x0 + ins, yb, z0, x1 - ins, ya, z1, c)]
    return chain((x0 + x1) / 2, (z0 + z1) / 2, ytop, ybot, n, mk, ph, (sway[0] * 0.28, 0.0, sway[2] * 0.28), per)


HM = '#f7e08a'
# 後ろ髪: 頭のうしろから腰まで、幅広のなめらかな髪を3枚(長さを少しずつ変え、位相をずらして波のように流れる)。外がわは少し広がる
back_panels = [(-5.0, -1.7, -11.0, 0.00, -5.0), (-1.7, 1.7, -13.0, 0.20, -5.4), (1.7, 5.0, -11.0, 0.40, -5.0)]
for x0, x1, yb, ph, zb in back_panels:
    HAT['angel'].extend(lock(x0, x1, 8.4, yb, zb, -4.0, ph, sway=(4.5, 0.0, 1.5), per=3.4))
for sx in (-1, 1):                                  # 外がわの後ろ髪(肩に沿って流れる)
    HAT['angel'].extend(lock(min(sx * 4.6, sx * 6.2), max(sx * 4.6, sx * 6.2), 7.6, -7.5, -4.2, -1.0, 0.1 if sx < 0 else 0.55, sway=(4.0, 0.0, sx * 5.0), per=3.0))
# 横髪(顔まわりの長い毛束): 顔の両わきから胸まで
HAT['angel'].extend(lock(-5.8, -3.6, 8.4, -4.5, 2.4, 3.6, 0.0, sway=(6.0, 0.0, -3.0), per=2.6))
HAT['angel'].extend(lock(3.6, 5.8, 8.4, -4.5, 2.4, 3.6, 0.5, sway=(6.0, 0.0, 3.0), per=2.6))
# 前髪(姫カット): 額の上に、眉の上でまっすぐ切りそろえた厚い前髪(髪の箱の外に出す。動かさない)。5房で、毛先を少しだけ段にする
for i, (cx, yb) in enumerate(((-2.56, 5.9), (-1.28, 6.2), (0.0, 5.9), (1.28, 6.2), (2.56, 5.9))):
    HAT['angel'] += [B(cx - 0.64, yb, 4.85, cx + 0.64, 9.5, 5.4, HC), B(cx - 0.64, yb, 4.85, cx + 0.64, yb + 0.5, 5.4, HL)]

# 胴まわりの豪華な飾り(背中の部品として付ける): 肩当て、胸の紋章、金の帯、前後の長い垂れ布
BACK['angel'] = [B(-4.0, 8.6, -2.7, 4.0, 9.8, -2.2, GD), B(-1.2, 8.0, -4.6, 1.2, 12.0, -2.0, WH)]
for sx in (-1, 1):
    BACK['angel'] += [B(sx * 3.9, 10.2, -2.6, sx * 8.4, 12.2, 2.6, GD), B(sx * 4.3, 12.2, -2.2, sx * 8.0, 12.9, 2.2, GD2), B(sx * 4.6, 12.9, -1.6, sx * 7.6, 14.0, 1.6, WH),
                      B(sx * 5.0, 13.8, -1.0, sx * 7.0, 14.8, 1.0, IV), B(sx * 5.6, 10.6, 2.6, sx * 7.0, 12.0, 2.9, BL)]
BACK['angel'] += [B(-1.7, 5.8, 2.0, 1.7, 9.8, 2.5, GD), B(-0.9, 6.6, 2.5, 0.9, 9.0, 2.9, GD2), B(-0.5, 7.2, 2.9, 0.5, 8.4, 3.3, BL),
                  B(-4.3, 2.6, -2.3, 4.3, 3.8, 2.3, GD), B(-1.0, 2.5, 2.3, 1.0, 4.0, 2.7, BL),
                  B(-2.6, -6.4, 2.3, 2.6, 2.6, 2.7, CRM), B(-2.6, -6.4, 2.3, 2.6, -5.4, 2.8, GD), B(-0.5, -4.6, 2.7, 0.5, 1.8, 2.9, GD),
                  B(-2.6, -6.4, -2.7, 2.6, 2.6, -2.3, CRM), B(-2.6, -6.4, -2.8, 2.6, -5.4, -2.3, GD)]


def angel_wing(sx):
    """参考: 天使の羽(上が丸く盛り上がり、長い風切り羽が下へ、外へゆるく反りながら垂れる)。
    根もとの線(肩→外へ)に沿って羽を植え、列ごとに前から奥へ重ねる。羽は先へ反る(曲がる)4つの箱+軸。"""
    fe = []
    st = ST((sx * 1.8, 10.0, -3.6), rot=(0, sx * 12, 0), bias=(0, sx * 12, sx * 14), per=3.6, shape='flap')
    off = ST((0, 0, 0), pos=(sx * 1.4, 0.0, -2.0), per=1.0, shape='one')     # 羽を外・うしろへずらして、後ろ髪が見えるようにする
    stl = [off, st]

    def feather(root, ang, L, w, z0, c0, c1, curve=5.0):
        x, y = root
        a = ang
        n = 5
        mine = []
        idx = len(fe)
        for j, (f, ww, col) in enumerate(zip((0.26, 0.52, 0.74, 0.90, 1.0), (0.78, 1.0, 0.98, 0.82, 0.5), (c0, c0, c1, c1, CRM))):
            seg = L * (f - ([0, 0.26, 0.52, 0.74, 0.90][j]))
            mine.append(B(sx * x, y - w * ww / 2, z0, sx * (x + seg), y + w * ww / 2, z0 + 0.5, col, sx * a, (sx * x, y, 0)))
            r = math.radians(a)
            x, y = x + seg * math.cos(r), y + seg * math.sin(r)
            a += curve
        # 羽1枚ごとに、根もとを軸にふわふわ揺れる(長い羽ほど大きく、1枚ずつずれて波打つ)
        rip = ST((sx * root[0], root[1], 0), rot=(0, 0, sx * min(7.0, 1.2 + L * 0.3)), per=2.4, ph=(idx % 17) * 0.06 + root[0] * 0.03, shape='sin')
        fe.append(G([off, st, rip, ST((0, 0, 0), rot=(0.86, 0, 0), per=2.6, ph=1.0 - (root[0] * 0.05 + L * 0.02), shape='glow')], *mine))
        return

    # (列, 根もとの始点, 終点, 枚数, 角度の始〜終, 長さ(最小,最大), 幅, z, 色)
    rows = [
        ((3.2, 9.6), (13.0, 11.2), 11, (-100, -58), (13.0, 20.0), 3.0, -5.9, (IV, WH)),
        ((3.0, 10.6), (12.4, 12.2), 10, (-98, -56), (8.5, 12.5), 3.0, -5.4, (WH, IV)),
        ((2.8, 11.6), (11.6, 13.2), 9, (-92, -50), (5.5, 8.0), 2.7, -4.9, (IV, WH)),
        ((2.6, 12.4), (10.0, 14.2), 8, (-85, -40), (3.6, 5.0), 2.4, -4.5, (WH, '#fffaf0')),
    ]
    for r0, r1, n, (a0, a1), (l0, l1), wd, z0, cols in rows:
        for k in range(n):
            t = k / (n - 1)
            root = (r0[0] + (r1[0] - r0[0]) * t, r0[1] + (r1[1] - r0[1]) * t)
            ang = a0 + (a1 - a0) * t
            L = l0 + (l1 - l0) * (math.sin(math.pi * (0.15 + 0.7 * t)))
            feather(root, ang, L, wd, z0 + (0.1 if k % 2 else 0), cols[k % 2], cols[(k + 1) % 2])
    # 肩の丸いふくらみ: 小さな羽を、手首のあたりを中心に放射状に重ねる
    for ring_i, (rr, ln, wd, z0) in enumerate(((0.6, 3.4, 2.6, -4.6), (2.2, 3.6, 2.6, -4.4), (3.6, 3.6, 2.4, -4.2), (5.4, 3.2, 2.4, -3.8))):
        for k in range(9):
            th = 176 - 168 * k / 8
            root = (7.6 + rr * math.cos(math.radians(th)), 12.2 + rr * 0.9 * math.sin(math.radians(th)))
            feather(root, th, ln, wd, z0 + (0.1 if k % 2 else 0), WH if k % 2 else IV, WH, curve=-3.0)
    bone = B(sx * 1.0, 9.0, -3.2, sx * 6.2, 10.4, -2.6, GD, sx * 38, (sx * 1.0, 9.4, 0))
    glow = []
    return [G(stl, bone)] + glow + fe



# ---- 豪華化: 光る部品と飾りを足す(セラフィムらしく)。glow = 色の明るさが脈打つ(Infernal と同じ)
GLOWS = lambda lo, per=1.8, ph=0.0: ST((0, 0, 0), rot=(lo, 0, 0), per=per, ph=ph, shape='glow')
GLW, GLG = '#fffbe0', '#ffe27a'
# 冠: 額に5本の金のとげ(まん中がいちばん高い)+光る宝石
crown = []
for i, (cx, hh) in enumerate(((-3.2, 1.2), (-1.6, 2.0), (0.0, 3.0), (1.6, 2.0), (3.2, 1.2))):
    crown += [B(cx - 0.45, 10.8, 3.5, cx + 0.45, 10.8 + hh, 4.3, GD), B(cx - 0.3, 10.8 + hh, 3.7, cx + 0.3, 10.8 + hh + 0.5, 4.1, GLW)]
HAT['angel'] += [G([GLOWS(0.55, 1.8)], *[b for b in crown if b[6] == GLW]), *crown[0::2]]
HAT['angel'] += [B(-0.9, 11.4, 4.3, 0.9, 13.0, 4.7, GD2)]
# 輪から放射する光の筋(輪といっしょに上下して回る)
rays = []
for sx_, sz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    if sz_ == 0:
        rays += [B(min(sx_ * 4.8, sx_ * 8.4), 12.9, -0.45, max(sx_ * 4.8, sx_ * 8.4), 13.5, 0.45, GLG)]
    else:
        rays += [B(-0.45, 12.9, min(sz_ * 4.8, sz_ * 8.4), 0.45, 13.5, max(sz_ * 4.8, sz_ * 8.4), GLG)]
for sx_ in (-1, 1):
    for sz_ in (-1, 1):
        rays += [B(min(sx_ * 5.0, sx_ * 6.6), 12.9, min(sz_ * 5.0, sz_ * 6.6), max(sx_ * 5.0, sx_ * 6.6), 13.5, max(sz_ * 5.0, sz_ * 6.6), GLG)]
HAT['angel'].append(G([bob_st, spin_st, GLOWS(0.75, 1.8, 0.3)], *rays))
# 背中の後光(太陽のような放射): 羽のうしろの金のとげが光る
sun = [B(-0.5, 9.0, -3.5, 0.5, 9.0 + 9.0, -3.1, GLG, a, (0, 9.0, 0)) for a in (-80, -50, -25, 0, 25, 50, 80)]
sun += [B(-0.5, 9.0, -3.5, 0.5, 9.0 + 6.0, -3.1, GLW, a, (0, 9.0, 0)) for a in (-65, -37, -12, 12, 37, 65)]
BACK['angel'].append(G([ST((0, 9.0, -3.3), rot=(0, 0, 6), per=7.0, shape='sin'), GLOWS(0.5, 2.4)], *sun))
BACK['angel'] += [B(-1.6, 7.4, -3.7, 1.6, 10.6, -3.1, GD), B(-0.8, 8.0, -4.1, 0.8, 10.0, -3.7, GLW)]
# 胸の大きな光る核と、金のふち取り
core = [B(-1.1, 6.4, 2.9, 1.1, 8.8, 3.5, GLG), B(-2.0, 7.2, 2.9, 2.0, 8.0, 3.4, GLG), B(-0.5, 8.8, 2.9, 0.5, 9.8, 3.4, GLG), B(-0.5, 5.4, 2.9, 0.5, 6.4, 3.4, GLG)]
BACK['angel'].append(G([GLOWS(0.72, 1.6)], *core))
BACK['angel'] += [B(-2.4, 6.0, 2.5, -1.8, 9.4, 2.9, GD2), B(1.8, 6.0, 2.5, 2.4, 9.4, 2.9, GD2)]
# 肩から垂れる光る房飾り(肩当ての前)と、すその房
tass = []
for sx_ in (-1, 1):
    pass
for cx in (-3.6, -1.8, 0.0, 1.8, 3.6):
    tass += [B(cx - 0.3, -8.4, 2.5, cx + 0.3, -6.4, 2.9, GLG), B(cx - 0.4, -9.0, 2.5, cx + 0.4, -8.4, 2.9, GLG)]
BACK['angel'].append(G([GLOWS(0.7, 2.0, 0.2)], *tass))
# 背中から長く垂れる飾り帯(2本。同時に・同じ向きに、ケープのようになめらかに動く)
for sx_ in (-1, 1):
    def mk_sash(j, ya, yb, sx_=sx_):
        return [B(sx_ * 1.0 - 0.9, yb, -3.0, sx_ * 1.0 + 0.9, ya, -2.6, WH), B(sx_ * 1.0 - 0.9, yb, -3.0, sx_ * 1.0 - 0.5, ya, -2.55, GD), B(sx_ * 1.0 + 0.5, yb, -3.0, sx_ * 1.0 + 0.9, ya, -2.55, GD)] + ([B(sx_ * 1.0 - 0.9, yb - 1.2, -3.0, sx_ * 1.0 + 0.9, yb, -2.6, GD2)] if j == 9 else [])
    BACK['angel'] += chain(sx_ * 1.0, -2.8, 8.2, -7.0, 10, mk_sash, 0.0, (2.4, 0.0, 0.8), per=3.2, lag=0.09)


# ---- 手の部品(Hands スロット): 金の籠手+羽の手首飾り+光る宝石。左腕の部品を作ると右腕には鏡写しで付く
hd = [B(-1.7, -12.6, -2.7, 3.2, -9.6, 2.7, WH), B(-1.8, -12.8, -2.8, 3.3, -12.0, 2.8, GD), B(-1.8, -9.8, -2.8, 3.3, -9.2, 2.8, GD),
      B(-1.9, -9.2, -2.9, 3.4, -8.4, 2.9, GD2), B(-1.7, -8.4, -2.7, 3.2, -7.6, 2.7, IV)]
hd_gem = [B(0.2, -11.6, 2.8, 1.8, -10.0, 3.3, BL), B(0.2, -11.6, -3.3, 1.8, -10.0, -2.8, BL)]
hd_fe = []
for k, (a_, L_, c_) in enumerate(((-30, 3.6, WH), (-52, 4.8, IV), (-74, 5.8, WH), (-96, 4.8, IV), (-118, 3.6, WH))):
    hd_fe.append(B(-1.0, -9.2 - 0.0, 2.9, -1.0 + L_, -8.4, 3.5, c_, a_, (-1.0, -8.8, 0)))
    hd_fe.append(B(-1.0, -9.2 - 0.0, -3.5, -1.0 + L_, -8.4, -2.9, c_, a_, (-1.0, -8.8, 0)))
HANDS['angel'] = hd + [G([GLOWS(0.35, 1.8, 0.2)], *hd_gem)]

BACK['angel'] += angel_wing(1) + angel_wing(-1)
# 宝石は自分で光る(明るさが脈打つ)
for lst in (HAT['angel'], BACK['angel']):
    gem = [b for b in lst if isinstance(b, tuple) and len(b) == 9 and b[6] == BL]
    for b in gem:
        lst.remove(b)
    if gem:
        lst.append(G([ST((0, 0, 0), rot=(0.55, 0, 0), per=1.8, shape='glow')], *gem))

CH = [
    C('drake', 'Ember', 'skin_pk_drake', H('#2e7d4f', '#5fae5a', 'spikes', 4.0, 2.0, '#1d4f32'), ('basic', '#e0b030'),
      ('scales', '#3f9a58', '#2f7a46', '#e8f0b0'), ('scales', '#3a8c52', '#2f7a46'), ('#2f7a46', '#f6d98a')),
    C('phoenix', 'Ignis', 'skin_0_12', H('#c92f1a', '#ff8a1f', 'swoop', 1.0, -2.5, '#8a1d10'), ('basic', '#d98a1c'),
      ('drip', '#b8281a', '#ff8a1f', '#ffe070'), ('solid', '#8a1d10', '#ff8a1f'), ('#f2c53a', '#8a1d10')),
    C('unicorn', 'Stella', 'skin_0_22', H('#f6a8d0', '#ffd0e8', 'bangs', 0.5, 1.5, '#d878a8'), ('center', '#8a5ad6'),
      ('dots', '#fbf1fb', '#f6a8d0', '#c79af5'), ('stripe', '#fbf1fb', '#f6a8d0'), ('#c79af5', '#fbf1fb')),
    C('ghost', 'Wisp', 'skin_pk_ghost', H('#cfd6ff', '#eef0ff', 'curls', 1.5, 2.5, '#8a93c8'), ('low', '#6a76d0'),
      ('waves', '#eef0ff', '#cfd6f5', '#b8c0ea'), ('waves', '#dfe4ff', '#c4cbef'), ('#cfd6f5', '#9aa4da')),
    C('angel', 'Seraph', 'skin_pk_angel', H('#f2d46c', '#fff0a8', 'hime', 1.0, 2.0, '#a8761a'), ('basic', '#ffc83a'),
      ('drip', '#ffffff', '#ffd84a', '#f6e7b8'), ('solid', '#ffffff', '#ffd84a'), ('#ffd84a', '#ffffff')),
]
ORIGINAL_FACE = {'angel'}
OFFICIAL_FACE = {'phoenix': ('eyes_0_3', 'eyebrows_3_2'), 'unicorn': ('eyes_2_1', 'eyebrows_2_0'), 'drake': ('eyes_5_4', 'eyebrows_2_2'), 'ghost': ('eyes_0_0', 'eyebrows_3_0'), 'angel': ('eyes_2_1', 'eyebrows_3_2')}

ATT, ATTEX = {}, {}


def build(aid, boxes, dest, node, mirror=0):
    if not boxes:
        return
    stat = [b for b in boxes if b[0] != 'G']
    groups = [b for b in boxes if b[0] == 'G']
    allb = stat + [b for g in groups for b in g[2]]
    pal = Pal({c: c for c in sorted({b[6] for b in allb})})

    def mesh(bs):
        m = Mesh(pal)
        for x0, y0, z0, x1, y1, z1, c, rz, piv in bs:
            lo, hi = (min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1))
            m.box(lo, hi, c, xf=rot('z', rz, piv=piv)) if rz else m.box(lo, hi, c)
        return {'dest': dest, 'node': node, 'mirror': mirror, 'texName': aid + '_tex', 'pos': [round(v, 5) for v in m.pos], 'uv': [round(v, 5) for v in m.uv], 'idx': m.idx}
    parts = [mesh(stat)] if stat else []
    for _, stages, bs in groups:
        p = mesh(bs)
        p['anim'] = stages
        parts.append(p)
    ATT[aid] = {'parts': parts}
    ATTEX[aid + '_tex'] = pal.png()


for c in CH:
    build('hat_pk_' + c['key'], HAT[c['key']], 'Head', 'HeadMesh')
    build('back_pk_' + c['key'], BACK[c['key']], 'TorsoNode', 'BodyMesh_back')
    if c['key'] in HANDS:
        build('hands_pk_' + c['key'], HANDS[c['key']], 'LeftArm', 'ArmLeftMesh', 1)

# ---------------------------------------------------------------- 専用の肌(Ember: ウロコの緑 / Wisp: 青白いおばけ)
def drake_skin(name, n, x, y, z, i, j, w, h):
    k = n[0]
    u = z if k == 0 else x
    v = z if k == 1 else y
    base = '#5fae5a'
    if name == 'BodyMesh' and n == (2, 1) and abs(x) < 2.7 and y < 9.4:
        return '#e4eeaa' if int(y * 0.7) % 2 == 0 else '#cfe08e'
    if name.startswith('Head') and n == (2, 1) and y < 2.2:
        return '#e4eeaa'
    return shade(base, 0.94 if (int(u // 2) + int(v // 2)) % 2 else 1.0)


def ghost_skin(name, n, x, y, z, i, j, w, h):
    if name.startswith('Head') and n == (2, 1) and abs(abs(x) - 2.6) < 0.9 and 1.6 < y < 2.8:
        return '#f3d4ea'
    return shade('#dbe3ff', 0.96 if (int(x * 0.5) + int(y * 0.5)) % 3 == 0 else 1.0)


def angel_skin(name, n, x, y, z, i, j, w, h):
    if name.startswith('Head') and n == (2, 1) and abs(abs(x) - 2.6) < 0.9 and 1.6 < y < 2.8:
        return '#f6c6c0'                                       # ほおの赤み
    if name.startswith('Arm') and n[0] == 1 and 0.0 <= y < 1.3:
        return '#ffd84a'                                       # 手首の金の腕輪
    return shade('#fcefdf', 0.97 if (int(x * 0.5) + int(y * 0.5)) % 3 == 0 else 1.0)


SKIN_FN = {'skin_pk_drake': drake_skin, 'skin_pk_ghost': ghost_skin, 'skin_pk_angel': angel_skin}
SKIN_IMG = {}
PRESETS = {}
for c in CH:
    k, h, (es, ec) = c['key'], c['hair'], c['eyes']
    if c['skin'] in SKIN_FN:
        SKIN_IMG[k] = paint(['HeadMesh', 'BodyMesh'] + ARMS + LEGS, SKIN_FN[c['skin']])
        put(c['skin'], SKIN_IMG[k])
    else:
        assert c['skin'] in CELLS
    put('head_pk_' + k, paint(['HeadMesh_1'], hair_fn(h)))
    put('body_pk_' + k, paint(['BodyMesh'] + ARMS, top_fn(*c['top'])))
    put('legs_pk_' + k, paint(['BodyMesh'] + LEGS, legs_fn(*c['legs'])))
    put('shoes_pk_' + k, paint(LEGS, shoes_fn(*c['shoes'], k in ('phoenix', 'drake'))))
    if k in ORIGINAL_FACE:                       # 目と眉も、公式のセルを使わない完全オリジナル
        eid, bid = 'eyes_pk_' + k, 'eyebrows_pk_' + k
        put(eid, eye_img(es, ec))
        if k == 'angel':
            bid = 'eyebrows_none'                  # 眉はなし
        else:
            put(bid, brow_img(h['brow']))
    else:
        eid, bid = OFFICIAL_FACE[k]
        assert eid in CELLS and bid in CELLS, (k, eid, bid)
    PRESETS['pk_' + k] = {'skin': c['skin'], 'head': 'head_pk_' + k, 'eyebrows': bid, 'eyes': eid, 'hat': 'hat_pk_' + k, 'back': 'back_pk_' + k,
                          'body': 'body_pk_' + k, 'legs': 'legs_pk_' + k, 'shoes': 'shoes_pk_' + k}
    if k in HANDS:
        PRESETS['pk_' + k]['hands'] = 'hands_pk_' + k


# ---- 部品サムネ用の灰色の人形(公式の見本に合わせて、頭だけ・手だけ・足だけ)
def grey_head(name, n, x, y, z, i, j, w, h):
    if n == (2, 1) and 5.25 <= y < 6.75:
        return '#a9acb2'
    if n == (2, 1) and y < 2.4 and abs(x) > 2.2:
        return '#c0c3c8'
    if n == (1, 1):
        return '#c0c3c8' if abs(x) < 2.4 and abs(z) < 2.4 else '#b7babf'
    return '#b4b7bd'


put('skin_pk_greyhead', paint(['HeadMesh'], grey_head))
put('skin_pk_greyhands', paint(['ArmLeftMesh', 'ArmRightMesh_1'], lambda *a: '#b4b7bd'))
put('skin_pk_greyfeet', paint(['LegLeftMesh_2', 'LegRightMesh'], lambda *a: '#b4b7bd'))
mask = paint(['HeadMesh'], lambda *a: '#ffffff').getchannel('A')
for k in ('drake',):                              # 顔の絵(チャットの札)用: 頭だけの肌
    img = SKIN_IMG[k].copy()
    img.putalpha(Image.composite(img.getchannel('A'), Image.new('L', (64, 64), 0), mask))
    put('skin_pk_head_' + k, img)
buf = io.BytesIO()
atl.save(buf, 'PNG', optimize=True)
s = s.replace(ATLAS_RE.group(1), base64.b64encode(buf.getvalue()).decode(), 1)
s = s.replace('"CELLS":{', '"CELLS":{' + ','.join('"%s":%s' % (k, json.dumps(v)) for k, v in NEW.items()) + ',', 1)

# ---- 動くパーツのしくみをビューアに足す(尻尾のほかにも、ATTACH の part に anim があれば動かす)
ENGINE = r'''
/* 動くパーツ(Mythic Beasts): part.anim = 段のリスト。外側の段から順に「軸へ移動 → 回す/のばす → 戻す」を掛ける。window.__clock があればその時刻で止める */
function animAttach(aw,A){
  const t=nowSec(),k=S/16;
  for(const g of A){
    const u=t/g.per+(g.ph||0),w=u*Math.PI*2;
    if(g.shape==='glow'){window.__gk=g.rot[0]+(1-g.rot[0])*(0.5+0.5*Math.sin(w));continue;}   /* 発光: 色の明るさが脈打つ(Infernalの赤い部分と同じ) */
    let f=Math.sin(w);
    if(g.shape==='flap')f=Math.sin(w)+0.28*Math.sin(2*w-0.6);
    else if(g.shape==='spin')f=u;
    else if(g.shape==='one')f=1;
    else if(g.shape==='twitch'){const q=((u%1)+1)%1;f=q<0.14?Math.sin(q/0.14*Math.PI):0;}
    const r=g.rot,b=g.bias,p=g.pos,c=g.scl,v=g.piv;
    aw=M4Mul(aw,M4T((v[0]+p[0]*f)*k,(v[1]+p[1]*f)*k,(v[2]+p[2]*f)*k));
    aw=M4Mul(aw,M4Euler((b[0]+r[0]*f)*RAD,(b[1]+r[1]*f)*RAD,(b[2]+r[2]*f)*RAD));
    if(c[0]||c[1]||c[2])aw=M4Mul(aw,M4Scale3(1+c[0]*f,1+c[1]*f,1+c[2]*f));
    aw=M4Mul(aw,M4T(-v[0]*k,-v[1]*k,-v[2]*k));
  }
  return aw;
}
'''
for a, b in (('chainPath:p.chainPath,', 'chainPath:p.chainPath,anim:p.anim,'), ('drawAttachMesh(cid,pi,aw);', 'window.__gk=null;if(p.anim)aw=animAttach(aw,p.anim);drawAttachMesh(cid,pi,aw);')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)

a = "gl.uniform1f(loc.uMode,3);gl.uniform1f(loc.uA,1);\n  gl.uniform1f(loc.uCM,0);"
assert s.count(a) == 1
s = s.replace(a, a + "if(window.__gk!=null){const q=window.__gk*255;gl.uniform1f(loc.uCM,1);gl.uniform3f(loc.uCol,q,q,q);}")
a = "for(const layer of ['back','cape','body','legs','shoes','eyes','head','hat']){"
assert s.count(a) == 1
s = s.replace(a, "for(const layer of ['back','cape','body','legs','shoes','eyes','head','hat','hands']){")
a = "if(rd)drawAttachMesh(cid,pi,M4Mul(parentWorld(rd),M4Scale3(-1,1,1)),true);"
assert s.count(a) == 1
s = s.replace(a, "if(rd){let mw=M4Mul(parentWorld(rd),M4Scale3(-1,1,1));window.__gk=null;if(p.anim)mw=animAttach(mw,p.anim);drawAttachMesh(cid,pi,mw,true);}")
# ---- ランクの見本ボタン(元のビューアが持っているものだけ)
a = 'const attachBufs={},attachTexes={},attachImg={};'
assert s.count(a) == 1
s = s.replace(a, 'Object.assign(MODEL_DATA.ATTACHTEX,' + json.dumps(ATTEX) + ');Object.assign(ATTACH,' + json.dumps(ATT) + ');Object.assign(MODEL_DATA.PRESETS,' + json.dumps(PRESETS) + ');  /* Mythic Beasts */\n' + ENGINE + a)


# ---- パックのエモート
def tr(d):
    return {str(k): v for k, v in d.items()}


def emo(name, length, bones):
    return {'name': name, 'anim': {'loop': True, 'animation_length': length, 'bones': {b: {'rotation': tr(v)} for b, v in bones.items()}}}


PEMO = {
    'phoenixRise': emo('Phoenix Rise', 2.4, {
        'LeftArm': {0.0: [0, 0, 20], 0.6: [0, 0, 150], 1.2: [0, 0, 165], 1.8: [0, 0, 150], 2.4: [0, 0, 20]},
        'RightArm': {0.0: [0, 0, -20], 0.6: [0, 0, -150], 1.2: [0, 0, -165], 1.8: [0, 0, -150], 2.4: [0, 0, -20]},
        'Head': {0.0: [0, 0, 0], 0.6: [-18, 0, 0], 1.2: [-22, 0, 0], 1.8: [-18, 0, 0], 2.4: [0, 0, 0]},
        'TorsoNode': {0.0: [0, 0, 0], 0.6: [-6, 0, 0], 1.2: [-8, 0, 0], 1.8: [-6, 0, 0], 2.4: [0, 0, 0]},
        'LeftLeg': {0.0: [0, 0, 4], 1.2: [0, 0, 10], 2.4: [0, 0, 4]}, 'RightLeg': {0.0: [0, 0, -4], 1.2: [0, 0, -10], 2.4: [0, 0, -4]}}),
    'ghostFloat': emo('Ghost Float', 2.6, {
        'LeftArm': {0.0: [-70, 0, 10], 1.3: [-82, 0, 16], 2.6: [-70, 0, 10]},
        'RightArm': {0.0: [-70, 0, -10], 1.3: [-82, 0, -16], 2.6: [-70, 0, -10]},
        'TorsoNode': {0.0: [0, 0, -7], 1.3: [0, 0, 7], 2.6: [0, 0, -7]},
        'Head': {0.0: [8, 0, 6], 1.3: [8, 0, -6], 2.6: [8, 0, 6]},
        'LeftLeg': {0.0: [10, 0, 2], 1.3: [-10, 0, 2], 2.6: [10, 0, 2]}, 'RightLeg': {0.0: [-10, 0, -2], 1.3: [10, 0, -2], 2.6: [-10, 0, -2]}}),
}
a = 'const EMOTES={'
assert s.count(a) == 1
s = s.replace(a, a + ','.join('%s:%s' % (json.dumps(k), json.dumps(v)) for k, v in PEMO.items()) + ',')
a = "jesterDance:'道化のダンス',shiver:'ふるえる',snowAngel:'スノーエンジェル'};"
assert s.count(a) == 1
s = s.replace(a, a[:-2] + ",\n  phoenixRise:'不死鳥のはばたき',ghostFloat:'おばけふわふわ'};")
s = s.replace('Ultra + Mega + Hatchling + Emotes', 'Ultra + Mega + Hatchling + Mythic Beasts + Emotes')
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('mythic ok', len(CH), 'cells', len(NEW))
json.dump({'chars': [[c['key'], c['name']] for c in CH], 'presets': PRESETS}, open(os.path.join(HERE, 'packs.json'), 'w'))
