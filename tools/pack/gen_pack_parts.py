# オリジナルの3スキンパック(Sweets / Deep Sea / Samurai、各4キャラ)の部品をビューアに足す。絵はすべて箱と色から自作。
import base64, io, json, os, re
from PIL import Image
from partslib import Pal, Mesh, rot, hexrgb

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'rank-skinviewer', 'skinviewer_ranks.html')
OUT = os.path.join(HERE, '..', 'rank-skinviewer', 'skinviewer_ranks.html')
s = open(SRC, encoding='utf-8').read()


def B(x0, y0, z0, x1, y1, z1, c, rz=0, piv=None):
    return (x0, y0, z0, x1, y1, z1, c, rz, piv)


def LR(fn):            # 左右対称
    return [fn(1), fn(-1)]


def cap(y0, y1, c, hw=5.0):          # 頭の上にかぶせる板
    return B(-hw, y0, -hw, hw, y1, hw, c)


# ---------------------------------------------------------------- 帽子(頭: x,z ±4.5 / y 0..9、顔が +z)
HAT = {}
BACK = {}      # 胴(x ±4 / y 0..11 / z ±2)の飾り。前も後ろも入れてよい

# ---- Sweets
HAT['mille'] = [cap(8.6, 10.4, '#fff7ee', 4.9), B(-4.2, 10.4, -4.2, 4.2, 13.2, 4.2, '#ffffff'), B(-5.0, 12.2, -3.4, 5.0, 14.4, 3.4, '#ffffff'),
                B(-3.4, 12.2, -5.0, 3.4, 14.4, 5.0, '#ffffff'), B(-3.2, 14.4, -3.2, 3.2, 15.3, 3.2, '#f6ece0'), cap(8.7, 9.5, '#f08aa8', 5.05)]
BACK['mille'] = [B(-3.2, -3.4, 2.05, 3.2, 6.0, 2.6, '#ffffff'), B(-2.2, 6.0, 2.05, 2.2, 9.2, 2.55, '#ffffff'), B(-4.15, 5.4, -2.2, 4.15, 6.2, 2.7, '#f08aa8'),
                 B(-1.6, 0.6, 2.6, 1.6, 3.0, 2.9, '#f08aa8'), B(-0.9, 5.2, -2.8, 0.9, 6.6, -2.2, '#f08aa8'), B(-2.6, 3.2, -2.7, -0.6, 5.6, -2.2, '#f08aa8', 24, (-0.9, 5.6, 0)),
                 B(0.6, 3.2, -2.7, 2.6, 5.6, -2.2, '#f08aa8', -24, (0.9, 5.6, 0))]
HAT['berry'] = [cap(8.0, 10.4, '#e8384f', 5.15), B(-4.4, 10.4, -4.4, 4.4, 11.8, 4.4, '#e8384f'), B(-3.2, 11.8, -3.2, 3.2, 12.8, 3.2, '#c9243c'),
                B(-3.4, 12.8, -0.9, 3.4, 13.4, 0.9, '#4fae45'), B(-0.9, 12.8, -3.4, 0.9, 13.45, 3.4, '#3f9438'), B(-0.5, 13.4, -0.5, 0.5, 15.4, 0.5, '#2f6e2c', -12, (0, 13.4, 0))]
HAT['berry'] += [B(x - 0.35, y, 5.14, x + 0.35, y + 0.8, 5.3, '#ffe9a0') for x, y in [(-3.4, 8.7), (-1.1, 9.4), (1.4, 8.6), (3.5, 9.3), (-2.4, 10.7), (2.4, 10.8)]]
HAT['berry'] += [B(sx * 5.14, y, z, sx * 5.3, y + 0.8, z + 0.7, '#ffe9a0') for sx in (-1, 1) for y, z in [(8.8, -2.6), (9.5, 0.4), (8.7, 2.8)]]
BACK['berry'] = [B(-4.5, 8.6, -2.5, 4.5, 11.3, 2.55, '#4fae45'), B(-1.0, 7.4, 2.1, 1.0, 8.7, 2.7, '#4fae45'), B(-3.4, 1.4, -4.4, 3.4, 8.0, -2.2, '#e8384f'),
                 B(-2.4, 0.2, -4.2, 2.4, 1.4, -2.3, '#c9243c'), B(-2.6, 8.0, -4.3, 2.6, 9.0, -2.2, '#3f9438'), B(-1.6, 5.4, -4.6, -0.8, 6.2, -4.35, '#ffe9a0'),
                 B(0.9, 3.4, -4.6, 1.7, 4.2, -4.35, '#ffe9a0'), B(-0.4, 2.0, -4.6, 0.4, 2.8, -4.35, '#ffe9a0')]
MID, LIT, DRK, GRV = '#7a4020', '#a8663a', '#52270f', '#3a1a08'


