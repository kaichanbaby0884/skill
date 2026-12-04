# UltraPass(Block Pass 画面の二次創作)を作る。
# 元: 本家 Block Pass 画面の実測(renders/pass_s0.json = 左端 / pass_s1.json = 右端までスクロール。1920x1080 の1要素ごとの位置・色・フォント)。
# 本家と同じ「マスの並び(種類)」のまま、中身(名前・画像・数字)を Ultra に差し替え、色を青 → 紫に。
# 出力: ultrapass_fanmade.html / ultrapass_p2_fanmade.html(→ export_pass.py で 3840x2160 の PNG)
import base64, colorsys, copy, os, re
from PIL import ImageFont
from passlib import load, render, PAGE, has

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'renders')
ULTRA_R = os.path.join(HERE, '..', 'ultrarank-preview', 'renders')


def b64(path, mime):
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(path, 'rb').read()).decode())


LOGO = b64(os.path.join(ULTRA_R, 'ultra_logo.svg'), 'image/svg+xml')
IMG = {
    'crown': b64(os.path.join(ULTRA_R, 'thumb_crown.png'), 'image/png'),
    'wings': b64(os.path.join(ULTRA_R, 'thumb_wings.png'), 'image/png'),
    'outfit': b64(os.path.join(ULTRA_R, 'thumb_outfit.png'), 'image/png'),
    'pet': b64(os.path.join(ULTRA_R, 'thumb_pet.png'), 'image/png'),
}
for n in ('fx_flames', 'fx_starlight', 'fx_nebula', 'fx_ember', 'fx_smoke', 'th_em_roar', 'th_em_fire', 'th_em_claw', 'th_h1', 'th_h2', 'th_h3', 'th_h4'):
    IMG[n] = b64(os.path.join(R, n + '.png'), 'image/png')

FONT = {400: r'C:\Windows\Fonts\segoeui.ttf', 600: r'C:\Windows\Fonts\seguisb.ttf', 700: r'C:\Windows\Fonts\segoeuib.ttf', 800: r'C:\Windows\Fonts\segoeuib.ttf', 900: r'C:\Windows\Fonts\seguibl.ttf'}
_fc = {}
# 本家の実測(位置の幅)÷ PIL で測った幅。フォントの違い・字間の分
RATIO = {(10.56, 900): 1.76, (12.0, 900): 1.43, (12.8, 800): 1.12, (13.6, 700): 1.071, (14.56, 700): 1.042, (15.2, 600): 1.06, (15.2, 700): 1.064,
         (16.0, 600): 1.068, (20.0, 900): 1.04, (20.8, 600): 1.044, (20.8, 800): 1.094, (24.0, 900): 1.032, (25.5, 900): 1.03, (25.6, 800): 1.075,
         (25.6, 900): 1.03, (26.05, 900): 1.176, (51.0, 900): 1.014, (30.4, 900): 1.03}


def tw(text, size, weight=700):
    """文字の幅(Segoe UI で測る)"""
    k = (size, weight)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT.get(weight, FONT[700]), 200)
    return _fc[k].getlength(text) * size / 200.0 * RATIO.get((round(size, 2), weight), 1.05)


# ---------------------------------------------------------------- 平らな並び ⇔ 木
def to_tree(items):
    stack, root = [], []
    for it in items:
        n = dict(it)
        n.pop('end', None)
        n['ch'] = []
        while stack and stack[-1][1] <= it['i']:
            stack.pop()
        (stack[-1][0]['ch'] if stack else root).append(n)
        stack.append((n, it.get('end', it['i'] + 1)))
    return root


def to_flat(roots):
    out = []

    def walk(n, d):
        it = {k: v for k, v in n.items() if k != 'ch'}
        it['i'] = len(out)
        it['d'] = d
        out.append(it)
        for c in n['ch']:
            walk(c, d + 1)
        it['end'] = len(out)
    for r_ in roots:
        walk(r_, 0)
    return out


def walk(n):
    yield n
    for c in n['ch']:
        yield from walk(c)


def finds(n, cls):
    return [x for x in walk(n) if has(x, cls)]


def shift(n, dx, dy):
    for x in walk(n):
        x['r'] = [round(x['r'][0] + dx, 2), round(x['r'][1] + dy, 2), x['r'][2], x['r'][3]]


