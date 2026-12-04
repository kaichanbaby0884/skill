# 本家 Block Pass 画面(1920x1080)を、1要素ごとの「位置・大きさ・色・フォント」に平らにしたもの(renders/pass_s0.json, pass_s1.json)から HTML を作る道具。
# 位置は画面の座標(スクロール後)。overflow が hidden の要素は、子をその枠で切り抜く。
import copy, html as _html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    items = json.load(open(os.path.join(HERE, 'renders', name), encoding='utf-8'))
    for it in items:
        if 'text' in it:
            it['txt'] = it.pop('text')
    return items


def has(it, cls):
    return cls in it['k'].split()


def find(items, cls, a=0, b=None):
    b = len(items) if b is None else b
    return [it for it in items[a:b] if has(it, cls)]


def end(items, it):
    return it.get('end', it['i'] + 1)


def _vis(it):
    if it.get('svg') or it.get('src'):
        return True
    if (it.get('txt') or '').strip():
        return True
    s = it.get('s', '')
    return 'background-color' in s or 'background-image' in s or 'box-shadow' in s or ('border-top-style:solid' in s and not re.search(r'border-top-width:0px', s)) or 'border-bottom-style:solid' in s or 'border-right-style:solid' in s or 'border-left-style:solid' in s


def render(items, a=0, b=None, ox=0, oy=0):
    """items[a:b] を絶対配置の HTML に。ox, oy は親(切り抜き枠)の左上。"""
    b = len(items) if b is None else b
    out = []
    i = a
    while i < b:
        it = items[i]
        x, y, w, h = it['r']
        e = min(end(items, it), b)
        if it.get('raw'):    # 手で作った HTML(回転・切り抜きのある部品)。r の左上が原点
            out.append('<div style="position:absolute;left:%spx;top:%spx;width:%spx;height:%spx">%s</div>' % (round(x - ox, 2), round(y - oy, 2), w, h, it['raw']))
            i = e
            continue
        s = it.get('s', '')
        pos = 'position:absolute;left:%spx;top:%spx;width:%spx;height:%spx;margin:0;box-sizing:border-box;' % (round(x - ox, 2), round(y - oy, 2), w, h)
        if it.get('svg'):
            svg = re.sub(r'^<svg ', '<svg style="%scolor:%s;fill:%s" ' % (pos, it.get('col', '#fff'), it.get('fill', 'currentColor')), it['svg'], 1)
            svg = re.sub(r'(<svg style="[^"]*") style="[^"]*"', r'\1', svg, 1)
            out.append(svg)
            i = e
            continue
        if it.get('src'):
            out.append('<img src="%s" style="%s">' % (it['src'], _html.escape(pos + s, quote=True)))
            i = e
            continue
        if it['t'] == 'text':
            ln = it.get('line') or [h, h, 1]
            ex = ('white-space:nowrap;line-height:%spx;' % h) if ln[2] == 1 else ('line-height:%spx;width:%spx;' % (ln[1], w + 2))
            out.append('<div style="%s">%s</div>' % (_html.escape(pos + 'display:block;' + ex + s, quote=True), _html.escape(it.get('txt') or '', quote=False)))
            i += 1
            continue
        clip = ('overflow-x:hidden' in s or 'overflow-y:hidden' in s or 'overflow-x:auto' in s or 'overflow-y:auto' in s or 'overflow-x:scroll' in s) and e > i + 1
        if clip:
            sty = re.sub(r'overflow-[xy]:[a-z]+;?', '', s)
            out.append('<div style="%s">%s</div>' % (_html.escape(pos + 'overflow:hidden;' + sty, quote=True), render(items, i + 1, e, x, y)))
            i = e
            continue
        if _vis(it):
            out.append('<div style="%s"></div>' % _html.escape(pos + s, quote=True))
        i += 1
    return ''.join(out)


PAGE = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%(title)s</title><style>html,body{margin:0;height:100%%;overflow:hidden;background:%(bg)s}'
        '#s{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0;overflow:hidden;color:#fff;user-select:none}</style></head>'
        '<body><div id="s">%(body)s</div><script>function fit(){var s=document.getElementById("s"),k=Math.min(innerWidth/1920,innerHeight/1080);'
        's.style.transform="scale("+k+")";s.style.left=(innerWidth-1920*k)/2+"px";s.style.top=(innerHeight-1080*k)/2+"px"}addEventListener("resize",fit);fit()</script></body></html>')
