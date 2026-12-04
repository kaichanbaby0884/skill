// 本家の Block Pass 画面(いまの公式)を、1要素ごとの「位置・大きさ・色・フォント」に平らにして、左端(s0)と右端(s1)の2枚を recv.py(ポート 8801)へ送る。
// 手順: ビルトインブラウザで bloxd.io にログイン → Block Pass タブを開く → resize_window 1920x1080(直後に)→ 下を javascript_tool で実行。
//       recv.py <作業>/renders 8801 を起動しておく。出来た pass_s0.json / pass_s1.json は gen_pass.py(passlib.py)の入力。
// ブラウザの言語が日本語だとタブが「設定」などになる(gen_pass.py が英語にする)。本家が変わったら、これで取り直す。
(async () => {
  if (innerWidth !== 1920) return 'viewport ' + innerWidth;
  const urlCache = {};
  async function dataUrl(u) { if (urlCache[u]) return urlCache[u]; try { const r = await fetch(u); const b = await r.blob(); const d = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(b); }); urlCache[u] = d; return d; } catch (e) { return u; } }
  const hyph = p => p.replace(/[A-Z]/g, m => '-' + m.toLowerCase());
  const SKIP = new Set(['normal','none','0px','rgba(0, 0, 0, 0)','visible','start','auto','repeat','0% 0%','scroll','initial','1','border-box']);
  const BOXP = ['backgroundColor','backgroundImage','backgroundSize','backgroundPosition','backgroundRepeat','backgroundClip',
   'borderTopWidth','borderRightWidth','borderBottomWidth','borderLeftWidth','borderTopStyle','borderRightStyle','borderBottomStyle','borderLeftStyle','borderTopColor','borderRightColor','borderBottomColor','borderLeftColor',
   'borderTopLeftRadius','borderTopRightRadius','borderBottomLeftRadius','borderBottomRightRadius','boxShadow','opacity','filter','overflowX','overflowY','mixBlendMode','objectFit'];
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
  let items = [];
  async function walk(el, depth) {
    const cs = getComputedStyle(el); if (cs.display === 'none') return;
    const r = el.getBoundingClientRect();
    const it = { i: items.length, d: depth, t: el.tagName.toLowerCase(), k: (el.className && el.className.baseVal !== undefined ? el.className.baseVal : (el.className || '')).toString(), r: rr(r) };
    if (['IFRAME', 'SCRIPT', 'STYLE', 'CANVAS'].includes(el.tagName)) return;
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
  const sc = document.querySelector('.SeasonPassTrackScroller');
  const max = sc.scrollWidth - sc.clientWidth;
  const res = {};
  for (const [nm, pos] of [['s0', 0], ['s1', max]]) {
    sc.scrollLeft = pos; await new Promise(r => setTimeout(r, 600));
    items = []; await walk(document.querySelector('.EverythingMenu'), 0);
    const txt = JSON.stringify(items); const body = btoa(unescape(encodeURIComponent(txt)));
    const r = await fetch('http://127.0.0.1:8801/pass_' + nm + '.json', { method: 'POST', body }); res[nm] = [items.length, txt.length, r.status, sc.scrollLeft];
  }
  sc.scrollLeft = 0;
  return JSON.stringify(res);
})()