def texts(n):
    return [x for x in walk(n) if x['t'] == 'text']


# ---------------------------------------------------------------- 色: 青 → 紫(色相をずらす。金・赤・緑・灰はそのまま)
HUE = 40 / 360
RANK = 'Ultra'            # 札・ボタンに出るランク名(Mega 版は gen_pass_mega.py が差し替える)
TITLE = ['Block Pass · 🐉', 'Dragon']
EMOJI = '🐉'
RAYC = '200,150,255'
XPMAX = '2000'
TITLE_TXT = 'UltraPass 画面(二次創作・非公式・実在しません)'


def shift_rgb(m):
    r_, g_, b_ = (int(m.group(i)) for i in (2, 3, 4))
    h, l, s = colorsys.rgb_to_hls(r_ / 255, g_ / 255, b_ / 255)
    if 180 / 360 <= h <= 255 / 360 and s > 0.12:
        h = (h + HUE) % 1
        r_, g_, b_ = (round(v * 255) for v in colorsys.hls_to_rgb(h, l, s))
    return '%s(%d, %d, %d' % (m.group(1), r_, g_, b_)


def recolor(items):
    for it in items:
        if it.get('s'):
            it['s'] = re.sub(r'(rgba?)\((\d+), (\d+), (\d+)', shift_rgb, it['s'])
    return items


