# UltraPass 用の部品を、UltraRank のビューア(../ultrarank-preview/skinviewer_ultra.html)に足して skinviewer_ultrapass.html を作る。
#   エモート 3つ  … dragonRoar(ドラゴンの咆哮)/ dragonFire(ファイアブレス)/ dragonClaw(爪の一撃)  → 公式の EMOTES と同じ形(骨ごとの回転キーフレーム)
#   無料の「ハッチリング」の服 4つ … hat_hatch(帽子)/ body_hatch / legs_hatch / shoes_hatch(公式の既存セルの塗り替え。緑)
import base64, io, json, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'megarank-preview'))
from partslib import Pal, Mesh, rot, hexrgb

SRC = os.path.join(HERE, '..', 'ultrarank-preview', 'skinviewer_ultra.html')
OUT = os.path.join(HERE, 'skinviewer_ultrapass.html')
s = open(SRC, encoding='utf-8').read()

# ---------------------------------------------------------------- 帽子: ハッチリング(ドラゴンの赤ちゃん)フード
HP = {'green': '#2f9e5a', 'dark': '#1b5e36', 'cream': '#f2e6a8', 'light': '#8be0a0', 'orange': '#e08a2e'}
hp = Pal(HP)
hat = Mesh(hp)
hat.box((-4.5, 6.2, -4.5), (4.5, 9.0, 4.5), 'green')                                   # 頭の上のフード
hat.box((-4.6, 6.2, -4.6), (4.6, 7.0, 4.6), 'dark')                                    # ふち
hat.box((-4.5, 6.2, 3.6), (4.5, 8.2, 4.7), 'green')
for sx in (-1, 1):
    xf = rot('z', -sx * 12, piv=(sx * 2.6, 9.0, 0))
    hat.box((sx * 2.6 - 0.9, 9.0, -0.9), (sx * 2.6 + 0.9, 12.0, 0.9), 'cream', xf=xf)    # 角
    hat.box((sx * 2.6 - 0.9, 11.2, -0.9), (sx * 2.6 + 0.9, 12.0, 0.9), 'orange', xf=xf)
for k, z in enumerate((-2.6, 0.0, 2.6)):                                               # 背びれ
    hat.box((-0.5, 9.0, z - 0.8), (0.5, 10.6 - abs(z) * 0.2, z + 0.8), 'light')


def attach(mesh, pal_, dest, node, texname):
    return {'parts': [{'dest': dest, 'node': node, 'texName': texname, 'pos': [round(v, 5) for v in mesh.pos], 'uv': [round(v, 5) for v in mesh.uv], 'idx': mesh.idx}]}, {texname: pal_.png()}


ha, ht = attach(hat, hp, 'Head', 'HeadMesh', 'hat_hatch_tex')
ATT = {'hat_hatch': ha}
ATTEX = dict(ht)

# ---------------------------------------------------------------- 服: 公式の既存セルを緑に塗り替えて、アトラスの空きセルへ
ATLAS_RE = re.search(r'ATLAS_B64="([^"]+)"', s)
atl = Image.open(io.BytesIO(base64.b64decode(ATLAS_RE.group(1)))).convert('RGBA')
ci = s.index('"CELLS":')
CELLS, _ = json.JSONDecoder().raw_decode(s[ci + 8:])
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


def recolour(base, order):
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
    return blk


GREEN = ['#2f9e5a', '#1b5e36', '#f2e6a8', '#fff6cf', '#8be0a0', '#e08a2e']
NEW = {}
for newid, base, order in [('body_hatch', 'body_4_4', GREEN), ('legs_hatch', 'legs_0_1', GREEN),
                           ('shoes_hatch', 'shoes_9_2', ['#1b5e36', '#f2e6a8', '#8be0a0', '#fff6cf', '#e08a2e', '#2f9e5a'])]:
    blk = recolour(base, order)
    cell = free_cells(1)[0]
    used.add(cell)
    atl.paste(blk, (cell[0] * 64, cell[1] * 64))
    NEW[newid] = list(cell)
buf = io.BytesIO()
atl.save(buf, 'PNG', optimize=True)
s = s.replace(ATLAS_RE.group(1), base64.b64encode(buf.getvalue()).decode(), 1)
s = s.replace('"CELLS":{', '"CELLS":{' + ','.join('"%s":%s' % (k, json.dumps(v)) for k, v in NEW.items()) + ',', 1)
a = 'const attachBufs={},attachTexes={},attachImg={};'
assert s.count(a) == 1
s = s.replace(a, 'Object.assign(MODEL_DATA.ATTACHTEX,' + json.dumps(ATTEX) + ');Object.assign(ATTACH,' + json.dumps(ATT) + ');  /* UltraPass: ハッチリングの帽子 */\n' + a)

