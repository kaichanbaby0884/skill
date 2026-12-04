# 二次創作「LoseRank」(イースター × 赤)の新しい部品を作って、複製ビューア(skinviewer_lose.html)に足す。元は renders/skinviewer_base.html。
#   ・pet_mega         … ペット「イースターバニー」(赤い体・ピンクの耳・クリームのしっぽ)
#   ・aura_mega        … オーラ「エッグコンフェッティ」(小さな卵が舞い上がる)
#   ・hat_mega_ears    … うさ耳のカチューシャ  ・back_mega_egg … 背中の大きなイースターエッグ
#   ・body_mega / legs_mega / shoes_mega … 赤とクリームの服(公式の既存セルを塗り替え)  ・cape_mega … 赤いマント
#   ・ネームタグのランク MEGA
import base64, colorsys, io, json, math, os, re
from PIL import Image
from partslib import Pal, Mesh, rot, hexrgb

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'renders', 'skinviewer_base.html')
OUT = os.path.join(HERE, 'skinviewer_lose.html')
s = open(SRC, encoding='utf-8').read()


import random
# ---------------------------------------------------------------- 二次創作「LoseRank」(P2Lose = 払うほど損する。値段だけ高くて、見た目はゴミ)
#   pet_lose(うんこのペット+ハエ)/ hat_lose_crown(曲がった段ボールの王冠+よだれ・鼻水)/ back_lose_bag(ゴミ袋)/ body・legs・shoes_lose(ボロ服。穴あき)/ aura_lose(くさい煙とハエ)/ cape_lose / ランク LOSE
BN = {'brown': '#6b4a2a', 'brown2': '#8a6236', 'dark': '#3a2614', 'tan': '#b58a52', 'green': '#8fae2e', 'white': '#ffffff', 'black': '#121212',
      'red': '#b8322a', 'yellow': '#d8c640'}
pal = Pal(BN)


def M():
    return Mesh(pal)


body = M()
body.box((-4.4, -0.6, -4.4), (4.4, 2.2, 4.4), 'brown').box((-4.6, -0.6, -4.6), (4.6, 0.4, 4.6), 'dark')
body.box((-3.4, 2.2, -3.4), (3.4, 4.4, 3.4), 'brown2').box((-2.4, 4.4, -2.4), (2.4, 6.4, 2.4), 'brown')
body.box((-1.2, 6.4, -1.2), (1.2, 7.8, 1.2), 'brown2').box((-0.5, 7.8, -0.5), (1.4, 8.6, 0.9), 'brown')
for sx in (-1, 1):
    body.box((sx * 1.4 - 1.0, 2.3, 3.3), (sx * 1.4 + 1.0, 4.3, 3.6), 'white')
body.box((-1.6, 2.8, 3.55), (-0.9, 3.7, 3.85), 'black').box((0.9, 2.5, 3.55), (1.6, 3.4, 3.85), 'black')
body.box((-2.2, 0.3, 4.4), (2.2, 0.9, 4.7), 'black')
body.box((-2.2, 0.9, 4.4), (-1.6, 1.5, 4.7), 'black').box((1.6, 0.9, 4.4), (2.2, 1.5, 4.7), 'black')
body.box((0.4, -0.5, 4.4), (1.4, 0.4, 4.7), 'red')
for sx, h in ((-1, 3.4), (0, 4.4), (1, 3.0)):
    body.box((sx * 2.6 - 0.3, 9.0, -0.3), (sx * 2.6 + 0.3, 9.0 + h, 0.3), 'green')
