# 全部入りビューア(ローカル専用・公開しない): 最新の ../skin-viewer/index.html を土台に、
# Ultra → Hatchling+ドラゴンのエモート → Mega+エモート → Gomi+エモート を順に足して skinviewer_ranks.html を作る。
# 各ランクの生成スクリプトは書き換えず、読み込んで SRC / OUT と差し込み位置だけを合わせて実行する。
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = lambda *a: os.path.join(ROOT, *a)
sys.path.insert(0, P('megarank-preview'))
WORK = os.path.join(HERE, '_work.html')
OUT = os.path.join(HERE, 'skinviewer_ranks.html')

s = open(P('skin-viewer', 'index.html'), encoding='utf-8').read()
base = open(P('megarank-preview', 'renders', 'skinviewer_base.html'), encoding='utf-8').read()
# 紫マント(cape_ultra)と ULTRA のネームタグを、土台に足す
m = re.search(r'"cape_ultra":"[A-Za-z0-9+/=]+"', base)
prev = re.search(r'"(\w+)":"[A-Za-z0-9+/=]+",$', base[:m.start()]).group(1)
mp = re.search(r'"%s":"[A-Za-z0-9+/=]+"' % prev, s)
assert mp, 'マントの入れ先が見つからない: ' + prev
s = s[:mp.end()] + ',' + m.group(0) + s[mp.end():]
ultra = re.search(r"\n  ultra:\{label:'ULTRA'[^\n]*", base).group(0)
h = re.search(r"\n  hyper:\{label:'HYPER'[^\n]*", s).group(0)
s = s.replace(h, h + ultra, 1)
open(WORK, 'w', encoding='utf-8', newline='').write(s)


def add_lists(s, pet, aura):
    m = re.search(r"lay==='pet'\?\[([^\]]*)\]:lay==='aura'\?\[([^\]]*)\]", s)
    return s[:m.start()] + "lay==='pet'?[%s,'%s']:lay==='aura'?[%s,'%s']" % (m.group(1), pet, m.group(2), aura) + s[m.end():]


def add_rank(s, line):
    m = re.search(r"\n  ultra:\{label:'ULTRA'[^\n]*", s)
    return s[:m.end()] + '\n  ' + line + s[m.end():]


def run(script, name):
    code = open(script, encoding='utf-8').read()
    code, n1 = re.subn(r'(?m)^SRC = .*$', lambda m: 'SRC = %r' % WORK, code, count=1)
    code, n2 = re.subn(r'(?m)^OUT = .*$', lambda m: 'OUT = %r' % WORK, code, count=1)
    assert n1 == 1 and n2 == 1, script
    # ペット・オーラの一覧への追加は、前のランクが足した後でも効くようにする
    code = re.sub(r'''(?m)^a = "lay==='pet'\?.*\nassert s\.count\(a\) == 1\ns = s\.replace\(a, "lay==='pet'\?.*?'(pet_\w+)'\]:lay==='aura'\?.*?'(aura_\w+)'\]"\)$''',
                  r"s = add_lists(s, '\1', '\2')", code)
    # ネームタグのランク
    code = re.sub(r'''(?m)^a = "ultra:\{label:'ULTRA'.*\nassert s\.count\(a\) == 1\ns = s\.replace\(a, a \+ "\\n  (.*)"\)$''',
                  lambda m: 's = add_rank(s, %r)' % m.group(1), code)
    g = {'__file__': script, '__name__': name, 'add_lists': add_lists, 'add_rank': add_rank}
    print('==', name)
    exec(compile(code, script, 'exec'), g)


run(P('ultrarank-preview', 'gen_parts.py'), 'ultra')
run(P('ultrapass-preview', 'gen_pass_parts.py'), 'hatchling')
run(P('rank-skinviewer', 'gen_rank_viewer.py'), 'mega')
run(P('lose-preview', 'gen_parts.py'), 'gomi')
sys.path.insert(0, P('pack-preview'))
run(P('pack-preview', 'gen_pack_parts.py'), 'packs')
os.replace(WORK, OUT)
