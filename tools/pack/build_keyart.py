import random, math
from PIL import Image, ImageDraw, ImageFilter
d='/tmp/claude-0/s/000130688939/scratchpad/w/art4/'
W,H=3840,2160
random.seed(7)
def fig(k,h):
    im=Image.open(d+f'a_{k}.png').convert('RGBA'); im=im.crop(im.getbbox())
    return im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
# (key, height, centre x, bottom y)
L=[('ghost',1200,1920,1180),('unicorn',1500,2750,1900),('drake',1500,1150,1900),('phoenix',1650,1950,2110)]
cl=Image.new('RGBA',(W,H),(0,0,0,0))
for k,h,cx,by in L:
    f=fig(k,h)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); 
    P=80; a=Image.new('L',(f.width+2*P,f.height+2*P),0); a.paste(f.getchannel('A'),(P,P))
    ga=a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(25)).point(lambda v:int(v*0.55))
    g=Image.new('RGBA',a.size,(255,230,170,255)); g.putalpha(ga)
    sh.alpha_composite(g,(cx-f.width//2-P,by-f.height-P)); cl=Image.alpha_composite(cl,sh)
    cl.alpha_composite(f,(cx-f.width//2,by-f.height))
cl.save(d+'cluster_transparent.png')
# background: dusk gradient
bg=Image.new('RGB',(W,H)); px=bg.load()
top=(38,22,84);mid=(150,60,130);bot=(255,150,110)
for y in range(H):
    t=y/H
    c=[int(top[i]+(mid[i]-top[i])*t/0.6) for i in range(3)] if t<0.6 else [int(mid[i]+(bot[i]-mid[i])*(t-0.6)/0.4) for i in range(3)]
    for x in range(0,W): px[x,y]=tuple(c)
bg=bg.convert('RGBA')
def glow(cx,cy,r,col,al):
    l=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(l).ellipse((cx-r,cy-r,cx+r,cy+r),fill=col+(al,));return l.filter(ImageFilter.GaussianBlur(r//2))
for g in [glow(1920,1150,1100,(255,200,140),170),glow(500,500,600,(140,110,255),110),glow(3400,600,700,(255,120,200),100)]: bg=Image.alpha_composite(bg,g)
dr=ImageDraw.Draw(bg)
# soft clouds
cld=Image.new('RGBA',(W,H),(0,0,0,0));cd=ImageDraw.Draw(cld)
for _ in range(26):
    x=random.randint(0,W);y=random.randint(1500,2100)
    for j in range(5): cd.ellipse((x+j*90,y-random.randint(20,70),x+j*90+260,y+60),fill=(255,205,190,70))
bg=Image.alpha_composite(bg,cld.filter(ImageFilter.GaussianBlur(30)))
dr=ImageDraw.Draw(bg)
for _ in range(240):
    x=random.randint(0,W);y=random.randint(0,1400);r=random.choice([2,2,3,4]);a=random.randint(120,255)
    dr.ellipse((x-r,y-r,x+r,y+r),fill=(255,255,235,a))
for _ in range(28):
    x=random.randint(100,W-100);y=random.randint(80,1700);r=random.randint(14,34);c=random.choice([(255,240,180),(255,255,255),(190,230,255)])
    dr.polygon([(x,y-r),(x+r*0.22,y-r*0.22),(x+r,y),(x+r*0.22,y+r*0.22),(x,y+r),(x-r*0.22,y+r*0.22),(x-r,y),(x-r*0.22,y-r*0.22)],fill=c+(230,))
bg=Image.alpha_composite(bg,cl)
bg.convert('RGB').save(d+'keyart_mythic.png')
bg.convert('RGB').resize((1920,1080)).save(d+'prev.png')