# ---------------------------------------------------------------- 名前の文字(中央そろえで、行を組み直す)
def set_name(tile, name):
    nt = finds(tile, 'SeasonPassRewardTileNameText')[0]
    ns = finds(tile, 'SeasonPassRewardTileName')[0]
    old = texts(nt)[0]
    size = float(re.search(r'font-size:([\d.]+)px', old['s']).group(1))
    wt = int(re.search(r'font-weight:(\d+)', old['s']).group(1))
    lh = old['line'][1]
    maxw = ns['r'][2] - 12
    words, lines, cur = name.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if tw(t, size, wt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    ws = [tw(ln, size, wt) for ln in lines]
    cx = ns['r'][0] + ns['r'][2] / 2
    cy = nt['r'][1] + nt['r'][3] / 2
    y0 = cy - len(lines) * lh / 2
    nt['r'] = [round(cx - max(ws) / 2 - 2, 2), round(y0, 2), round(max(ws) + 4, 2), round(len(lines) * lh, 2)]
    new = []
    for k, (ln, w) in enumerate(zip(lines, ws)):
        it = copy.deepcopy(old)
        it['txt'] = ln
        it['r'] = [round(cx - w / 2, 2), round(y0 + k * lh, 2), round(w, 2), lh]
        it['line'] = [lh, lh, 1]
        it['ch'] = []
        new.append(it)
    nt['ch'] = [c for c in nt['ch'] if c['t'] != 'text'] + new


def set_icon_img(tile, src, fit='contain'):
    ic = finds(tile, 'SeasonPassRewardIcon')[0]
    r_ = ic['r']
    flt = ''     # 未解放のマスは、本家が絵に filter(彩度 .6・明るさ .65 = 薄灰色っぽく)をかけている。置き換えても同じにする
    for x in walk(ic):
        m = re.search(r'filter:[^;]+;', x.get('s', ''))
        if m and 'saturate' in m.group(0):
            flt = m.group(0)
            break
    ic['ch'] = [{'i': 0, 'd': 0, 't': 'img', 'k': 'SeasonPassRewardIconPreview', 'r': list(r_), 'src': src,
                 's': 'object-fit:%s;%s' % (fit, flt), 'ch': []}]


def set_xp(tile, mult):
    for t in texts(finds(tile, 'SeasonPassRewardIcon')[0]):
        if t['txt'].strip().endswith('×'):
            t['txt'] = '%s×' % mult


def columns(roots):
    """各列の (有料のマス, 無料のマス) と、それを入れているスロット"""
    cols = [x for r_ in roots for x in finds(r_, 'SeasonPassTrackColumn')]
    out = []
    for c in cols:
        hy = finds(c, 'SeasonPassTrackSlot-hyper')[0]
        fr = finds(c, 'SeasonPassTrackSlot-free')[0]
        out.append((finds(hy, 'SeasonPassRewardTile')[0], finds(fr, 'SeasonPassRewardTile')[0], hy, fr))
    return out


# ---------------------------------------------------------------- Ultra の中身(本家と同じ並び。種類はそのまま、中身だけ)
# 有料(Hyper の段): 並びは公式と変えてよい。種類: img(画像) / xp / coinP(Pirates Gold) / coinG(Greenville Gold) / tick(SMP 宝くじ) / gem(ジェム袋)
UP = {
    1: ('img', 'crown', 'Dragon 1/3: Crown'), 2: ('xp', 6), 3: ('img', 'fx_flames', 'Violet Flames Profile Effect'),
    4: ('gem', '+740 bonus on 2,100 SuperGems'), 5: ('img', 'wings', 'Dragon 2/3: Wings'), 6: ('xp', 6),
    7: ('img', 'th_em_roar', 'Dragon Roar Emote'), 8: ('coinP', '3,000 Pirates Gold'), 9: ('img', 'outfit', 'Dragon 3/3: Outfit'),
    10: ('xp', 6), 11: ('img', 'th_em_fire', 'Fire Breath Emote'), 12: ('tick', '36 SMP Lottery Tickets'),
    13: ('img', 'fx_starlight', 'Starlight Profile Effect'), 14: ('xp', 6), 15: ('coinG', '90,000 Greenville Gold'),
    16: ('img', 'fx_nebula', 'Violet Aurora Profile Effect'), 17: ('gem2', '+2,600 bonus on 5,250 SuperGems'), 18: ('xp', 6),
    19: ('coinP', '8,000 Pirates Gold'), 20: ('img', 'pet', 'Baby Dragon Pet'),
}
# 無料の段: 服・効果・エモートだけ差し替え(コイン・チケット・ジェム・XP は本家と同じ)
FREE = {
    1: ('fx_ember', 'Ember Profile Effect'), 4: ('th_h1', 'Hatchling 1/4: Trousers'), 7: ('th_h2', 'Hatchling 2/4: Shoes'),
    10: ('th_em_claw', 'Claw Swipe Emote'), 13: ('th_h3', 'Hatchling 3/4: Hat'), 15: ('fx_smoke', 'Smoke Profile Effect'),
    20: ('th_h4', 'Hatchling 4/4: Sweater'),
}
FIT = {'fx_flames': 'cover', 'fx_starlight': 'cover', 'fx_nebula': 'cover', 'fx_ember': 'cover', 'fx_smoke': 'cover'}
TPL = {'img': 0, 'xp': 1, 'coinP': 7, 'tick': 13, 'gem': 16, 'coinG': 17, 'gem2': 18}    # 見本にする列(0 始まり。有料の段)


def fill_tiles(roots):
    cols = columns(roots)
    tpl = {k: copy.deepcopy(cols[i][0]) for k, i in TPL.items()}
    for n, (hy, fr, hslot, fslot) in enumerate(cols, 1):
        kind, *rest = UP[n]
        if n != 20:   # 最後の列(FINAL REWARD)は元のマスをそのまま使う。それ以外は、種類の見本を複製して置く
            new = copy.deepcopy(tpl[kind])
            shift(new, hy['r'][0] - new['r'][0], hy['r'][1] - new['r'][1])
            hslot['ch'][hslot['ch'].index(hy)] = new
            hy = new
        if kind == 'xp':
            set_xp(hy, rest[0])
            set_name(hy, '%s× XP for 15 min' % rest[0])
        elif kind == 'img':
            set_icon_img(hy, IMG[rest[0]], FIT.get(rest[0], 'contain'))
            set_name(hy, rest[1])
        else:
            set_name(hy, rest[0])
        spec = FREE.get(n)
        if spec:
            set_icon_img(fr, IMG[spec[0]], FIT.get(spec[0], 'contain'))
            set_name(fr, spec[1])


# ---------------------------------------------------------------- 上のバー・見出し・左の札
TABS = [('設定', 'Settings', 'O'), ('プレイヤー', 'Player', 'N'), ('ソーシャル', 'Social', None), ('Block Pass', 'Block Pass', None), ('Store', 'Store', None)]


def fix_top(roots):
    root = roots[0]
    # ウォレット: gem 99,999(カンマ付き)。+ ボタンを右へ
    wal = finds(root, 'PremiumCurrencyAmountBalance')[0]
    t = texts(wal)[0]
    size = float(re.search(r'font-size:([\d.]+)px', t['s']).group(1))
    w = tw('99,999', size, 900)
    dx = w - t['r'][2]
    t['txt'] = '99,999'
    t['r'][2] = round(w, 2)
    wal['r'][2] = round(wal['r'][2] + dx, 2)
    for x in walk(finds(root, 'StoreWalletPlusContainer')[0]):
        x['r'][0] = round(x['r'][0] + dx, 2)
    for x in walk(finds(root, 'StoreWallet')[0]):
        if has(x, 'StoreWallet'):
            x['r'][2] = round(x['r'][2] + dx, 2)
    # タブ: 日本語 → 英語にして、並べ直す(左右の余白 16.95、文字とキーの間 6.4、タブの間 16。全体は中央)
    inner = finds(root, 'EverythingMenuTabListInner')[0]
    tabs = [c for c in inner['ch'] if has(c, 'EverythingMenuTab')]
    GAP, PADL, PADR, KG = 16, 16.95, 17, 6.4
    layout = []
    for tab, (ja, en, key) in zip(tabs, TABS):
        txt = [x for x in walk(tab) if x['t'] == 'text' and x['txt'].strip() not in ('O', 'N')]
        sz = float(re.search(r'font-size:([\d.]+)px', txt[0]['s']).group(1))
        wt = int(re.search(r'font-weight:(\d+)', txt[0]['s']).group(1))
        t0 = txt[0]
        if has(tab, 'EverythingMenuTabActive'):
            emo = txt[0]
            emo['txt'] = EMOJI
            t0 = txt[1]
        if ja != en and 'Block' not in ja and 'Store' not in ja:
            t0['txt'] = en
        tww = tw(t0['txt'], sz, wt)
        layout.append((tab, t0, tww, key, sz, wt))
    widths = []
    for tab, t0, tww, key, sz, wt in layout:
        if has(tab, 'EverythingMenuTabActive'):
            widths.append(tab['r'][2])        # 絵文字つきは元の幅のまま
        elif key:
            widths.append(PADL + tww + KG + 29.11 + PADR)
        else:
            widths.append(tab['r'][2] - (t0['r'][2] - tww))
    total = sum(widths) + GAP * (len(widths) - 1)
    x = 960 - total / 2
    for (tab, t0, tww, key, sz, wt), w_ in zip(layout, widths):
        ox = tab['r'][0]
        for q in walk(tab):
            q['r'] = [round(q['r'][0] - ox + x, 2), q['r'][1], q['r'][2], q['r'][3]]
        tab['r'][2] = round(w_, 2)
        if not has(tab, 'EverythingMenuTabActive'):
            t0['r'][2] = round(tww, 2)
            if key:
                for q in walk(tab):
                    if has(q, 'EverythingMenuTabKey'):
                        q['r'][0] = round(x + PADL + tww + KG, 2)
                        for z in walk(q):
                            if z is not q:
                                z['r'][0] = round(q['r'][0] + (q['r'][2] - z['r'][2]) / 2, 2)
        x += w_ + GAP
    # 見出し: "Block Pass · 🐉 Dragon"(2行)
    tt = finds(root, 'SeasonPassHeaderTitle')[0]
    old = texts(tt)[0]
    lh = old['line'][1]
    tt['ch'] = []
    for k, ln in enumerate(TITLE):
        it = copy.deepcopy(old)
        it['txt'] = ln
        it['r'] = [old['r'][0], round(old['r'][1] + k * lh, 2), round(tw(ln, 30.4, 900) if k else max(old['r'][2], tw(ln, 30.4, 900)), 2), lh]
        it['line'] = [lh, lh, 1]
        it['ch'] = []
        tt['ch'].append(it)
    # 進捗: 0 / 2000 XP
    for q in walk(root):
        if q['t'] == 'text' and q['txt'].strip() == '0 / 1400 XP':
            q['txt'] = '0 / %s XP' % XPMAX
    # 左の札: HYPER → ULTRA、ロゴ、ボタン
    for q in walk(root):
        if q['t'] == 'text':
            if q['txt'].strip().upper() == 'HYPER':
                q['txt'] = RANK
            elif 'HyperRank' in q['txt']:
                q['txt'] = q['txt'].replace('HyperRank', RANK + 'Rank')
        if q['t'] == 'img' and has(q, 'HyperRankLogo'):
            q['src'] = LOGO
    # 左の札(チケット)と、ラベルの放射状の光線: 本家は rotate(傾き)・clip-path(切り欠き)・::after(光の筋)・::before(光線)を使っている。
    # 平らな部品には入らないので、本家のHTMLをそのまま取ったもの(renders/ticket_*.json)を差し込む
    lab = finds(root, 'SeasonPassTrackLabelHyper')[0]
    freelab = finds(root, 'SeasonPassTrackLabelFree')[0]
    rays = ('<div style="position:absolute;left:-210.46px;top:-168.6px;width:636.93px;height:636.93px;'
            'background-image:repeating-conic-gradient(rgba(@C@,.12) 0deg,rgba(@C@,.12) 7deg,rgba(0,0,0,0) 7deg,rgba(0,0,0,0) 18deg);'
            '-webkit-mask-image:radial-gradient(circle closest-side,#000 20%,rgba(0,0,0,.4));mask-image:radial-gradient(circle closest-side,#000 20%,rgba(0,0,0,.4))"></div>').replace('@C@', RAYC)

    def ticket(nm, label, ultra):
        import json
        d = json.load(open(os.path.join(R, 'ticket_%s.json' % nm), encoding='utf-8'))
        m, h = d['meta'], d['html']
        h = re.sub(r'(rgba?)\((\d+), (\d+), (\d+)', shift_rgb, h)
        if ultra:
            h = h.replace('>Hyper<', '>%s<' % RANK)
            h = re.sub(r'<img src="data:[^"]+"', '<img src="%s"' % LOGO, h, 1)
        tk = [c for c in label['ch'] if has(c, 'SeasonPassTicket')][0]
        wrap = ('<div style="position:absolute;left:0;top:0;width:%spx;height:%spx">%s</div>' % (m['w'], m['h'], h))
        raw = {'i': 0, 'd': 0, 't': 'raw', 'k': 'ticket', 'r': [round(m['cx'] - m['w'] / 2, 2), round(m['cy'] - m['h'] / 2, 2), m['w'], m['h']], 'raw': wrap, 'ch': []}
        label['ch'][label['ch'].index(tk)] = raw

    ticket('hyper', lab, True)
    ticket('free', freelab, False)
    lab['ch'].insert(0, {'i': 0, 'd': 0, 't': 'raw', 'k': 'rays', 'r': [lab['r'][0], lab['r'][1], 0, 0], 'raw': rays, 'ch': []})
    # (ボタンの「Get UltraRank」は、札とは別の部品)
    # 広告枠は消す(中身だけ。背景は残す)
    for q in walk(root):
        if has(q, 'EverythingMenuBannerDiv'):
            q['ch'] = []


def build(src, out_name):
    items = load(src)
    roots = to_tree(items)
    # 青 → 紫(画像の中身は変えない。タイルの画像は後から差し替えるので先に色だけ)
    roots_flat = recolor(to_flat(roots))
    roots = to_tree(roots_flat)
    fix_top(roots)
    fill_tiles(roots)
    # 親に filter(未解放の薄灰色)があるとき、平らにすると文字には掛からないので、中の文字にも同じ filter を付ける
    for r_ in roots:
        for n in walk(r_):
            m = re.search(r'filter:saturate[^;]+;', n.get('s', ''))
            if m and n['t'] != 'text':
                for q in walk(n):
                    if q['t'] == 'text' and 'filter:' not in q.get('s', ''):
                        q['s'] = q.get('s', '') + m.group(0)
    flat = to_flat(roots)
    body = '<div style="position:absolute;left:0;top:0;width:1920px;height:1080px;background:#1c1530"></div>' + render(flat)
    page = PAGE % dict(title=TITLE_TXT, bg='#1c1530', body=body)
    open(os.path.join(HERE, out_name), 'w', encoding='utf-8', newline='\n').write(page)
    print(out_name, len(page))


if __name__ == '__main__':
    build('pass_s0.json', 'ultrapass_fanmade.html')
    build('pass_s1.json', 'ultrapass_p2_fanmade.html')
