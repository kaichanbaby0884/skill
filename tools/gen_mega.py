# MegaRank(二次創作・イースター × 赤)の画面を2枚作る。本家 HyperRank ストア(1920x1080)の実寸の部品(renders/snap2.json)を、snap.py で組み直す。
#   1枚目 megarank_fanmade.html      … 上限の表(本家そのまま) + Block Pass + 特典の表
#   2枚目 megarank_p2w_fanmade.html  … Survival power の表 + Block Pass(真ん中) + Combat & extras の表
# 2枚とも同じ作り(表 → Block Pass → 表。下は購入バーで切れる)。数字や特典はすべて想像。
import base64, copy, io, os, re
from PIL import Image
from snap import load, render, Part

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'hyperrank-preview', 'hyperrank_16x9.html')
R = os.path.join(HERE, 'renders')
html = open(SRC, encoding='utf-8').read()


def b64png(path):
    im = Image.open(path).convert('RGBA')
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def img_size(path):
    return Image.open(path).size


# ---- ロゴ: 渡された SVG(稲妻 + きらめき)の青を赤に替えたもの(UltraRank と同じ形)
svg = open(os.path.join(R, 'logo_src.svg'), encoding='utf-8').read()
for x, y in [('#85baff', '#ffc4c4'), ('#2e80ee', '#e5303c'), ('#463bd9', '#8f1620'), ('#1a1f2e', '#2a0a10')]:
    svg = svg.replace(x, y)
open(os.path.join(R, 'mega_logo.svg'), 'w', encoding='utf-8').write(svg)
logo = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()

# ページの枠(上のバー・タイトル)と末尾(スクリプト)。間の中身は作り直す
c_start = html.index('<div class="a" style="left:30px;top:954.72px;width:640px;height:26px;background:radial-gradient')
c_end = html.index('</div><div id="n">')
head, tail = html[:c_start], html[c_end:]
for a, b in [
    ('radial-gradient(circle at 78% 42%,#2e80ee,transparent 50%),linear-gradient(135deg,#1a1f2e,#222a9f 58%,#2671d7)',
     'radial-gradient(circle at 78% 42%,#ff5a5a,transparent 52%),linear-gradient(135deg,#2a0a10,#7a1220 58%,#c82a36)'),
    ('rgba(48,58,89,.35)', 'rgba(110,40,46,.35)'), ('#22283b', '#2e0e14'), ('#3c4b68', '#6b3036'),
    ('>HyperRank<', '>MegaRank<'),
    ('HyperRank 画面の再現(非公式)', 'MegaRank 画面(二次創作・非公式・実在しません)'),
]:
    assert a in head, a
    head = head.replace(a, b)
# タイトル(ロゴ + UltraRank)を、文字を潰さずに中央へ。元の「HyperRank」用の幅合わせ(fit)は使わない
ti = re.search(r'<img class="a" src="https://bloxd\.io/static/media/hyperRankLogo[^>]*>', head)
if not ti:
    ti = re.search(r'<img class="a" src="data:image/svg\+xml;base64,[^"]+" style="left:828px[^>]*>', head)
tt = re.search(r'<div class="a t fit" data-w="214"[^>]*>MegaRank</div>', head)
assert ti and tt
head = head.replace(ti.group(0), '').replace(tt.group(0), (
    '<div class="a" style="left:0;top:56px;width:1919px;height:72px;display:flex;align-items:center;justify-content:center;gap:10px">'
    f'<img src="{logo}" style="height:42px;width:auto">'
    '<span class="t" style="font-size:36px;line-height:72px;text-shadow:2px 2px 0 #26080d,-2px 2px 0 #26080d,2px -2px 0 #26080d,-2px -2px 0 #26080d,0 3px 0 #26080d">MegaRank</span></div>'))
# ジェムの所持数 99999(桁が増えるので、+ボタンを右へ)
assert '>810<' in head
head = head.replace('data-w="43" style="left:50px;top:-1px;height:52px;line-height:52px;font-size:26px;color:#ffb914">810<',
                    'data-w="91" style="left:50px;top:-1px;height:52px;line-height:52px;font-size:26px;color:#ffb914">99,999<')
