# megarank_fanmade.html と megarank_p2w_fanmade.html を、ヘッドレスの Edge で 3840×2160 の PNG にする
import os
import subprocess

EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
HERE = os.path.dirname(os.path.abspath(__file__))
for name in ('megarank_fanmade', 'megarank_p2w_fanmade'):
    out = os.path.join(HERE, name + '.png')
    page = 'file:///' + os.path.join(HERE, name + '.html').replace('\\', '/')
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1920,1080',
                    '--force-device-scale-factor=2', '--virtual-time-budget=6000', '--screenshot=' + out, page],
                   capture_output=True, timeout=100)
    print(name, os.path.getsize(out))
