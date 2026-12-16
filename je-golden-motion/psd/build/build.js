const fs=require('fs');const {PNG}=require('pngjs');const {writePsdBuffer}=require('ag-psd');
const [D,OUTF]=process.argv.slice(2);const S=2,W=2160,H=2700;
const L=JSON.parse(fs.readFileSync(D+'/layout.json'));
const png=f=>PNG.sync.read(fs.readFileSync(D+'/'+f));
function cropLayer(f){const p=png(f);let x0=W,y0=H,x1=-1,y1=-1;
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){if(p.data[(y*W+x)*4+3]>0){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}}
 if(x1<0)return null;const w=x1-x0+1,h=y1-y0+1,d=new Uint8ClampedArray(w*h*4);
 for(let y=0;y<h;y++)d.set(p.data.subarray(((y+y0)*W+x0)*4,((y+y0)*W+x0+w)*4),y*w*4);
 return {left:x0,top:y0,imageData:{width:w,height:h,data:d}};}
const rgb=s=>{const m=s.match(/[\d.]+/g).map(Number);return {r:m[0],g:m[1],b:m[2]}};
const BG={r:21,g:21,b:23};
const font=f=>/Anton/.test(f)?'Anton-Regular':/Oswald/.test(f)?'Oswald-Bold':'Prida65';
function textLayer(it,i){
 const runs=it.runs.map(r=>({...r,text:r.text==='\r'?'\n':r.text}));
 const text=runs.map(r=>r.text).join('').replace(/ +\n/g,'\n');
 const lead=it.lines.length>1?(it.lines[1].base-it.lines[0].base)*S:undefined;
 const st=r=>{let c=rgb(r.color);if(r.op<1)c={r:Math.round(c.r*r.op+BG.r*(1-r.op)),g:Math.round(c.g*r.op+BG.g*(1-r.op)),b:Math.round(c.b*r.op+BG.b*(1-r.op))};
  const s={font:{name:font(r.family)},fontSize:r.size*S,fillColor:c,tracking:Math.round(r.ls/r.size*1000),autoKerning:true};
  if(lead){s.autoLeading=false;s.leading=lead}return s;};
 // rebuild runs aligned with final text (spaces before \n trimmed)
 const styleRuns=[];let pos=0;
 for(const r of runs){let t=r.text;if(t==='\n'){styleRuns.push({length:1,style:st(r)});continue}
  styleRuns.push({length:t.length,style:st(r)});}
 // fix lengths to match trimmed text
 let total=styleRuns.reduce((a,b)=>a+b.length,0);if(total!==text.length){let diff=total-text.length;for(const sr of styleRuns){if(diff<=0)break;const cut=Math.min(diff,sr.length-1);sr.length-=cut;diff-=cut;}}
 const x=(it.just==='right'?it.lines[0].xr:it.lines[0].x)*S,y=it.lines[0].base*S;
 const px=cropLayer('item_'+i+'.png');
 return {name:it.name,opacity:it.opacity,...(px||{}),
  text:{text,transform:[1,0,0,1,x,y],antiAlias:'smooth',style:st(runs[0]),styleRuns,
   paragraphStyle:{justification:it.just==='right'?'right':'left'}}};}
const idx=n=>L.items.findIndex(i=>i.name===n);
const T=n=>textLayer(L.items[idx(n)],idx(n));
// grit mask
const g=png('grit.png');const gm=new Uint8ClampedArray(W*H*4);
for(let k=0;k<W*H;k++){const v=g.data[k*4];gm[k*4]=gm[k*4+1]=gm[k*4+2]=v;gm[k*4+3]=255;}
const bg=png('bg.png');const full=png('full.png');
const psd={width:W,height:H,imageData:{width:W,height:H,data:full.data},
 imageResources:{resolutionInfo:{horizontalResolution:144,horizontalResolutionUnit:'PPI',widthUnit:'Inches',verticalResolution:144,verticalResolutionUnit:'PPI',heightUnit:'Inches'}},
 children:[
  {name:'Background (texture)',left:0,top:0,imageData:{width:W,height:H,data:bg.data}},
  {name:'HEADLINE (grit texture = group mask)',opened:true,mask:{left:0,top:0,right:W,bottom:H,defaultColor:0,imageData:{width:W,height:H,data:gm}},children:[
    {name:'MOTION blur trail 1',opacity:1,...cropLayer('t1.png')},
    {name:'MOTION blur trail 2',...cropLayer('t2.png')},
    {name:'MOTION blur trail 3',...cropLayer('t3.png')},
    T('MOTION'),T('IN'),T('YEAR'),T('ONE'),
    T('3PM · 2026'),T('DEC 27'),T('sunday'),
    T('Everyone is Welcome!'),T('Music Fashion Food Drinks'),T('EXPECT:'),
  ]},
  T('FOG Originals Lekki Lagos'),T('1st Year Anniversary Party'),T('JE GOLDEN'),
  {name:'Emblem',...cropLayer('emb.png')},
 ]};
fs.writeFileSync(OUTF,Buffer.from(writePsdBuffer(psd,{invalidateTextLayers:true})));
console.log('written',OUTF);
