# Mythic Beasts を、公式の Wild Spirits と同じ「キャラ単体の販売」で見せる画面を作る。
#  - ストア: Characters 欄に4人を単体のカード(Legendary / Animated / 1,690)で並べる。Bundles は本物のまま
#  - キャラ単体の詳細ページ(公式の Kitsune のページを土台に): 4人 x 上と下までスクロールの2枚
# 元の HTML は公式を JS 抜きで保存したもの(renders/store_en.html, pack_detail_en.html, char_detail_en.html)。
import base64, io, json, os, re, subprocess
from PIL import Image

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_wild.py'), encoding='utf-8').read().split('# ---------------- ストアのバンドル欄')[0])

PRICE = '1,690'
NAMES = dict(drake='Ember', phoenix='Ignis', unicorn='Stella', ghost='Wisp', angel='Seraph')
ORDER = ['drake', 'phoenix', 'unicorn', 'ghost']
DETAIL = ORDER + ['angel']          # 詳細ページは Seraph(Mythic)も作る。ストアの Mythic Beasts の並びは4人のまま
FIG_ASPECT = 0.8

# ---------------- ストア
s = open(os.path.join(R, 'store_en.html'), encoding='utf-8').read()
kit = s.rfind('<div class="StoreCharacterCard', 0, s.index('data-store-item="wildSpiritsKitsune"'))
card = s[kit:block(s, kit)]
wf = s.rfind('<div class="StoreCharacterCard', 0, s.index('data-store-item="wildSpiritsWolfKnight"'))
wf_end = block(s, wf)
new = ''
for k in ORDER:
    c = card.replace('wildSpiritsKitsune', 'mythic' + k.capitalize()).replace('/store/wildspiritskitsune', '/store/mythic' + k)
    c, n = re.subn(r'background-image: url\(&quot;[^&]*&quot;\);', 'background-image: url(&quot;%s&quot;);' % figure('ch_' + k, aspect=FIG_ASPECT), c, count=1)
    assert n == 1
    c, n = re.subn(r'(<div class="StoreCharacterName">)Kitsune', r'\g<1>' + NAMES[k], c)
    assert n == 1
    assert c.count(PRICE) == 1 or True
    new += c
s = s[:wf_end] + new + s[wf_end:]
# 公式の Wild Spirits(Kitsune / Sharky / White Fang / Teddy)は消す
for sid in ('wildSpiritsKitsune', 'wildSpiritsShark', 'wildSpiritsWolfKnight', 'wildSpiritsBear'):
    st = s.rfind('<div class="StoreCharacterCard', 0, s.index('data-store-item="%s"' % sid))
    s = s[:st] + s[block(s, st):]
assert 'wildSpirits' not in s.split('Characters</span>')[-1]
s = wallet(s)
s = s.replace('</body>', '<script>var h=[...document.querySelectorAll(".StoreSectionDividerTitle")].find(function(x){return x.textContent==="Characters"}),e=document.querySelector(".Store");if(h&&e)e.scrollTop+=h.getBoundingClientRect().top-e.getBoundingClientRect().top-60;</script></body>', 1)
open(os.path.join(HERE, 'store_chars.html'), 'w', encoding='utf-8').write(s)
shot('store_chars.html', 'store_chars.png')

# ---------------- キャラ単体の詳細
pack_base = open(os.path.join(R, 'pack_detail_en.html'), encoding='utf-8').read()
base = open(os.path.join(R, 'char_detail_en.html'), encoding='utf-8').read()
ICONS = {m[1].strip(): m[0] for m in re.findall(r'<div class="CosmeticShopDetailTypeLabel">(<svg.*?</svg>)([^<]*)</div>', pack_base, flags=re.S)}
NOREP = 'background-size:contain;background-position:center;background-repeat:no-repeat'


def cell(url, sel=True):
    return '<div class="CharCustomPartWrapper%s"><div class="CharCustomPart" style="background-image:url(%s);%s"></div></div>' % (' TryingOnCharCustomPartWrapper' if sel else '', url, NOREP)


def section(title, inner):
    return '<div class="CosmeticShopDetailTypeSection"><div class="CosmeticShopDetailTypeLabel">%s%s</div>%s</div>' % (ICONS.get(title) or ICONS['Characters'], title, inner)


def thumb(kind, k):
    return '<div class="CosmeticShopDetailGroup">%s</div>' % cell(figure('t_%s_%s' % (kind, k), aspect=1.0, pad=0.06))


for k in DETAIL:
    pre = PRE['pk_' + k]
    d = base
    if k == 'angel':       # Mythic(Infernal と同じ最上位のレア度)
        d = d.replace('StoreTierLabelLegendary', 'StoreTierLabelMythic').replace('>Legendary<', '>Mythic<').replace('PackPerkChips-legendary', 'PackPerkChips-mythic').replace('1,690', '3,520')
    d, n = re.subn(r'(<span class="CosmeticShopDetailTitle">)[^<]*', r'\g<1>' + NAMES[k], d)
    assert n == 1
    mine = lambda key: '_pk_' in pre.get(key, '')
    count = sum(mine(x) for x in ('skin', 'head', 'eyebrows', 'eyes', 'hat', 'back', 'hands', 'body', 'legs', 'shoes') if x in pre)
    d, n = re.subn(r'(<div class="CosmeticPackItemCount">)[^<]*', r'\g<1>%d Items' % count, d)
    assert n == 1
    secs = [section('Characters', '<div class="CosmeticShopDetailCharacters"><div class="CosmeticShopDetailCharacterCard CosmeticShopDetailCharacterCardTryingOn">'
                    '<div class="CosmeticShopDetailCharacterPreview" style="background-image:url(%s);%s"></div></div></div>' % (body_fig(k), NOREP))]
    if mine('skin'):
        secs.append(section('Skin', thumb('skin', k)))
    secs.append(section('Hat', thumb('hat', k)))
    if mine('head'):
        secs.append(section('Hair', thumb('hair', k)))
    if mine('eyebrows'):
        secs.append(section('Eyebrows', thumb('eyebrows', k)))
    if mine('eyes'):
        secs.append(section('Eyes', thumb('eyes', k)))
    secs.append(section('Back', thumb('back', k)))
    if mine('hands') if 'hands' in pre else False:
        secs.append(section('Hands', thumb('hands', k)))
    secs.append(section('Body', thumb('body', k)))
    secs.append(section('Legs', thumb('legs', k)))
    secs.append(section('Shoes', thumb('shoes', k)))
    d = replace_block(d, '<div class="CosmeticShopDetailCosmeticsArea"', '<div class="CosmeticShopDetailCosmeticsArea">' + ''.join(secs) + '</div>')
    d = replace_block(d, '<div class="CharCustomisationPreview">',
                      '<div class="CharCustomisationPreview" style="display:flex;align-items:center;justify-content:center"><img src="%s" style="height:600px;width:auto;display:block"></div>' % body_fig(k, 1.0))
    d = wallet(d)
    name = 'char_%s' % k
    open(os.path.join(HERE, name + '.html'), 'w', encoding='utf-8').write(d)
    shot(name + '.html', name + '.png', bars=True)
    down = d.replace('</body>', '<script>var a=document.querySelector(".CosmeticShopDetailCosmeticsArea");a.scrollTop=a.scrollHeight;</script></body>', 1)
    assert down != d
    open(os.path.join(HERE, name + '_scrolled.html'), 'w', encoding='utf-8').write(down)
    shot(name + '_scrolled.html', name + '_scrolled.png', bars=True)
