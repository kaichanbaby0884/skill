# 二次創作の新しい部品を作って、複製ビューア(skinviewer_ultra.html)に足す。元は renders/skinviewer_ultra.before-pet.html(マントとタグだけ入った状態)。
#   ・pet_ultra   … 新しいペット「ベビードラゴン」(箱を組んで作る。公式のトナカイは使わない)
#   ・aura_ultra  … 新しいオーラ「スターライト」(金とシアンの星が渦を巻いて昇る)
#   ・hat_ultra_crown … 王冠(頭に載せる)  ・back_ultra_wings … 羽(背中)
#   ・防具の新素材 Ultra(黒紫に金の縁。公式の防具の画像の1ブロックを塗り替えて、新しい列に足す)
# 形は、公式の部品(ATTACH の形式・防具の画像・ペットのノード構造)に合わせてある。
import base64, io, json, math, os, re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'renders', 'skinviewer_base.html')
OUT = os.path.join(HERE, 'skinviewer_ultra.html')
s = open(SRC, encoding='utf-8').read()

# ---------------------------------------------------------------- 箱を組む道具
SHADE = (1.18, 1.0, 0.86, 0.66)   # 上, 前後, 横, 下


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Pal:
    """色ごとに 4 段(上/前後/横/下)の 8px セルを並べた小さな画像。面ごとに同じ座標を指すので、立体の陰影だけが付く"""
    def __init__(self, colours):
        self.names = list(colours)
        self.cols = [hexrgb(colours[n]) for n in self.names]

    def uv(self, name, shade):
        i = self.names.index(name)
        W, H = 8 * len(self.names), 32
        return ((i * 8 + 4) / W, (shade * 8 + 4) / H)

    def png(self):
        im = Image.new('RGBA', (8 * len(self.cols), 32), (0, 0, 0, 0))
        px = im.load()
        for i, c in enumerate(self.cols):
            for sh, k in enumerate(SHADE):
                col = tuple(max(0, min(255, int(v * k))) for v in c)
                for x in range(8):
                    for y in range(8):
                        px[i * 8 + x, sh * 8 + y] = col + (255,)
        b = io.BytesIO()
        im.save(b, 'PNG', optimize=True)
        return base64.b64encode(b.getvalue()).decode()


