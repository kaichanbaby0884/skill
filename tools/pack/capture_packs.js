(async () => {
await new Promise(r => setTimeout(r, 8000));
const P = {
  // Sweets ← High Society の並び
  mille: [0.22, {RightArm:[14,0,-12], LeftArm:[-16,0,13], RightLeg:[-24,0,0], LeftLeg:[20,0,0], Head:[0,0,3]}],        // 歩く
  berry: [0.38, {RightArm:[-6,0,-13], LeftArm:[-2,0,15], Head:[0,6,6]}],                                              // 立って首をかしげる
  choco: [0.18, {RightArm:[-4,0,-17], LeftArm:[-4,0,17], RightLeg:[0,0,-5], LeftLeg:[0,0,5]}],                        // 肩を張る
  soda:  [0.30, {RightArm:[34,0,12], LeftArm:[34,0,-12], Head:[-3,0,0]}],                                             // 手を後ろ
  // Deep Sea ← Bee の並び
  diver:   [-0.12, {RightArm:[10,0,-12], LeftArm:[-14,0,14], RightLeg:[-26,0,0], LeftLeg:[22,0,0]}],                  // 歩く
  jelly:   [0.38,  {RightArm:[-4,0,-12], LeftArm:[-4,0,12]}],                                                         // 立つ
  octo:    [0.06,  {RightArm:[-48,0,-30], LeftArm:[-48,0,30], RightLeg:[-30,0,-20], LeftLeg:[-30,0,20], Head:[4,0,0]}], // しゃがむ
  lantern: [-0.30, {RightArm:[-14,0,-136], LeftArm:[-8,0,28], Head:[2,0,-8]}],                                        // 手を振る
  // Samurai ← Medieval の並び
  musha: [0.46, {RightArm:[0,0,-5], LeftArm:[0,0,5]}],                                                                // 直立
  tomoe: [0.30, {RightArm:[-6,0,-14], LeftArm:[-6,0,14], Head:[0,4,0]}],                                              // 立つ
  kage:  [0.28, {TorsoNode:[0,0,13], RightArm:[-18,0,-46], LeftArm:[-6,0,28], Head:[4,0,12], RightLeg:[-8,0,-26], LeftLeg:[10,0,4]}],  // 体を傾ける
  ronin: [0.36, {RightArm:[38,0,-128], LeftArm:[-4,0,12], Head:[0,0,-3]}],                                            // 後ろ手に振る
};
const NONE = {cape:'cape_none', pet:'pet_none', aura:'aura_none', hands:'hands_none'};
const names = Object.keys(P), sets = {}, bad = [];
for (const k of names) { [...document.querySelectorAll('button')].find(b => b.textContent.toLowerCase() === 'pk_' + k).click(); sets[k] = Object.assign({}, __VD.cos, NONE); }
const pose = j => { for (const n of Object.keys(tgt)) { const v = (j[n] || [0,0,0]).slice(); tgt[n] = v.slice(); cur[n] = v; } };
for (let i = 0; i < 2; i++) for (const k of names) { __VD.cos = sets[k]; render(); await new Promise(r => setTimeout(r, 300)); }
const send_ = async n => { const st = await fetch('http://127.0.0.1:8895/' + n + '.png', {method:'POST', body: cv.toDataURL('image/png')}).then(r => r.status).catch(e => String(e)); if (st !== 200) bad.push(n); };
const shot = async (n, cos, cam) => { __VD.cos = cos; Object.assign(__VD.cam, {tx:0, ...cam}); render(); await new Promise(r => setTimeout(r, 280)); render();
  const st = await fetch('http://127.0.0.1:8895/' + n + '.png', {method:'POST', body: cv.toDataURL('image/png')}).then(r => r.status).catch(e => String(e)); if (st !== 200) bad.push(n); };
for (const k of names) { pose(P[k][1]); await new Promise(r => setTimeout(r, 300)); await shot('ch_' + k, sets[k], {yaw:P[k][0], pitch:0.16, dist:150, ty:42}); }
pose({}); await new Promise(r => setTimeout(r, 500));
const G = {skin:'skin_none', head:'head_none', eyebrows:'eyebrows_none', eyes:'eyes_none', hat:'hat_none', back:'back_none', body:'body_none', legs:'legs_none', shoes:'shoes_none', ...NONE};
const H = {...G, skin:'skin_pk_greyhead'};
const face = {yaw:0.3, pitch:0.2, dist:62, ty:67};
for (const k of names) {
  await shot('t_hat_' + k, {...H, hat:'hat_pk_' + k}, {yaw:0.45, pitch:0.2, dist:80, ty:73});
  await shot('t_hair_' + k, {...H, head:sets[k].head}, {...face, dist:70, ty:66});
  await shot('t_eyes_' + k, {...H, eyes:sets[k].eyes}, face);
  await shot('t_back_' + k, {...G, skin:'skin_grey', back:sets[k].back}, {yaw:['mille','choco','diver','jelly'].includes(k) ? 0.45 : Math.PI-0.4, pitch:0.12, dist:110, ty:44});
  await shot('t_body_' + k, {...G, skin:'skin_pk_greyhands', body:sets[k].body}, {yaw:0.4, pitch:0.14, dist:80, ty:44});
  await shot('t_legs_' + k, {...G, skin:'skin_pk_greyfeet', legs:sets[k].legs}, {yaw:0.4, pitch:0.14, dist:70, ty:18});
  await shot('t_shoes_' + k, {...G, shoes:sets[k].shoes}, {yaw:0.4, pitch:0.2, dist:55, ty:9});
}
await shot('t_skin_choco', {...G, skin:'skin_pk_choco'}, {yaw:0.4, pitch:0.12, dist:120, ty:38});
// 顔の絵(チャットの札の見本): 頭だけを斜めから
for (const k of ['mille','diver','musha']) await shot('face_' + k, {...G, skin:'skin_pk_head_' + k, eyes:sets[k].eyes, eyebrows:sets[k].eyebrows, head:sets[k].head}, {yaw:0.5, pitch:0.16, dist:62, ty:67});
// エモートの見本(灰色の人形の一コマ)
for (const [id, t] of [['jellyFloat', 0.5], ['katanaSlash', 0.45], ['ninjaSign', 0.4]]) {
  window.__emote.set(id); window.__emote.state.start -= t;
  __VD.cos = {...G, skin:'skin_grey'}; Object.assign(__VD.cam, {tx:0, yaw:0.55, pitch:0.14, dist:135, ty:40}); render(); await send_('e_' + id);
}
window.__emote.set('');
window.__done = JSON.stringify({bad});
})();
