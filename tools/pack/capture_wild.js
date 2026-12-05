// Mythic Beasts の撮影(Playwright 版): node capture_wild.js <viewer.html> <出力フォルダ>
// ポーズ付きの全身(ch_*)、部品サムネ(t_*)、顔(face_*)、エモート(e_*)を撮る。動くパーツは window.__clock で時刻を止めて撮る。
const {chromium} = require('playwright'); const fs = require('fs');
const [, , viewer, out] = process.argv;
const CLOCK = {drake: 0.55, phoenix: 0.3, unicorn: 0.7, ghost: 0.6, angel: 0.9};          // 動くパーツが見映えする時刻
const P = {   // 公式の Wild Spirits と同じく、棒立ち。動くパーツが見えるよう斜めに立たせる(yaw)
  drake:   [1.1,  {RightArm:[0,0,-4], LeftArm:[0,0,4]}],     // 背中の翼
  phoenix: [1.1, {RightArm:[0,0,-4], LeftArm:[0,0,4]}],     // 頭の炎の冠
  unicorn: [1.1,  {RightArm:[0,0,-4], LeftArm:[0,0,4]}],     // 背中のたてがみ
  ghost:   [1.1,  {RightArm:[0,0,-4], LeftArm:[0,0,4]}],     // 背中の竿のランタン
  angel:   [1.1,  {RightArm:[0,0,-4], LeftArm:[0,0,4]}],     // 背中の羽の翼+頭の上の光の輪
};
const names = Object.keys(P);
(async () => {
  fs.mkdirSync(out, {recursive: true});
  const b = await chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 2});
  p.on('pageerror', e => console.log('E:', e.message.slice(0, 300)));
  await p.goto('file://' + viewer); await p.waitForTimeout(7000);
  await p.evaluate(async names => {
    const NONE = {cape:'cape_none', pet:'pet_none', aura:'aura_none'};
    window.__S = {}; window.__NONE = NONE;
    for (const k of names) { [...document.querySelectorAll('button')].find(b => b.textContent.toLowerCase() === 'pk_' + k).click(); window.__S[k] = Object.assign({}, __VD.cos, NONE); }
    window.__pose = j => { for (const n of Object.keys(tgt)) { const v = (j[n] || [0,0,0]).slice(); tgt[n] = v.slice(); cur[n] = v; } };
    window.__shot = async (cos, cam, clock) => { __VD.cos = cos; window.__clock = clock; Object.assign(__VD.cam, {tx:0, ...cam}); render(); await new Promise(r => setTimeout(r, 250)); render(); return cv.toDataURL('image/png'); };
  }, names);
  const save = (n, d) => fs.writeFileSync(out + '/' + n + '.png', Buffer.from(d.split(',')[1], 'base64'));
  const shot = async (n, cosJs, cam, clock) => save(n, await p.evaluate(async ([cosJs, cam, clock]) => window.__shot(eval(cosJs), cam, clock), [cosJs, cam, clock]));
  const G = "({skin:'skin_none', head:'head_none', eyebrows:'eyebrows_none', eyes:'eyes_none', hat:'hat_none', back:'back_none', body:'body_none', legs:'legs_none', shoes:'shoes_none', hands:'hands_none', ...__NONE})";
  for (const k of names) {
    await p.evaluate(j => window.__pose(j), P[k][1]); await p.waitForTimeout(200);
    await shot('ch_' + k, `__S.${k}`, {yaw: P[k][0], pitch: 0.16, dist: k === 'drake' ? 200 : 175, ty: k === 'phoenix' ? 58 : 44}, CLOCK[k]);
  }
  await p.evaluate(() => window.__pose({})); await p.waitForTimeout(300);
  const face = {yaw: 0.3, pitch: 0.2, dist: 62, ty: 67};
  for (const k of names) {
    const c = CLOCK[k];
    await shot('t_hat_' + k, `({...${G}, skin:'skin_pk_greyhead', hat:'hat_pk_${k}'})`, {yaw: 0.45, pitch: 0.2, dist: 84, ty: 76}, c);
    await shot('t_hair_' + k, `({...${G}, skin:'skin_pk_greyhead', head:__S.${k}.head})`, {...face, dist: 70, ty: 66}, c);
    await shot('t_back_' + k, `({...${G}, skin:'skin_grey', back:__S.${k}.back})`, {yaw: Math.PI - 0.4, pitch: 0.12, dist: k === 'ghost' ? 150 : 115, ty: k === 'ghost' ? 52 : 46}, c);
    await shot('t_body_' + k, `({...${G}, skin:'skin_pk_greyhands', body:__S.${k}.body})`, {yaw: 0.4, pitch: 0.14, dist: 80, ty: 44}, c);
    await shot('t_legs_' + k, `({...${G}, skin:'skin_pk_greyfeet', legs:__S.${k}.legs})`, {yaw: 0.4, pitch: 0.14, dist: 70, ty: 18}, c);
    await shot('t_shoes_' + k, `({...${G}, shoes:__S.${k}.shoes})`, {yaw: 0.4, pitch: 0.2, dist: 55, ty: 9}, c);
  }
  for (const k of ['drake', 'ghost', 'angel']) await shot('t_skin_' + k, `({...${G}, skin:'skin_pk_${k}'})`, {yaw: 0.4, pitch: 0.12, dist: 120, ty: 38}, CLOCK[k]);
  await shot('t_hands_angel', `({...${G}, skin:'skin_pk_greyhands', hands:__S.angel.hands})`, {yaw: 0.5, pitch: 0.12, dist: 70, ty: 22}, CLOCK.angel);       // 手の部品
  await shot('t_eyes_angel', `({...${G}, skin:'skin_pk_greyhead', eyes:__S.angel.eyes})`, {yaw: 0.3, pitch: 0.2, dist: 62, ty: 67}, CLOCK.angel);       // 完全オリジナルの目と眉
  await shot('t_eyebrows_angel', `({...${G}, skin:'skin_pk_greyhead', eyebrows:__S.angel.eyebrows})`, {yaw: 0.3, pitch: 0.2, dist: 62, ty: 67}, CLOCK.angel);
  await shot('face_drake', `({...${G}, skin:'skin_pk_head_drake', eyes:__S.drake.eyes, eyebrows:__S.drake.eyebrows, head:__S.drake.head})`, {yaw: 0.5, pitch: 0.16, dist: 62, ty: 67}, CLOCK.drake);
  for (const [id, t] of [['phoenixRise', 1.0], ['ghostFloat', 0.7]]) {
    await p.evaluate(([id, t]) => { window.__clock = 5; window.__emote.set(id); window.__emote.state.start -= t; }, [id, t]);
    save('e_' + id, await p.evaluate(async () => { __VD.cos = Object.assign({}, {skin:'skin_grey', head:'head_none', eyebrows:'eyebrows_none', eyes:'eyes_none', hat:'hat_none', back:'back_none', body:'body_none', legs:'legs_none', shoes:'shoes_none', hands:'hands_none'}, window.__NONE); Object.assign(__VD.cam, {tx:0, yaw:0.55, pitch:0.14, dist:135, ty:40}); render(); await new Promise(r => setTimeout(r, 250)); render(); return cv.toDataURL('image/png'); }));
    await p.evaluate(() => window.__emote.set(''));
  }
  await b.close(); console.log('captured');
})();