def tile(x0, y0, x1, y1, z, d):
    """板チョコ 1 かけら(正面向き): 台 + 盛り上がり + 上の光と下の影。d は出っぱる向き"""
    return [B(x0 + 0.15, y0 + 0.15, z, x1 - 0.15, y1 - 0.15, z + d * 0.45, MID),
            B(x0 + 0.65, y0 + 0.65, z + d * 0.45, x1 - 0.65, y1 - 0.65, z + d * 0.85, MID),
            B(x0 + 0.65, y1 - 1.0, z + d * 0.85, x1 - 0.65, y1 - 0.65, z + d * 0.95, LIT),
            B(x0 + 0.65, y0 + 0.65, z + d * 0.85, x1 - 0.65, y0 + 1.0, z + d * 0.95, DRK)]


# 頭の上へのびる板(右上の 1 かけらは、かじられて欠けている)
HAT['choco'] = [B(-5.4, 8.6, -1.6, 5.4, 12.2, 1.6, GRV), B(-5.4, 12.2, -1.6, 1.8, 15.8, 1.6, GRV), B(1.8, 12.2, -1.6, 3.0, 14.2, 1.6, GRV),
                B(3.0, 12.2, -1.6, 4.2, 13.2, 1.6, GRV)]
for x0, x1 in ((-5.4, -1.8), (-1.8, 1.8), (1.8, 5.4)):
    HAT['choco'] += tile(x0, 8.6, x1, 12.2, 1.6, 1) + tile(x0, 8.6, x1, 12.2, -1.6, -1)
for x0, x1 in ((-5.4, -1.8), (-1.8, 1.8)):
    HAT['choco'] += tile(x0, 12.2, x1, 15.8, 1.6, 1) + tile(x0, 12.2, x1, 15.8, -1.6, -1)
for sx in (-1, 1):                                                                         # 頭の横の四角
    for y in (0.6, 4.6):
        HAT['choco'] += [B(sx * 4.75, y, -3.4, sx * 5.15, y + 3.4, 2.4, MID), B(sx * 5.15, y + 0.6, -2.8, sx * 5.45, y + 2.8, 1.8, MID),
                         B(sx * 5.45, y + 2.4, -2.8, sx * 5.55, y + 2.8, 1.8, LIT)]
RED, FOIL, FOIL2, GOLD, CRM = '#d02c3a', '#e4e8f0', '#b4bac8', '#f2c53a', '#fff3d6'
BACK['choco'] = [B(-4.35, -0.3, -2.4, 4.35, 6.2, 2.4, RED), B(-4.4, 6.2, -2.45, 4.4, 7.0, 2.45, FOIL2), B(-4.4, -0.9, -2.45, 4.4, -0.3, 2.45, GOLD),
                 B(-3.0, 1.4, 2.4, 3.0, 4.8, 2.65, GOLD), B(-2.5, 1.9, 2.65, 2.5, 4.3, 2.8, CRM), B(-1.7, 2.7, 2.8, 1.7, 3.5, 2.9, DRK)]
for i in range(6):                                                                          # やぶれた銀紙のぎざぎざ
    x = -4.4 + i * 1.47
    h_ = (1.8, 0.9, 1.4, 2.2, 0.8, 1.5)[i]
    for z0, z1 in ((2.1, 2.6), (-2.6, -2.1)):
        BACK['choco'] += [B(x, 7.0, z0, x + 1.47, 7.0 + h_ * 0.55, z1, FOIL), B(x + 0.35, 7.0 + h_ * 0.55, z0, x + 1.1, 7.0 + h_, z1, FOIL)]
HAT['soda'] = [cap(8.8, 10.0, '#5fd0e8', 5.0), B(-3.8, 10.0, -3.8, 3.8, 10.8, 3.8, '#bff1fb'), B(-5.1, 7.9, -5.1, 5.1, 8.8, 5.1, '#2f9fc4'),
               B(1.2, 10.4, -1.0, 2.4, 16.0, 0.2, '#ffffff', -16, (1.8, 10.4, 0)), B(1.2, 12.0, -1.05, 2.4, 13.0, 0.25, '#e8384f', -16, (1.8, 10.4, 0)),
               B(1.2, 14.2, -1.05, 2.4, 15.2, 0.25, '#e8384f', -16, (1.8, 10.4, 0)), B(-3.6, 10.8, -0.4, -1.0, 13.4, 0.4, '#ffd34d', 20, (-2.3, 11.0, 0)),
               B(-2.9, 11.5, 0.4, -1.7, 12.7, 0.55, '#fff2a8', 20, (-2.3, 11.0, 0))]
BACK['soda'] = [B(-2.6, 0.8, -5.6, 2.6, 8.8, -2.3, '#8fe3f5'), B(-2.65, 3.4, -5.65, 2.65, 6.2, -2.25, '#2f9fc4'), B(-1.4, 8.8, -4.9, 1.4, 10.2, -3.0, '#8fe3f5'),
                B(-1.6, 10.2, -5.1, 1.6, 11.2, -2.8, '#e8384f'), B(-1.0, 4.0, -5.9, 1.0, 5.6, -5.65, '#ffffff')]

