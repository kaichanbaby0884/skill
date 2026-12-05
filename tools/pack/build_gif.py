import glob,sys
from PIL import Image
d='/tmp/claude-0/s/000130688939/scratchpad/w/gif/'
o='/tmp/claude-0/s/000130688939/scratchpad/w/gifout/'
import os;os.makedirs(o,exist_ok=True)
def bg(w,h):
    top=(38,22,84);bot=(235,130,110);im=Image.new('RGB',(w,h))
    px=im.load()
    for y in range(h):
        t=y/h;c=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3))
        for x in range(w):px[x,y]=c
    return im
for k,fps in [('drake',20),('phoenix',20),('unicorn',20),('ghost',20),('angel',20)]:
    fr=[Image.open(f).convert('RGBA') for f in sorted(glob.glob(d+k+'_*.png'))]
    bb=None
    for f in fr:
        b=f.getbbox();bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
    pad=40;bb=(bb[0]-pad,bb[1]-pad,bb[2]+pad,bb[3]+pad)
    w,h=bb[2]-bb[0],bb[3]-bb[1];sc=720/h
    base=Image.new('RGB',(w,h),(52,44,92));out=[]
    for f in fr:
        c=base.copy().convert('RGBA');c.alpha_composite(f.crop(bb));out.append(c.convert('RGB').resize((round(w*sc),720),Image.LANCZOS))
    q=[x.quantize(256,method=Image.MEDIANCUT,dither=Image.NONE) for x in out]
    q[0].save(o+f'{k}.gif',save_all=True,append_images=q[1:],duration=1000//fps,loop=0,optimize=False,disposal=1)
    out[len(out)//3].save(o+f'{k}_still.png');print(k,out[0].size,len(out),os.path.getsize(o+f'{k}.gif')//1024,'KB')
