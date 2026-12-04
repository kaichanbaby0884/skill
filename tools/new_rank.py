# 新しいランク(例: Giga)用の作業フォルダを作る。
#   python new_rank.py <作業場所> <名前>      例: python new_rank.py C:\work giga
# できるもの:
#   <作業場所>\hyperrank-preview\hyperrank_16x9.html   … 画面の枠(上のバー・タイトル)の元。gen_page.py が相対パスで読む
#   <作業場所>\<名前>-preview\                           … ここで作業する(スクリプト一式 + renders\ に素材)
# 最初は Mega を雛形にコピーする。中の mega / Mega / 赤 などを、新しいランクの名前・色・部品に書き換えて使う。
import os, shutil, sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ws, name = sys.argv[1], sys.argv[2].lower()
work = os.path.join(ws, name + '-preview')
os.makedirs(os.path.join(ws, 'hyperrank-preview'), exist_ok=True)
os.makedirs(os.path.join(work, 'renders'), exist_ok=True)
shutil.copy(os.path.join(SK, 'assets', 'hyperrank_16x9.html'), os.path.join(ws, 'hyperrank-preview', 'hyperrank_16x9.html'))
for f in ('partslib.py', 'snap.py', 'export_png.py', 'recv.py', 'srv.py', 'capture_viewer.js'):
    shutil.copy(os.path.join(SK, 'tools', f), work)
for f in ('skinviewer_base.html', 'snap2.json', 'logo_src.svg'):
    shutil.copy(os.path.join(SK, 'assets', f), os.path.join(work, 'renders', f))
for src, dst in (('gen_mega_parts.py', 'gen_parts.py'), ('gen_mega.py', 'gen_page.py')):
    t = open(os.path.join(SK, 'tools', src), encoding='utf-8').read()
    t = t.replace('megarank', name + 'rank').replace('skinviewer_mega', 'skinviewer_' + name)
    open(os.path.join(work, dst), 'w', encoding='utf-8').write(t)
e = open(os.path.join(work, 'export_png.py'), encoding='utf-8').read().replace('megarank', name + 'rank')
open(os.path.join(work, 'export_png.py'), 'w', encoding='utf-8').write(e)
print('作業フォルダ:', work)
print('次: gen_parts.py(部品)→ ビューアで撮影 → gen_page.py(画面)→ export_png.py。手順は SKILL.md')
