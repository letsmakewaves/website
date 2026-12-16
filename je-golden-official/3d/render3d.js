const {chromium}=require('playwright');(async()=>{const [url,out,w,h]=process.argv.slice(2);
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:1});
p.on('console',m=>console.log('console:',m.text())); p.on('pageerror',e=>console.log('err:',e.message));
await p.goto(url);await p.waitForFunction('window.__done===true',null,{timeout:600000});
const data=await p.evaluate(()=>document.querySelector('canvas').toDataURL('image/png'));
require('fs').writeFileSync(out,Buffer.from(data.split(',')[1],'base64'));await b.close();})();
