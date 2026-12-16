// node measure.js <flyer dir> <outdir>
const {chromium}=require('/opt/node-tools/node_modules/playwright');
const fs=require('fs');
const [DIR,OUT]=process.argv.slice(2);
(async()=>{
const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+DIR+'/flyer.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
await p.screenshot({path:OUT+'/full.png'});
const items=await p.evaluate(()=>{
 const q=s=>document.querySelector(s), rows=[...document.querySelectorAll('.head .row')];
 const defs=[['JE GOLDEN','.brand'],['1st Year Anniversary Party',q('.presents'),'right'],
  ['ONE',rows[0].querySelector('.word')],['EXPECT:',q('.label')],['Music Fashion Food Drinks',rows[0].querySelector('.val')],
  ['YEAR',rows[1].querySelector('.word')],['Everyone is Welcome!',rows[1].querySelector('.val')],
  ['IN',rows[2].querySelector('.word')],['sunday',q('.day')],['DEC 27',q('.big')],['3PM · 2026',q('.time')],
  ['MOTION',q('.mo .word:last-child')],['FOG Originals Lekki Lagos',q('.foot')]];
 const out=[];
 for(const [name,s,just] of defs){
  const el=typeof s==='string'?q(s):s; el.dataset.item=name;
  // runs
  const runs=[];const csEl=getComputedStyle(el);
  const walk=(n)=>{for(const c of n.childNodes){
    if(c.nodeType===3){let t=c.textContent.replace(/\s+/g,' ');if(!t.trim()&&!runs.length)continue;
      const st=getComputedStyle(c.parentElement); if(st.textTransform==='uppercase')t=t.toUpperCase();
      let op=1;for(let e=c.parentElement;e&&e!==el;e=e.parentElement)op*=+getComputedStyle(e).opacity;
      runs.push({text:t,color:st.color,size:parseFloat(st.fontSize),family:st.fontFamily,ls:parseFloat(st.letterSpacing)||0,op});}
    else if(c.tagName==='BR'){runs.length&&runs.push({...runs[runs.length-1],text:'\r'});}
    else if(c.nodeType===1&&!c.classList.contains('mk'))walk(c);}};
  walk(el);
  // markers: line starts & ends
  const mk=()=>{const m=document.createElement('span');m.className='mk';m.style.cssText='display:inline-block;width:0;height:0;vertical-align:baseline';return m};
  const brs=[...el.querySelectorAll('br')];
  const starts=[mk()];el.insertBefore(starts[0],el.firstChild);
  const ends=[];
  for(const br of brs){const e=mk();br.parentNode.insertBefore(e,br);ends.push(e);const s2=mk();br.parentNode.insertBefore(s2,br.nextSibling);starts.push(s2);}
  const e=mk();el.appendChild(e);ends.push(e);
  const R=x=>x.getBoundingClientRect();
  out.push({name,just:just||'left',opacity:+csEl.opacity,
    lines:starts.map((s,i)=>({x:R(s).left,base:R(s).top,xr:R(ends[i]).left})),runs});
  [...starts,...ends].forEach(m=>m.remove());
 }
 const h=q('.head').getBoundingClientRect();
 return {items:out,head:{x:h.left,y:h.top,w:h.width,h:h.height}};
});
fs.writeFileSync(OUT+'/layout.json',JSON.stringify(items,null,1));
// raster layers
const hideAll=async(keep)=>p.evaluate((keep)=>{
  for(const s of ['.brand','.presents','.head','.foot','.emb','#tex'])document.querySelector(s).style.visibility='hidden';
  document.querySelectorAll('.head *').forEach(e=>e.style.visibility='hidden');
  document.querySelector('.page').style.background='none';document.body.style.background='none';document.documentElement.style.background='none';
  document.querySelector('.head').style.filter='none';
  for(const s of keep){const e=document.querySelector(s);e.style.visibility='visible';e.querySelectorAll&&e.querySelectorAll('*').forEach(c=>c.style.visibility='visible');}
},keep);
const reset=async()=>{await p.reload();await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);};
// background
await reset();await p.evaluate(()=>{for(const s of ['.brand','.presents','.head','.foot','.emb'])document.querySelector(s).style.visibility='hidden'});
await p.screenshot({path:OUT+'/bg.png'});
for(const [k,s] of [['emb','.emb'],['t1','.t1'],['t2','.t2'],['t3','.t3']]){await reset();await hideAll([s]);await p.screenshot({path:OUT+'/'+k+'.png',omitBackground:true});}
// each text item preview (no grit)
for(const it of items.items){await reset();
  await p.evaluate(()=>document.querySelectorAll('.mk').forEach(m=>m.remove()));
  await hideAll([]);
  await p.evaluate((n)=>{const rows=[...document.querySelectorAll('.head .row')];const q=s=>document.querySelector(s);
   const m={'JE GOLDEN':q('.brand'),'1st Year Anniversary Party':q('.presents'),'ONE':rows[0].querySelector('.word'),'EXPECT:':q('.label'),
   'Music Fashion Food Drinks':rows[0].querySelector('.val'),'YEAR':rows[1].querySelector('.word'),'Everyone is Welcome!':rows[1].querySelector('.val'),
   'IN':rows[2].querySelector('.word'),'sunday':q('.day'),'DEC 27':q('.big'),'3PM · 2026':q('.time'),'MOTION':q('.mo .word:last-child'),'FOG Originals Lekki Lagos':q('.foot')};
   const el=m[n];let e=el;while(e&&e!==document.body){e.style.visibility='visible';e=e.parentElement}
   el.querySelectorAll('*').forEach(c=>c.style.visibility='visible');
   // ancestors visible would show their own text nodes? rows/side have no own text; .page none
  },it.name);
  await p.screenshot({path:OUT+'/item_'+items.items.indexOf(it)+'.png',omitBackground:true});}
// grit mask: white box at head position with grit filter on black
await reset();
await p.evaluate((h)=>{document.querySelectorAll('.page > *:not(svg)').forEach(e=>e.style.visibility='hidden');
 document.querySelector('.page').style.background='#000';
 const d=document.createElement('div');d.style.cssText=`position:absolute;left:${h.x}px;top:${h.y}px;width:${h.w}px;height:${h.h}px;background:#fff;box-shadow:0 0 0 400px #fff;filter:url(#grit)`;
 document.querySelector('.page').appendChild(d);},items.head);
await p.waitForTimeout(300);await p.screenshot({path:OUT+'/grit.png'});
await b.close();})();
