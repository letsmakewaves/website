const {chromium}=require('/opt/node-tools/node_modules/playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2160,height:2700}});
await p.goto('file://'+__dirname+'/bg.html');await p.waitForFunction(()=>document.title==='done',null,{timeout:120000});
await p.screenshot({path:process.argv[2]});await b.close();})();
