# capture_viewer.js が撮った raw_* / th_* を、ページ用の画像に仕上げる。
#   python crop_assets.py [renders フォルダ=renders]
#   raw_front/raw_back → skin_front.png / skin_back.png(透明の余白を bbox で切り抜き)
#   th_<名前>          → thumb_<名前>.png(192x192 の透明な正方形に、188px に収めて中央に置く)
import glob, os, sys
from PIL import Image

D = sys.argv[1] if len(sys.argv) > 1 else 'renders'
for f in sorted(glob.glob(os.path.join(D, 'raw_*.png'))):
    im = Image.open(f).convert('RGBA')
    out = os.path.join(D, 'skin_' + os.path.basename(f)[4:-4] + '.png')
    im.crop(im.getbbox()).save(out)
    print(out)
for f in sorted(glob.glob(os.path.join(D, 'th_*.png'))):
    im = Image.open(f).convert('RGBA')
    c = im.crop(im.getbbox())
    k = min(188 / c.width, 188 / c.height)
    c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    o = Image.new('RGBA', (192, 192), (0, 0, 0, 0))
    o.paste(c, ((192 - c.width) // 2, (192 - c.height) // 2), c)
    out = os.path.join(D, 'thumb_' + os.path.basename(f)[3:-4] + '.png')
    o.save(out)
    print(out)
