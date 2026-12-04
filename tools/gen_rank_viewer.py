# 二次創作「MegaRank」(イースター × 赤)の新しい部品を作って、複製ビューア(skinviewer_mega.html)に足す。元は renders/skinviewer_base.html。
#   ・pet_mega         … ペット「イースターバニー」(赤い体・ピンクの耳・クリームのしっぽ)
#   ・aura_mega        … オーラ「エッグコンフェッティ」(小さな卵が舞い上がる)
#   ・hat_mega_ears    … うさ耳のカチューシャ  ・back_mega_egg … 背中の大きなイースターエッグ
#   ・body_mega / legs_mega / shoes_mega … 赤とクリームの服(公式の既存セルを塗り替え)  ・cape_mega … 赤いマント
#   ・ネームタグのランク MEGA
import base64, colorsys, io, json, math, os, re
from PIL import Image
from partslib import Pal, Mesh, rot, hexrgb

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'ultrapass-preview', 'skinviewer_ultrapass.html')   # Ultra部品+Hatchling+エモート入り
OUT = os.path.join(HERE, 'skinviewer_ranks.html')
s = open(SRC, encoding='utf-8').read()

# ---------------------------------------------------------------- ペット: イースターバニー
BN = {'red': '#d6282f', 'dark': '#8f1620', 'cream': '#fff3d6', 'pink': '#ff8fb0', 'gold': '#ffd34d', 'mint': '#7fe0b5',
      'black': '#2a1218', 'white': '#ffffff'}
pal = Pal(BN)


def M():
    return Mesh(pal)


body = M()
body.box((-3.4, -2.6, -4.4), (3.4, 3.2, 3.6), 'red').box((-2.5, -2.7, -3.4), (2.5, -2.3, 2.6), 'cream')     # 体と、クリームのおなか
body.box((-2.6, 0.2, 3.5), (2.6, 3.0, 3.9), 'cream')                                                        # 胸の毛
for sx in (-1, 1):
    body.box((sx * 2.2 - 1.0, -4.6, 2.2), (sx * 2.2 + 1.0, -2.4, 4.4), 'red')                                # 前足
    body.box((sx * 2.2 - 1.1, -5.0, 2.0), (sx * 2.2 + 1.1, -4.4, 4.8), 'cream')
    body.box((sx * 3.5 - 1.2, -5.0, -4.8), (sx * 3.5 + 1.2, -1.2, -0.8), 'red')                              # 後ろ足(太もも)
    body.box((sx * 3.5 - 1.3, -5.2, -5.6), (sx * 3.5 + 1.3, -4.4, 0.4), 'cream')                              # 大きな足
tail = M().box((-1.6, -1.6, -1.6), (1.6, 1.6, 1.6), 'white').box((-1.0, -1.0, -2.0), (1.0, 1.0, 2.0), 'cream')
head = M()
head.box((-3.0, -2.6, -2.6), (3.0, 2.8, 2.8), 'red')
head.box((-1.5, -1.5, 2.7), (1.5, 0.5, 3.1), 'cream')                                                       # 小さなクリームの口まわり
head.box((-0.55, 0.0, 3.0), (0.55, 0.75, 3.35), 'pink').box((-0.15, -0.6, 3.0), (0.15, 0.0, 3.25), 'dark')   # 小さな鼻と口
for sx in (-1, 1):
    head.box((sx * 1.9 - 0.55, 0.7, 2.75), (sx * 1.9 + 0.55, 2.1, 3.2), 'black')                           # 目(縦長で、まるい)
    head.box((sx * 1.9 - 0.35, 1.4, 3.15), (sx * 1.9 + 0.05, 1.9, 3.3), 'white')                            # 目のハイライト


def ear(sx):
    m = M()
    xf = rot('z', -sx * 10)
    m.box((-0.95, 0, -0.5), (0.95, 7.4, 0.5), 'red', xf=xf).box((-0.55, 0.3, 0.45), (0.55, 6.6, 0.8), 'pink', xf=xf)
    m.box((-0.95, 7.4, -0.5), (0.95, 8.0, 0.5), 'dark', xf=xf)
    return m


