# ultrapass_fanmade.html / ultrapass_p2_fanmade.html を 3840x2160 の PNG にする
import os, subprocess
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
HERE = os.path.dirname(os.path.abspath(__file__))
for name in ('ultrapass_fanmade', 'ultrapass_p2_fanmade'):
    out = os.path.join(HERE, name + '.png')
    page = 'file:///' + os.path.join(HERE, name + '.html').replace(chr(92), '/')
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1920,1080',
                    '--force-device-scale-factor=2', '--virtual-time-budget=6000', '--screenshot=' + out, page],
                   capture_output=True, timeout=100)
    print(name, os.path.getsize(out))
