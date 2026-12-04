# Player タブ > Characters(カスタマイズ画面)に、Wild Spirits と同じ「4人セット」として Mythic Beasts を足した画面を作る。
# 元は公式の画面を JS 抜きで保存したもの(renders/player_chars_en.html。node save_player.js で取り直せる)。
import base64, io, os, re, subprocess
from PIL import Image

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_wild.py'), encoding='utf-8').read().split('# ---------------- ストアのバンドル欄')[0])

ORDER = ['drake', 'phoenix', 'unicorn', 'ghost']
s = open(os.path.join(R, 'player_chars_en.html'), encoding='utf-8').read()
i = s.rfind('<div class="CosmeticPackGroup"', 0, s.index('>Wild Spirits<'))
j = block(s, i)
grp = s[i:j]
new = grp.replace('>Wild Spirits<', '>Mythic Beasts<')
urls = re.findall(r'background-image: url\(&quot;[^&]*&quot;\);', new)
assert len(urls) == 4, urls
for k, u in zip(ORDER, urls):
    new = new.replace(u, 'background-image: url(&quot;%s&quot;);' % figure('ch_' + k, aspect=0.62, pad=0.02), 1)
s = s[:i] + new + s[j:]          # 公式の Wild Spirits の枠は、Mythic Beasts に置き換える(消す)
s, n = re.subn(r'(?<=>)[A-Z][a-z]+[A-Z][a-z]+\d{5,8}(?=<)', 'Arthur', s)
s = re.sub(r'(value="|/player/)[A-Z][a-z]+[A-Z][a-z]+\d{5,8}', r'\g<1>Arthur', s)


def rename_tag(html):
    """右のプレイヤー像は、名前の札ごと1枚の絵になっている。札を消して、Arthur の札を同じ作りで描き直す"""
    from PIL import ImageDraw, ImageFont
    i = html.index('<div class="CharCustomisationPreview"')
    m = re.compile(r'src="data:image/png;base64,([^"]+)"').search(html, i)
    im = Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGBA')
    tag = im.crop((0, 0, im.width, 52)).getchannel('A').getbbox()
    px = im.load()
    for y in range(0, 52):
        for x in range(tag[0], tag[2]):
            px[x, y] = (0, 0, 0, 0)
    font = ImageFont.truetype('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf', 41)
    w = int(font.getlength('Arthur'))
    cx = (tag[0] + tag[2]) // 2
    x0, x1 = cx - w // 2 - 14, cx + w // 2 + 14
    d = ImageDraw.Draw(im)
    d.rectangle([x0, 0, x1, 49], fill=(34, 40, 59, 255))
    d.text((cx - w // 2, 3), 'Arthur', font=font, fill=(223, 248, 255, 255), stroke_width=2, stroke_fill=(16, 24, 40, 255))
    b = io.BytesIO()
    im.save(b, 'PNG')
    return html[:m.start(1)] + base64.b64encode(b.getvalue()).decode() + html[m.end(1):]


s = rename_tag(s)
s = wallet(s)
s = s.replace('</body>', '<script>var t=[...document.querySelectorAll(".CosmeticPackGroupLabelName")].find(function(x){return x.textContent==="Mythic Beasts"}),g=t.closest(".CosmeticPackGroup"),sc=g.parentElement;while(sc&&sc.scrollHeight<=sc.clientHeight)sc=sc.parentElement;sc.scrollTop+=g.getBoundingClientRect().top-sc.getBoundingClientRect().top-6;</script></body>', 1)
open(os.path.join(HERE, 'player_chars.html'), 'w', encoding='utf-8').write(s)
shot('player_chars.html', 'player_chars.png', bars=True)