head = head.replace('left:104px;top:10px;width:26px;height:26px;background:#c16088', 'left:149px;top:10px;width:26px;height:26px;background:#c16088')
head = head.replace('left:95px;top:12.0px;width:44px', 'left:140px;top:12.0px;width:44px')
assert '99,999' in head and 'left:149px' in head
tail = tail.replace('<div id="n">非公式の再現 · 購入はできません</div>', '')
assert '非公式' not in tail
m8 = re.search(r'data-w="\d+"( style="left:954px;top:7px;[^"]*">)8<', head)
assert m8
head = head.replace(m8.group(0), 'data-w="16"' + m8.group(1).replace('left:954px', 'left:951px') + '32<')

# ---- 色(本家の青 → 紫)。部品のスタイル文字列に当てる
CMAP = [
    ('rgb(63, 210, 242)', 'rgb(255, 178, 186)'), ('rgb(133, 186, 255)', 'rgb(255, 200, 204)'),
    ('rgb(60, 75, 104)', 'rgb(107, 48, 54)'), ('rgb(26, 31, 46)', 'rgb(38, 12, 16)'),
    ('rgb(48, 58, 89)', 'rgb(92, 36, 42)'), ('rgb(46, 128, 238)', 'rgb(222, 52, 62)'),
    ('rgba(70, 59, 217, 0.75)', 'rgba(168, 28, 38, 0.75)'), ('rgb(70, 59, 217)', 'rgb(168, 28, 38)'),
    ('rgb(34, 42, 159)', 'rgb(110, 18, 28)'), ('rgb(38, 113, 215)', 'rgb(200, 40, 50)'),
    ('rgb(57, 73, 128)', 'rgb(130, 50, 58)'), ('rgb(34, 40, 59)', 'rgb(52, 18, 24)'),
]


def recolor(part):
    for it in part.items:
        s = it.get('s', '')
        s = re.sub(r'transform:[^;]*;', '', s)            # 位置は「変形後」の座標で取ってあるので、変形は外す
        s = re.sub(r'transform-origin:[^;]*;', '', s)
        for a, b in CMAP:
            s = s.replace(a, b)
        it['s'] = s
        for k in ('col', 'fill'):
            if it.get(k):
                for a, b in CMAP:
                    it[k] = it[k].replace(a, b)
    return part


# ---- 部品の道具
def sl(part, a, b):
    items = copy.deepcopy(part.items[a:b])
    for x in items:
        x['i'] -= a
        if 'end' in x:
            x['end'] -= a
    return Part(items)


def ralign(it, right, w=140):
    x, y, ww, h = it['r']
    it['r'] = [round(right - w, 2), y, w, h]
    it['s'] = it.get('s', '') + 'text-align:right;'


def set_icon(it, icon):
    x, y, w, h = it['r']
    col = it.get('col', 'rgb(255, 200, 204)')
    it.pop('svg', None)
    it['html'] = f'<i class="fa-solid fa-{icon}"></i>'
    it['s'] = f'font-size:{h}px;line-height:1;color:{col};'
    it['k'] = 'icon'


LI_X = 808.66           # 左の列の行の左端
COL2 = 509.73           # 右の列までの距離
FREE_R, ULTRA_R = 383.91, 482.53   # 行の左端から、「無料」「Ultra」の数字の右端まで


def row(col, y, icon, name, sub, free, ultra):
    """本家の GameBenefit の行(li)を複製して、中身を入れ替える。戻り値は (部品, 高さ)"""
    B = load('benefits')
    p = sl(B, 30, 43) if sub else sl(B, 8, 19)
    h = p.items[0]['r'][3]
    it = p.items
    n = 5 if sub else 5
    set_icon(it[2], icon)
    it[5]['txt'] = name
    if sub:
        it[7]['txt'] = sub
        fi, ui = 9, 12
    else:
        fi, ui = 7, 10
    it[fi]['txt'] = free
    ralign(it[fi], LI_X + FREE_R)
    it[ui]['txt'] = ultra
    ralign(it[ui], LI_X + ULTRA_R)
    p.shift((LI_X + COL2 if col else LI_X) - LI_X, y - p.items[0]['r'][1])
    return p, h


PANEL_TOP_GAP = 79.72
PANEL_BOTTOM = 11.87