fly = M().box((-0.5, -0.4, -0.5), (0.5, 0.4, 0.5), 'black').box((-0.2, 0.4, -1.1), (0.2, 0.5, 1.1), 'white')
fly2 = M().box((-0.5, -0.4, -0.5), (0.5, 0.4, 0.5), 'black').box((-0.2, 0.4, -1.1), (0.2, 0.5, 1.1), 'white')
P = lambda n, t, c, mesh=None: {'name': n, 't': [round(v / 16, 5) for v in t], 'c': c, 'prims': [mesh.prim()] if mesh else []}
nodes = [
    P('PetRoot', (0, 0, 0), [1]),
    P('Root', (0, 0, 0), [2]),
    P('Body', (0, 0, 0), [], body),
]
anim = {'animation_length': 1.6, 'loop': True, 'bones': {
    'Body': {'rotation': {'0': [0, 0, -4], '0.8': [0, 0, 4], '1.6': [0, 0, -4]}},
}}
PS = 1.9
for n_ in nodes:
    n_['t'] = [round(v * PS, 5) for v in n_['t']]
    for pr in n_['prims']:
        pr['pos'] = [round(v * PS, 5) for v in pr['pos']]
PET = {'nodes': nodes, 'tex': pal.png(), 'anim': anim}

# ---------------------------------------------------------------- 帽子(曲がった段ボールの王冠 + よだれ・鼻水)と背中(ゴミ袋)
HP = {'card': '#a98355', 'card2': '#7d5e38', 'tape': '#cfcfc6', 'drool': '#bfe3ee', 'snot': '#9ccc3a', 'tongue': '#c8506a', 'bag': '#1d1d22', 'bag2': '#34343c',
      'skin': '#e8b48c', 'goo': '#7fb02a', 'stem': '#3d5a22', 'wilt': '#5a3a1e', 'bone': '#e6dfc8', 'knot': '#26262c', 'white': '#ffffff', 'black': '#101010', 'brow': '#2a1a10', 'leaf': '#3fa23a', 'leaf2': '#2a7a28', 'leaf3': '#63c24c'}
hp = Pal(HP)
crown = Mesh(hp)
y0 = 8.4
xf0 = rot('z', 9, piv=(0, y0, 0))
crown.box((-4.6, y0, -4.6), (4.6, y0 + 1.2, -3.6), 'card2', xf=xf0).box((-4.6, y0, 3.6), (4.6, y0 + 1.2, 4.6), 'card', xf=xf0)
crown.box((-4.6, y0, -4.6), (-3.6, y0 + 1.2, 4.6), 'card2', xf=xf0).box((3.6, y0, -4.6), (4.6, y0 + 1.2, 4.6), 'card', xf=xf0)
for k, (x_, hh) in enumerate(((-3.4, 3.4), (-1.0, 2.2), (1.4, 4.0), (3.4, 2.4))):
    crown.box((x_ - 0.9, y0 + 1.2, 3.65), (x_ + 0.9, y0 + 1.2 + hh, 4.35), 'card' if k % 2 else 'card2', xf=rot('z', 9 + (k - 1.5) * 6, piv=(0, y0, 0)))
crown.box((-1.0, y0 - 0.1, 4.55), (1.2, y0 + 1.3, 4.7), 'tape')
crown.box((1.8, y0 + 0.9, 4.0), (2.2, y0 + 5.6, 4.4), 'stem').box((1.3, y0 + 5.4, 3.8), (2.7, y0 + 6.6, 4.6), 'wilt')
FY = 0.0
FZ = 4.5
crown.box((0.5, 0.6 + FY, FZ), (1.6, 1.9 + FY, FZ + 0.35), 'drool').box((0.8, -3.0 + FY, FZ), (1.3, 0.6 + FY, FZ + 0.3), 'drool').box((0.4, -4.2 + FY, FZ), (1.7, -3.0 + FY, FZ + 0.35), 'drool')
crown.box((1.9, 1.2 + FY, FZ), (3.1, 1.9 + FY, FZ + 0.3), 'tongue')
crown.box((-1.6, 2.6 + FY, FZ), (-0.7, 3.6 + FY, FZ + 0.3), 'snot').box((-1.3, 2.0 + FY, FZ), (-0.9, 2.6 + FY, FZ + 0.3), 'snot')
# 離れ目: 大きな白目を顔の端ぎりぎりに離して置き、黒目はバラバラの方向(左は上外へ、右は下内へ)
EZ = FZ + 0.4
crown.box((-4.1, 2.2, EZ), (-1.5, 5.2, EZ + 0.3), 'white').box((1.5, 2.0, EZ), (4.1, 5.0, EZ + 0.3), 'white')
crown.box((-4.1, 5.5, EZ), (0.2, 6.9, EZ + 0.35), 'brow', xf=rot('z', -8, piv=(0, 6.2, EZ))).box((-0.2, 5.5, EZ), (4.1, 6.9, EZ + 0.35), 'brow', xf=rot('z', 8, piv=(0, 6.2, EZ)))   # つながった太眉
crown.box((-4.1, 3.4, EZ + 0.3), (-2.3, 5.2, EZ + 0.6), 'black')                  # 左の黒目: 左上
crown.box((2.3, 2.0, EZ + 0.3), (4.1, 3.8, EZ + 0.6), 'black')                      # 右の黒目: 右下