# ---- Deep Sea
HAT['diver'] = [cap(9.0, 10.4, '#c9902f', 4.2), B(-5.4, -0.4, -5.4, 5.4, 0.9, 5.4, '#c9902f'), B(-5.4, 8.6, -5.4, 5.4, 9.3, 5.4, '#e3b25a'),
                B(-5.4, 0.9, -5.4, 5.4, 8.6, -4.8, '#c9902f'), B(-1.2, 10.4, -1.2, 1.2, 11.8, 1.2, '#8a5e1c')]
HAT['diver'] += LR(lambda sx: B(sx * 4.8, 0.9, -4.8, sx * 5.4, 8.6, 2.0, '#c9902f')) + LR(lambda sx: B(sx * 4.6, 0.9, 4.8, sx * 5.4, 8.6, 5.4, '#e3b25a'))
HAT['diver'] += LR(lambda sx: B(sx * 5.4, 3.0, -1.6, sx * 6.2, 5.6, 1.4, '#8a5e1c'))
BACK['diver'] = LR(lambda sx: B(sx * 0.5, 1.0, -5.0, sx * 3.0, 9.6, -2.4, '#f2c53a')) + LR(lambda sx: B(sx * 1.2, 9.6, -4.2, sx * 2.3, 10.8, -3.1, '#8a5e1c'))
BACK['diver'] += [B(-3.2, 2.4, -5.1, 3.2, 3.4, -2.3, '#5b4326'), B(-3.2, 7.0, -5.1, 3.2, 8.0, -2.3, '#5b4326'), B(-4.2, 1.4, -2.3, 4.2, 2.8, 2.35, '#5b4326'),
                  B(-1.0, 1.2, 2.35, 1.0, 3.0, 2.7, '#e3b25a'), B(-1.8, 5.2, 2.05, 1.8, 8.4, 2.45, '#e3b25a'), B(-1.0, 6.0, 2.45, 1.0, 7.6, 2.6, '#8fe3f5')]
HAT['jelly'] = [cap(8.4, 10.6, '#d79bf0', 5.6), B(-4.6, 10.6, -4.6, 4.6, 12.2, 4.6, '#e3b4f7'), B(-3.0, 12.2, -3.0, 3.0, 13.2, 3.0, '#f1d6fc'),
                B(-3.4, 10.7, 4.6, -1.8, 11.9, 4.8, '#ffffff'), B(-5.65, 8.0, -5.65, 5.65, 8.5, 5.65, '#b56fd8')]
