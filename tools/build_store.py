# 二次創作の新ストア画面(bloxd.io/store に「HyperGem のパック」と「UltraRank / MegaRank の枠」を足した画面)を作る。
#   元: ../assets/store/store_orig.html(本家ストアのHTMLを JS 抜きで保存。<base href=https://bloxd.io/> つき)
#   キャラ: ../assets/store/{hyper,ultra,mega}_tile2.png(470x352 の透過PNG。Hyper は雪だるま+Arthur タグ、Ultra/Mega は Arthur+そのランクの全パーツ)
#   使い方: 出したい場所に cd して  python build_store.py   → store_fanmade.html と store_fanmade_p1.png / _p2.png(3840x2160)ができる
import base64, colorsys, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets', 'store')          # スキルの assets/store
SRC = os.path.join(ASSETS, 'store_orig.html')
EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
s = open(SRC, encoding='utf-8').read()


# ---------------------------------------------------------------- 道具
def block(h, start):
    """start にある <div ...> から、対応する </div> の直後までを返す"""
    i, d = start, 0
    for m in re.finditer(r'<div\b|</div>', h[start:]):
        d += 1 if m.group(0) != '</div>' else -1
        if d == 0:
            return start + m.end()
    raise ValueError


def rot(rgb, deg):
    r, g, b = [v / 255 for v in rgb]
    h, l, sat = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb((h + deg / 360) % 1, l, sat)
    return 'rgb(%d,%d,%d)' % (round(r * 255), round(g * 255), round(b * 255))


def hexrot(hx, deg):
    hx = hx.lstrip('#')
    rgb = [int(hx[i:i + 2], 16) for i in (0, 2, 4)]
    c = rot(rgb, deg)
    return '#%02x%02x%02x' % tuple(int(x) for x in re.findall(r'\d+', c))


def png_uri(path):
    return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()



def add_hyper_buy(t, sg_price):
    """「Buy 30 days · [SuperGem] N」のボタンを複製して、HyperGem(SuperGem の3倍の価値)での値段のボタンを横に足す"""
    i = t.index('<div class="StoreCta StoreCtaLabelFirst"')
    j = block(t, i)
    c = t[i:j]
    hg = {'1,600': 550, '6,700': 2300, '8,800': 3000}[sg_price]        # HyperGem での値段(指定どおり)
    c2 = c.replace('StoreCta StoreCtaLabelFirst', 'StoreCta StoreCtaLabelFirst StoreCtaHyperGem').replace(sg_price + '</span>', '{:,}</span>'.format(hg))
    assert c2 != c
    return t[:j] + c2 + t[j:]


# ---------------------------------------------------------------- 1. HyperGem のパック(SuperGems の行を複製して、青い宝石・2.5倍の値段に)
i0 = s.index('<div class="PremiumCurrencyBundles StoreSuperGems"')
i1 = block(s, i0)
row = s[i0:i1]
# SuperGems 1個 = HyperGem 1/3個の価値(HyperGem は3倍の価値)。パックの個数は同じ段階のまま、値段だけ 2.5 倍(.99 に丸める)
PRICE = {'4.99': '12.49', '9.99': '24.99', '19.99': '49.99', '49.99': '124.99', '99.99': '249.99'}
hrow = row.replace('PremiumCurrencyBundles StoreSuperGems', 'PremiumCurrencyBundles StoreSuperGems StoreHyperGems')
hrow = re.sub(r'\$(\d+\.\d\d)', lambda m: '$' + PRICE[m.group(1)], hrow)      # 1回の置き換えで(順に替えると 19.99→49.99→124.99 と二重に替わる)
hrow = hrow.replace('SuperGems', 'HyperGems')
assert hrow.count('$') == 10, hrow.count('$')      # 各パック ボタンの表示と aria-label の2か所
s = s[:i1] + hrow + s[i1:]

