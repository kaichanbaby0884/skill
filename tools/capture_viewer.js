// ビューア(skinviewer_<name>.html)で、スキンの全身像と報酬のサムネイルを撮って、recv.py に送る。
// ブラウザ(Claude のビルトインブラウザ)の javascript_tool に貼って使う。使い方は SKILL.md。
// 前提: ビューアを開いて、読み込みが終わるまで待つ(ページは起動時に一度、自分で再読み込みする)。
//       ブラウザのペインが「隠れている」と requestAnimationFrame が止まって、古い絵が撮れる → show_pane(preview) で表に出す。
// 編集するところ: NAME(ランク名)、F(全身に着せるもの)、サムネの組(jobs の下半分)。
const NAME = 'mega';                  // ← 部品の id の後ろ(hat_<NAME>_..., pet_<NAME>, aura_<NAME>)に合わせて書き換える
const F = {skin:'skin_0_12', head:'head_2_2', eyebrows:'eyebrows_3_2', eyes:'eyes_0_0',
           hat:'hat_mega_ears', back:'back_mega_egg', body:'body_mega', legs:'legs_mega', shoes:'shoes_mega',
           cape:'cape_mega', pet:'pet_mega', aura:'aura_mega'};
// サムネ用: 灰色一色のマネキン(顔・髪なし)。ペットだけは skin_none にして、ペット単体を撮る。
const G = {skin:'skin_grey', head:'head_none', eyebrows:'eyebrows_none', eyes:'eyes_none', hat:'hat_none', back:'back_none',
           body:'body_none', legs:'legs_none', shoes:'shoes_none', cape:'cape_none', pet:'pet_none', aura:'aura_none'};
const N = {...G, skin:'skin_none'};
await new Promise(r => { const t = () => document.readyState === 'complete' && window.__withTag && window.__VD ? r() : setTimeout(t, 500); t(); });
await new Promise(r => setTimeout(r, 4000));
// ネームタグ: Dev + <ランク>(ランクは gen_parts.py で RANKS に足したもの)
const rs = [...document.getElementById('tagRanks').children];
for (const r of ['developer', NAME]) { const b = rs.find(x => x.dataset.r === r); if (b && !b.classList.contains('on')) b.click(); }
const nm = document.getElementById('tagName'); nm.value = 'Arthur'; nm.dispatchEvent(new Event('input', {bubbles: true}));
const jobs = [
  // [出力名, 着せ方, カメラ, 名前タグを付けるか]   出力は raw_* → 後で bbox で切り抜いて skin_front.png などにする
  ['raw_front', F, {dist:150, tx:0, ty:40, yaw:0.45, pitch:0.1}, true],
  ['raw_back',  F, {dist:150, tx:0, ty:40, yaw:Math.PI-0.45, pitch:0.1}, true],
  ['th_pet',    {...N, pet:'pet_' + NAME}, {dist:95, tx:-24, ty:64, yaw:0.7, pitch:0.2}, false],
  ['th_ears',    {...G, hat:'hat_mega_ears'}, {dist:85, tx:0, ty:76, yaw:0.5, pitch:0.15}, false],
  ['th_egg',   {...G, back:'back_mega_egg'}, {dist:115, tx:0, ty:46, yaw:Math.PI-0.35, pitch:0.1}, false],
  ['th_outfit', {...G, body:'body_mega', legs:'legs_mega', shoes:'shoes_mega'}, {dist:105, tx:0, ty:36, yaw:0.4, pitch:0.1}, false],
];
const out = {};
for (const [name, cos, cam, tag] of jobs) {
  __VD.cos = cos; Object.assign(__VD.cam, cam);
  await new Promise(r => setTimeout(r, 3000));                  // 描き直しを待つ(短いと前の絵が撮れる)
  const c = tag ? window.__withTag(cv) : cv;
  const r = await fetch('http://127.0.0.1:8794/' + name + '.png', {method: 'POST', body: c.toDataURL('image/png')}).catch(e => String(e));
  out[name] = r.status || r;
}
__VD.cos = F;
JSON.stringify(out)