for i, (x, z, d) in enumerate([(-5.2, 4.7, 5.0), (5.2, 4.7, 5.6), (-5.2, 1.4, 8.0), (-5.2, -2.4, 6.0),
                               (5.2, 1.4, 7.0), (5.2, -2.4, 8.6), (-3.2, -5.2, 7.4), (0.0, -5.3, 9.0), (3.2, -5.2, 6.6)]):
    for k in range(int(d // 1.6) + 1):
        HAT['jelly'].append(B(x - 0.35 + (0.3 if k % 2 else -0.1), 8.4 - 1.6 * (k + 1), z - 0.3, x + 0.35 + (0.3 if k % 2 else -0.1), 8.4 - 1.6 * k, z + 0.3, '#e3b4f7' if k % 2 else '#b56fd8'))
BACK['jelly'] = [B(-4.5, 9.6, -2.5, 4.5, 11.2, 2.5, '#e3b4f7'), B(-0.9, 7.8, 2.1, 0.9, 9.6, 2.7, '#8fe3f5')]
HAT['octo'] = [cap(8.4, 11.0, '#f0743e', 5.2), B(-4.2, 11.0, -4.2, 4.2, 13.0, 4.2, '#f0743e'), B(-2.8, 13.0, -2.8, 2.8, 14.0, 2.8, '#ff9a5c')]
HAT['octo'] += LR(lambda sx: B(sx * 2.0 - 0.8, 9.4, 5.2, sx * 2.0 + 0.8, 11.6, 5.5, '#ffffff')) + LR(lambda sx: B(sx * 2.0 - 0.45, 9.6, 5.5, sx * 2.0 + 0.45, 10.8, 5.65, '#23160f'))
for sx in (-1, 1):
    for z in (-3.2, 0.4):
        HAT['octo'] += [B(sx * 5.0, 5.6, z, sx * 6.0, 9.0, z + 1.4, '#f0743e'), B(sx * 5.4, 3.0, z + 0.1, sx * 6.4, 5.8, z + 1.3, '#d85a28'),
                        B(sx * 6.0, 2.6, z + 0.2, sx * 7.4, 3.6, z + 1.2, '#f0743e')]
BACK['octo'] = []
for sx in (-1, 1):
    BACK['octo'] += [B(sx * 1.0, 5.0, -3.4, sx * 3.6, 7.0, -2.2, '#f0743e'), B(sx * 3.6, 6.2, -3.4, sx * 5.8, 8.0, -2.3, '#d85a28'),
                     B(sx * 5.0, 8.0, -3.4, sx * 6.2, 10.4, -2.3, '#f0743e'), B(sx * 1.4, 1.0, -3.3, sx * 3.0, 5.0, -2.2, '#d85a28'),
                     B(sx * 3.0, 0.0, -3.3, sx * 4.8, 1.4, -2.3, '#f0743e')]
HAT['lantern'] = [cap(8.5, 10.6, '#24466b', 5.1), B(-3.4, 10.6, -3.4, 3.4, 11.6, 3.4, '#2f5a85'), B(-0.4, 11.6, -0.4, 0.4, 15.6, 0.4, '#5f86ad'),
                  B(-0.4, 14.8, 0.4, 0.4, 15.6, 5.6, '#5f86ad'), B(-0.4, 13.2, 4.8, 0.4, 14.8, 5.6, '#5f86ad'), B(-1.3, 10.9, 4.3, 1.3, 13.3, 6.5, '#fff27a'),
                  B(-0.7, 11.5, 6.5, 0.7, 12.7, 6.8, '#ffffff')]
HAT['lantern'] += [B(x, 8.5 - 1.3, 5.05, x + 0.9, 8.6, 5.35, '#eef6ff') for x in (-4.4, -2.6, -0.8, 1.0, 2.8)]
HAT['lantern'] += LR(lambda sx: B(sx * 5.1, 9.0, 1.0, sx * 5.35, 10.3, 2.6, '#fff27a'))
BACK['lantern'] = [B(-0.5, 2.0, -5.2, 0.5, 10.0, -2.1, '#2f5a85'), B(-0.45, 4.0, -6.4, 0.45, 8.0, -5.2, '#5f86ad'), B(-4.4, 9.0, -2.4, 4.4, 11.2, 2.4, '#2f5a85'),
                   B(-1.0, 7.2, 2.1, 1.0, 9.0, 2.6, '#fff27a')]

# ---- Samurai(昔の日本)
HAT['musha'] = [cap(8.2, 10.6, '#7d1f24', 5.2), B(-4.2, 10.6, -4.2, 4.2, 11.9, 4.2, '#8f262c'), B(-2.6, 11.9, -2.6, 2.6, 12.8, 2.6, '#7d1f24'),
                B(-6.4, 6.6, -6.2, 6.4, 7.8, -4.6, '#5e161b'), B(-6.9, 5.4, -6.6, 6.9, 6.6, -4.8, '#7d1f24'), B(-5.6, 8.2, 4.6, 5.6, 9.2, 6.4, '#2a1d1d'),
                B(-1.0, 9.4, 5.3, 1.0, 11.4, 5.9, '#e3b23c')]
HAT['musha'] += LR(lambda sx: B(sx * 0.8, 10.6, 5.3, sx * 2.0, 16.4, 5.9, '#e3b23c', -sx * 30, (sx * 1.0, 10.8, 5.6)))
HAT['musha'] += LR(lambda sx: B(sx * 5.0, 3.6, -5.2, sx * 6.2, 8.4, 0.5, '#5e161b')) + LR(lambda sx: B(sx * 5.2, 2.2, -5.4, sx * 6.6, 3.6, 0.2, '#7d1f24'))
BACK['musha'] = []
for sx in (-1, 1):
    BACK['musha'] += [B(sx * 4.2, 7.0 - k * 1.7, -2.9, sx * (7.6 + k * 0.15), 8.5 - k * 1.7, 2.9, ('#7d1f24', '#5e161b')[k % 2]) for k in range(3)]
    BACK['musha'] += [B(sx * 4.0, 8.5, -2.9, sx * 7.4, 11.6, 2.9, '#8f262c')]
BACK['musha'] += [B(-4.3, 1.2, -2.5, 4.3, 2.6, 2.5, '#e3b23c'), B(-0.55, -4.0, -3.9, 0.55, 8.0, -2.8, '#1d1a22', 55, (0, 3.0, 0)),
                  B(-0.7, 8.0, -4.0, 0.7, 12.0, -2.7, '#e3b23c', 55, (0, 3.0, 0))]
HAT['ronin'] = [cap(7.8, 8.6, '#c9a867', 8.4), cap(8.6, 9.5, '#bb9856', 6.6), cap(9.5, 10.4, '#c9a867', 4.8), cap(10.4, 11.3, '#bb9856', 2.8),
                cap(11.3, 12.0, '#8a6d3a', 1.0)]
BACK['ronin'] = [B(-0.55, -3.0, -3.7, 0.55, 8.0, -2.6, '#2b2d3d', 58, (0, 4.0, 0)), B(-0.7, 8.0, -3.8, 0.7, 12.0, -2.5, '#6b1f2a', 58, (0, 4.0, 0)),
                 B(-1.4, 7.6, -3.9, 1.4, 8.3, -2.4, '#d9b45a', 58, (0, 4.0, 0)), B(-4.2, 1.6, -2.3, 4.2, 3.2, 2.35, '#6b1f2a'), B(1.6, -2.0, 2.3, 3.0, 2.0, 2.75, '#6b1f2a')]
HAT['tomoe'] = [B(-5.0, 6.6, -5.0, 5.0, 7.6, 5.05, '#f4f1ea'), B(-0.9, 6.6, 5.05, 0.9, 7.6, 5.25, '#c8323c'), B(-1.4, 7.8, -6.8, 1.4, 11.0, -4.6, '#c8323c'),
                B(-1.6, 4.0, -8.4, 1.6, 10.0, -6.2, '#17131c'), B(-1.3, -1.0, -8.8, 1.3, 4.2, -6.6, '#17131c'), B(-0.9, -5.0, -8.6, 0.9, -0.8, -6.8, '#231d2b'),
                B(0.6, 1.0, -6.0, 1.6, 7.2, -5.2, '#f4f1ea', 20, (1.1, 7.2, 0))]
BACK['tomoe'] = [B(-0.4, -8.0, -3.8, 0.4, 14.0, -3.0, '#6a4526', -28, (0, 4.0, 0)), B(-0.9, 14.0, -3.9, 0.9, 15.0, -2.9, '#e3b23c', -28, (0, 4.0, 0)),
                 B(-0.7, 15.0, -3.8, 0.9, 19.6, -3.0, '#d8dde6', -28, (0, 4.0, 0)), B(-4.4, 8.6, -2.6, -1.6, 11.5, 2.7, '#c8323c'), B(-4.2, 1.4, -2.35, 4.2, 3.4, 2.4, '#f4f1ea')]
HAT['kage'] = [cap(8.9, 9.7, '#20232e', 4.95), B(-5.05, 6.4, -5.05, 5.05, 8.2, 5.05, '#3a2a6e'), B(-2.2, 6.5, 5.05, 2.2, 8.1, 5.35, '#c3c9d6'),
               B(-0.4, 7.0, 5.35, 0.4, 7.6, 5.45, '#4a4f60'), B(-4.75, -0.3, 3.0, 4.75, 2.1, 5.05, '#20232e'),
               B(1.2, 2.0, -5.8, 2.4, 7.2, -5.1, '#3a2a6e', 22, (1.8, 7.2, 0)), B(-0.6, 1.0, -5.9, 0.6, 7.0, -5.15, '#2c2054', -12, (0, 7.0, 0))]
BACK['kage'] = [B(-0.55, -1.0, -3.6, 0.55, 13.0, -2.4, '#4a4f60', -34, (0, 6.0, 0)), B(-0.7, 13.0, -3.7, 0.7, 16.2, -2.3, '#6b1f2a', -34, (0, 6.0, 0)),
                B(-1.4, 12.6, -3.8, 1.4, 13.3, -2.2, '#d9b45a', -34, (0, 6.0, 0)), B(-4.5, 9.4, -2.5, 4.5, 11.4, 2.5, '#3a2a6e'),
                B(-4.15, 1.2, -2.25, 4.15, 2.6, 2.3, '#3a2a6e')]

# ---------------------------------------------------------------- キャラの定義(肌だけ公式。目・眉・髪・服・ズボン・靴は新しく描く)
def C(key, name, skin, hair, eyes, top, legs, shoes):
    return dict(key=key, name=name, skin=skin, hair=hair, eyes=eyes, top=top, legs=legs, shoes=shoes)


def H(col, light, fringe, side=3.0, back=1.0, brow=None):
    return dict(col=col, light=light, fringe=fringe, side=side, back=back, brow=brow or col)


CH = [
    C('mille', 'Mille', 'skin_0_12', H('#b5703f', '#dd9a5e', 'swoop', 1.0, -2.5), ('basic', '#8a4a24'),
      ('chef', '#fff4ee', '#f08aa8', '#c9607f'), ('solid', '#6e4334', '#f08aa8'), ('#f08aa8', '#fff4ee')),
    C('berry', 'Berry', 'skin_0_20', H('#e04a63', '#ff8c9c', 'bangs', -3.5, -5.5, '#a8283f'), ('center', '#3c8844'),
      ('dots', '#e8384f', '#ffe9a0', '#4fae45'), ('stripe', '#fff2e6', '#f2a6b3'), ('#3f9438', '#ffe9a0')),
    C('choco', 'Choco', 'choco', None, ('basic', '#3a1c0c'),
      ('wrapper', '#d8323c', '#d9dde6', '#f2c53a'), None, ('#d9dde6', '#b9bdc9')),
    C('soda', 'Fizz', 'skin_0_3', H('#2fc4e0', '#a8f0fa', 'spikes', 4.0, 2.5, '#14708a'), ('basic', '#1f9fc4'),
      ('jersey', '#8fe3f5', '#ffffff', '#e8384f'), ('stripe', '#257f9e', '#ffffff'), ('#ffffff', '#e8384f')),
    C('diver', 'Bosun', 'skin_0_14', H('#8a8f99', '#c4c9d2', 'short', 4.5, 3.5), ('low', '#3a6ea5'),
      ('suit', '#6f7d52', '#e3b25a', '#5b4326'), ('solid', '#5d6a44', '#e3b25a'), ('#5b4326', '#e3b25a')),
    C('jelly', 'Luma', 'skin_0_22', H('#b9a6f5', '#e8defd', 'bangs', -4.5, -6.2, '#7e68c8'), ('center', '#27b8cc'),
      ('waves', '#9a54c0', '#e3b4f7', '#8fe3f5'), ('waves', '#6a3f94', '#b56fd8'), ('#e3b4f7', '#8fe3f5')),
    C('octo', 'Inky', 'skin_0_0', H('#23306b', '#4c63b8', 'swoop', -1.0, -1.5), ('basic', '#c25a24'),
      ('sailor', '#2f5a85', '#ffffff', '#f0743e'), ('solid', '#23334a', '#f0743e'), ('#f0743e', '#ffffff')),
    C('lantern', 'Abyss', 'skin_0_13', H('#0f2a33', '#2f6f7a', 'split', -2.0, -4.0, '#0f2a33'), ('low', '#d9a81c'),
      ('scales', '#1c2c46', '#2f4d73', '#fff27a'), ('scales', '#152236', '#22395a'), ('#152236', '#fff27a')),
    C('musha', 'Musha', 'skin_0_12', H('#1b1620', '#453a52', 'short', 3.0, 0.5), ('basic', '#6b3418'),
      ('armor', '#7d1f24', '#e3b23c', '#2a1d1d'), ('plates', '#5e161b', '#e3b23c'), ('#2a1d1d', '#e3b23c')),
    C('tomoe', 'Tomoe', 'skin_0_20', H('#17131c', '#4a4058', 'split', -4.0, -5.0), ('center', '#a8283c'),
      ('kimono', '#f4f1ea', '#c8323c', '#e3b23c'), ('hakama', '#a8222f', '#7d1822'), ('#f4f1ea', '#c8323c')),
    C('kage', 'Kage', 'skin_0_12', H('#1b1620', '#2f2838', 'short', 3.0, 0.5), ('low', '#4a3a7a'),
      ('ninja', '#262a38', '#3a2a6e', '#c3c9d6'), ('solid', '#1c1f2a', '#3a2a6e'), ('#14161f', '#3a2a6e')),
    C('ronin', 'Ronin', 'skin_0_14', H('#2b1f1a', '#5e463a', 'ragged', 0.5, -3.0), ('low', '#4a4a52'),
      ('haori', '#3d4a63', '#e9e2cf', '#6b1f2a'), ('hakama', '#2b2d3d', '#1e2030'), ('#5b4326', '#c9a867')),
]

OFFICIAL_FACE = {'mille': ('eyes_0_3', 'eyebrows_1_2'), 'berry': ('eyes_2_1', 'eyebrows_2_0'), 'choco': ('eyes_5_4', 'eyebrows_none'),
                 'soda': ('eyes_0_0', 'eyebrows_2_2'), 'musha': ('eyes_0_3', 'eyebrows_3_2'), 'tomoe': ('eyes_0_3', 'eyebrows_2_0'),
                 'kage': ('eyes_0_0', 'eyebrows_3_0'), 'ronin': ('eyes_5_4', 'eyebrows_3_2')}

ATT, ATTEX = {}, {}


def build(aid, boxes, dest, node):
    if not boxes:
        return
    cols = sorted({b[6] for b in boxes})
    pal = Pal({c: c for c in cols})
    m = Mesh(pal)
    for x0, y0, z0, x1, y1, z1, c, rz, piv in boxes:
        lo = (min(x0, x1), min(y0, y1), min(z0, z1))
        hi = (max(x0, x1), max(y0, y1), max(z0, z1))
        if rz:
            m.box(lo, hi, c, xf=rot('z', rz, piv=piv))
        else:
            m.box(lo, hi, c)
    ATT[aid] = {'parts': [{'dest': dest, 'node': node, 'texName': aid + '_tex', 'pos': [round(v, 5) for v in m.pos], 'uv': [round(v, 5) for v in m.uv], 'idx': m.idx}]}
    ATTEX[aid + '_tex'] = pal.png()


for c in CH:
    build('hat_pk_' + c['key'], HAT[c['key']], 'Head', 'HeadMesh')
    build('back_pk_' + c['key'], BACK[c['key']], 'TorsoNode', 'BodyMesh_back')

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
        return shade(base, 0.9 if y < h['back'] + 1.2 else 1.0)
    return fn


# ---- 目と眉: 公式と同じ作り(白と、上が色・下が黒の四角だけ)
def eye_img(style, col):
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    def box(x0, y0, x1, y1, c):
        img.paste(Image.new('RGBA', (x1 - x0, y1 - y0), hexrgb(c) + (255,)), (x0, y0))
    W, K = '#ffffff', '#000000'
    if style == 'basic':                     # 公式 eyes_0 と同じ並び
        box(49, 2, 55, 7, col); box(49, 7, 55, 12, K); box(55, 2, 61, 12, W)
    elif style == 'center':                  # 白・瞳・白
        box(49, 2, 61, 10, W); box(53, 2, 57, 6, col); box(53, 6, 57, 10, K)
    else:                                    # low: 背の低い目
        box(49, 4, 55, 7, col); box(49, 7, 55, 10, K); box(55, 4, 61, 10, W)
    return img


def brow_img(col):
    img = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    for y in (2, 6):                          # 左右の眉は、公式と同じ 2 行に分かれている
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
PRESETS = {}
for c in CH:
    k, h, (es, ec) = c['key'], c['hair'], c['eyes']
    if c['skin'] == 'choco':
        put('skin_pk_choco', paint(['HeadMesh', 'BodyMesh'] + ARMS + LEGS, choco_fn))
    else:
        assert c['skin'] in CELLS
    if h:
        put('head_pk_' + k, paint(['HeadMesh_1'], hair_fn(h)))
        if k not in OFFICIAL_FACE:
            put('eyebrows_pk_' + k, brow_img(h['brow']))
    if k not in OFFICIAL_FACE:
        put('eyes_pk_' + k, eye_img(es, ec))
    put('body_pk_' + k, paint(['BodyMesh'] + ARMS, top_fn(*c['top'])))
    if c['legs']:
        put('legs_pk_' + k, paint(['BodyMesh'] + LEGS, legs_fn(*c['legs'])))
    put('shoes_pk_' + k, paint(LEGS, shoes_fn(*c['shoes'], k in ('diver', 'musha', 'octo', 'ronin', 'kage'))))
    PRESETS['pk_' + k] = {'skin': 'skin_pk_choco' if c['skin'] == 'choco' else c['skin'], 'head': 'head_pk_' + k if h else 'head_none', 'eyebrows': 'eyebrows_pk_' + k if h else 'eyebrows_none', 'eyes': 'eyes_pk_' + k,
                          'hat': 'hat_pk_' + k, 'back': 'back_pk_' + k if 'back_pk_' + k in ATT else 'back_none',
                          'body': 'body_pk_' + k, 'legs': 'legs_pk_' + k if c['legs'] else 'legs_none', 'shoes': 'shoes_pk_' + k}
for k, (eid, bid) in OFFICIAL_FACE.items():
    assert eid in CELLS and (bid in CELLS or bid.endswith('_none')), (k, eid, bid)
    PRESETS['pk_' + k].update(eyes=eid, eyebrows=bid)


# ---- 部品サムネ用の灰色の人形(公式の見本に合わせて、頭だけ・手だけ・足だけ)
def grey_head(name, n, x, y, z, i, j, w, h):
    if n == (2, 1) and 5.25 <= y < 6.75:
        return '#a9acb2'                      # 額の段
    if n == (2, 1) and y < 2.4 and abs(x) > 2.2:
        return '#c0c3c8'                      # ほお
    if n == (1, 1):
        return '#c0c3c8' if abs(x) < 2.4 and abs(z) < 2.4 else '#b7babf'
    return '#b4b7bd'


put('skin_pk_greyhead', paint(['HeadMesh'], grey_head))
put('skin_pk_greyhands', paint(['ArmLeftMesh', 'ArmRightMesh_1'], lambda *a: '#b4b7bd'))
put('skin_pk_greyfeet', paint(['LegLeftMesh_2', 'LegRightMesh'], lambda *a: '#b4b7bd'))
mask = paint(['HeadMesh'], lambda *a: '#ffffff').getchannel('A')
for k, sk in (('mille', 'skin_0_12'), ('diver', 'skin_0_14'), ('musha', 'skin_0_12')):
    x, y = CELLS[sk]
    img = atl.crop((x * 64, y * 64, x * 64 + 64, y * 64 + 64))
    img.putalpha(Image.composite(img.getchannel('A'), Image.new('L', (64, 64), 0), mask))
    put('skin_pk_head_' + k, img)
buf = io.BytesIO()
atl.save(buf, 'PNG', optimize=True)
s = s.replace(ATLAS_RE.group(1), base64.b64encode(buf.getvalue()).decode(), 1)
s = s.replace('"CELLS":{', '"CELLS":{' + ','.join('"%s":%s' % (k, json.dumps(v)) for k, v in NEW.items()) + ',', 1)

# ---- ランクの見本ボタン
base = {'skin': 'skin_0_12', 'head': 'head_2_2', 'eyebrows': 'eyebrows_3_2', 'eyes': 'eyes_0_0'}
rank = lambda hat, back, n, **kw: dict(base, hat=hat, back=back, body='body_' + n, legs='legs_' + n, shoes='shoes_' + n, cape='cape_' + n, pet='pet_' + n, aura='aura_' + n, **kw)
RANKPRE = {'ultraRank': rank('hat_ultra_crown', 'back_ultra_wings', 'ultra'),
           'megaRank': rank('hat_mega_ears', 'back_mega_egg', 'mega'),
           'gomiRank': rank('hat_lose_crown', 'back_lose_bag', 'lose', **{}),
           'hatchling': dict(base, hat='hat_hatch', back='back_none', body='body_hatch', legs='legs_hatch', shoes='shoes_hatch')}
RANKPRE['gomiRank'].update(head='head_gomi', eyebrows='eyebrows_none', eyes='eyes_none')
PRESETS = {**RANKPRE, **PRESETS}
a = 'const attachBufs={},attachTexes={},attachImg={};'
assert s.count(a) == 1
s = s.replace(a, 'Object.assign(MODEL_DATA.ATTACHTEX,' + json.dumps(ATTEX) + ');Object.assign(ATTACH,' + json.dumps(ATT) + ');Object.assign(MODEL_DATA.PRESETS,' + json.dumps(PRESETS) + ');  /* オリジナル3パックと見本 */\n' + a)

# ---- パックのエモート
def tr(d):
    return {str(k): v for k, v in d.items()}


def emo(name, length, bones):
    return {'name': name, 'anim': {'loop': True, 'animation_length': length, 'bones': {b: {'rotation': tr(v)} for b, v in bones.items()}}}


PEMO = {
    'jellyFloat': emo('Jellyfish Float', 2.0, {
        'LeftArm': {0.0: [10, 0, 40], 0.5: [10, 0, 110], 1.0: [10, 0, 40], 1.5: [10, 0, 110], 2.0: [10, 0, 40]},
        'RightArm': {0.0: [10, 0, -40], 0.5: [10, 0, -110], 1.0: [10, 0, -40], 1.5: [10, 0, -110], 2.0: [10, 0, -40]},
        'LeftLeg': {0.0: [0, 0, 6], 0.5: [14, 0, 18], 1.0: [0, 0, 6], 1.5: [-14, 0, 18], 2.0: [0, 0, 6]},
        'RightLeg': {0.0: [0, 0, -6], 0.5: [-14, 0, -18], 1.0: [0, 0, -6], 1.5: [14, 0, -18], 2.0: [0, 0, -6]},
        'TorsoNode': {0.0: [0, 0, -8], 1.0: [0, 0, 8], 2.0: [0, 0, -8]},
        'Head': {0.0: [0, 0, 10], 1.0: [0, 0, -10], 2.0: [0, 0, 10]}}),
    'katanaSlash': emo('Katana Slash', 1.6, {
        'TorsoNode': {0.0: [0, -24, 0], 0.5: [-4, -30, 0], 0.75: [14, 28, 0], 1.2: [14, 28, 0], 1.6: [0, -24, 0]},
        'RightArm': {0.0: [120, 0, 26], 0.5: [165, 0, 34], 0.75: [40, 0, -34], 1.2: [40, 0, -34], 1.6: [120, 0, 26]},
        'LeftArm': {0.0: [110, 0, 18], 0.5: [150, 0, 24], 0.75: [30, 0, -10], 1.2: [30, 0, -10], 1.6: [110, 0, 18]},
        'LeftLeg': {0.0: [-24, 0, 6], 0.75: [-38, 0, 8], 1.6: [-24, 0, 6]},
        'RightLeg': {0.0: [24, 0, -6], 0.75: [36, 0, -8], 1.6: [24, 0, -6]}}),
    'ninjaSign': emo('Ninja Sign', 1.8, {
        'RightArm': {0.0: [70, 0, 34], 0.4: [88, 0, 40], 0.9: [70, 0, 34], 1.3: [88, 0, 40], 1.8: [70, 0, 34]},
        'LeftArm': {0.0: [70, 0, -34], 0.4: [58, 0, -40], 0.9: [70, 0, -34], 1.3: [58, 0, -40], 1.8: [70, 0, -34]},
        'Head': {0.0: [8, 0, 0], 0.9: [12, 0, 0], 1.8: [8, 0, 0]},
        'LeftLeg': {0.0: [0, 0, 18], 1.8: [0, 0, 18]},
        'RightLeg': {0.0: [0, 0, -18], 1.8: [0, 0, -18]}}),
}
a = 'const EMOTES={'
assert s.count(a) == 1
s = s.replace(a, a + ','.join('%s:%s' % (json.dumps(k), json.dumps(v)) for k, v in PEMO.items()) + ',')

# ---- エモートの日本語名
a = "jesterDance:'道化のダンス',shiver:'ふるえる',snowAngel:'スノーエンジェル'};"
assert s.count(a) == 1
s = s.replace(a, a[:-2] + ",\n  dragonRoar:'ドラゴンの咆哮',dragonFire:'ファイアブレス',dragonClaw:'爪の一撃',bunnyHop:'バニーホップ',eggToss:'エッグトス',eggWobble:'エッグウォブル',\n  jellyFloat:'クラゲただよい',katanaSlash:'居合斬り',ninjaSign:'忍者の印',poopSquat:'ふんばりポーズ',smellFan:'くさい!',faintFlop:'気絶'};")
s = s.replace('Ultra + Mega + Hatchling + Emotes', 'Ultra + Mega + Gomi + Hatchling + 3 Packs + Emotes')
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('packs ok', len(CH), 'cells', len(NEW))
json.dump({'chars': [[c['key'], c['name']] for c in CH], 'presets': PRESETS}, open(os.path.join(HERE, 'packs.json'), 'w'))