class Mesh:
    def __init__(self, pal):
        self.pal, self.pos, self.uv, self.idx = pal, [], [], []

    def box(self, a, b, colour, xf=None, scale=1 / 16, flip=False):
        """a, b: 対角の2点(px)。xf: 頂点を動かす関数(回転など)。向きは外向きの反時計回りに揃える"""
        (x0, y0, z0), (x1, y1, z1) = a, b
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        # (法線, 4頂点, 陰影の段)
        faces = [
            ((0, 1, 0), [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], 0),
            ((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 3),
            ((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 1),
            ((0, 0, -1), [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], 1),
            ((1, 0, 0), [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], 2),
            ((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], 2),
        ]
        for n, vs, sh in faces:
            base = len(self.pos) // 3
            for v in vs:
                v = xf(v) if xf else v
                self.pos += [v[0] * scale, v[1] * scale, v[2] * scale]
                self.uv += list(self.pal.uv(colour, sh))
            self.idx += [base, base + 2, base + 1, base, base + 3, base + 2] if flip else [base, base + 1, base + 2, base, base + 2, base + 3]
        return self

    def prim(self):
        return {'pos': [round(v, 5) for v in self.pos], 'uv': [round(v, 5) for v in self.uv], 'idx': self.idx}


def rot(ax, deg, piv=(0, 0, 0), then=None):
    """点を、pivot まわりに ax 軸で deg 度回す関数(then を渡すと、その後にもう一度回す)"""
    c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def f(p):
        x, y, z = p[0] - piv[0], p[1] - piv[1], p[2] - piv[2]
        if ax == 'z':
            x, y = x * c - y * sn, x * sn + y * c
        elif ax == 'y':
            x, z = x * c + z * sn, -x * sn + z * c
        else:
            y, z = y * c - z * sn, y * sn + z * c
        q = (x + piv[0], y + piv[1], z + piv[2])
        return then(q) if then else q
    return f


# ---------------------------------------------------------------- 新しいペット: スターライト・ドラゴン(藍色の体 + 金の腹と角 + シアンの目)
DR = {'indigo': '#3b2a8f', 'violet': '#6a4bd8', 'dark': '#1d1252', 'gold': '#ffc83d', 'cream': '#fff0a8', 'cyan': '#3de0d0',
      'white': '#ffffff', 'mem': '#a98cff', 'mem2': '#7f5af0'}
pal = Pal(DR)


def M():
    return Mesh(pal)


NECK_A = 38   # 首の上向き角(度)
neck_xf = rot('x', NECK_A, piv=(0, 1, 5))
body = M()
body.box((-3.2, -2.6, -6), (3.2, 3, 5), 'indigo').box((-2.4, 2.9, -6), (2.4, 3.3, 5), 'violet')
body.box((-2.5, -2.9, -5.6), (2.5, -2.6, 4.6), 'gold')
for z in (-4.6, -2.6, -0.6, 1.4, 3.4):            # 腹のしま
    body.box((-2.6, -3.0, z), (2.6, -2.55, z + 0.8), 'cream')
body.box((-2.7, -2, 4.6), (2.7, 2.6, 6.2), 'indigo')   # 胸
body.box((-1.9, 1, 5), (1.9, 3.6, 8.2), 'indigo', xf=neck_xf).box((-1.5, 3.4, 5), (1.5, 3.8, 8.2), 'violet', xf=neck_xf)
body.box((-1.5, 0.2, 5.2), (1.5, 0.8, 8.0), 'gold', xf=neck_xf)
for i, z in enumerate([-5, -3.2, -1.4, 0.4, 2.2, 4.0]):   # 背びれ(金のとげ)
    h = 2.0 + (0.6 if i % 2 == 0 else 0)
    body.box((-0.55, 3.3, z), (0.55, 3.3 + h, z + 1.1), 'gold')
for sx in (-1, 1):                                  # 脚と爪
    for z in (-4.6, 1.8):
        body.box((sx * 3.3 - 1.1, -5.6, z), (sx * 3.3 + 1.1, -2.4, z + 2.6), 'indigo')
        body.box((sx * 3.3 - 1.2, -6.1, z - 0.4), (sx * 3.3 + 1.2, -5.6, z + 3.2), 'gold')
HEAD_T = (0, 1 + 4.2 * math.sin(math.radians(NECK_A)) + 0.6, 5 + 4.2 * math.cos(math.radians(NECK_A)))
head = M()
head.box((-2.5, -1.8, -1.2), (2.5, 2.4, 3.6), 'indigo').box((-2.0, 2.3, -1), (2.0, 2.7, 3.3), 'violet')
head.box((-1.6, -1.6, 3.6), (1.6, 0.8, 7), 'indigo').box((-1.4, -1.9, 3.4), (1.4, -1.5, 6.6), 'gold')   # 鼻先と下あご
head.box((-0.9, 0.5, 6.9), (-0.3, 1.0, 7.2), 'dark').box((0.3, 0.5, 6.9), (0.9, 1.0, 7.2), 'dark')       # 鼻の穴
for sx in (-1, 1):
    head.box((sx * 2.5 - (0.15 if sx > 0 else 0.45), 0.3, 0.6), (sx * 2.5 + (0.45 if sx > 0 else 0.15), 1.7, 2.2), 'white')
    head.box((sx * 2.5 - (0.1 if sx > 0 else 0.5), 0.55, 1.0), (sx * 2.5 + (0.5 if sx > 0 else 0.1), 1.5, 2.0), 'cyan')
    head.box((sx * 2.4 - 0.4, -0.6, -0.4), (sx * 2.4 + 0.4, 0.5, 1.8), 'gold')                             # ほおのひれ
head.box((-0.6, 2.7, 0.4), (0.6, 3.9, 2.0), 'cyan')                                                         # 額の宝石


def horn(sx):
    m = M()
    xf = rot('x', -52)
    m.box((-0.65, 0, -0.65), (0.65, 3.4, 0.65), 'cream', xf=xf).box((-0.45, 3.4, -0.45), (0.45, 5.4, 0.45), 'gold', xf=xf)
    return m


tail1 = M().box((-2.2, -2.0, -4.2), (2.2, 2.0, 0), 'indigo').box((-1.6, 1.9, -4.2), (1.6, 2.2, 0), 'violet').box((-0.5, 2.2, -3.8), (0.5, 3.6, -2.4), 'gold')
tail2 = M().box((-1.6, -1.5, -4.2), (1.6, 1.5, 0), 'indigo').box((-1.2, 1.4, -4.2), (1.2, 1.7, 0), 'violet').box((-0.45, 1.7, -3.8), (0.45, 2.9, -2.4), 'gold')
tail3 = M().box((-1.1, -1.0, -4), (1.1, 1.0, 0), 'indigo')
sp = rot('y', 45)
tail3.box((-2.2, -0.35, -7.8), (2.2, 0.35, -4.6), 'gold', xf=rot('y', 0)).box((-1.0, -0.35, -9.2), (1.0, 0.35, -7.8), 'gold')   # しっぽのひし形
tail3.box((-3.3, -0.35, -6.8), (3.3, 0.35, -5.6), 'cyan')


def wing(sign):
    """翼: 腕の骨(金) + ひれの膜(薄紫)。x を反転する側は、面の向きを揃えるため flip する"""
    m = M()
    fl = sign < 0
    X = (lambda p: (-p[0], p[1], p[2])) if fl else (lambda p: p)

    def put(a, b, col, xf=None):
        m.box(a, b, col, xf=(lambda p: X(xf(p))) if xf else X, flip=fl)
    put((0, -0.7, -0.7), (6.5, 0.7, 0.7), 'gold')                              # 上腕
    put((6.5, -0.6, -0.6), (14, 0.6, 0.6), 'gold', xf=rot('y', 14, piv=(6.5, 0, 0)))   # 前腕(少し後ろへ)
    for ang, L, col in [(16, 15, 'mem'), (36, 14, 'mem2'), (56, 12.5, 'mem'), (76, 10.5, 'mem2')]:
        put((0.5, -0.25, -1.9), (L, 0.25, 1.9), col, xf=rot('y', ang, piv=(0.5, 0, 0)))   # 膜(扇状)
        put((0.5, -0.4, -0.4), (L + 0.8, 0.4, 0.4), 'gold', xf=rot('y', ang, piv=(0.5, 0, 0)))   # 指の骨
    return m


P = lambda n, t, c, mesh=None: {'name': n, 't': [round(v / 16, 5) for v in t], 'c': c, 'prims': [mesh.prim()] if mesh else []}
nodes = [
    P('PetRoot', (0, 0, 0), [1]),
    P('Root', (0, 0, 0), [2, 3, 4, 5, 6]),
    P('Body', (0, 0, 0), [], body),
    P('Head', HEAD_T, [7, 8], head),
    P('WingL', (2.6, 2.8, 1.5), [], wing(1)),
    P('WingR', (-2.6, 2.8, 1.5), [], wing(-1)),
    P('Tail1', (0, 0.3, -6), [9], tail1),
    P('HornL', (1.5, 2.1, 0.4), [], horn(1)),
    P('HornR', (-1.5, 2.1, 0.4), [], horn(-1)),
    P('Tail2', (0, 0, -4.2), [10], tail2),
    P('Tail3', (0, 0, -4.2), [], tail3),
]
flap = {}
for k in range(9):
    flap[f'{k * 0.15:.2f}'] = [0, 0, 62 if k % 2 == 0 else 20]
flapR = {k: [0, 0, -v[2]] for k, v in flap.items()}
anim = {'animation_length': 1.2, 'loop': True, 'bones': {
    'Root': {'position': {'0': [0, 0, 0], '0.3': [0, 1.4, 0], '0.6': [0, 0, 0], '0.9': [0, 1.4, 0], '1.2': [0, 0, 0]}},
    'WingL': {'rotation': flap}, 'WingR': {'rotation': flapR},
    'Head': {'rotation': {'0': [0, -6, 0], '0.6': [4, 6, 0], '1.2': [0, -6, 0]}},
    'Tail1': {'rotation': {'0': [0, 12, 0], '0.6': [0, -12, 0], '1.2': [0, 12, 0]}},
    'Tail2': {'rotation': {'0': [0, -14, 0], '0.6': [0, 14, 0], '1.2': [0, -14, 0]}},
    'Tail3': {'rotation': {'0': [0, 18, 0], '0.6': [0, -18, 0], '1.2': [0, 18, 0]}},
}}
PS = 1.7   # ペット全体の大きさ
for n_ in nodes:
    n_['t'] = [round(v * PS, 5) for v in n_['t']]
    for pr in n_['prims']:
        pr['pos'] = [round(v * PS, 5) for v in pr['pos']]
for b_ in anim['bones'].values():
    if 'position' in b_:
        b_['position'] = {k: [v * PS for v in vv] for k, vv in b_['position'].items()}
PET = {'nodes': nodes, 'tex': pal.png(), 'anim': anim}
open(os.path.join(HERE, 'renders', 'pet_dragon_tex.png'), 'wb').write(base64.b64decode(PET['tex']))

# ---------------------------------------------------------------- 王冠(hat)と羽(back): 公式の ATTACH と同じ形式
CR = {'gold': '#ffc83d', 'light': '#fff0a8', 'cyan': '#3de0d0', 'pink': '#ff4fb8', 'dark': '#b8801c'}
cp = Pal(CR)
crown = Mesh(cp)
y0 = 8.7   # 頭の上(px)。頭の上端は 0.5625 ブロック = 9px
for (a, b) in [((-5.3, y0, -5.3), (5.3, y0 + 2.2, -4.3)), ((-5.3, y0, 4.3), (5.3, y0 + 2.2, 5.3)),
               ((-5.3, y0, -5.3), (-4.3, y0 + 2.2, 5.3)), ((4.3, y0, -5.3), (5.3, y0 + 2.2, 5.3))]:
    crown.box(a, b, 'gold')
crown.box((-5.4, y0 + 2.2, -5.4), (5.4, y0 + 2.7, -4.2), 'light').box((-5.4, y0 + 2.2, 4.2), (5.4, y0 + 2.7, 5.4), 'light')
for (x, z, h) in [(-4.8, -4.8, 3.4), (4.8, -4.8, 3.4), (-4.8, 4.8, 3.4), (4.8, 4.8, 3.4), (0, -4.8, 4.8), (0, 4.8, 4.8), (-4.8, 0, 3.4), (4.8, 0, 3.4)]:
    crown.box((x - 0.9, y0 + 2.7, z - 0.9), (x + 0.9, y0 + 2.7 + h, z + 0.9), 'gold').box((x - 0.5, y0 + 2.7 + h, z - 0.5), (x + 0.5, y0 + 3.7 + h, z + 0.5), 'cyan' if x else 'pink')
crown.box((-1, y0 + 0.5, 5.3), (1, y0 + 1.9, 5.6), 'pink').box((-3.6, y0 + 0.5, 5.3), (-2.4, y0 + 1.7, 5.6), 'cyan').box((2.4, y0 + 0.5, 5.3), (3.6, y0 + 1.7, 5.6), 'cyan')
for i in range(0, len(crown.pos), 3):   # 頭に合わせて小さめに
    crown.pos[i] *= 0.78
    crown.pos[i + 2] *= 0.78
    crown.pos[i + 1] = y0 / 16 + (crown.pos[i + 1] - y0 / 16) * 0.85
WG = {'white': '#f6f2ff', 'lilac': '#cdbbff', 'gold': '#ffc83d', 'cyan': '#3de0d0', 'dark': '#7a5fc9'}
wp = Pal(WG)
wings = Mesh(wp)
for sign in (1, -1):
    for i, (L, ang) in enumerate([(16, 64), (15, 50), (13.5, 36), (11.5, 23), (9.5, 10)]):
        def xf(p, sign=sign, ang=ang, i=i):
            q = rot('z', ang)(p)                    # 上に開く
            q = (q[0], q[1], q[2])
            q = rot('y', -22)(q)                    # 後ろへ流す
            return (q[0] * sign + sign * 2.6, q[1] + 4.0, q[2] - 6.4 + i * 0.32)   # 羽ごとに奥行きをずらす(同じ面が重なって描画がちらつくのを防ぐ)
        wings.box((0.4, -1.3, -0.5), (0.4 + L, 1.3, 0.5), 'white' if i % 2 == 0 else 'lilac', xf=xf, flip=sign < 0)
        wings.box((0.4 + L, -0.8, -0.5), (0.4 + L + 1.2, 0.8, 0.5), 'gold', xf=xf, flip=sign < 0)
wings.box((-1.2, 4.4, -7.0), (1.2, 7.0, -6.0), 'cyan')


def attach(mesh, dest, node, texname):
    return {'parts': [{'dest': dest, 'node': node, 'texName': texname, 'pos': [round(v, 5) for v in mesh.pos], 'uv': [round(v, 5) for v in mesh.uv], 'idx': mesh.idx}]}, {texname: (cp if mesh is crown else wp).png()}


ca, ct = attach(crown, 'Head', 'HeadMesh', 'hat_ultra_crown_tex')
wa, wt = attach(wings, 'TorsoNode', 'BodyMesh_back', 'back_ultra_wings_tex')
ATT = {'hat_ultra_crown': ca, 'back_ultra_wings': wa}
ATTEX = {**ct, **wt}

# ---------------------------------------------------------------- 服の新パーツ(body/legs/shoes): 公式の既存セルを塗り替えて、アトラスの空きセルに足す
# 防具ではなく、公式の「body_x_y / legs_x_y / shoes_x_y」と同じ仕組み(64x64のセル)で作る
ATLAS_RE = re.search(r'ATLAS_B64="([^"]+)"', s)
atl = Image.open(io.BytesIO(base64.b64decode(ATLAS_RE.group(1)))).convert('RGBA')
ci = s.index('"CELLS":')
CELLS, cend = json.JSONDecoder().raw_decode(s[ci + 8:])
used = {tuple(v) for v in CELLS.values()}
N = atl.width // 64


def free_cells(n):
    out = []
    for y in range(N - 2, -1, -1):
        for x in range(N - 2, -1, -1):
            if (x, y) in used:
                continue
            if atl.crop((x * 64, y * 64, x * 64 + 64, y * 64 + 64)).getchannel('A').getbbox() is None:
                out.append((x, y))
                if len(out) == n:
                    return out
    raise SystemExit('空きセルなし')


THEME = ['#4b2a96', '#2a1658', '#ffc83d', '#fff0a8', '#3de0d0', '#ff4fb8']   # 紫・濃紫・金・薄金・シアン・ピンク


def recolour(base, order=THEME):
    x, y = CELLS[base]
    blk = atl.crop((x * 64, y * 64, x * 64 + 64, y * 64 + 64))
    px = blk.load()
    cnt = {}
    for i in range(64):
        for j in range(64):
            if px[i, j][3]:
                cnt[px[i, j][:3]] = cnt.get(px[i, j][:3], 0) + 1
    rank = sorted(cnt, key=lambda c: -cnt[c])
    mp = {c: hexrgb(order[min(k, len(order) - 1)]) for k, c in enumerate(rank)}
    for i in range(64):
        for j in range(64):
            if px[i, j][3]:
                px[i, j] = mp[px[i, j][:3]] + (px[i, j][3],)
    return blk, len(rank)


NEWCELLS = {}
for newid, base, order in [('body_ultra', 'body_4_4', THEME), ('legs_ultra', 'legs_0_1', THEME),
                           ('shoes_ultra', 'shoes_9_2', ['#2a1658', '#ffc83d', '#3de0d0', '#fff0a8', '#ff4fb8', '#4b2a96'])]:
    blk, nc = recolour(base, order)
    cell = free_cells(1)[0]
    used.add(cell)
    atl.paste(blk, (cell[0] * 64, cell[1] * 64))
    NEWCELLS[newid] = list(cell)
    print(newid, 'from', base, 'colours', nc, 'cell', cell)
# 報酬サムネ用の「灰色一色」のスキン(顔も髪も無し)
gx, gy = CELLS['skin_0_12']
gblk = atl.crop((gx * 64, gy * 64, gx * 64 + 64, gy * 64 + 64))
gp = gblk.load()
for i in range(64):
    for j in range(64):
        if gp[i, j][3]:
            gp[i, j] = (150, 150, 158, 255)
gcell = free_cells(1)[0]
used.add(gcell)
atl.paste(gblk, (gcell[0] * 64, gcell[1] * 64))
NEWCELLS['skin_grey'] = list(gcell)
buf = io.BytesIO()
atl.save(buf, 'PNG', optimize=True)
s = s.replace(ATLAS_RE.group(1), base64.b64encode(buf.getvalue()).decode(), 1)
s = s.replace('"CELLS":{', '"CELLS":{' + ','.join('"%s":%s' % (k, json.dumps(v)) for k, v in NEWCELLS.items()) + ',', 1)

# ---------------------------------------------------------------- ビューアへ組み込む
# 2) 部品(王冠・羽)を ATTACH に。位置は mkA の前に入れる
a = 'const attachBufs={},attachTexes={},attachImg={};'
assert s.count(a) == 1
s = s.replace(a, 'Object.assign(MODEL_DATA.ATTACHTEX,' + json.dumps(ATTEX) + ');Object.assign(ATTACH,' + json.dumps(ATT) + ');  /* 二次創作の部品 */\n' + a)
# 3) ペット
a = 'for(const id in PETS){const P=PETS[id];for(const n of P.nodes)n.geo'
assert s.count(a) == 1
s = s.replace(a, 'PETS.pet_ultra=' + json.dumps(PET) + ';  /* 二次創作: ベビードラゴン */\n' + a)
a = "lay==='pet'?['none','pet_reindeer','pet_brown_reindeer']:lay==='aura'?['none','aura_snowfall']"
assert s.count(a) == 1
s = s.replace(a, "lay==='pet'?['none','pet_reindeer','pet_brown_reindeer','pet_ultra']:lay==='aura'?['none','aura_snowfall','aura_ultra']")
# 4) オーラ: 金とシアンの星
aura = '''
/* 二次創作の「スターライト」オーラ: 金・シアン・白の星が、足元から渦を巻いて立ちのぼる */
let starTex=[null,null,null];
(function(){
  const mk=(col,i)=>{const c=document.createElement('canvas');c.width=c.height=8;const g=c.getContext('2d');
    g.fillStyle=col;
    for(let k=0;k<8;k++){const a=k<=1||k>=6?0.45:k<=2||k>=5?0.8:1;g.globalAlpha=a;g.fillRect(3,k,2,1);g.fillRect(k,3,1,2);}
    g.globalAlpha=1;g.fillStyle='#ffffff';g.fillRect(3,3,2,2);
    mkImgTex(c.toDataURL('image/png').split(',')[1],t=>starTex[i]=t);};
  mk('#ffc83d',0);mk('#3de0d0',1);mk('#fff4c2',2);
})();
function drawUltraAura(now){
  if(!starTex[0])return;
  const RATE=9,LIFE=3.0,last=Math.floor(now*RATE);
  const cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),cp=Math.cos(cam.pitch),sp=Math.sin(cam.pitch);
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
  for(let i=last;i>last-LIFE*RATE;i--){
    const age=now-i/RATE,R=k=>rnd(i,k+40),u=age/LIFE;
    const rad=0.8+0.5*R(1)+0.2*Math.sin(age*2.2+R(2)*6), ang=R(3)*6.2832+age*(1.0+R(4)*0.9);
    const x=Math.cos(ang)*rad, z=Math.sin(ang)*rad, y=0.05+u*2.9+0.2*R(5);
    const w=(0.09+0.1*R(6))*(1-0.3*u)*S,r=R(7);
    drawGeo(snowQuad,[cy*w,0,-sy*w,0, -sp*sy*w,cp*w,-sp*cy*w,0, cp*sy,sp,cp*cy,0, x*S,y*S,z*S,1],starTex[r<0.45?0:r<0.8?1:2],0.95*Math.sin(Math.PI*Math.min(1,u)));
  }
  gl.depthMask(true);gl.blendFunc(gl.ONE,gl.ZERO);
}
'''
a = 'const renderCharacter=render;'
assert s.count(a) == 1
s = s.replace(a, aura + a)
a = "  if(curCos.aura==='aura_snowfall')drawSnow(now);"
assert s.count(a) == 1
s = s.replace(a, a + "\n  if(curCos.aura==='aura_ultra')drawUltraAura(now);")
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s), 'pet', len(json.dumps(PET)), 'crown', len(crown.pos) // 3, 'wings', len(wings.pos) // 3)
