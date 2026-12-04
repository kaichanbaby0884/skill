// node art.js viewer outdir yaw
const {chromium}=require('playwright');const fs=require('fs');
const [,,viewer,out,YAW]=process.argv;const yaw=parseFloat(YAW||'1.0');
const CLOCK={drake:0.55,phoenix:0.3,unicorn:0.7,ghost:0.6};
const POSE=JSON.parse(process.env.POSE||'{}');
(async()=>{fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:2880,height:1800},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('E',e.message.slice(0,200)));
await p.goto('file://'+viewer);await p.waitForTimeout(7000);
await p.evaluate(()=>{const NONE={cape:'cape_none',pet:'pet_none',aura:'aura_none',hands:'hands_none'};window.__S={};
for(const k of ['drake','phoenix','unicorn','ghost']){[...document.querySelectorAll('button')].find(b=>b.textContent.toLowerCase()==='pk_'+k).click();window.__S[k]=Object.assign({},__VD.cos,NONE);}
window.__pose=j=>{for(const n of Object.keys(tgt)){const v=(j[n]||[0,0,0]).slice();tgt[n]=v.slice();cur[n]=v;}};});
for(const k of Object.keys(CLOCK)){
 await p.evaluate(j=>window.__pose(j),POSE[k]||{});await p.waitForTimeout(200);
 const d=await p.evaluate(async([k,yaw,c])=>{__VD.cos=__S[k];window.__clock=c;Object.assign(__VD.cam,{tx:0,yaw,pitch:0.14,dist:162,ty:41});render();await new Promise(r=>setTimeout(r,250));render();return cv.toDataURL('image/png');},[k,(JSON.parse(process.env.YAWS||'{}')[k]??yaw),CLOCK[k]]);
 fs.writeFileSync(out+'/a_'+k+'.png',Buffer.from(d.split(',')[1],'base64'));}
await b.close();})();