# 上のバーの残高にも HyperGem を足す
w0 = s.index('<span class="StoreWallet">')
w1 = s.index('</span></span>', s.index('StoreWalletPlus', w0)) + len('</span></span>')   # StoreWallet の終わり
wallet = s[w0:w1]
bal0 = wallet.index('<span class="PremiumCurrencyAmount PremiumCurrencyAmountBalance">')
bal1 = wallet.index('</span>', bal0) + len('</span>')
bal = wallet[bal0:bal1].replace('PremiumCurrencyAmountBalance', 'PremiumCurrencyAmountBalance HyperBalance')
wallet2 = (wallet[:bal1] + bal + wallet[bal1:]).replace('>0</span>', '>99,999</span>')      # 残高は SuperGem も HyperGem も 99,999
s = s[:w0] + wallet2 + s[w1:]

# ---------------------------------------------------------------- 2. UltraRank / MegaRank の枠(HyperRank の枠を複製して、色を回して、中身を替える)
t0 = s.index('<div class="StoreTile StoreSuperRankTile StoreHyperRankTile"')
t1 = block(s, t0)
tile = s[t0:t1]
HY_HUE = 215
RANKS = [
    dict(id='Ultra', hue=276, png=os.path.join(ASSETS, 'ultra_tile2.png'), sub='Subscribe · $59.99/month', price='6,700',
         perks=['Everything in HyperRank', 'Ultra pets, wings &amp; crown', 'UltraRank nametag', 'No adverts &amp; 12 more']),
    dict(id='Mega', hue=357, png=os.path.join(ASSETS, 'mega_tile2.png'), sub='Subscribe · $79.99/month', price='8,800',
         perks=['Everything in UltraRank', 'Mega pets, aura &amp; ears', 'MegaRank nametag', 'No adverts &amp; 20 more']),
]


def recolour_logo(t, deg):
    def f(m):
        svg = base64.b64decode(m.group(1)).decode()
        svg = re.sub(r'#[0-9a-fA-F]{6}', lambda x: x.group(0) if x.group(0).lower() in ('#1a1f2e', '#ffffff') else hexrot(x.group(0), deg), svg)
        return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
    return re.sub(r'data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)', f, t)


made = []
for R in RANKS:
    deg = R['hue'] - HY_HUE
    t = tile.replace('StoreHyperRankTile', 'StoreHyperRankTile StoreRank' + R['id'] + 'Tile', 1)
    t = recolour_logo(t, deg)
    t = t.replace(' HyperRank</div>', ' %sRank</div>' % R['id'])
    t = t.replace('aria-label="HyperRank"', 'aria-label="%sRank"' % R['id'])
    t = t.replace('More homes &amp; protectors', R['perks'][0]).replace('Block Pass Hyper track', R['perks'][1])
    t = t.replace('HyperRank nametag', R['perks'][2]).replace('No adverts &amp; 6 more', R['perks'][3])
    t = t.replace('Subscribe · $11.99/month', R['sub']).replace('>1,600<', '>' + R['price'] + '<') \
         if '>1,600<' in t else t.replace('Subscribe · $11.99/month', R['sub']).replace('1,600</span>', R['price'] + '</span>')
    t = re.sub(r'<img id="hyperchar"[^>]*>', '<img id="rankchar" style="width:100%%;height:100%%;display:block" src="%s">' % png_uri(R['png']), t)
    bg = ('radial-gradient(circle at 78%% 42%%, %s, transparent 50%%), linear-gradient(135deg, %s, %s 58%%, %s)'
          % (rot((46, 128, 238), deg), rot((26, 31, 46), deg), rot((34, 42, 159), deg), rot((38, 113, 215), deg)))
    border = rot((79, 148, 241), deg)
    t = t.replace('role="button"', 'style="background:%s;border-color:%s" role="button"' % (bg, border), 1)
    t = t.replace('<span class="StoreSubscribeSave">Save 32%</span>', '')
    t = add_hyper_buy(t, R['price'])
    made.append(t)
# Hyper の枠は、キャラ画像(雪だるま)はそのままで、ネームタグだけ Arthur+開発者の印に替える(hyper_tile.png)。複製した2つを、HyperRank の枠のあとに並べる
tile = add_hyper_buy(tile, '1,600')
tile = re.sub(r'<img id="hyperchar"[^>]*>', '<img id="hyperchar" style="width:100%%;height:100%%;display:block" src="%s">' % png_uri(os.path.join(ASSETS, 'hyper_tile2.png')), tile)
s = s[:t0] + tile + s[t1:]
t1 = t0 + len(tile)
s = s[:t1] + ''.join(made) + s[t1:]

