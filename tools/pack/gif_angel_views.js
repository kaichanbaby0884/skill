// node gif.js viewer outdir : 各キャラの動くパーツのループ用コマ(Dev + HyperRank、名前 Arthur、白)を撮る
const {chromium}=require('playwright');const fs=require('fs');
const [,,viewer,out]=process.argv;const YAWV=process.env.YAW?parseFloat(process.env.YAW):null;
const LOOP={drake:3.2,phoenix:3.8,unicorn:2.6,ghost:2.4,angel:3.6};
const CAM={drake:{yaw:2.2,ty:42,dist:150},phoenix:{yaw:0.3,ty:44,dist:140},unicorn:{yaw:2.4,ty:42,dist:150},ghost:{yaw:2.4,ty:42,dist:150},angel:{yaw:2.3,ty:46,dist:165}};
const FPS=20;
(async()=>{fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1920,height:1080}});
p.on('pageerror',e=>console.log('E',e.message.slice(0,200)));
await p.goto('file://'+viewer);await p.waitForTimeout(7000);
await p.evaluate(()=>{const NONE={cape:'cape_none',pet:'pet_none',aura:'aura_none',hands:'hands_none'};window.__S={};
for(const k of ['drake','phoenix','unicorn','ghost','angel']){[...document.querySelectorAll('button')].find(b=>b.textContent.toLowerCase()==='pk_'+k).click();window.__S[k]=Object.assign({},__VD.cos,NONE);}
const rs=[...document.getElementById('tagRanks').children];for(const r of ['developer','hyper']){const x=rs.find(x=>x.dataset.r===r);if(x&&!x.classList.contains('on'))x.click();}
const nm=document.getElementById('tagName');nm.value='Arthur';nm.dispatchEvent(new Event('input',{bubbles:true}));
const df=document.querySelector('#tagColours button[data-c=default]');df&&df.click();
for(const n of Object.keys(tgt)){tgt[n]=[0,0,0];cur[n]=[0,0,0];} cur.RightArm=[0,0,-4];cur.LeftArm=[0,0,4];tgt.RightArm=[0,0,-4];tgt.LeftArm=[0,0,4];});
for(const k of Object.keys(LOOP).filter(x=>!process.env.ONLY||x===process.env.ONLY)){const n=Math.round(LOOP[k]*FPS);
 for(let i=0;i<n;i++){
  const d=await p.evaluate(async([k,t,cam])=>{__VD.cos=__S[k];window.__clock=t;Object.assign(__VD.cam,{tx:0,pitch:0.14,...cam});render();await new Promise(r=>setTimeout(r,30));render();return __withTag(cv).toDataURL('image/png');},[k,i/FPS,YAWV!==null?{...CAM[k],yaw:YAWV}:CAM[k]]);
  fs.writeFileSync(`${out}/${k}_${String(i).padStart(3,'0')}.png`,Buffer.from(d.split(',')[1],'base64'));}
 console.log(k,n);}
await b.close();})();