P = lambda n, t, c, mesh=None: {'name': n, 't': [round(v / 16, 5) for v in t], 'c': c, 'prims': [mesh.prim()] if mesh else []}
nodes = [
    P('PetRoot', (0, 0, 0), [1]),
    P('Root', (0, 0, 0), [2, 3, 4]),
    P('Body', (0, 0, 0), [], body),
    P('Head', (0, 3.6, 4.2), [5, 6], head),
    P('Tail', (0, 0.6, -5.4), [], tail),
    P('EarL', (1.6, 2.6, -0.4), [], ear(1)),
    P('EarR', (-1.6, 2.6, -0.4), [], ear(-1)),
]
hop = {'0': [0, 0, 0], '0.25': [0, 2.2, 0], '0.5': [0, 0, 0], '0.75': [0, 2.2, 0], '1.0': [0, 0, 0]}
anim = {'animation_length': 1.0, 'loop': True, 'bones': {
    'Root': {'position': hop},
    'EarL': {'rotation': {'0': [0, 0, 0], '0.25': [18, 0, 8], '0.5': [0, 0, 0], '0.75': [18, 0, 8], '1.0': [0, 0, 0]}},
    'EarR': {'rotation': {'0': [0, 0, 0], '0.25': [18, 0, -8], '0.5': [0, 0, 0], '0.75': [18, 0, -8], '1.0': [0, 0, 0]}},
    'Head': {'rotation': {'0': [0, -8, 0], '0.5': [4, 8, 0], '1.0': [0, -8, 0]}},
    'Tail': {'rotation': {'0': [0, 0, 0], '0.5': [0, 0, 16], '1.0': [0, 0, 0]}},
}}
PS = 1.9
for n_ in nodes:
    n_['t'] = [round(v * PS, 5) for v in n_['t']]
    for pr in n_['prims']:
        pr['pos'] = [round(v * PS, 5) for v in pr['pos']]
for b_ in anim['bones'].values():
    if 'position' in b_:
        b_['position'] = {k: [v * PS for v in vv] for k, vv in b_['position'].items()}
PET = {'nodes': nodes, 'tex': pal.png(), 'anim': anim}

# ---------------------------------------------------------------- うさ耳(hat)と卵(back): 公式の ATTACH と同じ形式
HP = {'red': '#d6282f', 'pink': '#ff8fb0', 'dark': '#8f1620', 'cream': '#fff3d6', 'gold': '#ffd34d', 'mint': '#7fe0b5'}
hp = Pal(HP)
ears = Mesh(hp)
y0 = 8.6
ears.box((-4.2, y0, -0.9), (4.2, y0 + 1.1, 0.9), 'dark')                                                    # カチューシャ(頭の上を横切る)
ears.box((-4.3, y0 - 5.0, -1.0), (-3.3, y0 + 1.1, 1.0), 'dark').box((3.3, y0 - 5.0, -1.0), (4.3, y0 + 1.1, 1.0), 'dark')   # 頭の横へ降りる
for sx in (-1, 1):
    xf = rot('z', -sx * 9, piv=(sx * 2.3, y0 + 1.0, 0))
    ears.box((sx * 2.3 - 1.25, y0 + 1.0, -0.8), (sx * 2.3 + 1.25, y0 + 9.6, 0.8), 'red', xf=xf, flip=False)
    ears.box((sx * 2.3 - 0.75, y0 + 1.6, 0.75), (sx * 2.3 + 0.75, y0 + 8.4, 1.1), 'pink', xf=xf)
    ears.box((sx * 2.3 - 1.25, y0 + 9.6, -0.8), (sx * 2.3 + 1.25, y0 + 10.4, 0.8), 'dark', xf=xf)
ears.box((-1.2, y0 + 0.2, 0.9), (1.2, y0 + 2.2, 1.5), 'gold').box((-0.5, y0 + 0.6, 1.4), (0.5, y0 + 1.6, 1.8), 'pink')   # 金のリボン飾り
egg = Mesh(hp)
# 卵: 輪切りの箱を縦に重ねて、丸みを作る (y0, y1, 半幅, 色)
bands = [(-6.0, -4.6, 2.4, 'red'), (-4.6, -2.8, 3.3, 'pink'), (-2.8, -1.2, 3.8, 'red'), (-1.2, 0.6, 4.0, 'cream'),
         (0.6, 2.4, 4.0, 'red'), (2.4, 4.2, 3.7, 'gold'), (4.2, 6.0, 3.1, 'red'), (6.0, 7.4, 2.3, 'pink'), (7.4, 8.4, 1.3, 'red')]
