// node render-layers.js outdir scale [full]
const {chromium}=require('playwright');
const ids=['bg','shade','brand','kick','t1','t2','date','venue','rule','info','emb'];
(async()=>{const [out,sc]=[process.argv[2],+process.argv[3]];
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:sc});
await p.goto('file://'+__dirname+'/flyer-4x5.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
await p.screenshot({path:out+'/full.png'});
if(process.argv[4]!=='full'){for(const id of ids){
 await p.evaluate(([ids,id])=>ids.forEach(i=>document.getElementById(i).style.visibility=i===id?'visible':'hidden'),[ids,id]);
 await p.screenshot({path:out+'/'+id+'.png',omitBackground:true});}}
await b.close();})();
