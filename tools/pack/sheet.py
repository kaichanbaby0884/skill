from PIL import Image, ImageDraw
names = ['mille','berry','choco','soda','diver','jelly','octo','lantern','musha','tomoe','kage','ronin']
sheet = Image.new('RGBA', (4 * 340, 3 * 440), (72, 82, 104, 255))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open('renders/ch_%s.png' % n).convert('RGBA')
    im = im.crop(im.getbbox())
    im.thumbnail((320, 410))
    x, y = (i % 4) * 340, (i // 4) * 440
    sheet.alpha_composite(im, (x + (340 - im.width) // 2, y + 20 + (410 - im.height) // 2))
    d.text((x + 8, y + 6), n, fill='white')
sheet.save('renders/sheet.png')
