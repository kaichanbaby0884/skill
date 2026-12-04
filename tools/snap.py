# 本家の HyperRank ストア(1920x1080)から取り出した部品(renders/snap2.json)を、そのままの寸法で HTML にして、中身を差し替えて使う道具。
# snap2.json は、本家ページの1要素ごとの「位置・大きさ・色・フォント」(計算済みスタイル)を並べたもの。
# 全部を絶対配置で並べるので、本家と同じ寸法になる。行や欄は、小さな部品(スライス)として複製・移動できる。
import copy, html as _html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = json.load(open(os.path.join(HERE, 'renders', 'snap2.json'), encoding='utf-8'))
for _v in SNAP.values():
    for _it in _v:
        if 'text' in _it:
            _it['txt'] = _it.pop('text')


class Part:
    """部品 = 要素の並び(深さ優先)。位置は画面の座標。"""
    def __init__(self, items):
        self.items = items

    def clone(self):
        return Part(copy.deepcopy(self.items))

    def shift(self, dx=0, dy=0):
        for it in self.items:
            it['r'][0] = round(it['r'][0] + dx, 2)
            it['r'][1] = round(it['r'][1] + dy, 2)
        return self

    @property
    def box(self):
        return self.items[0]['r']

    def find(self, cls, nth=None):
        r = [it for it in self.items if cls in it['k'].split()]
        return r if nth is None else r[nth]

    def sub(self, cls, nth=0):
        """class を持つ nth 番目の要素とその子孫だけを、新しい部品として取り出す(複製)"""
        it = [x for x in self.items if cls in x['k'].split()][nth]   # 読み込んだ直後の部品でだけ使う(i が並び順と一致)
        a, b = it['i'], it.get('end', it['i'] + 1)
        sl = copy.deepcopy(self.items[a:b])
        for x in sl:
            x['i'] -= a
            if 'end' in x:
                x['end'] -= a
        return Part(sl)

    def set_text(self, cls, text, nth=0):
        self.find(cls, nth)['txt'] = text
        return self

    def add(self, other):
        self.items += other.items
        return self


def load(name):
    return Part(copy.deepcopy(SNAP[name]))


def _vis(it):
    if it.get('svg') or it.get('src') or it.get('html'):
        return True
    if (it.get('txt') or '').strip():
        return True
    s = it.get('s', '')
    return 'background-color' in s or 'background-image' in s or 'box-shadow' in s or bool(re.search(r'border-(top|right|bottom|left)-width:(?!0px)[^;]*;border-(top|right|bottom|left)-width', s) and 'border-top-style:solid' in s)


def render(part, clip=None):
    out = []
    for it in part.items:
        if not _vis(it):
            continue
        x, y, w, h = it['r']
        pos = 'position:absolute;left:%spx;top:%spx;width:%spx;height:%spx;margin:0;box-sizing:border-box;' % (x, y, w, h)
        if it.get('svg'):
            svg = re.sub(r'^<svg ', '<svg style="%scolor:%s;fill:%s" ' % (pos, it.get('col', '#fff'), it.get('fill', 'currentColor')), it['svg'], 1)
            svg = re.sub(r'(<svg style="[^"]*") style="[^"]*"', r'\1', svg, 1)
            out.append(svg)
        elif it.get('html'):
            out.append('<div style="%s">%s</div>' % (_html.escape(pos + 'display:flex;align-items:center;justify-content:center;' + it.get('s', ''), quote=True), it['html']))
        elif it.get('src'):
            out.append('<img src="%s" style="%s">' % (it['src'], _html.escape(pos + it.get('s', ''), quote=True)))
        else:
            txt = _html.escape(it.get('txt') or '', quote=False)
            ex = ''
            if it['t'] == 'text':
                ln = it.get('line') or [h, h, 1]
                ex = ('white-space:nowrap;line-height:%spx;' % h) if ln[2] == 1 else ('line-height:%spx;width:%spx;' % (ln[1], w + 2))
            out.append('<div style="%s">%s</div>' % (_html.escape(pos + 'display:block;' + ex + it.get('s', ''), quote=True), txt))
    return ''.join(out)