def panel(top, title, headL, headR, rowsL, rowsR):
    """本家の「Bigger limits」と同じ作りの表。戻り値は (部品, 高さ)"""
    B = load('benefits')
    box = sl(B, 0, 3)
    box.items[2]['txt'] = title
    out = Part([])
    heights = []
    for col, rows in ((0, rowsL), (1, rowsR)):
        y = top + PANEL_TOP_GAP
        for r in rows:
            p, h = row(col, y, *r)
            out.add(p)
            y += h + 6.4
        heights.append(y - 6.4 - top)
    H = max(heights) + PANEL_BOTTOM
    box.items[0]['r'][3] = round(H, 2)
    box.shift(0, top - 188.38)
    parts = Part(box.items)
    for col, head in ((0, headL), (1, headR)):
        h4 = sl(load('benefits'), 5, 7)
        h4.items[1]['txt'] = head
        h4.shift(col * COL2, top + 51.86 - h4.items[0]['r'][1])
        parts.add(h4)
    parts.add(out)
    return parts, H


def block_pass(top, thumbs):
    p = load('bp')
    it = p.items
    it[5]['txt'] = 'Block Pass · Season 3: Mega track'
    it[7]['txt'] = '20 tiers · ends April 30'
    it[10]['txt'] = '6 Mega cosmetics'
    ralign(it[10], 1808.93, 240)
    # 報酬の4枠 (14, 17=オーロラの枠, 33, 36) に、新しい画像を入れる
    it[14]['src'] = thumbs[0]
    it[33]['src'] = thumbs[2]
    it[36]['src'] = thumbs[3]
    it[17]['t'] = 'img'
    it[17]['src'] = thumbs[1]
    it[17]['s'] = it[14].get('s', '')
    del it[18:31]
    for x in p.items:
        if x.get('src') and x['k'].startswith('SeasonPassRewardIconPreview'):
            x['s'] = x.get('s', '') + 'object-fit:contain;'
    for x in p.items:
        if x.get('txt') == '4× XP boosts, not 2×':
            x['txt'] = '10× XP boosts, not 2×'
        if (x.get('txt') or '').startswith('Hyper rewards'):
            x['txt'] = "Mega rewards from tiers you've already reached unlock at once"
    p.shift(0, top - 616.78)
    return p


def bar():
    p = load('bar')
    it = p.items
    it[8]['txt'] = 'Subscribe · $79.99/month'
    it[22]['txt'] = '8,800'
    del it[9:11]   # Save 32% のタグは付けない
    return p


def bigger_limits():
    p = load('benefits')
    it = p.items
    for idx, new, right in ((18, '24', 1291.19), (29, '64', 1291.19), (42, '365', 1291.19), (59, '400', 1800.93),
                            (70, '200', 1800.93), (85, '×5', 1291.19), (96, '40', 1800.93), (107, '800', 1291.19)):
        it[idx]['txt'] = new
        ralign(it[idx], right)
    return p


def perk_tile(x, y, icon, title, sub):
    """本家の小さな特典タイル(Colourful names など)。title が None なら虹色の Colourful names のまま"""
    p = load('tile')
    it = p.items
    if title is not None:
        st = load('bp').items[5]['s']
        it[5].update({'t': 'text', 'txt': title, 's': st, 'r': list(it[4]['r'])})
        del it[6:35]
        it[7]['txt'] = sub
        set_icon(it[2], icon)
    p.shift(x - 796.79, y - 769.29)
    return p


def hero_fit(path, left, top, maxw, maxh):
    w, h = img_size(path)
    k = min(maxw / w, maxh / h)
    ww, hh = round(w * k), round(h * k)
    x, y = left + (maxw - ww) / 2, top + (maxh - hh) / 2
    return (f'<img src="{b64png(path)}" style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{ww}px;height:{hh}px;'
            'object-fit:contain;filter:drop-shadow(0 18px 0 rgba(10,4,30,.30))">')


def scrollbar(thumb_top, thumb_h=120):
    # 本家のページの右端のスクロールバー(x 1903.8, y 133, 幅 16.2, 高さ 947)。つまみは薄い白
    return (f'<div style="position:absolute;left:1903.8px;top:133px;width:16.2px;height:947px;background:rgba(0,0,0,.18)"></div>'
            f'<div style="position:absolute;left:1905.8px;top:{thumb_top}px;width:12.2px;height:{thumb_h}px;border-radius:6px;background:rgba(242,242,242,.3)"></div>')


def clip(inner, top=0):   # 購入バーの上端(957)で、特典の表が途中で切れる。top を下げると上側も切れる(スクロールした感じ)
    return (f'<div style="position:absolute;left:0;top:{top}px;width:1919px;height:{957 - top}px;overflow:hidden">'
            f'<div style="position:absolute;left:0;top:{-top}px;width:1919px;height:1080px">{inner}</div></div>')


