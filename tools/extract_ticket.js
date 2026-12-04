// Block Pass 画面の左の札(HYPER / FREE のチケット)と、ラベルの光線は、本家が rotate(傾き)・clip-path(切り欠き)・::after(光の筋)・::before を使っている。
// 平らに分解する extract_pass.js では取れないので、この JS で「計算済みスタイルを全部つけた HTML」にして取る(ticket_hyper.json / ticket_free.json)。
// 使い方は extract_pass.js と同じ(Block Pass タブを開いて 1920x1080、recv.py 8801 を起動)。出力は gen_pass.py が使う。
(async () => {
  if (innerWidth !== 1920) return 'viewport ' + innerWidth;
  const cache = {};
  async function dataUrl(u) { if (cache[u]) return cache[u]; const r = await fetch(u); const b = await r.blob(); const d = await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(b); }); return cache[u] = d; }
  const SKIPP = new Set(['animation','animation-name','transition','cursor','pointer-events','will-change','perspective-origin','transform-origin','-webkit-text-fill-color']);
  function styleOf(cs) { let o = ''; for (const p of cs) { if (SKIPP.has(p) || p.startsWith('animation') || p.startsWith('transition')) continue; const v = cs.getPropertyValue(p); if (v) o += p + ':' + v + ';'; } return o; }
  async function inl(el) {
    if (el.tagName.toLowerCase() === 'svg') { const c = getComputedStyle(el); return el.outerHTML.replace(/^<svg /, '<svg style="width:' + c.width + ';height:' + c.height + ';color:' + c.color + ';fill:' + c.fill + ';display:block;flex:none" '); }
    const cs = getComputedStyle(el); const tag = el.tagName.toLowerCase();
    let inner = '';
    if (tag === 'img') { return '<img src="' + await dataUrl(el.src) + '" style="' + styleOf(cs).replace(/"/g, "'") + '">'; }
    for (const ch of el.childNodes) { if (ch.nodeType === 3) inner += ch.textContent.replace(/</g, '&lt;'); else if (ch.nodeType === 1) inner += await inl(ch); }
    const af = getComputedStyle(el, '::after'); const bf = getComputedStyle(el, '::before');
    for (const [pe, p] of [['b', bf], ['a', af]]) { if (p.content !== 'none' && p.content !== 'normal' && p.display !== 'none') { const s = styleOf(p); inner = (pe === 'b' ? '<span style="' + s.replace(/"/g, "'") + '"></span>' + inner : inner + '<span style="' + s.replace(/"/g, "'") + '"></span>'); } }
    return '<' + tag + ' style="' + styleOf(cs).replace(/"/g, "'") + '">' + inner + '</' + tag + '>';
  }
  const res = {};
  for (const [nm, sel] of [['hyper', '.SeasonPassTicket-hyper'], ['free', '.SeasonPassTicket-free']]) {
    const el = document.querySelector(sel); const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    const h = await inl(el);
    const meta = { cx: r.x + r.width / 2, cy: r.y + r.height / 2, w: el.offsetWidth, h: el.offsetHeight, rotate: cs.rotate };
    const body = btoa(unescape(encodeURIComponent(JSON.stringify({ meta, html: h }))));
    const rr = await fetch('http://127.0.0.1:8801/ticket_' + nm + '.json', { method: 'POST', body }); res[nm] = [h.length, rr.status, meta];
  }
  return JSON.stringify(res);
})()
