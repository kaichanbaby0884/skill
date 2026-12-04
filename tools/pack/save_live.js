// 公式ページを JS 抜きで保存する(同意ダイアログは押さずに消すだけ)。node save_live.js <url> <out.html>
const {chromium}=require('playwright');const fs=require('fs');
const [,,url,out]=process.argv;
(async()=>{
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
await p.goto(url,{waitUntil:'load',timeout:90000}).catch(e=>console.log('goto',e.message));
await p.waitForTimeout(10000);
const html=await p.evaluate(()=>{
  // 同意ダイアログ(押さずに取り除く)
  const h=[...document.querySelectorAll('*')].find(d=>d.children.length===0&&d.textContent.trim()==='Accept Privacy Policy');
  if(h){let e=h;while(e.parentElement&&e.parentElement.textContent.length<1800)e=e.parentElement;e.remove();}
  const c=document.documentElement.cloneNode(true);
  c.querySelectorAll('script,noscript,iframe').forEach(e=>e.remove());
  const src=[...document.querySelectorAll('canvas')],dst=[...c.querySelectorAll('canvas')];
  dst.forEach((e,i)=>{try{const im=document.createElement('img');im.src=src[i].toDataURL();im.className=e.className;im.setAttribute('style',e.getAttribute('style')||'');e.replaceWith(im);}catch(x){}});
  const base=document.createElement('base');base.href='https://bloxd.io/';c.querySelector('head').prepend(base);
  return '<!DOCTYPE html>'+c.outerHTML;
});
fs.writeFileSync(out,html);console.log(out,html.length);
await b.close();})();