bagm = Mesh(hp)
bagm.box((-4.2, -5.6, -9.4), (4.2, 3.6, -3.0), 'bag').box((-3.2, -6.4, -8.8), (3.2, -5.6, -3.4), 'bag2')
bagm.box((-4.4, 0.0, -9.6), (-3.2, 3.2, -3.0), 'bag2').box((3.2, -3.4, -9.6), (4.4, -0.2, -3.0), 'bag2')
bagm.box((-1.4, 3.6, -7.4), (1.4, 5.2, -5.4), 'knot').box((-2.4, 5.0, -8.0), (-0.4, 6.4, -5.0), 'knot').box((0.4, 5.0, -8.0), (2.4, 6.0, -5.0), 'knot')
bagm.box((-3.0, -7.6, -9.5), (-1.6, -5.6, -9.5), 'goo').box((1.2, -8.8, -9.5), (2.4, -5.6, -9.5), 'goo')
bagm.box((-1.8, -1.2, -9.7), (0.6, 0.0, -9.7), 'bone').box((-0.4, -2.6, -9.7), (0.8, -1.2, -9.7), 'bone')


# 葉っぱ(前の下のほうを隠す。背中の部品と同じ TorsoNode につける)
LZ = 2.75
LY = 2.2
LXF = rot('z', 38, piv=(0.6, -3.4 + LY, LZ))
def lbox(a, c, col):
    bagm.box((a[0], a[1] + LY, a[2]), (c[0], c[1] + LY, c[2]), col, xf=LXF)
lbox((-2.8, -6.4, LZ), (2.8, -3.2, LZ + 0.5), 'leaf')
lbox((-1.8, -3.2, LZ), (1.8, -2.2, LZ + 0.5), 'leaf')
lbox((-0.9, -2.2, LZ), (0.9, -1.4, LZ + 0.5), 'leaf3')
lbox((-0.3, -6.5, LZ + 0.5), (0.3, -1.6, LZ + 0.65), 'leaf2')
lbox((-2.4, -5.0, LZ + 0.5), (-0.3, -4.7, LZ + 0.62), 'leaf2')
lbox((0.3, -5.0, LZ + 0.5), (2.4, -4.7, LZ + 0.62), 'leaf2')
lbox((-2.8, -6.4, LZ - 0.2), (2.8, -5.6, LZ), 'leaf2')


def attach(mesh, pal_, dest, node, texname):
    return {'parts': [{'dest': dest, 'node': node, 'texName': texname, 'pos': [round(v, 5) for v in mesh.pos], 'uv': [round(v, 5) for v in mesh.uv], 'idx': mesh.idx}]}, {texname: pal_.png()}


ea, et = attach(crown, hp, 'Head', 'HeadMesh', 'hat_lose_crown_tex')
ga, gt = attach(bagm, hp, 'TorsoNode', 'BodyMesh_back', 'back_lose_bag_tex')
ATT = {'hat_lose_crown': ea, 'back_lose_bag': ga}
ATTEX = {**et, **gt}

# ---------------------------------------------------------------- 服: 公式の既存セルを、ボロボロの色に塗り替えて穴を開け、アトラスの空きセルへ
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



