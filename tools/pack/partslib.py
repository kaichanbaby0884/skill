# 箱を組む道具(ultrarank-preview/gen_parts.py から抜き出したもの)
import base64, io, math
from PIL import Image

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
        self.al = [int(colours[n].lstrip('#')[6:8], 16) if len(colours[n].lstrip('#')) == 8 else 255 for n in self.names]   # 8桁(#rrggbbaa)なら半透明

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
                        px[i * 8 + x, sh * 8 + y] = col + (self.al[i],)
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