GAP = 11.19
thumbs = [b64png(os.path.join(R, n)) for n in ('thumb_pet.png', 'thumb_ears.png', 'thumb_egg.png', 'thumb_outfit.png')]
HERO = (99, 152, 672, 908)


def page(skins, content_parts, thumb_top, ctop=0):
    parts = Part([])
    for c in content_parts:
        parts.add(c)
    recolor(parts)
    b = recolor(bar())
    if isinstance(skins, str):
        skins = [skins]
    x0, y0, w0, h0 = HERO if len(skins) == 1 else (20, 152, 751, 908)
    hw = w0 / len(skins)
    heroes = ''.join(hero_fit(os.path.join(R, sk), x0 + i * hw, y0, hw, h0) for i, sk in enumerate(skins))
    return (head + heroes + clip(render(parts), ctop) + render(b) + scrollbar(thumb_top) + tail)


# ================= 1枚目: ストア =================
P1_TOP = 188.38
lim = bigger_limits()
bp1 = block_pass(P1_TOP + 417.21 + GAP, thumbs)
# ================= 2枚目: Pay-to-win の特典(プロテクター以外) =================
A = [
    ('heart', 'Max hearts', 'Survival', '100', '200'),
    ('stopwatch', 'Respawn time', 'After you die', '5s', '0s'),
    ('box-archive', 'Keep on death', 'Item slots kept', '0', '12'),
    ('table-cells', 'Inventory', 'Slots', '46', '90'),
    ('vault', 'Moonchest', 'Slots', '36', '120'),
]
A2 = [
    ('wand-magic-sparkles', 'Aura gain', 'Mining, farming, chopping', '×1', '×5'),
    ('hammer', 'Mining speed', 'Survival', '×1', '×2'),
    ('person-running', 'Walk speed', 'Survival', '+0%', '+25%'),
]
B1 = [
    ('burst', 'Hit damage', 'PvP', '×1', '×1.35'),
    ('shield-halved', 'Armour wear', 'Slower breaking', '×1', '×0.4'),
    ('egg', 'Egg drops', 'Easter hunt', '×1', '×3'),
    ('flag', 'Extra vote', 'Minigame votes', '×1', '×6'),
    ('paw', 'Pets out at once', 'Companions', '1', '8'),
]
B2 = [
    ('percent', 'Market tax', 'SMP sales', '10%', '1%'),
    ('hourglass', 'Listing time', 'SMP market', '24h', '168h'),
    ('coins', 'Daily gold', 'Free every day', '0', '1,500'),
    ('gift', 'Daily SuperGems', 'Free every day', '0', '75'),
    ('shirt', 'Saved looks', 'Outfit slots', '3', '40'),
]
# 2枚目: 下へスクロールした見た目。上に Combat & extras の下半分、その下に Survival power が全部入る(Block Pass は無し)
CTOP = 129
tc, hc = panel(CTOP - 205, 'Combat & extras', 'PvP & Minigames', 'SMP & Profile', B1, B2)
t1, h1 = panel(CTOP - 205 + hc + GAP, 'Survival power', 'Survival & Classic', 'Boosts', A, A2)
t2b, _ = panel(P1_TOP + 417.21 + GAP + 141.31 + GAP, 'Combat & extras', 'PvP & Minigames', 'SMP & Profile', B1, B2)
store = page('skin_front.png', [lim, bp1, t2b], 133 + 6)
open(os.path.join(HERE, 'megarank_fanmade.html'), 'w', encoding='utf-8').write(store)
ty = CTOP - 205 + hc + GAP + h1 + GAP
tiles = [perk_tile(796.79, ty, None, None, None), perk_tile(1314.4, ty, 'shirt', 'Unlock capes', 'Wear any cape'),
         perk_tile(796.79, ty + 92.26, 'user', 'MegaRank nametag', 'The logo by your name'),
         perk_tile(1314.4, ty + 92.26, 'eye-slash', 'No adverts', 'Play without breaks')]
p2w = page('skin_back.png', [tc, t1] + tiles, 133 + 947 - 120 - 2, CTOP)
open(os.path.join(HERE, 'megarank_p2w_fanmade.html'), 'w', encoding='utf-8').write(p2w)
print('written', len(store), len(p2w), 'panel heights', h1, hc)