# ---------------------------------------------------------------- エモート(公式と同じ形式。角度は度。arm の x が +90 で前、+180 で真上)
L = 'linear'


def tr(d):
    return {str(k): v for k, v in d.items()}


EMO = {
    # ドラゴンの咆哮: のけぞって両腕を上げ、爪を広げてふるわせる
    'dragonRoar': {'name': 'Dragon Roar', 'anim': {'loop': True, 'animation_length': 1.6, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [0, 0, 0], 0.4: [-14, 0, 0], 0.6: [-16, 0, 0], 1.0: [-14, 0, 0], 1.6: [0, 0, 0]})},
        'Head': {'rotation': tr({0.0: [0, 0, 0], 0.4: [-38, 0, 0], 0.5: [-42, 0, 2], 0.6: [-38, 0, -2], 0.7: [-42, 0, 2], 0.8: [-38, 0, -2], 1.0: [-40, 0, 0], 1.6: [0, 0, 0]})},
        'LeftArm': {'rotation': tr({0.0: [0, 0, 0], 0.4: [130, 0, -38], 0.55: [135, 0, -42], 0.7: [130, 0, -38], 0.85: [135, 0, -42], 1.0: [130, 0, -38], 1.6: [0, 0, 0]})},
        'RightArm': {'rotation': tr({0.0: [0, 0, 0], 0.4: [130, 0, 38], 0.55: [135, 0, 42], 0.7: [130, 0, 38], 0.85: [135, 0, 42], 1.0: [130, 0, 38], 1.6: [0, 0, 0]})},
        'LeftLeg': {'rotation': tr({0.0: [0, 0, 0], 0.4: [8, 0, -8], 1.0: [8, 0, -8], 1.6: [0, 0, 0]})},
        'RightLeg': {'rotation': tr({0.0: [0, 0, 0], 0.4: [-8, 0, 8], 1.0: [-8, 0, 8], 1.6: [0, 0, 0]})},
    }}},
    # ファイアブレス: 大きく息を吸って(のけぞり)、前へ吐く(前かがみ、両腕を前へ)
    'dragonFire': {'name': 'Fire Breath', 'anim': {'loop': True, 'animation_length': 2.0, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-16, 0, 0], 0.9: [-16, 0, 0], 1.1: [22, 0, 0], 1.6: [22, 0, 0], 2.0: [0, 0, 0]})},
        'Head': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-30, 0, 0], 0.9: [-30, 0, 0], 1.1: [10, 0, 0], 1.6: [10, 0, 0], 2.0: [0, 0, 0]})},
        'LeftArm': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-35, 0, -14], 0.9: [-35, 0, -14], 1.1: [95, 0, -8], 1.6: [95, 0, -8], 2.0: [0, 0, 0]})},
        'RightArm': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-35, 0, 14], 0.9: [-35, 0, 14], 1.1: [95, 0, 8], 1.6: [95, 0, 8], 2.0: [0, 0, 0]})},
    }}},
    # 爪の一撃: 左右の腕を交互に振り下ろす
    'dragonClaw': {'name': 'Claw Swipe', 'anim': {'loop': True, 'animation_length': 1.0, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [0, -10, 0], 0.5: [0, 10, 0], 1.0: [0, -10, 0]})},
        'LeftArm': {'rotation': tr({0.0: [165, 0, -25], 0.25: [60, 0, 15], 0.5: [165, 0, -25], 1.0: [165, 0, -25]})},
        'RightArm': {'rotation': tr({0.0: [60, 0, -15], 0.5: [165, 0, 25], 0.75: [60, 0, -15], 1.0: [60, 0, -15]})},
        'LeftLeg': {'rotation': tr({0.0: [0, 0, -6], 1.0: [0, 0, -6]})},
        'RightLeg': {'rotation': tr({0.0: [0, 0, 6], 1.0: [0, 0, 6]})},
    }}},
}
a = 'const EMOTES={'
assert s.count(a) == 1
s = s.replace(a, a + ','.join('%s:%s' % (json.dumps(k), json.dumps(v)) for k, v in EMO.items()) + ',')
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s), NEW)