THEME = ['#6e6552', '#4a4233', '#9a8d5e', '#b3a56a', '#3a342a', '#86795a']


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
    rnd = random.Random(sum(map(ord, base)))
    for _ in range(70):          # ボロ: 小さな穴(透明にして、下の肌が見える)
        x0, y0_ = rnd.randrange(0, 60), rnd.randrange(0, 60)
        w_, h_ = rnd.choice((3, 4, 6, 8, 10)), rnd.choice((3, 4, 6, 8))
        for i in range(x0, min(64, x0 + w_)):
            for j in range(y0_, min(64, y0_ + h_)):
                px[i, j] = (0, 0, 0, 0)
    for _ in range(24):          # しみ
        x0, y0_ = rnd.randrange(0, 58), rnd.randrange(0, 58)
        for i in range(x0, min(64, x0 + rnd.choice((3, 5, 6)))):
            for j in range(y0_, min(64, y0_ + rnd.choice((3, 4, 6)))):
                if px[i, j][3]:
                    px[i, j] = (92, 84, 40, 255)
    return blk, len(rank)



NEWCELLS = {}
for newid, base, order in [('body_lose', 'body_4_4', THEME), ('legs_lose', 'legs_0_1', ['#4f4636', '#7a6d4e', '#948a68', '#3a342a', '#86795a', '#5c5238']),
                           ('shoes_lose', 'shoes_9_2', ['#3a2a18', '#5e4528', '#8a7a58', '#2a2018', '#6b5a38', '#4a3a20'])]:
    blk, nc = recolour(base, order)
    cell = free_cells(1)[0]
    used.add(cell)
    atl.paste(blk, (cell[0] * 64, cell[1] * 64))
    NEWCELLS[newid] = list(cell)
    print(newid, 'from', base, 'colours', nc, 'cell', cell)
hx, hy = CELLS['head_2_2']
hblk = atl.crop((hx * 64, hy * 64, hx * 64 + 64, hy * 64 + 64))
hp_ = hblk.load()
hr = random.Random(11)
for _ in range(46):
    x0, y0_ = hr.randrange(0, 60), hr.randrange(0, 60)
    w_, h_ = hr.choice((4, 6, 8, 10, 14)), hr.choice((4, 6, 8, 12))
    for i_ in range(x0, min(64, x0 + w_)):
        for j_ in range(y0_, min(64, y0_ + h_)):
            hp_[i_, j_] = (0, 0, 0, 0)
hcell = free_cells(1)[0]
used.add(hcell)
atl.paste(hblk, (hcell[0] * 64, hcell[1] * 64))
NEWCELLS['head_gomi'] = list(hcell)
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

# ---------------------------------------------------------------- マント: 紫のマントの色相を回してくすませる(泥の色)
m = re.search(r'"cape_ultra":"([A-Za-z0-9+/=]+)"', s)
cim = Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGBA')
cp_ = cim.load()
for i in range(cim.width):
    for j in range(cim.height):
        r, g, b, a = cp_[i, j]
        if a:
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb((h - 0.60) % 1.0, sat * 0.6, v * 0.62)
            cp_[i, j] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
cb = io.BytesIO()
cim.save(cb, 'PNG')
s = s.replace(m.group(0), m.group(0) + ',"cape_lose":"' + base64.b64encode(cb.getvalue()).decode() + '"', 1)

# ---------------------------------------------------------------- ビューアへ組み込む
POO = ("M96 480C40 480 32 400 96 384L416 384C480 400 472 480 416 480Z M128 384C84 384 88 304 144 296L368 296C424 304 428 384 384 384Z "
        "M176 296C140 296 150 216 200 208L312 208C362 216 372 296 336 296Z M224 208C216 150 250 130 262 70C300 110 320 150 296 208Z "
        "")
