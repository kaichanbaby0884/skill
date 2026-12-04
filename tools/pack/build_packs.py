# オリジナル3パックの画面を作る: ストアのバンドル欄 1枚 + パック詳細 3枚(3840x2160)。
# 元: スキルの store_orig.html(ストア)と renders/pack_detail.html(詳細ページを JS 抜きで保存)。絵は renders/ の自作キャラ。
import base64, io, os, re, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'renders')
EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
GEM = '99,999'

PACKS = [
    dict(id='sweets', name='Sweets', tier='Rare', price='1,000', chars=['mille', 'berry', 'choco', 'soda'], old='highSociety', emotes=[], face='mille',
         bg='radial-gradient(circle at 12px 12px, rgba(255,255,255,.5) 5px, transparent 6px) 0 0/46px 46px, radial-gradient(circle at 35px 35px, rgba(255,214,102,.55) 4px, transparent 5px) 0 0/46px 46px, linear-gradient(160deg,#ff9ec4,#e0619a 55%,#8a3a6a)'),
    dict(id='deepSea', name='Deep Sea', tier='Epic', price='1,500', chars=['diver', 'jelly', 'octo', 'lantern'], old='bee', emotes=[('jellyFloat', 'Jellyfish Float')], face='diver',
         bg='radial-gradient(circle at 20px 20px, transparent 9px, rgba(190,240,255,.35) 10px, transparent 12px) 0 0/90px 74px, radial-gradient(circle at 60px 50px, transparent 4px, rgba(190,240,255,.3) 5px, transparent 7px) 0 0/90px 74px, linear-gradient(180deg,#2fb6d8,#14608f 50%,#07203f)'),
    dict(id='samurai', name='Samurai', tier='Legendary', price='2,750', chars=['musha', 'tomoe', 'kage', 'ronin'], old='medieval', emotes=[('katanaSlash', 'Katana Slash'), ('ninjaSign', 'Ninja Sign')], face='musha',
         bg='radial-gradient(circle at 76% 26%, #ffd9a0 0 8%, rgba(255,150,90,.35) 9%, transparent 22%), repeating-radial-gradient(circle at 50% 100%, transparent 0 22px, rgba(255,225,170,.13) 23px 25px) 0 0/96px 48px, linear-gradient(180deg,#8f2530,#4a1620 55%,#170a10)'),
]
import json
PRE = json.load(open(os.path.join(HERE, 'packs.json')))['presets']
KEYS = ['skin', 'head', 'eyebrows', 'eyes', 'hat', 'back', 'body', 'legs', 'shoes']


def items(p):      # パックの実際の部品数(公式の肌と「なし」は数えない)
    return sum('_pk_' in PRE['pk_' + c][k] for c in p['chars'] for k in KEYS) + len(p.get('emotes', [])) + 1      # + エモート + Profile Effect