# ---------------------------------------------------------------- 3. CSS(色回し・青い宝石)
css = '''<style id="fanmade">
/* HyperGem: 赤い宝石の絵を青へ(色相を回す)。背景は、宝石と見分けがつくよう深い青緑に */
.StoreHyperGems .PremiumCurrencyIcon, .StoreHyperGems .PremiumCurrencyBundlePile img, .HyperBalance .PremiumCurrencyIcon { filter: hue-rotate(228deg) saturate(1.15) brightness(1.08); }
.StoreHyperGems .PremiumCurrencyBundle { background: radial-gradient(circle at 50% 52%, #1f9ee6, #1668c9 45%, #0a2f78) !important; }
.StoreHyperGems .PremiumCurrencyBundleBuy .PremiumCurrencyIcon { filter: hue-rotate(228deg); }
%s
/* 購入ボタンが3つ並ぶので、キャラの欄を少し狭くして、ボタンが1行に収まるようにする */
.StoreSuperRankTile.StoreHyperRankTile .StoreHyperRankTileStage { width: 25%; }
.StoreSuperRankTile.StoreHyperRankTile .StoreTileActions { flex-wrap: nowrap; }
/* キャラの絵は、欄の形に引き伸ばさず、縦横比のまま収める */
.StoreHyperRankTile .HyperRankStageLive img { object-fit: contain; }
/* スクロールバー(本家の見た目に近い、細い暗い溝と明るいつまみ) */
.Store { scrollbar-width: auto; }
.Store::-webkit-scrollbar { width: 16px; }
.Store::-webkit-scrollbar-track { background: rgba(0,0,0,.35); }
.Store::-webkit-scrollbar-thumb { background: #b4bad4; border: 3px solid rgba(0,0,0,.35); border-radius: 0; }
</style>'''
per = '.StoreHyperRankTile .StoreCtaHyperGem .PremiumCurrencyIcon { filter: hue-rotate(228deg) saturate(1.15) brightness(1.08); }\n'
for R in RANKS:
    deg = R['hue'] - HY_HUE
    c = 'StoreRank%sTile' % R['id']
    per += ('.%(c)s .HyperRankPerkIcon, .%(c)s .HyperRankStageGlow, .%(c)s .HyperRankStageFloor, .%(c)s .StoreTileActions .NewButton { filter: hue-rotate(%(d)ddeg); }\n'
            '.%(c)s .StoreTileActions .NewButton .PremiumCurrencyIcon { filter: hue-rotate(%(n)ddeg); }\n'
            '.%(c)s .StoreCtaHyperGem .NewButton .PremiumCurrencyIcon { filter: hue-rotate(%(h)ddeg) saturate(1.15) brightness(1.08) !important; }\n'
            '.StoreSuperRankTile.%(c)s:hover { border-color: %(b)s; }\n') % dict(c=c, d=deg, n=-deg, h=228 - deg, b=rot((63, 210, 242), deg))
s = s.replace('</head>', css.replace('%s', per) + '</head>', 1)

s = s.replace('<span>🎅</span>Block Pass', 'Block Pass')      # Block Pass の絵文字は付けない

# スクロール位置(#y=数字)。本家はスクロールする箱(.Store)の中身が動く
s = s.replace('</body>', '<script>var m=location.hash.match(/y=(\\d+)/);if(m){var e=document.querySelector(".Store");if(e)e.scrollTop=+m[1];}</script></body>', 1)
out = os.path.join(os.getcwd(), 'store_fanmade.html')
open(out, 'w', encoding='utf-8').write(s)
print('html', len(s))


# ---------------------------------------------------------------- 4. PNG(3840 幅)
def shot(name, w, h, frag):
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--window-size=%d,%d' % (w, h), '--force-device-scale-factor=2',
                    '--virtual-time-budget=8000', '--user-data-dir=C:/tmp/edgeprof', '--screenshot=' + os.path.join(os.getcwd(), name),
                    'file:///' + out.replace(os.sep, '/') + frag], capture_output=True)
    print(name, os.path.getsize(os.path.join(os.getcwd(), name)))


if __name__ == '__main__':
    shot('store_fanmade_p1.png', 1920, 1080, '')
    shot('store_fanmade_p2.png', 1920, 1080, '#y=1000')