a = 'const attachBufs={},attachTexes={},attachImg={};'
assert s.count(a) == 1
s = s.replace(a, 'Object.assign(MODEL_DATA.ATTACHTEX,' + json.dumps(ATTEX) + ');Object.assign(ATTACH,' + json.dumps(ATT) + ');  /* 二次創作の部品 */\n' + a)
a = 'for(const id in PETS){const P=PETS[id];for(const n of P.nodes)n.geo'
assert s.count(a) == 1
s = s.replace(a, 'PETS.pet_lose=' + json.dumps(PET) + ';  /* うんこのペット */\n' + a)
a = "lay==='pet'?['none','pet_reindeer','pet_brown_reindeer']:lay==='aura'?['none','aura_snowfall']"
assert s.count(a) == 1
s = s.replace(a, "lay==='pet'?['none','pet_reindeer','pet_brown_reindeer','pet_lose']:lay==='aura'?['none','aura_snowfall','aura_lose']")
aura = """
/* くさいオーラ: 緑の煙のかたまりがもくもく昇り、ハエが飛び回る */
let stinkTex=[null,null], flyTex=null;
(function(){
  const puff=(col,rim)=>{const c=document.createElement('canvas');c.width=c.height=8;const g=c.getContext('2d');
    [[3,0,2],[1,1,6],[0,2,8],[0,3,8],[0,4,8],[1,5,6],[2,6,4]].forEach(r=>{g.fillStyle=col;g.fillRect(r[0],r[1],r[2],1);});
    g.fillStyle=rim;g.fillRect(2,3,2,2);return c;};
  const mk=(c,cb)=>mkImgTex(c.toDataURL('image/png').split(',')[1],cb);
  mk(puff('rgba(120,160,40,0.9)','rgba(80,110,20,0.9)'),t=>stinkTex[0]=t);
  mk(puff('rgba(150,170,60,0.9)','rgba(100,120,30,0.9)'),t=>stinkTex[1]=t);
  const f=document.createElement('canvas');f.width=f.height=8;const g=f.getContext('2d');
  g.fillStyle='#fff';g.fillRect(1,2,2,2);g.fillRect(5,2,2,2);g.fillStyle='#111';g.fillRect(3,3,2,3);
  mk(f,t=>flyTex=t);
})();
function drawLoseAura(now){
  if(!stinkTex[0]||!flyTex)return;
  const cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),cp=Math.cos(cam.pitch),sp=Math.sin(cam.pitch);
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
  const quad=(x,y,z,w,tex,a)=>drawGeo(snowQuad,[cy*w,0,-sy*w,0, -sp*sy*w,cp*w,-sp*cy*w,0, cp*sy,sp,cp*cy,0, x*S,y*S,z*S,1],tex,a);
  const RATE=6,LIFE=3.2,last=Math.floor(now*RATE);
  for(let i=last;i>last-LIFE*RATE;i--){
    const age=now-i/RATE,R=k=>rnd(i,k+90),u=age/LIFE;
    const ang=R(1)*6.2832, rad=0.2+0.45*R(2)+0.25*u;
    quad(Math.cos(ang)*rad+0.15*Math.sin(age*2+R(3)*6), 0.05+u*2.4, Math.sin(ang)*rad, (0.28+0.3*R(4))*(0.6+u)*S, stinkTex[R(5)<0.5?0:1], 0.8*Math.sin(Math.PI*Math.min(1,u)));
  }
  for(let k=0;k<6;k++){
    const t=now*(1.6+0.4*k)+k*1.7, rad=0.55+0.25*Math.sin(now*3+k*2);
    quad(Math.cos(t)*rad, 0.5+0.28*k+0.18*Math.sin(now*9+k), Math.sin(t)*rad, 0.07*S, flyTex, 1);
  }
  gl.depthMask(true);gl.blendFunc(gl.ONE,gl.ZERO);
}
"""
a = 'const renderCharacter=render;'
assert s.count(a) == 1
s = s.replace(a, aura + a)
a = "  if(curCos.aura==='aura_snowfall')drawSnow(now);"
assert s.count(a) == 1
s = s.replace(a, a + "\n  if(curCos.aura==='aura_lose')drawLoseAura(now);")
a0 = 'const ICONS={'
assert s.count(a0) == 1
s = s.replace(a0, a0 + "poo:[512,512,'" + POO + "'],")
a = "ultra:{label:'ULTRA',icon:'zap',main:'#b44dff',shadow:'#4a1a8a'},"
assert s.count(a) == 1
s = s.replace(a, a + "\n  lose:{label:'GOMI',icon:'poo',main:'#8a9a2a',shadow:'#2e3410'},")