EY, EK = 4.0, 1.2     # 卵の高さ(背中の上のほうへ)と大きさ
for a_, b_, hw, col in bands:
    egg.box((-hw * EK, (a_ + EY) , -7.9 - hw * 0.15), (hw * EK, (b_ + EY), -2.3 + hw * 0.15), col)
egg.box((-1.0, 0.0 + EY, -8.15), (1.0, 1.4 + EY, -7.8), 'mint').box((-1.0, 2.6 + EY, -8.1), (1.0, 3.6 + EY, -7.8), 'cream')     # 卵のもよう(ひし形の点)
egg.box((-3.0, -3.2 + EY, -8.0), (3.0, -2.4 + EY, -7.7), 'cream')


def attach(mesh, pal_, dest, node, texname):
    return {'parts': [{'dest': dest, 'node': node, 'texName': texname, 'pos': [round(v, 5) for v in mesh.pos], 'uv': [round(v, 5) for v in mesh.uv], 'idx': mesh.idx}]}, {texname: pal_.png()}


ea, et = attach(ears, hp, 'Head', 'HeadMesh', 'hat_mega_ears_tex')
ga, gt = attach(egg, hp, 'TorsoNode', 'BodyMesh_back', 'back_mega_egg_tex')
ATT = {'hat_mega_ears': ea, 'back_mega_egg': ga}
ATTEX = {**et, **gt}

# ---------------------------------------------------------------- 服の新パーツ: 公式の既存セルを塗り替えて、アトラスの空きセルに足す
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


THEME = ['#d6282f', '#8f1620', '#fff3d6', '#ffd34d', '#ff8fb0', '#7fe0b5']   # 赤・濃赤・クリーム・金・ピンク・ミント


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
for newid, base, order in [('body_mega', 'body_4_4', THEME), ('legs_mega', 'legs_0_1', ['#8f1620', '#d6282f', '#fff3d6', '#ffd34d', '#ff8fb0', '#7fe0b5']),
                           ('shoes_mega', 'shoes_9_2', ['#8f1620', '#fff3d6', '#ffd34d', '#ff8fb0', '#7fe0b5', '#d6282f'])]:
    blk, nc = recolour(base, order)
    cell = free_cells(1)[0]
    used.add(cell)
    atl.paste(blk, (cell[0] * 64, cell[1] * 64))
    NEWCELLS[newid] = list(cell)
    print(newid, 'from', base, 'colours', nc, 'cell', cell)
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

# ---------------------------------------------------------------- 赤いマント(紫のマントの色相を回す)
m = re.search(r'"cape_ultra":"([A-Za-z0-9+/=]+)"', s)
cim = Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGBA')
cp_ = cim.load()
for i in range(cim.width):
    for j in range(cim.height):
        r, g, b, a = cp_[i, j]
        if a:
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            r2, g2, b2 = colorsys.hsv_to_rgb((h - 0.76) % 1.0, min(1, sat * 1.05), v)
            cp_[i, j] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
cb = io.BytesIO()
cim.save(cb, 'PNG')
s = s.replace(m.group(0), m.group(0) + ',"cape_mega":"' + base64.b64encode(cb.getvalue()).decode() + '"', 1)

