// 本家のストア(https://bloxd.io/store/hyperrank)の部品を、1要素ごとの「位置・大きさ・色・フォント」に平らにして取り出す。
// → assets/snap2.json の元。本家の見た目が変わったときだけ、作り直す(普段は assets/snap2.json をそのまま使う)。
// 手順: ビルトインブラウザで本家ストアを開く → resize_window 1920x1080(測る直前にもう一度!)→ この JS を javascript_tool で実行
//       → recv.py(ポート 8794)が snap2.json を受け取る。出来た JSON は renders/snap2.json に置く。
// 出力の形: {benefits, bp, tile, bar} それぞれ item の配列。item = {i,d,t,k,r:[x,y,w,h],s:style文字列,(svg|src|text|line),end}
(async () => {
  const urlCache = {};
  async function dataUrl(u) { if (urlCache[u]) return urlCache[u]; try { const r = await fetch(u); const b = await r.blob(); const d = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(b); }); urlCache[u] = d; return d; } catch (e) { return u; } }
  const hyph = p => p.replace(/[A-Z]/g, m => '-' + m.toLowerCase());
  const SKIP = new Set(['normal','none','0px','rgba(0, 0, 0, 0)','visible','start','auto','repeat','0% 0%','scroll','initial','1','border-box']);
  const BOXP = ['backgroundColor','backgroundImage','backgroundSize','backgroundPosition','backgroundRepeat','backgroundClip',
   'borderTopWidth','borderRightWidth','borderBottomWidth','borderLeftWidth','borderTopStyle','borderRightStyle','borderBottomStyle','borderLeftStyle','borderTopColor','borderRightColor','borderBottomColor','borderLeftColor',
   'borderTopLeftRadius','borderTopRightRadius','borderBottomLeftRadius','borderBottomRightRadius','boxShadow','opacity','transform','transformOrigin','filter','overflowX','overflowY','mixBlendMode','objectFit'];
  const TXTP = ['color','fontFamily','fontSize','fontWeight','fontStyle','letterSpacing','textShadow','textTransform','textDecorationLine','opacity'];
  async function sty(el, props) {
    const cs = getComputedStyle(el); let o = '';
    for (const p of props) {
      let v = cs[p]; if (!v) continue; if (SKIP.has(v)) continue;
      if (p === 'backgroundImage') { for (const mm of [...v.matchAll(/url\("?([^")]+)"?\)/g)]) v = v.replace(mm[0], 'url(' + await dataUrl(new URL(mm[1], location.href).href) + ')'); }
      o += hyph(p) + ':' + v + ';';
    }
    return o;
  }
  const rr = r => [Math.round(r.x * 100) / 100, Math.round(r.y * 100) / 100, Math.round(r.width * 100) / 100, Math.round(r.height * 100) / 100];
  const items = [];
  async function walk(el, depth) {
    const cs = getComputedStyle(el); if (cs.display === 'none') return;
    const r = el.getBoundingClientRect();
    const it = { i: items.length, d: depth, t: el.tagName.toLowerCase(), k: (el.className && el.className.baseVal !== undefined ? el.className.baseVal : (el.className || '')).toString(), r: rr(r) };
    items.push(it);
    if (it.t === 'svg') { it.svg = el.outerHTML; it.col = cs.color; it.fill = cs.fill; it.end = items.length; return; }
    if (it.t === 'img') { it.src = await dataUrl(el.src); it.s = await sty(el, BOXP); it.end = items.length; return; }
    it.s = await sty(el, BOXP);
    for (const ch of el.childNodes) {
      if (ch.nodeType === 3 && ch.textContent.trim().length) {
        const rg = document.createRange(); rg.selectNodeContents(ch);
        const rects = [...rg.getClientRects()]; if (!rects.length) continue;
        const br = rg.getBoundingClientRect(); const lh = parseFloat(cs.lineHeight) || (parseFloat(cs.fontSize) * 1.2);
        items.push({ i: items.length, d: depth + 1, t: 'text', k: 'txt', r: rr(br), text: ch.textContent, line: [Math.round(rects[0].height * 100) / 100, Math.round(lh * 100) / 100, rects.length], s: await sty(el, TXTP), end: items.length + 1 });
      } else if (ch.nodeType === 1) await walk(ch, depth + 1);
    }
    it.end = items.length;
  }
  const tiles = document.querySelector('[class*=HyperRankPerkTiles]'); const kids = [...tiles.children];
  const out = {};
  for (const [name, el] of [['benefits', kids[0]], ['bp', kids[1]], ['tile', kids[2]], ['bar', document.querySelector('.StoreTileActions')]]) { items.length = 0; await walk(el, 0); out[name] = items.map(x => x); }
  const txt = JSON.stringify(out); const body = btoa(unescape(encodeURIComponent(txt)));
  let st; try { const r = await fetch('http://127.0.0.1:8794/snap2.json', { method: 'POST', body }); st = r.status; } catch (e) { st = String(e); }
  return JSON.stringify({ len: txt.length, post: st });
})()