def tr(d):
    return {str(k): v for k, v in d.items()}


MEMO = {
    # うんこポーズ: しゃがんで、顔をしかめて踏ん張る
    'poopSquat': {'name': 'Squat Pose', 'anim': {'loop': True, 'animation_length': 1.6, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [24, 0, 0], 0.4: [30, 0, 0], 0.8: [24, 0, 0], 1.2: [30, 0, 0], 1.6: [24, 0, 0]})},
        'Head': {'rotation': tr({0.0: [-10, 0, 0], 0.8: [-16, 0, 4], 1.6: [-10, 0, 0]})},
        'LeftArm': {'rotation': tr({0.0: [40, 0, -30], 0.8: [48, 0, -34], 1.6: [40, 0, -30]})},
        'RightArm': {'rotation': tr({0.0: [40, 0, 30], 0.8: [48, 0, 34], 1.6: [40, 0, 30]})},
        'LeftLeg': {'rotation': tr({0.0: [-85, 0, -22], 0.8: [-80, 0, -26], 1.6: [-85, 0, -22]})},
        'RightLeg': {'rotation': tr({0.0: [-85, 0, 22], 0.8: [-80, 0, 26], 1.6: [-85, 0, 22]})},
    }}},
    # くさい!: 片手で鼻をつまみ、もう片手で空気をあおぐ
    'smellFan': {'name': 'Smell Fan', 'anim': {'loop': True, 'animation_length': 1.0, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [-6, 8, 0], 0.5: [-6, -8, 0], 1.0: [-6, 8, 0]})},
        'Head': {'rotation': tr({0.0: [-12, 0, 8], 0.5: [-12, 0, -8], 1.0: [-12, 0, 8]})},
        'LeftArm': {'rotation': tr({0.0: [150, 0, -8], 1.0: [150, 0, -8]})},
        'RightArm': {'rotation': tr({0.0: [80, 0, 40], 0.25: [80, 0, 70], 0.5: [80, 0, 40], 0.75: [80, 0, 70], 1.0: [80, 0, 40]})},
        'LeftLeg': {'rotation': tr({0.0: [0, 0, -4], 1.0: [0, 0, -4]})},
        'RightLeg': {'rotation': tr({0.0: [0, 0, 4], 1.0: [0, 0, 4]})},
    }}},
    # 気絶: そのまま後ろへばたり
    'faintFlop': {'name': 'Faint Flop', 'anim': {'loop': True, 'animation_length': 2.0, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [0, 0, 0], 0.7: [-78, 0, 0], 1.3: [-78, 0, 0], 2.0: [0, 0, 0]})},
        'Head': {'rotation': tr({0.0: [0, 0, 0], 0.7: [-30, 0, 18], 1.3: [-30, 0, 18], 2.0: [0, 0, 0]})},
        'LeftArm': {'rotation': tr({0.0: [0, 0, 0], 0.7: [160, 0, -40], 1.3: [160, 0, -40], 2.0: [0, 0, 0]})},
        'RightArm': {'rotation': tr({0.0: [0, 0, 0], 0.7: [150, 0, 55], 1.3: [150, 0, 55], 2.0: [0, 0, 0]})},
        'LeftLeg': {'rotation': tr({0.0: [0, 0, 0], 0.7: [-40, 0, -10], 1.3: [-40, 0, -10], 2.0: [0, 0, 0]})},
        'RightLeg': {'rotation': tr({0.0: [0, 0, 0], 0.7: [-20, 0, 14], 1.3: [-20, 0, 14], 2.0: [0, 0, 0]})},
    }}},
}
a = 'const EMOTES={'
assert s.count(a) == 1
s = s.replace(a, a + ','.join('%s:%s' % (json.dumps(k), json.dumps(v)) for k, v in MEMO.items()) + ',')
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s))