# ---------------------------------------------------------------- ビューアへ組み込む
a = 'const attachBufs={},attachTexes={},attachImg={};'
assert s.count(a) == 1
s = s.replace(a, 'Object.assign(MODEL_DATA.ATTACHTEX,' + json.dumps(ATTEX) + ');Object.assign(ATTACH,' + json.dumps(ATT) + ');  /* 二次創作の部品 */\n' + a)
a = 'for(const id in PETS){const P=PETS[id];for(const n of P.nodes)n.geo'
assert s.count(a) == 1
s = s.replace(a, 'PETS.pet_mega=' + json.dumps(PET) + ';  /* 二次創作: イースターバニー */\n' + a)
a = "lay==='pet'?['none','pet_reindeer','pet_brown_reindeer','pet_ultra']:lay==='aura'?['none','aura_snowfall','aura_ultra']"
assert s.count(a) == 1
s = s.replace(a, "lay==='pet'?['none','pet_reindeer','pet_brown_reindeer','pet_ultra','pet_mega']:lay==='aura'?['none','aura_snowfall','aura_ultra','aura_mega']")
aura = '''
/* 二次創作の「エッグコンフェッティ」オーラ: 赤・ピンク・金・クリームの小さな卵が、足元から舞い上がる */
let eggTex=[null,null,null,null];
(function(){
  const mk=(col,band,i)=>{const c=document.createElement('canvas');c.width=c.height=8;const g=c.getContext('2d');
    const rows=[[3,2],[2,4],[1,6],[1,6],[1,6],[2,4],[3,2]];
    rows.forEach((r,y)=>{g.fillStyle=col;g.fillRect(r[0],y,r[1],1);});
    g.fillStyle=band;g.fillRect(1,3,6,1);g.fillStyle='#ffffff';g.fillRect(3,1,1,1);
    mkImgTex(c.toDataURL('image/png').split(',')[1],t=>eggTex[i]=t);};
  mk('#d6282f','#fff3d6',0);mk('#ff8fb0','#ffffff',1);mk('#ffd34d','#d6282f',2);mk('#fff3d6','#ff8fb0',3);
})();
function drawMegaAura(now){
  if(!eggTex[0])return;
  const RATE=8,LIFE=3.0,last=Math.floor(now*RATE);
  const cy=Math.cos(cam.yaw),sy=Math.sin(cam.yaw),cp=Math.cos(cam.pitch),sp=Math.sin(cam.pitch);
  gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
  for(let i=last;i>last-LIFE*RATE;i--){
    const age=now-i/RATE,R=k=>rnd(i,k+60),u=age/LIFE;
    const rad=0.8+0.5*R(1)+0.2*Math.sin(age*2.2+R(2)*6), ang=R(3)*6.2832+age*(0.8+R(4)*0.8);
    const x=Math.cos(ang)*rad, z=Math.sin(ang)*rad, y=0.05+u*2.8+0.2*R(5)+0.08*Math.sin(age*7+R(8)*6);
    const w=(0.1+0.1*R(6))*(1-0.25*u)*S,r=R(7);
    drawGeo(snowQuad,[cy*w,0,-sy*w,0, -sp*sy*w,cp*w,-sp*cy*w,0, cp*sy,sp,cp*cy,0, x*S,y*S,z*S,1],eggTex[r<0.3?0:r<0.55?1:r<0.8?2:3],0.95*Math.sin(Math.PI*Math.min(1,u)));
  }
  gl.depthMask(true);gl.blendFunc(gl.ONE,gl.ZERO);
}
'''
a = 'const renderCharacter=render;'
assert s.count(a) == 1
s = s.replace(a, aura + a)
a = "  if(curCos.aura==='aura_snowfall')drawSnow(now);"
assert s.count(a) == 1
s = s.replace(a, a + "\n  if(curCos.aura==='aura_mega')drawMegaAura(now);")
a = "ultra:{label:'ULTRA',icon:'zap',main:'#b44dff',shadow:'#4a1a8a'},"
assert s.count(a) == 1
s = s.replace(a, a + "\n  mega:{label:'MEGA',icon:'zap',main:'#ee3b44',shadow:'#7a1018'},")
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s), 'pet', len(json.dumps(PET)), 'ears', len(ears.pos) // 3, 'egg', len(egg.pos) // 3)

# ---- 更新ウォッチとは別物にする: 「ウォッチに戻る」リンクを消し、題名と版の表示を差し替える
s = open(OUT, encoding='utf-8').read()
i = s.index('更新ウォッチ')
a = s.rfind('<div', 0, i)
b = s.index('</div>', i) + 6
s = s[:a] + s[b:]
s = s.replace('v2026.11.21-13:17', 'Ultra + Mega + Hatchling + Emotes', 1)
s = s.replace('<span data-i="h1">Bloxd スキンビューア</span>', '<span data-i="h1">Bloxd スキンビューア(Ultra / Mega 部品+エモート・二次創作)</span>', 1)
s = re.sub(r'<title>[^<]*</title>', '<title>Bloxd スキンビューア — Ultra / Mega ランク部品+エモート(二次創作・非公式)</title>', s, 1)
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('separated from update-watch')

# ---- MegaPass 用のエモート 3つ(bunnyHop / eggToss / eggWobble)を足す
def tr(d):
    return {str(k): v for k, v in d.items()}