def uri(im):
    b = io.BytesIO()
    im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def figure(name, aspect=0.5, pad=0.02):
    """切り抜いて、足元をそろえた縦長の透明キャンバスに置く"""
    im = Image.open(os.path.join(R, name + '.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    h = int(max(im.height, im.width / aspect) * (1 + pad * 2))
    w = int(h * aspect)
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    c.alpha_composite(im, ((w - im.width) // 2, h - im.height - int(h * pad)))
    return uri(c)


def window():
    ids = [c for p in PACKS for c in p['chars']]
    boxes = [Image.open(os.path.join(R, 'ch_%s.png' % c)).getchannel('A').getbbox() for c in ids]
    return min(b[1] for b in boxes) - 6, max(b[3] for b in boxes) + 6


def outline(im, px=2):
    from PIL import ImageFilter
    alpha = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(px * 2 + 1))
    rim = Image.new('RGBA', im.size, (255, 255, 255, 0))
    rim.putalpha(alpha)
    rim.alpha_composite(im)
    return rim


def body_fig(cid, aspect=0.64):
    im = Image.open(os.path.join(R, 'ch_%s.png' % cid)).convert('RGBA')
    top, bot = window()
    w = int((bot - top) * aspect)
    cx = im.width // 2
    return uri(outline(im.crop((cx - w // 2, top, cx - w // 2 + w, bot))))


def block(h, start):
    d = 0
    for m in re.finditer(r'<div\b|</div>', h[start:]):
        d += 1 if m.group(0) != '</div>' else -1
        if d == 0:
            return start + m.end()
    raise ValueError


def replace_block(h, marker, new, start=0):
    i = h.index(marker, start)
    return h[:i] + new + h[block(h, i):]


def wallet(s):
    n = s.count('PremiumCurrencyAmountBalance')
    s, k = re.subn(r'(PremiumCurrencyAmountBalance[^>]*>(?:<img[^>]*>)?)0<', r'\g<1>' + GEM + '<', s)
    assert k >= 1, ('残高が見つからない', n)
    return s.replace('<span>🎅</span>', '')


def bg_div(p, cls):
    return '<div class="PackBackground %s" style="position:absolute;inset:0;background:%s"></div>' % (cls, p['bg'])


def shot(html, png, frag='', bars=False):
    path = os.path.join(HERE, html)
    subprocess.run([EDGE, '--headless=new', '--disable-gpu'] + ([] if bars else ['--hide-scrollbars']) + ['--window-size=1920,1080', '--force-device-scale-factor=2',
                    '--virtual-time-budget=9000', '--user-data-dir=C:/tmp/edgeprof', '--screenshot=' + os.path.join(HERE, png),
                    'file:///' + path.replace(os.sep, '/') + frag], capture_output=True, timeout=100)
    print(png, os.path.getsize(os.path.join(HERE, png)))


# ---------------- ストアのバンドル欄
s = open(os.path.expanduser('~/.claude/skills/rank-store-screens/assets/store/store_orig.html'), encoding='utf-8').read()
s = open(os.path.join(R, 'store_en.html'), encoding='utf-8').read()
for p in PACKS:
    i = s.rfind('<div', 0, s.index('data-store-item="%s"' % p['old']))
    j = block(s, i)
    t = s[i:j]
    oldname = re.search(r'aria-label="([^"]+)"', t).group(1)
    t = t.replace('aria-label="%s"' % oldname, 'aria-label="%s"' % p['name']).replace(p['old'], p['id'])
    t = replace_block(t, '<div class="%sPackBackground' % (p['old'][0].upper() + p['old'][1:]), bg_div(p, 'PackBackgroundSimple'))
    chars = ''.join('<div class="StorePackCharacter" style="background-image:url(%s);background-size:contain;background-position:center bottom;background-repeat:no-repeat;transform:scale(1.2);transform-origin:center bottom"></div>' % body_fig(c) for c in p['chars'])
    t = replace_block(t, '<div class="StorePackCharacters">', '<div class="StorePackCharacters">' + chars + '</div>')
    t = re.sub(r'(<div class="StoreTileTitle">)[^<]*(<)', r'\g<1>%s\g<2>' % p['name'], t)
    t, k = re.subn(r'\d+ [Ii]tems', '%d items' % items(p), t)
    assert k == 1, t[-900:]
    s = s[:i] + t + s[j:]
s = wallet(s)
s = s.replace('</body>', '<script>var g=document.querySelector(".StorePackGrid"),e=document.querySelector(".Store");if(g&&e)e.scrollTop+=g.getBoundingClientRect().top-e.getBoundingClientRect().top-250;</script></body>', 1)
open(os.path.join(HERE, 'store_packs.html'), 'w', encoding='utf-8').write(s)
shot('store_packs.html', 'store_packs.png')

# ---------------- パック詳細(英語の Medieval のページを土台にする)
base = open(os.path.join(R, 'pack_detail_en.html'), encoding='utf-8').read()
ICONS = {m[1].strip(): m[0] for m in re.findall(r'<div class="CosmeticShopDetailTypeLabel">(<svg.*?</svg>)([^<]*)</div>', base, flags=re.S)}
EYE_ICON = ('<svg class="svg-inline--fa" viewBox="0 0 576 512"><path fill="currentColor" d="M288 32C160 32 64 128 0 256c64 128 160 224 288 224s224-96 288-224C512 128 416 32 288 32zm0 352a128 128 0 1 1 0-256 128 128 0 1 1 0 256zm0-192a64 64 0 1 0 0 128 64 64 0 1 0 0-128z"/></svg>')
NOREP = 'background-size:contain;background-position:center;background-repeat:no-repeat'


def cell(url, sel, extra=''):
    return '<div class="CharCustomPartWrapper%s"><div class="CharCustomPart" style="background-image:url(%s);%s%s"></div></div>' % (
        ' TryingOnCharCustomPartWrapper' if sel else '', url, NOREP, extra)


def part_row(kind, names):
    return '<div class="CosmeticShopDetailGroup">%s</div>' % ''.join(cell(figure('t_%s_%s' % (kind, n), aspect=1.0, pad=0.06), i == 0) for i, n in enumerate(names))


def section(title, inner):
    icon = ICONS.get(title) or (EYE_ICON if title == 'Eyes' else ICONS['Characters'])
    return '<div class="CosmeticShopDetailTypeSection"><div class="CosmeticShopDetailTypeLabel">%s%s</div>%s</div>' % (icon, title, inner)


def emote_row(p):
    return '<div class="CosmeticShopDetailGroup">%s</div>' % ''.join(
        '<div class="CharCustomPartWrapper EmoteCustomPartWrapper"><div class="CharCustomPart EmoteCustomPart"><div class="EmoteCustomPartIcon" style="background-image:url(%s)"></div>'
        '<span class="EmoteCustomPartLabel SmallTextBold">%s</span></div></div>' % (figure('e_' + i, aspect=1.0, pad=0.1), n) for i, n in p['emotes'])


# ---- チャットに出る Profile Effect: 公式の札の HTML をそのまま使い、地の柄と顔と名前だけ差し替える
MOTIF = {
    'sweets': ('#7a2a52', '<circle cx="12" cy="12" r="6" fill="none" stroke="#ff9ec4" stroke-width="4"/><rect x="27" y="22" width="9" height="3" rx="1.5" fill="#ffd36a" transform="rotate(35 31 23)"/>'),
    'deepSea': ('#0a3a60', '<circle cx="12" cy="13" r="6" fill="none" stroke="#6fd6f0" stroke-width="2"/><circle cx="30" cy="27" r="3" fill="none" stroke="#6fd6f0" stroke-width="1.5"/>'),
    'samurai': ('#5a1620', '<path d="M2 34a16 16 0 0 1 32 0M10 34a8 8 0 0 1 16 0" fill="none" stroke="#d9904a" stroke-width="2.5"/><circle cx="33" cy="9" r="3" fill="#ffb0c8"/>'),
}


def motif_bg(pid):
    col, shapes = MOTIF[pid]
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">%s</svg>' % shapes
    url = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
    return ('<div class="PackBackground PackBackgroundSimple ProfilePreviewBackground">'
            '<div style="position:absolute;inset:0;background:%s"></div>'
            '<div style="position:absolute;inset:0;background:url(%s) 6px 2px/40px 40px;opacity:.95"></div>'
            '<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 45%% 50%%,rgba(255,255,255,.1),rgba(0,0,0,.34) 100%%)"></div></div>') % (col, url)


def effect_row(p):
    i = base.index('<div class="ProfilePreview">')
    card = base[i:block(base, i)]
    j = card.index('<div class="MedievalPackBackground')
    card = card[:j] + motif_bg(p['id']) + card[block(card, j):]
    face = Image.open(os.path.join(R, 'face_%s.png' % p['face'])).convert('RGBA')
    face = face.crop(face.getbbox())
    side = max(face.size)
    sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    sq.paste(face, ((side - face.width) // 2, (side - face.height) // 2))
    card = replace_block(card, '<div class="ProfilePicture">',
                         '<div class="ProfilePicture"><img alt="" style="position:absolute;left:-12%%;top:-12%%;width:124%%;height:124%%" src="%s"></div>' % uri(sq))
    card, k = re.subn(r'(<div class="TextFromServerEntityName"[^>]*>)[^<]*', r'\g<1>Arthur', card)
    assert k == 1
    return ('<div class="CosmeticShopDetailGroup"><div class="CharCustomPartWrapper CharCustomPartWrapperProfileEffect">'
            '<div class="CharCustomPart CharCustomProfileEffect">' + card + '</div></div></div>')


def have(p, key):
    return [c for c in p['chars'] if '_pk_' in PRE['pk_' + c][key]]


for p in PACKS:
    d = base
    i = d.index('<div class="MedievalPackBackground')
    d = d[:i] + bg_div(p, '') + d[block(d, i):]
    d, k = re.subn(r'(<span class="CosmeticShopDetailTitle">)[^<]*', r'\g<1>' + p['name'], d)
    assert k == 1
    d = d.replace('StoreTierLabel StoreTierLabelLegendary CosmeticShopDetailTier">Legendary', 'StoreTierLabel StoreTierLabel%s CosmeticShopDetailTier">%s' % (p['tier'], p['tier']))
    d = d.replace('PackPerkChips-legendary', 'PackPerkChips-' + p['tier'].lower())
    d, k = re.subn(r'(<div class="CosmeticPackItemCount">)[^<]*', r'\g<1>%d Items' % items(p), d)
    assert k == 1
    i = d.index('<div class="PackPerkChips')
    j = d.index('<div class="CosmeticShopDetailBody">')
    chips = re.findall(r'<span class="PackPerkChip[^"]*">.*?</span>', d[i:j], flags=re.S)
    emo_t = next(c for c in chips if 'Emote:' in c)
    star = next(c for c in chips if 'Profile effect' in c)
    chips = [re.sub(r'Emote: [^<]+', 'Emote: ' + n, emo_t) for _, n in p['emotes']] + [c for c in chips if '3D parts' in c or 'characters' in c] + [star]
    head = d[i:d.index('>', i) + 1]
    d = d[:i] + head + ''.join(chips) + '</div>' + d[j:]
    cards = ''.join('<div class="CosmeticShopDetailCharacterCard%s"><div class="CosmeticShopDetailCharacterPreview" style="background-image:url(%s);%s"></div></div>'
                    % (' CosmeticShopDetailCharacterCardTryingOn' if n == 0 else '', body_fig(c), NOREP) for n, c in enumerate(p['chars']))
    secs = [section('Characters', '<div class="CosmeticShopDetailCharacters">' + cards + '</div>')]
    if p['emotes']:
        secs.append(section('Emotes', emote_row(p)))
    skins = [c for c in p['chars'] if PRE['pk_' + c]['skin'].startswith('skin_pk_')]
    if skins:
        secs.append(section('Skin', '<div class="CosmeticShopDetailGroup">%s</div>' % ''.join(cell(figure('t_skin_' + c, aspect=1.0, pad=0.06), True) for c in skins)))
    secs.append(section('Hat', part_row('hat', have(p, 'hat'))))
    secs.append(section('Hair', part_row('hair', have(p, 'head'))))
    if have(p, 'eyes'):
        secs.append(section('Eyes', part_row('eyes', have(p, 'eyes'))))
    for title, kind, key in (('Back', 'back', 'back'), ('Body', 'body', 'body'), ('Legs', 'legs', 'legs'), ('Shoes', 'shoes', 'shoes')):
        if have(p, key):
            secs.append(section(title, part_row(kind, have(p, key))))
    secs.append(section('Profile Effect', effect_row(p)))
    area = '<div class="CosmeticShopDetailCosmeticsArea">' + ''.join(secs) + '</div>'
    d = replace_block(d, '<div class="CosmeticShopDetailCosmeticsArea"', area)
    d = replace_block(d, '<div class="CharCustomisationPreview">',
                      '<div class="CharCustomisationPreview" style="display:flex;align-items:center;justify-content:center"><img src="%s" style="height:600px;width:auto;display:block"></div>' % body_fig(p['chars'][0], 0.78))
    d, k = re.subn(r'(class="PremiumCurrencyAmount CosmeticPackPrice"><img[^>]*>)2,750', r'\g<1>' + p['price'], d)
    assert k == 1
    d = wallet(d)
    d = re.sub(r'Kaichanbaby[A-Za-z0-9_]*', 'Arthur', d)
    name = 'pack_%s' % p['id']
    open(os.path.join(HERE, name + '.html'), 'w', encoding='utf-8').write(d)
    shot(name + '.html', name + '.png', bars=True)
    for suf, js in (('_mid', '(a.scrollHeight-a.clientHeight)/2'), ('_scrolled', 'a.scrollHeight')):
        down = d.replace('</body>', '<script>var a=document.querySelector(".CosmeticShopDetailCosmeticsArea");a.scrollTop=%s;</script></body>' % js, 1)
        assert down != d
        open(os.path.join(HERE, name + suf + '.html'), 'w', encoding='utf-8').write(down)
        shot(name + suf + '.html', name + suf + '.png', bars=True)
