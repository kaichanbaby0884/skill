# HyperRank のネームタグの印が、稲妻(zap)から新ロゴ(稲妻+きらめき、縦グラデの板)に変わった。
# 公式クライアント(2026-12-03 の rnibpp)の描き方と同じにして、ULTRA / MEGA も同じ形で色違いにする。
# 使い方: python patch_hyperlogo.py <ビューアの HTML> ...   (同じ内容に二重にかけても壊れない)
import sys, colorsys, re

BOLT = "M884 71C950 10 1065 90 1030 190L800 838H1228C1290 838 1321 890 1321 943C1321 975 1310 1003 1288 1024L440 1814C400 1852 340 1850 310 1810C285 1775 280 1730 290 1696L521 1049H92C40 1049 0 1002 0 943C0 912 12 883 33 863Z"
SPARK = "M1297 258C1320 258 1340 272 1345 298L1354 350C1358 372 1373 387 1395 391L1447 399C1473 404 1487 424 1487 448C1487 472 1473 492 1447 497L1395 505C1373 509 1358 524 1354 546L1345 598C1340 624 1320 638 1297 638C1274 638 1254 624 1249 598L1240 546C1236 524 1221 509 1199 505L1147 497C1121 492 1106 472 1106 448C1106 424 1121 404 1147 399L1199 391C1221 387 1236 372 1240 350L1249 298C1254 272 1274 258 1297 258Z"
# 公式の値(hU): 板の上下の色、上下 4px の縁、影の色、印の高さ 50px
HY = dict(top='#62a8ff', bottom='#3550e6', light='#a8d0ff', dark='#2a2fae', vt='#1d2386')


def hexrgb(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def rot(h, deg):
    r, g, b = hexrgb(h); H, L, S = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb((H + deg / 360) % 1, L, S)
    return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))


def hue(h):
    return colorsys.rgb_to_hls(*hexrgb(h))[0] * 360


def grad(main):
    d = (hue(main) - hue('#4f94f1')) % 360          # hyper の青から、そのランクの色へ回す角度
    return {k: rot(v, d) for k, v in HY.items()}


def js(d):
    return "grad:{top:'%s',bottom:'%s',light:'%s',dark:'%s',vt:'%s',h:50}" % (d['top'], d['bottom'], d['light'], d['dark'], d['vt'])


OLD_A = "const items=st.ranks.filter(r=>RANKS[r]).map(r=>{const R=RANKS[r],i=ICONS[R.icon];return{R,i,w:T_ICON*i[0]/i[1]+T_PAD};});"
NEW_A = "const items=st.ranks.filter(r=>RANKS[r]).map(r=>{const R=RANKS[r],i=ICONS[R.icon];return{R,i,w:(R.grad?R.grad.h:T_ICON)*i[0]/i[1]+T_PAD};});"
OLD_B = "      g.fillStyle=it.R.main;g.fillRect(x,0,it.w,T_ROW);\n      const sc=T_ICON/it.i[1],ix=x+(it.w-it.i[0]*sc)/2,iy=(T_ROW-T_ICON)/2,path=new Path2D(it.i[2]);\n      const put=(dx,dy,col)=>{g.save();g.translate(ix+dx,iy+dy);g.scale(sc,sc);g.fillStyle=col;g.fill(path);g.restore();};\n      for(const dx of[-2,2])for(const dy of[-2,2])put(dx,dy,it.R.shadow);\n      put(0,0,'white');"
NEW_B = """      const G=it.R.grad;
      if(G){ /* 新しい HyperRank 系の板: 縦のグラデ+上下 4px の縁。印は高さ G.h(公式の描き方) */
        const gg=g.createLinearGradient(0,0,0,T_ROW);gg.addColorStop(0,G.top);gg.addColorStop(1,G.bottom);
        g.fillStyle=gg;g.fillRect(x,0,it.w,T_ROW);
        g.fillStyle=G.light;g.fillRect(x,0,it.w,4);g.fillStyle=G.dark;g.fillRect(x,T_ROW-4,it.w,4);
      }else{g.fillStyle=it.R.main;g.fillRect(x,0,it.w,T_ROW);}
      const IH=G?G.h:T_ICON,sc=IH/it.i[1],ix=x+(it.w-it.i[0]*sc)/2+(it.i[3]||0)*sc,iy=(T_ROW-IH)/2,path=new Path2D(it.i[2]);
      const put=(dx,dy,col)=>{g.save();g.translate(ix+dx,iy+dy);g.scale(sc,sc);g.fillStyle=col;g.fill(path);g.restore();};
      for(const dx of[-2,2])for(const dy of[-2,2])put(dx,dy,G?G.vt:it.R.shadow);
      put(0,0,'white');"""
ICON = "  hyperlogo:[1570,1886,'%s%s',40],\n" % (BOLT, SPARK)   # 4 つ目の値 40 = 公式の viewBox の x(-40)を打ち消す分


def patch(f):
    s = open(f, encoding='utf-8', newline='').read()
    if 'hyperlogo' in s:
        print(f, 'already'); return
    assert s.count(OLD_A) == 1 and s.count(OLD_B) == 1 and s.count('const ICONS={') == 1, f
    s = s.replace(OLD_A, NEW_A).replace(OLD_B, NEW_B)
    s = s.replace('const ICONS={', 'const ICONS={\n' + ICON, 1)
    n = 0
    for rid in ('hyper', 'ultra', 'mega'):
        m = re.search(r"%s:\{label:'(\w+)',icon:'zap',main:'(#\w+)',shadow:'(#\w+)'\}" % rid, s)
        if not m:
            continue
        new = "%s:{label:'%s',icon:'hyperlogo',main:'%s',shadow:'%s',%s}" % (rid, m.group(1), m.group(2), m.group(3), js(grad(m.group(2)) if rid != 'hyper' else HY))
        s = s.replace(m.group(0), new); n += 1
    open(f, 'w', encoding='utf-8', newline='').write(s)
    print(f, 'ok ranks:', n)


if __name__ == '__main__':
    for f in sys.argv[1:]:
        patch(f)