MEMO = {
    # バニーホップ: 両手をうさ耳のように頭の横へ立て、足を交互にはずませる
    'bunnyHop': {'name': 'Bunny Hop', 'anim': {'loop': True, 'animation_length': 1.0, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [6, 0, 0], 0.25: [-6, 0, 0], 0.5: [6, 0, 0], 0.75: [-6, 0, 0], 1.0: [6, 0, 0]})},
        'Head': {'rotation': tr({0.0: [0, 0, -6], 0.5: [0, 0, 6], 1.0: [0, 0, -6]})},
        'LeftArm': {'rotation': tr({0.0: [165, 0, -14], 0.25: [150, 0, -22], 0.5: [165, 0, -14], 0.75: [150, 0, -22], 1.0: [165, 0, -14]})},
        'RightArm': {'rotation': tr({0.0: [165, 0, 14], 0.25: [150, 0, 22], 0.5: [165, 0, 14], 0.75: [150, 0, 22], 1.0: [165, 0, 14]})},
        'LeftLeg': {'rotation': tr({0.0: [-28, 0, 0], 0.25: [10, 0, 0], 0.5: [-28, 0, 0], 0.75: [10, 0, 0], 1.0: [-28, 0, 0]})},
        'RightLeg': {'rotation': tr({0.0: [10, 0, 0], 0.25: [-28, 0, 0], 0.5: [10, 0, 0], 0.75: [-28, 0, 0], 1.0: [10, 0, 0]})},
    }}},
    # エッグトス: 右腕を後ろへ引いて、卵を前上へ投げる(左腕は前へ向けてねらう)
    'eggToss': {'name': 'Egg Toss', 'anim': {'loop': True, 'animation_length': 1.8, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-8, -18, 0], 0.8: [-8, -18, 0], 1.0: [10, 14, 0], 1.4: [10, 14, 0], 1.8: [0, 0, 0]})},
        'Head': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-8, 12, 0], 1.0: [-18, -8, 0], 1.4: [-18, -8, 0], 1.8: [0, 0, 0]})},
        'RightArm': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-70, 0, 20], 0.8: [-75, 0, 22], 1.0: [150, 0, 6], 1.4: [150, 0, 6], 1.8: [0, 0, 0]})},
        'LeftArm': {'rotation': tr({0.0: [0, 0, 0], 0.6: [80, 0, -10], 1.0: [95, 0, -14], 1.4: [95, 0, -14], 1.8: [0, 0, 0]})},
        'LeftLeg': {'rotation': tr({0.0: [0, 0, 0], 0.6: [14, 0, 0], 1.0: [-14, 0, 0], 1.4: [-14, 0, 0], 1.8: [0, 0, 0]})},
        'RightLeg': {'rotation': tr({0.0: [0, 0, 0], 0.6: [-14, 0, 0], 1.0: [14, 0, 0], 1.4: [14, 0, 0], 1.8: [0, 0, 0]})},
    }}},
    # エッグウォブル: 卵をだいて、体を左右にゆらゆらさせる
    'eggWobble': {'name': 'Egg Wobble', 'anim': {'loop': True, 'animation_length': 1.4, 'bones': {
        'TorsoNode': {'rotation': tr({0.0: [4, 0, -12], 0.35: [4, 0, 0], 0.7: [4, 0, 12], 1.05: [4, 0, 0], 1.4: [4, 0, -12]})},
        'Head': {'rotation': tr({0.0: [6, 0, 10], 0.7: [6, 0, -10], 1.4: [6, 0, 10]})},
        'LeftArm': {'rotation': tr({0.0: [70, 0, 24], 0.7: [62, 0, 30], 1.4: [70, 0, 24]})},
        'RightArm': {'rotation': tr({0.0: [70, 0, -24], 0.7: [62, 0, -30], 1.4: [70, 0, -24]})},
        'LeftLeg': {'rotation': tr({0.0: [0, 0, -5], 0.7: [0, 0, 5], 1.4: [0, 0, -5]})},
        'RightLeg': {'rotation': tr({0.0: [0, 0, -5], 0.7: [0, 0, 5], 1.4: [0, 0, -5]})},
    }}},
}
s = open(OUT, encoding='utf-8').read()
a = 'const EMOTES={'
assert s.count(a) == 1
s = s.replace(a, a + ','.join('%s:%s' % (json.dumps(k), json.dumps(v)) for k, v in MEMO.items()) + ',')
open(OUT, 'w', encoding='utf-8', newline='').write(s)
print('mega emotes added')
