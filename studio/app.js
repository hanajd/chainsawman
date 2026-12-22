'use strict'
const $=id=>document.getElementById(id),ctx=$('screen').getContext('2d'),offline=location.protocol==='file:',names=Object.keys(demo).filter(k=>k.endsWith('.webp')).map(k=>k.slice(0,-5))
const modes={split:'双人分屏',panel:'漫画特写',figure:'人物立绘',light:'窗格光影',door:'推拉门',kaleido:'万花筒',dissolve:'人物消蚀',card:'纯色字卡',ref:'原作参考帧',original:'原工程演出'}
const effects={text:'文字演出',halo:'神明光环',shade:'窗格投影',sand:'砂字沙漏',break:'画格破碎',invert:'反相闪切',noise:'颗粒与扫描线',eyes:'目字遮瞳'}
const colors=[['#171523','#fff8e9','#ba1233'],['#12293e','#fff6df','#375c82'],['#220f1b','#f79d97','#bd1238'],['#151a31','#f3c96e','#b61236'],['#372335','#cee2dd','#346d70']]
const local=new Map(),urls=new Map(),packs=new Map(),images=new Map(),processed=new Map(),originals=new Map()
let shots=[],idx=0,slot=0,pos=0,tab=0,native=false,busy=false,playing=false,serial=0,stopExport=false,playId=0
const S=()=>shots[idx],total=()=>shots.reduce((n,s)=>n+s.frames,0),offset=i=>shots.slice(0,i).reduce((n,s)=>n+s.frames,0),nearest=t=>Math.min(1,Math.max(0,t))
const setStatus=t=>$('status').textContent=t,fail=e=>{setStatus('操作失败 · '+e.message);console.error(e)}
function make(tag,text,cls){let el=document.createElement(tag);if(text!==undefined)el.textContent=text;if(cls)el.className=cls;return el}
function option(el,dict){for(let [k,v] of Object.entries(dict))el.add(new Option(v,k))}
function button(text,fn){let b=make('button',text);b.onclick=fn;return b}
function canvas(w=1920,h=1080){let el=make('canvas');el.width=w;el.height=h;return el}
function shot(mode='panel',a='pair',b='face',frames=48,fx=[]){
 return {mode,a,b,frames,fx,ink:colors[0][0],paper:colors[0][1],accent:colors[0][2],zoom:100,endZoom:100,x:0,y:0,split:50,brightness:0,contrast:100,mask:'none',threshold:225,feather:1,trim:0,strokes:[],raw:false,day:true,ref:8,caption:true}
}
function effect(name){return {name,start:0,end:100,x:50,y:50,size:160,text:'朝と夜',color:'#be1537',vertical:false,reveal:false,amount:60}}
// Layouts change composition, leaving authored text and timing intact.
const blackInk='#171523',ivory='#fff7e7',redInk='#ba1233',blueInk='#24476a'
const textLayouts=[
 ['横排字幕','下沿白字',50,92,52,'shadow'],['横排字幕','下沿墨条',50,91,58,'bar'],
 ['横排字幕','上沿白签',50,10,62,'paper'],['横排字幕','左下朱签',21,87,70,'red'],
 ['横排字幕','右下青签',79,87,70,'blue'],['横排字幕','居中宽字距',50,50,98,'spaced'],
 ['横排字幕','双行居中',50,76,80,'double'],['横排字幕','上下错行',50,50,94,'stagger'],
 ['竖排歌词','右侧竖排',89,50,89,'shadow',1],['竖排歌词','左侧竖排',11,50,89,'shadow',1],
 ['竖排歌词','中央白笺',50,50,116,'paper',1],['竖排歌词','右侧朱笺',90,50,95,'red',1],
 ['竖排歌词','左侧青笺',10,50,95,'blue',1],['竖排歌词','双列右起',78,50,102,'double',1],
 ['竖排歌词','三列错落',50,50,120,'triple',1],['竖排歌词','双列高低',22,50,102,'stagger',1],
 ['大字演出','正中朱字',50,50,350,'plain'],['大字演出','白字墨边',50,50,280,'outline'],
 ['大字演出','朱色空心',50,50,370,'hollow'],['大字演出','逐字方印',50,50,172,'tiles'],
 ['大字演出','竖列方印',80,50,165,'tiles',1],['大字演出','对角阶梯',50,50,174,'steps'],
 ['大字演出','朱蓝套印',50,50,228,'offset'],['大字演出','双线夹题',50,50,120,'rules']
]
const pairLayouts=[
 ['下角双印',16,85,84,85,147],['上角双印',16,15,84,15,147],
 ['左上右下',16,15,84,85,154],['左下右上',16,85,84,15,154],
 ['中缝对印',86,50,14,50,152],['两翼竖签',13,50,87,50,118,1],
 ['下沿居中',50,89,50,89,88],['左右空心',50,50,50,50,360,0,'hollow'],
 ['左右题字',50,77,50,77,165,0,'outline'],['内侧竖排',86,50,14,50,110,1,'shadow']
]
function presetPicker(host,title,items,selected,apply){
 const row=make('label',title),picker=make('select')
 picker.append(make('option','选择排版'))
 let group
 for(const item of items){
  if(!group||group.label!==item[0]){
   group=make('optgroup');group.label=item[0];picker.append(group)
  }
  const opt=make('option',item[1]);opt.selected=item[1]===selected;group.append(opt)
 }
 picker.onchange=()=>{
  const item=items.find(a=>a[1]===picker.value)
  if(item){apply(item);update()}
 }
 row.append(picker);host.append(row)
}
function applyLayout(f,[,layout,x,y,size,style,vertical]){
 Object.assign(f,{layout,x,y,size,style,vertical:!!vertical,badge:['paper','red','blue','bar'].includes(style),
  color:style==='paper'?blackInk:['hollow','plain'].includes(style)?redInk:ivory,
  bg:({paper:ivory,red:redInk,blue:blueInk,bar:blackInk})[style]||redInk})
}
function drawLayout(g,f,t,s){
 const letters=Array.from(f.text),style=f.style,v=f.vertical
 const lines=Math.min(letters.length,style==='triple'?3:['double','stagger'].includes(style)?2:1)
 const shown=f.reveal?Math.ceil(t*letters.length):letters.length
 const gap=style==='tiles'?1.34:style==='spaced'?1.68:v?1.15:1.04
 let cells=[],i=0
 for(let j=0;j<lines;j++){
  const count=Math.ceil((letters.length-i)/(lines-j))
  for(let r=0;r<count;r++,i++){
   const a=(r-(count-1)/2)*gap+(['triple','stagger'].includes(style)?(j-(lines-1)/2)*.84:0)
   const b=(j-(lines-1)/2)*1.55+(style==='steps'?a*.56:0)
   cells.push({x:v?-b:a,y:v?a:b,c:letters[i]})
  }
 }
 const split=s.split*19.2,base=f.side==='right'?split:0
 const width=f.side?(f.side==='left'?split:1920-split):1920
 const bounds=k=>{let a=cells.map(p=>p[k]);return [Math.min(...a),Math.max(...a)]}
 const [l,r]=bounds('x'),[u,d]=bounds('y'),w=r-l+1.48,h=d-u+(style==='rules'?1.95:1.48)
 const n=Math.min(f.size,(width-32)/w,1024/h)
 const x=Math.max(16+n*w/2,Math.min(width-16-n*w/2,width*f.x/100))
 const y=Math.max(28+n*h/2,Math.min(1052-n*h/2,10.8*f.y))
 g.save();g.translate(base+x,y);g.textAlign='center';g.textBaseline='middle'
 g.font=n+'px "Hiragino Mincho ProN","Songti SC","Noto Serif CJK JP",serif'
 g.lineJoin='round';g.fillStyle=f.bg||blackInk
 if(f.badge)g.fillRect(-w*n/2,-h*n/2,w*n,h*n)
 if(style==='rules'){
  g.fillStyle=f.color
  for(const sign of [-1,1])g.fillRect(-w*n/2,sign*n*h*.43,w*n,Math.max(2,n*.023))
 }
 cells.slice(0,shown).forEach(({x,y,c},i)=>{
  const px=(x-(l+r)/2)*n,py=(y-(u+d)/2)*n
  if(style==='tiles'){g.fillStyle=i%2?blueInk:redInk;g.fillRect(px-n*.61,py-n*.61,n*1.22,n*1.22)}
  if(style==='offset'){g.fillStyle=redInk;g.fillText(c,px+n*.048,py);g.fillStyle=blueInk;g.fillText(c,px-n*.048,py)}
  if(!f.badge&&!['tiles','plain','offset'].includes(style)){
   g.lineWidth=n*(style==='outline'?.085:style==='hollow'?.016:.048)
   g.strokeStyle=style==='hollow'?f.color:blackInk;g.strokeText(c,px,py)
  }
  if(style!=='hollow'){g.fillStyle=f.color;g.fillText(c,px,py)}
 })
 g.restore()
}

function nameplate(side,text){
 return {...effect('text'),side,x:side==='left'?16:84,y:85,text,size:147,color:'#fff8ee',
  badge:true,bg:side==='left'?'#ba1233':'#365775',hidden:false}
}
function splitControls(s){
 const group=make('div',undefined,'fx')
 const pair=['left','right'].map((side,i)=>{
  let f=s.fx.find(v=>v.side===side)
  if(!f){
   const b=button(i?'＋ 右侧字印':'＋ 左侧字印',()=>{
    s.fx.push(nameplate(side,i?'朝':'夜'));settings();update()
   })
   group.append(b)
  }else{
   const row=make('label',i?'右字':'左字')
   const input=make('input'),bg=make('input')
   input.type='text';input.maxLength=100;input.placeholder='留空隐藏';input.value=f.text
   bg.type='color';bg.value=f.bg;bg.setAttribute('aria-label',i?'右字底色':'左字底色')
   input.oninput=()=>{f.text=input.value;update()}
   bg.oninput=()=>{f.bg=bg.value;update()}
   row.append(input,bg);group.append(row)
  }
  return f
 })
 if(pair.every(Boolean)){
  const [l,r]=pair
  presetPicker(group,'双字排版',pairLayouts.map(a=>['分屏字印',...a]),s.pairLayout,([,name,lx,ly,rx,ry,size,vertical,style])=>{
   s.pairLayout=name
   for(const f of pair)Object.assign(f,{x:f===l?lx:rx,y:f===l?ly:ry,size,vertical:!!vertical,style:style||'',badge:!style,hidden:false,color:style==='hollow'?f.bg:ivory})
   settings()
  })
  group.append(button('互换字印',()=>{
   for(const key of ['text','bg','color','vertical','badge','size','reveal','start','end'])[l[key],r[key]]=[r[key],l[key]]
   settings();update()
  }),button(l.hidden&&r.hidden?'显示两字':'隐藏两字',()=>{
   l.hidden=r.hidden=!(l.hidden&&r.hidden);settings();update()
  }))
 }
 $('motion').append(group)
}
function initial(){
 const one=shot('split','direct','face',60)
 one.fx=[nameplate('left','夜'),nameplate('right','朝')]
 const d=shot('door','room');d.paper='#171523';d.ink='#ceb4ab'
 const h=shot('card','pair','face',131,[effect('sand'),{...effect('text'),text:'命の砂時計',vertical:true,x:77,size:126,color:'#fff4df'}]);h.paper='#171523'
 const g=shot('figure','mirror','face',60,[effect('halo')]);g.paper='#101c37';g.ink='#101b35';g.mask='auto'
 const v=shot('dissolve','slant');v.mask='auto'
 return [one,shot('light','window','face',52,[{...effect('break'),start:65}]),shot('kaleido','pair','face',24),d,g,h,v]
}
function cache(map,k,v,max){if(map.size>=max)map.delete(map.keys().next().value);map.set(k,v);return v}
function loadImg(url){
 if(images.has(url))return images.get(url)
 let im=new Image();im.src=url
 return cache(images,url,im.decode().then(()=>im).catch(()=>{images.delete(url);throw Error('图片无法解码，请使用 JPG、PNG 或 WebP')}),60)
}
// Archives built by pack.py and archive.py use ZIP_STORED. No network libraries.
function unpack(buf,prefix=''){
 const v=new DataView(buf),decoder=new TextDecoder()
 for(let i=0;i+30<=buf.byteLength&&v.getUint32(i,true)===0x04034b50;){
  const n=v.getUint16(i+26,true),start=i+30+n+v.getUint16(i+28,true),end=start+v.getUint32(i+18,true)
  if(v.getUint16(i+8,true)!==0||end>buf.byteLength)throw Error('素材包格式不匹配')
  const k=prefix+decoder.decode(new Uint8Array(buf,i+30,n))
  if(!urls.has(k))urls.set(k,URL.createObjectURL(new Blob([buf.slice(start,end)],{type:k.endsWith('png')?'image/png':'image/webp'})))
  i=end
 }
}
async function source(k,mask=false,clean=false){
 const prefix=clean?'clean/':''
 if(local.has(k))return local.get(k).url
 if(!Object.hasOwn(panels,k)&&!k.startsWith('@'))throw Error('找不到素材 '+k)
 let ref=k.startsWith('@'),name=ref?prefix+refs[+k.slice(1)][4]:k+(mask?'.png':'.webp')
 if(!urls.has(name)){
  if(demo[name])urls.set(name,'data:image/'+(mask?'png':'webp')+';base64,'+demo[name])
  else{
   if(offline)throw Error('请用 python studio.py 打开完整素材库，或访问在线版')
   let file=ref?(clean?'keyframes/clean.zip':'keyframes/reference.zip'):'assets/'+panels[k].pack
   if(!packs.has(file))packs.set(file,fetch(file+(ref?'?v=5':'?v=2')).then(r=>{if(!r.ok)throw Error('无法载入 '+file);return r.arrayBuffer()}).then(buf=>unpack(buf,prefix)).catch(e=>{packs.delete(file);throw e}))
   await packs.get(file)
  }
 }
 if(!urls.has(name))throw Error('素材包缺少 '+name)
 return urls.get(name)
}
async function imageFor(k){return loadImg(await source(k))}
const rgb=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16))
function flood(p,w,h,dark,threshold){
 const q=new Uint32Array(w*h);let end=0
 function add(i){let j=i*4;if(p[j+3]&&(dark?255-p[j]:p[j])>=threshold){p[j+3]=0;q[end++]=i}}
 for(let x=0;x<w;x++){add(x);add(w*(h-1)+x)}
 for(let y=0;y<h;y++){add(y*w);add(y*w+w-1)}
 for(let j=0;j<end;j++){let i=q[j];if(i%w)add(i-1);if(i%w<w-1)add(i+1);if(i>=w)add(i-w);if(i<w*(h-1))add(i+w)}
}
function strokeMask(g,s,w,h){
 g.save();g.lineCap='round';g.lineJoin='round'
 for(let line of s.strokes){
  if(line.shape){
   if(line.shape==='keep')g.clearRect(0,0,w,h)
   g.globalCompositeOperation=line.shape==='hole'?'destination-out':'source-over'
   g.fillStyle='#fff';g.beginPath()
   line.p.forEach(([x,y],i)=>i?g.lineTo(x*w,y*h):g.moveTo(x*w,y*h))
   g.closePath();g.fill('evenodd');continue
  }
  g.globalCompositeOperation=line.undo?'source-over':'destination-out';g.strokeStyle='#fff';g.lineWidth=line.r*w*2
  g.beginPath();g.moveTo(line.p[0][0]*w,line.p[0][1]*h)
  for(let [x,y] of line.p)g.lineTo(x*w,y*h)
  g.lineTo(line.p.at(-1)[0]*w+.01,line.p.at(-1)[1]*h);g.stroke()
 }g.restore()
}
function matteFor(s,right=false){
 if(!right)return s
 return s.rightMask??={mask:'none',threshold:225,trim:0,feather:1,strokes:[]}
}
function rightSide(s){return s.mode==='split'&&slot===1}
function currentKey(s){return rightSide(s)?s.b:s.a}
async function panel(k,s,second=false){
 if(second)s={...s,...matteFor(s,true)}
 const mask=s.mask,high=second?s.paper:s.mode==='split'?(s.paper===colors[0][1]&&s.accent===colors[0][2]?'#ffdfd0':blend(s.paper,s.accent,.16)):s.mode==='figure'&&s.paper==='#101c37'?'#ffe6bd':s.paper
 let key=JSON.stringify([k,mask,s.threshold,s.trim,s.feather,s.ink,high,s.raw,s.brightness,s.contrast,s.strokes])
 if(processed.has(key))return processed.get(key)
 const im=await imageFor(k),ratio=Math.min(1,2400/Math.max(im.width,im.height)),w=Math.max(1,Math.round(im.width*ratio)),h=Math.max(1,Math.round(im.height*ratio))
 let a=canvas(w,h),g=a.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0,w,h)
 const data=g.getImageData(0,0,w,h),p=data.data,lo=rgb(s.ink),hi=rgb(high)
 let matte=canvas(w,h),m=matte.getContext('2d'),ma=m.createImageData(w,h),v=ma.data
 if(mask==='auto'&&panels[k]?.mask){
  m.drawImage(await loadImg(await source(k,true)),0,0,w,h);let data=m.getImageData(0,0,w,h).data
  for(let i=0;i<v.length;i+=4)v[i+3]=data[i]
 }else{
  for(let i=0;i<v.length;i+=4){v[i]=(p[i]*.299+p[i+1]*.587+p[i+2]*.114);v[i+3]=p[i+3]}
  if(mask==='black'||mask==='white')flood(v,w,h,mask==='black',s.threshold)
 }
 if(s.strokes.length){
  m.putImageData(ma,0,0);strokeMask(m,s,w,h)
  v.set(m.getImageData(0,0,w,h).data)
 }
 if((mask!=='none'||s.strokes.length)&&s.trim>0){
  const orig=v.slice(),r=s.trim
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   let i=(y*w+x)*4+3
   for(let j=1;j<=r&&v[i];j++)if(x<j||y<j||x+j>=w||y+j>=h||Math.min(orig[i-j*4],orig[i+j*4],orig[i-j*w*4],orig[i+j*w*4])<80)v[i]=0
  }
 }
 for(let i=0;i<p.length;i+=4){
  const t=nearest(((.299*p[i]+.587*p[i+1]+.114*p[i+2]-128)*s.contrast/100+128+s.brightness-19)/220)
  for(let j=0;j<3;j++)p[i+j]=s.raw?(p[i+j]-128)*s.contrast/100+128+s.brightness:lo[j]+t*(hi[j]-lo[j])
  p[i+3]=255
 }
 g.putImageData(data,0,0);m.putImageData(ma,0,0)

 g.globalCompositeOperation='destination-in'
 if((mask!=='none'||s.strokes.length)&&s.feather)g.filter='blur('+s.feather+'px)'
 g.drawImage(matte,0,0)
 return cache(processed,key,a,14)
}
function cover(g,a,k,s,t,x=0,y=0,w=1920,h=1080,fit=false){
 const z=(s.zoom+(s.endZoom-s.zoom)*(.5-.5*Math.cos(Math.PI*t)))/100
 const scale=(fit?Math.min:Math.max)(w/a.width,h/a.height)*z,W=a.width*scale,H=a.height*scale
 let [u,v]=panels[k]?.eye||[.5,.5]
 let X=fit?(w-W)/2:Math.max(w-W,Math.min(0,w/2-u*W)),Y=fit?h-H:Math.max(h-H,Math.min(0,h*.45-v*H))
 g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.drawImage(a,x+X+w*s.x/100,y+Y+h*s.y/100,W,H);g.restore()
}
function label(g,fx,t,s){
 if(!fx.text.trim()||fx.hidden||(fx.side&&s.mode!=='split'))return
 if(fx.style)return drawLayout(g,fx,t,s)
 const letters=Array.from(fx.text),count=fx.reveal?Math.ceil(t*letters.length):letters.length
 const split=s.split*19.2,left=fx.side==='right'?split:0
 const width=fx.side?(fx.side==='left'?split:1920-split):1920
 let x=left+width*fx.x/100,y=10.8*fx.y,n=fx.size
 g.save();g.textAlign='center';g.textBaseline='middle'
 const font=size=>size+'px "Hiragino Mincho ProN","Songti SC","Noto Serif CJK JP",serif'
 g.font=font(n)
 const w=fx.vertical?1:Math.max(1,g.measureText(fx.text).width/n)
 const h=fx.vertical?1+(letters.length-1)*1.16:1
 if(fx.side){
  n=Math.min(n,(width-24)/(w+.4),1056/(h+.4))
  x=Math.max(left+12+n*(w+.4)/2,Math.min(x,left+width-12-n*(w+.4)/2))
  y=Math.max(12+n*(h+.4)/2,Math.min(y,1068-n*(h+.4)/2))
  g.font=font(n)
 }
 if(fx.badge){
  g.fillStyle=fx.bg||(fx.text==='朝'?'#365775':s.accent)
  g.fillRect(x-n*(w+.4)/2,y-n*(h+.4)/2,n*(w+.4),n*(h+.4))
 }
 g.fillStyle=fx.color
 if(fx.vertical)letters.slice(0,count).forEach((c,i)=>g.fillText(c,x,y+n*1.16*(i-(letters.length-1)/2)))
 else g.fillText(letters.slice(0,count).join(''),x,y)
 g.restore()
}
function shade(g,t,s){
 g.save();g.fillStyle=s.ink+'99';g.beginPath();g.rect(0,0,1920,1080)
 for(let i=-3;i<9;i++)for(let j=-2;j<5;j++){
  let x=i*345+360*t-j*95,y=j*388+70*t+i*25
  g.moveTo(x,y);g.lineTo(x+307,y+23);g.lineTo(x+211,y+375);g.lineTo(x-96,y+352);g.closePath()
 }g.fill('evenodd');g.restore()
}
function kaleido(g,a,t){
 let l=330,h=l*Math.sqrt(3)/2
 for(let j=0;j<5;j++)for(let i=-2;i<8;i++)for(let flip of [0,1]){
  g.save();g.translate(i*l+(j%2)*l/2+flip*l/2,j*h+flip*h);g.scale((i+j)%2?-1:1,flip?-1:1)
  g.beginPath();g.moveTo(-l/2-1,-1);g.lineTo(l/2+1,-1);g.lineTo(0,h+2);g.clip();g.translate(0,h/3);g.rotate(t*2);let z=560/Math.min(a.width,a.height);g.scale(z,z);g.drawImage(a,-a.width/2,-a.height/2);g.restore()
 }
}
function fracture(g,t,s){
 const a=canvas();a.getContext('2d').drawImage(g.canvas,0,0);g.fillStyle=s.accent;g.fillRect(0,0,1920,1080)
 for(let j=0;j<8;j++)for(let i=0;i<9;i++){
  let r=Math.sin(i*47+j*101),q=nearest((t-.29*Math.abs(i-4)/4-.1*(1+r))/.51)
  if(q>=1)continue
  g.save();g.translate(214*i+107+q*r*180,135*j+67.5+q*q*875);g.rotate(q*q*r*1.6);g.drawImage(a,i*214,j*135,214,135,-107,-67.5,214,135);g.restore()
 }
}
function overlay(g,f,t,s){
 if(t*100<f.start||t*100>f.end)return
 let q=nearest((t*100-f.start)/(f.end-f.start)),x=f.x*19.2,y=f.y*10.8
 g.save()
 switch(f.name){
 case 'shade':shade(g,q,s);break
 case 'text':label(g,f,q,s);break
 case 'break':fracture(g,q,s);break
 case 'invert':g.globalCompositeOperation='difference';g.fillStyle='white';g.fillRect(0,0,1920,1080);break
 case 'sand':g.font='26px serif';g.fillStyle=f.color;g.textAlign='center';for(let [dx,dy] of grains[Math.round(q*130)])g.fillText('砂',x+dx,y+dy);break
 case 'eyes':for(let dx of [-1,1]){g.fillStyle=s.ink;g.fillRect(x+dx*f.amount*7-f.size*.65,y-f.size*.65,1.3*f.size,1.3*f.size);label(g,{...f,text:'目',x:(x+dx*f.amount*7)/19.2,color:s.paper},q,s)}break
 case 'noise':g.globalAlpha=f.amount/500;g.fillStyle='#000';for(let i=0;i<1080;i+=4)g.fillRect(0,i,1920,1)
 for(let i=0;i<6000;i++)g.fillRect((i*73.31+q*100)%1920,Math.abs(Math.sin(i*317+q))*1080,2,2);break
 }g.restore()
}
function halo(g,f,t,s){
 if(t*100<f.start||t*100>f.end)return
 g.save();g.translate(19.2*f.x,10.8*f.y);g.rotate(t*1.2);g.fillStyle=g.strokeStyle=f.color
 let r=f.size*2;g.beginPath();g.arc(0,0,r,0,7);g.fill()
 for(let j of [9,34,72]){g.beginPath();g.arc(0,0,r+j,0,7);g.lineWidth=j===9?4:1.5;g.stroke()}
 for(let j=0;j<120;j++){g.rotate(Math.PI/60);g.fillRect(r+15,0,j%10?15:90,j%10?1:4)}g.restore()
}
async function render(s,t){
 let out=canvas(),g=out.getContext('2d')
 g.fillStyle=s.paper;g.fillRect(0,0,1920,1080)
 if(s.mode==='card'&&s.card)CardStudio.draw(g,s,t)
 s.fx.filter(f=>f.name==='halo').forEach(f=>halo(g,f,t,s))
 if(s.mode==='original'&&native){
  const [a,b]=refs[s.ref],f=+a+Math.round(t*(b-a-1))
  g.drawImage(await loadImg('frame/'+f+'/'+Number(s.caption)),0,0)
 }else if(['ref','original'].includes(s.mode)){
  g.drawImage(await loadImg(await source('@'+s.ref,false,!s.caption)),0,0,1920,1080)
 }else if(s.mode!=='card'){
  let a=await panel(s.a,s)
  if(s.mode==='split'){
   let x=Math.round(s.split*19.2)
   cover(g,a,s.a,s,t,0,0,x-3);cover(g,await panel(s.b,s,true),s.b,s,t,x+3,0,1917-x)
  }else if(s.mode==='kaleido')kaleido(g,a,t)
  else if(s.mode==='door'){
   let w=960*(1-nearest((t-.12)/.8))**1.7
   g.save();g.beginPath();g.rect(960-w,0,w*2,860);g.clip();cover(g,a,s.a,s,t,0,0,1920,860);g.restore()
   g.fillStyle=s.accent;g.beginPath();g.moveTo(960-w,860);g.lineTo(960+w,860);g.lineTo(610+1.15*w,1080);g.lineTo(610-1.15*w,1080);g.fill()
  }else if(s.mode==='dissolve'){
   let p=canvas(),d=p.getContext('2d');cover(d,a,s.a,s,t,0,0,1920,1080,true)
   for(let i=0;i<240;i++)for(let j=0;j<135;j++){
    let q=(.23*Math.sin(i*.12+j*.2)+.18*Math.sin(i*23+j*13)+.7*j/135+.41)/1.53
    if(q<t)d.clearRect(i*8,j*8,8,8)
   }g.drawImage(p,0,0);p.width=1
  }else{
   cover(g,a,s.a,s,t,0,0,1920,1080,s.mode==='figure')
   if(s.mode==='light')shade(g,t,s)
  }
 }
 for(let f of s.fx)overlay(g,f,t,s)
 return out
}
const pad=n=>String(n).padStart(2,'0'),time=n=>pad(Math.floor(n/1440))+':'+pad(Math.floor(n/24)%60)+':'+pad(n%24)
function where(n){for(let [i,s] of shots.entries()){if(n<s.frames)return [i,n/Math.max(1,s.frames-1)];n-=s.frames}return [shots.length-1,1]}
function stop(){playing=false;playId++;$('play').textContent='▶'}
let thumbTimer
// Diagnostic views never enter the export or the timeline thumbnails.
async function inspectMatte(s,view){
 const key=currentKey(s),right=rightSide(s)
 const a=view==='before'?await imageFor(key):await panel(key,s,right)
 const out=canvas(),g=out.getContext('2d')
 if(view!=='alpha'){
  g.fillStyle='#535768';g.fillRect(0,0,1920,1080)
  g.fillStyle='#888e9e'
  for(let y=0;y<1080;y+=40)for(let x=y%80;x<1920;x+=80)g.fillRect(x,y,40,40)
 }
 const z=Math.min(1920/a.width,1080/a.height),w=a.width*z,h=a.height*z
 g.drawImage(a,(1920-w)/2,(1080-h)/2,w,h)
 if(view==='alpha'){
  // Rebuild from alpha alone, independent of the image's ink.
  g.globalCompositeOperation='source-in';g.fillStyle='white';g.fillRect(0,0,1920,1080)
  g.globalCompositeOperation='destination-over';g.fillStyle='black';g.fillRect(0,0,1920,1080)
 }
 return out
}
function proofMode(){
 return !playing&&$('matte').open&&!$('matte').hidden?$('proof').value:'final'
}
$('proof').onchange=()=>{stop();preview()}
$('matte').ontoggle=()=>{
 $('proof').value=$('matte').open?'check':'final'
 stop();preview()
}
async function preview(){
 const token=++serial,[i,t]=where(pos)
 if(i!==idx){idx=i;slot=0;settings();highlight()}
 $('clock').textContent=time(pos)+' / '+time(total());$('seek').max=total()-1;$('seek').value=pos
 $('shot').textContent='镜头 '+pad(idx+1);$('kind').textContent=modes[S().mode];$('length').textContent=shots.length+' 镜 · '+(total()/24).toFixed(1)+' 秒'
 const view=proofMode()
 if(view!=='final')$('kind').textContent=$('proof').selectedOptions[0].textContent+' · 仅预览'
 try{let a=view==='final'?await render(S(),t):await inspectMatte(S(),view);if(token===serial)ctx.drawImage(a,0,0);a.width=1}catch(e){stop();fail(e)}
}
function update(){stop();pos=Math.min(offset(idx)+S().frames-1,Math.max(offset(idx),pos));preview();clearTimeout(thumbTimer);let i=idx;thumbTimer=setTimeout(()=>thumb(i),130)}
async function thumb(i){
 let b=$('track').children[i];if(!b)return
 let s=shots[i],stamp=++b.revision
 b.lastChild.textContent=pad(i+1)+'  '+modes[s.mode]+'  '+(s.frames/24).toFixed(1)+'s'
 try{let a=await render(s,.32);if(b.revision===stamp)b.firstChild.getContext('2d').drawImage(a,0,0,208,117);a.width=1}catch(e){fail(e)}
}
function highlight(){
 Array.from($('track').children).forEach((b,i)=>b.classList.toggle('active',idx===i))
 let el=$('track').children[idx];if(el)el.scrollIntoView({inline:'nearest',block:'nearest'})
}
function select(i,rebuild=false){
 stop();idx=i;slot=0;pos=offset(idx)
 if(rebuild){
  $('track').replaceChildren()
  shots.forEach((s,j)=>{let b=button('',()=>select(j));b.revision=0;b.append(canvas(208,117),make('span'));$('track').append(b);thumb(j)})
 }
 highlight();settings();preview()
}
function go(n){stop();pos=Math.max(0,Math.min(total()-1,n));preview()}
$('seek').oninput=e=>go(+e.target.value)
$('prev').onclick=()=>go(pos-1);$('next').onclick=()=>go(pos+1)
$('play').onclick=()=>{
 if(playing)return stop()
 if(pos>=total()-1)pos=0
 let id=++playId,start=performance.now()-pos*1000/24;playing=true;$('play').textContent='Ⅱ'
 async function step(){
  if(id!==playId)return
  let n=Math.floor((performance.now()-start)*24/1000)
  if(n>=total()){go(total()-1);return}
  if(n!==pos){pos=n;await preview()}
  requestAnimationFrame(step)
 }step()
}
document.onkeydown=e=>{
 if(busy||document.querySelector('dialog[open]')||e.target.matches('input,select,textarea')||e.metaKey||e.ctrlKey)return
 if(['Space','ArrowLeft','ArrowRight'].includes(e.code)){e.preventDefault();if(e.code==='Space')$('play').click();else go(pos+(e.code==='ArrowLeft'?-1:1))}
}
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('stage').requestFullscreen?.()
$('add').onclick=()=>{shots.splice(idx+1,0,shot());select(idx+1,true)}
$('copy').onclick=()=>{shots.splice(idx+1,0,structuredClone(S()));select(idx+1,true)}
$('remove').onclick=()=>{if(shots.length>1){shots.splice(idx,1);select(Math.min(idx,shots.length-1),true)}}
for(let [id,d] of [['left',-1],['right',1]])$(id).onclick=()=>{let j=idx+d;if(shots[j]){[shots[j],shots[idx]]=[shots[idx],shots[j]];select(j,true)}}
function control(parent,o,k,label,min=0,max=100,type='range'){
 const row=make('label',label),a=make('input'),val=make('output');a.type=type
 if(type==='range'){a.min=min;a.max=max;val.textContent=o[k]}
 if(type==='checkbox')a.checked=o[k];else a.value=o[k]
 if(type==='text')a.maxLength=100
 a.oninput=()=>{o[k]=type==='range'?+a.value:type==='checkbox'?a.checked:a.value;if(type==='range')val.textContent=a.value;update()}
 row.append(a);if(type==='range')row.append(val);parent.append(row)
}
const cardOptions=Object.fromEntries(CardStudio.styles.map(v=>[v,v]))
option($('newCard'),cardOptions)
$('newCard').onchange=e=>{
 if(!e.target.value)return
 const s=shot('card','pair','face',60)
 s.card=CardStudio.make(e.target.value)
 const current=S()
 Object.assign(s,{ink:current.ink,paper:current.paper,accent:current.accent,palette:current.palette})
 e.target.value=''
 shots.splice(idx+1,0,s);select(idx+1,true)
}
function cardControls(s){
 const host=$('motion'),o=s.card
 const row=make('label','整卡版式'),picker=make('select');option(picker,cardOptions)
 picker.value=o.layout;picker.onchange=()=>{o.layout=picker.value
  const defaults=CardStudio.make(o.layout)
  Object.assign(o,{reveal:defaults.reveal,flash:defaults.flash,numbered:defaults.numbered})
  settings();update()}
 row.append(picker);host.append(row)
 for(const [k,l] of [['title','主文'],['sub','副文'],['mark','题字首字']])control(host,o,k,l,0,0,'text')
 if(o.layout==='输入转换')control(host,o,'reading','转换前',0,0,'text')
 for(const [k,l] of [['numbered','汉字编号'],['reveal','逐字累加'],['flash','反色插帧']])control(host,o,k,l,0,0,'checkbox')
 control(host,o,'number','起始编号',1,999)
}
function settings(){
 const s=S(),ref=['ref','original'].includes(s.mode)
 syncColors(s)
 $('left').disabled=!idx;$('right').disabled=idx===shots.length-1;$('remove').disabled=shots.length===1
 for(let k of ['mode','frames','ink','paper','accent','mask'])$(k).value=s[k]
 $('slots').replaceChildren();$('motion').replaceChildren();$('grade').replaceChildren();$('edge').replaceChildren()
 $('matte').hidden=ref||s.mode==='card'
 $('grade').parentElement.hidden=ref
 if(ref){
  $('hint').textContent='原镜头 '+refs[s.ref][0]+' – '+refs[s.ref][1]+' 帧 · '+(s.mode==='original'&&native?'本地逐帧渲染':'参考静帧，可叠加演出')
  control($('motion'),s,'caption','中文字幕',0,0,'checkbox')
  $('motion').append(make('p','关闭后保留日文歌词和设计字。'))
 }else if(s.mode==='card'){
  $('hint').textContent=s.card?'整卡按全文定位。拖动进度条看文字累加。副文可留空。':'可添加文字、砂字沙漏等效果。'
  if(s.card)cardControls(s)
 }
 else{
  let split=s.mode==='split'
  if(!split)slot=0
  for(let j=0;j<=(split?1:0);j++){
   let k=j?s.b:s.a,b=button((split?(j?'右 · ':'左 · '):'素材 · ')+(local.get(k)?.name||k),()=>{slot=j;settings();preview()})
   b.classList.toggle('active',slot===j);$('slots').append(b)
  }
  $('hint').textContent=(split?'选中一侧换图或独立修边。':'点选素材库图片替换。')+(panels[currentKey(s)]?.mask?' 已配蒙版。':'')
  if(split){splitControls(s);control($('motion'),s,'split','分界位置',10,90)}
  if(s.mode!=='kaleido')for(let [k,l,a,b] of [['zoom','起始缩放',40,320],['endZoom','结束缩放',40,320],['x','水平偏移',-100,100],['y','垂直偏移',-100,100]])control($('motion'),s,k,l,a,b)
  control($('grade'),s,'raw','保留原色',0,0,'checkbox')
  control($('grade'),s,'brightness','亮度',-100,100);control($('grade'),s,'contrast','对比度',0,200)
  const key=currentKey(s),o=matteFor(s,rightSide(s)),has=panels[key]?.mask
  $('mask').value=o.mask
  $('maskTarget').textContent=(split?(slot?'右图 · ':'左图 · '):'素材 · ')+(local.get(key)?.name||key)
  const floodMode=['white','black'].includes(o.mask)
  const editable=floodMode||o.strokes.length||o.mask==='auto'&&(has||local.has(key))
  $('maskInfo').textContent=(floodMode?'仅去除与边缘相连的底色。降低阈值可扩大范围。':o.mask==='auto'&&has?'使用内置人物蒙版。':o.mask==='auto'&&local.has(key)?'仅读取已有透明度。不透明图片请选去白底或黑底。':o.strokes.length?'已应用手工笔迹。':has?'选「原图透明度 / 内置蒙版」启用人物蒙版。':'无内置蒙版。请选择去白底、去黑底或手工修蒙版。')+' 棋盘为透明区，蒙版白色为保留区。预览不影响导出。'
  if(floodMode)control($('edge'),o,'threshold','去底阈值',1,255)
  if(editable){control($('edge'),o,'trim','收边',0,8);control($('edge'),o,'feather','羽化',0,8)}
  $('edge').oninput=()=>{if(['before','final'].includes($('proof').value)){$('proof').value='check';preview()}}
 }
 $('quickText').replaceChildren()
 presetPicker($('quickText'),'新建文字',textLayouts,'',item=>{
  const f=effect('text');applyLayout(f,item);s.fx.push(f);settings()
  const last=$('fx').lastChild
  last.querySelector('input[type=text]').select();last.scrollIntoView({block:'nearest'})
 })
 $('fx').replaceChildren()
 s.fx.forEach((f,i)=>{
  if(f.side&&s.mode!=='split')return
  let block=make('div',undefined,'fx'),bar=make('div',undefined,'bar')
  bar.append(make('b',f.side?(f.side==='left'?'左字设置':'右字设置'):effects[f.name]),make('i','','grow'))
  for(let [l,d] of [['↑',-1],['↓',1],['×',0]]){
   let b=button(l,()=>{if(d)[s.fx[i],s.fx[i+d]]=[s.fx[i+d],s.fx[i]];else s.fx.splice(i,1);settings();update()})
   b.disabled=!!d&&!s.fx[i+d];bar.append(b)
  }
  block.append(bar)
  const ctrl=(...v)=>control(block,f,...v)
  if(f.name==='text'){if(!f.side){
   ctrl('text','文字',0,0,'text')
   presetPicker(block,'文字排版',textLayouts,f.layout,item=>{applyLayout(f,item);settings()})
   if(f.bg)ctrl('bg','字印底色',0,0,'color')
  }for(let [k,l] of [['vertical','竖排'],['reveal','逐字'],['badge','字印']])ctrl(k,l,0,0,'checkbox')}
  if(['sand','text','halo','eyes'].includes(f.name)){ctrl('x','水平');ctrl('y','垂直');if(f.name!=='eyes')ctrl('color','颜色',0,0,'color')}
  if(['text','halo','eyes'].includes(f.name))ctrl('size',f.name==='halo'?'半径 × ½':'字号',18,500)
  if(['noise','eyes'].includes(f.name))ctrl('amount',f.name==='noise'?'强度':'眼距')
  ctrl('start','开始 %',0,99);ctrl('end','结束 %',1,100)
  let sliders=block.querySelectorAll('input[type=range]'),a=sliders[sliders.length-2],b=sliders[sliders.length-1]
  a.max=f.end-1;b.min=f.start+1;a.addEventListener('input',()=>b.min=f.start+1);b.addEventListener('input',()=>a.max=f.end-1)
  $('fx').append(block)
 })
 for(let el of $('grid').children)el.classList.toggle('active',el.dataset.key===(ref?'@'+s.ref:slot?s.b:s.a))
}
$('mode').onchange=e=>{let s=S();s.mode=e.target.value;if(['figure','dissolve'].includes(s.mode)&&s.mask==='none')s.mask='auto';settings();update()}
$('frames').onchange=e=>{let n=S().frames=Math.min(1440,Math.max(1,Math.round(+e.target.value||1)));e.target.value=n;update()}
$('mask').oninput=()=>{
 matteFor(S(),rightSide(S())).mask=$('mask').value
 if($('proof').value!=='alpha')$('proof').value='check'
 settings();update()
}
function luma(c){const [r,g,b]=rgb(c);return .299*r+.587*g+.114*b}
function blend(a,b,t){
 const hi=rgb(b)
 return '#'+rgb(a).map((n,i)=>Math.round((1-t)*n+t*hi[i]).toString(16).padStart(2,'0')).join('')
}
const schemeFields=['ink','paper','accent','raw','palette']
let lastPalette=[],draggingColor=false
function snapshotColor(list){
 lastPalette=list.map(s=>({s,old:Object.fromEntries(schemeFields.map(k=>[k,s[k]])),
  text:s.fx.filter(f=>f.name==='text').map(f=>[f,f.color,f.bg])}))
 $('undoColor').disabled=false
}
function syncColors(s){
 const cfg=s.palette||{scheme:'分裂互补',hue:348,sat:73,dark:false}
 for(const key of ['ink','paper','accent'])$(key).value=s[key]
 for(const key of ['scheme','hue','sat'])$(key).value=cfg[key]
 $('dark').checked=cfg.dark
 $('hueVal').textContent=cfg.hue+'°';$('satVal').textContent=cfg.sat+'%'
 Array.from($('swatches').children).forEach((b,i)=>b.classList.toggle('active',
  MadTools.presets[i].slice(1).join('')===s.ink+s.paper+s.accent))
}
function paintPalette(s,values,cfg){
 Object.assign(s,values,{raw:false,palette:cfg})
 if($('linkType').checked)for(const f of s.fx){
  if(f.name!=='text')continue
  if(f.badge){
   f.bg=f.side==='right'?s.ink:s.accent
   f.color=luma(f.bg)>145?'#11111c':'#fff8eb'
  }else f.color=f.style==='hollow'?s.accent:s.ink
 }
}
function applyHere(values,cfg){
 if(!draggingColor)snapshotColor([S()])
 paintPalette(S(),values,cfg)
 settings();update()
}
option($('scheme'),Object.fromEntries(Object.keys(MadTools.schemes).map(k=>[k,k])))
for(const key of ['ink','paper','accent','hue','sat','scheme','dark']){
 const input=$(key)
 input.onpointerdown=()=>{snapshotColor([S()]);draggingColor=true}
 input.oninput=()=>{
  if(['ink','paper','accent'].includes(key))applyHere({[key]:input.value})
  else mixColors()
 }
 input.onchange=()=>{draggingColor=false}
}
window.addEventListener('pointerup',()=>draggingColor=false)
window.addEventListener('pointercancel',()=>draggingColor=false)
function mixColors(){
 const cfg={scheme:$('scheme').value,hue:+$('hue').value,sat:+$('sat').value,dark:$('dark').checked}
 applyHere(MadTools.formula(cfg),cfg)
}
$('mix').onclick=mixColors
MadTools.presets.forEach(([name,ink,paper,accent])=>{
 const b=button(name,()=>applyHere({ink,paper,accent}))
 b.title=[name,ink,paper,accent].join(' · ')
 b.style.background='linear-gradient(115deg,'+ink+' 36%,'+paper+' 36% 70%,'+accent+' 70%) top / 100% 17px no-repeat, #192335'
 $('swatches').append(b)
})
$('allColor').onclick=()=>{
 const list=shots.filter(s=>!['original','ref'].includes(s.mode))
 snapshotColor(list)
 const {ink,paper,accent,palette}=S()
 for(const s of list)paintPalette(s,{ink,paper,accent},palette)
 select(idx,true);setStatus('已统一 '+list.length+' 镜配色 · 可撤销')
}
$('undoColor').onclick=()=>{
 for(const {s,old,text} of lastPalette){
  Object.assign(s,old)
  for(const [f,color,bg] of text)Object.assign(f,{color,bg})
 }
 lastPalette=[];$('undoColor').disabled=true;select(idx,true);setStatus('已还原上一次配色')
}
const aiSample=[
  {"mode":"light","assets":["window"],"frames":60},
  {"mode":"split","assets":["direct","face"],"frames":48,"split":0.5},
  {"mode":"kaleido","assets":["pair"],"frames":18},
  {"mode":"door","assets":["room"],"frames":42,"paper":"#15131b","ink":"#ede3d3"},
  {"mode":"dissolve","assets":["mirror"],"frames":54,"paper":"#15131b"},
  {"mode":"card","frames":66,"paper":"#161624","effects":[{"name":"text","text":"残光","color":"#fff2d9","size":166,"start":0.12}]}
]
$('aiPrompt').value=[
 '请为我创作 12 秒、24 fps 静止系 MAD。主题是【残光，可改】。以朝和夜的关系推进镜头，留出停顿，表情与文案呼应。只输出合法 JSON 数组，禁止解释、代码和外链。每镜例如 {"mode":"light","assets":["window"],"frames":48}。总帧数 288，单镜 1 到 1440 帧，帧数为整数。',
 '可用模式 panel 特写、light 窗影、door 合门、kaleido 万花筒、figure 立绘、dissolve 消蚀，各一张图。split 两张，按左右顺序。card 纯字卡用空数组。可选 paper、ink 为 #RRGGBB，保证明暗反差。split 分界为 0.1 到 0.9 的常数。',
 '网页专用整卡可写 {"mode":"card","assets":[],"frames":60,"card":{"layout":"汉字索引","title":"朝と夜","sub":"朝与夜","mark":"夜"}}。layout 仅用 '+CardStudio.styles.join('、')+'。输入转换请在 card 内补充 reading。该字段仅用于网页，不用于命令行。',
 '素材名：direct 夜正面，yeye 夜眼睛，slant 夜逆光，face 朝微笑，aeye 朝眼睛，mirror 朝立绘，tears 朝落泪，window 朝望窗外，room 朝蜷卧，alone 朝独坐，mind 朝低头，pair 双人。figure 和 dissolve 只选 slant、mirror、tears、window 或 alone。',
 '可选 effects 数组，每项 name 仅可用 break、invert、sand、text。start、end 为 0 到 1 的小数且前小后大，省略代表整镜。text 示例 {"name":"text","text":"残光","x":960,"y":540,"size":150,"color":"#fff8e9","vertical":false}。画布 1920×1080。只用短标题，文字避开双眼。'
].join('\n')
$('aiOpen').onclick=()=>{stop();$('aiInfo').textContent='只导入镜头数据。命令行专用动画和曲线请用本地渲染。';$('aiBox').showModal()}
$('aiClose').onclick=()=>$('aiBox').close()
$('copyPrompt').onclick=async()=>{
 try{await navigator.clipboard.writeText($('aiPrompt').value);$('aiInfo').textContent='已复制，可粘贴给 AI 修改主题。'}
 catch{$('aiPrompt').select();$('aiInfo').textContent='已选中文本，请手动复制。'}
}
$('tryPlan').onclick=()=>{
 if($('plan').value.trim()&&!confirm('替换输入框中现有的镜头清单？'))return
 $('plan').value=JSON.stringify(aiSample,null,2)
}
$('replacePlan').onchange=()=>$('aiApply').textContent=$('replacePlan').checked?'替换序列':'追加镜头'
$('aiApply').onclick=()=>{
 try{
  const list=MadTools.convert($('plan').value,{panels,shot,effect,cards:CardStudio,allowed:offline?names:null})
  const replace=$('replacePlan').checked,first=replace?0:shots.length
  if(first+list.length>1000)throw Error('序列不能超过 1000 镜')
  if(replace&&!confirm('将替换全部镜头，未保存的编辑会丢失。继续吗？'))return
  shots=replace?list:shots.concat(list)
  $('aiBox').close();$('replacePlan').checked=false;$('replacePlan').onchange()
  $('matte').open=false;select(first,true)
  setStatus('已导入 '+list.length+' 镜 · '+(list.reduce((n,s)=>n+s.frames,0)/24).toFixed(2)+' 秒')
 }catch(e){$('aiInfo').textContent=e instanceof SyntaxError?'JSON 格式错误，请检查引号、逗号与方括号。':e.message}
}
$('plus').onclick=()=>{
 let f=effect($('effect').value)
 if(f.name==='halo'){f.color='#e9b75f';f.y=34}
 if(f.name==='sand')f.color='#ff3e49'
 if(f.name==='break')f.start=60
 if(f.name==='invert')f.end=10
 S().fx.push(f);settings();update();$('fx').lastChild.scrollIntoView({block:'nearest'})
}
const lazy=new IntersectionObserver(entries=>{for(let e of entries)if(e.isIntersecting){const im=e.target;lazy.unobserve(im);source(im.dataset.key).then(url=>im.src=url).catch(fail)}},{root:$('grid'),rootMargin:'90px'})
// Keep cutaways available for editing without mixing them with character portraits.
const cutaways=new Set('birds book cathead chains chair chicken clasp class clench dawn emptyroom eye field flock grasp hands lips moonlit noise palm rest ruins skyline wire'.split(' '))
$('group').onchange=library
function library(){
 $('group').hidden=tab!==0||offline
 const group=$('group').value
 lazy.disconnect();$('grid').replaceChildren();$('grid').classList.toggle('refs',tab===2)
 let q=$('search').value.toLowerCase(),all=tab===2?refs.map((v,i)=>'@'+i):tab===1?[...local.keys()]:offline?names:[...new Set([...names,...Object.keys(panels)])]
 for(let k of all){
  if(tab===0&&!offline&&group!=='all'&&cutaways.has(k)!==(group==='scene'))continue
  let n=+k.slice(1),label=tab===2?time(+refs[n][0])+' '+refs[n][3]:tab===1?local.get(k).name:k
  const detail=tab===2?'入帧 '+refs[n][0]:tab===1?label:[panels[k].caption,panels[k].source].filter(Boolean).join(' · ')
  if(!(label+' '+detail).toLowerCase().includes(q))continue
  const b=button('',()=>{
   let s=S()
   if(k.startsWith('@')){s.ref=n;s.mode=native?'original':'ref';s.frames=+refs[n][1]-refs[n][0];s.fx=[];pos=offset(idx)}
   else{
    if(['ref','original','card'].includes(s.mode)){s.mode='panel';slot=0}
    if(rightSide(s)){s.b=k;matteFor(s,true).strokes=[]}else{s.a=k;s.strokes=[]}
   }
   settings();update()
  })
  b.title=detail;b.dataset.key=k;let im=make('img');im.alt='';im.dataset.key=k
  if(tab===0){
   const [u,v]=panels[k].eye
   im.style.objectPosition=(100*nearest(u))+'% '+(100*nearest(v))+'%'
  }
  b.append(im,document.createTextNode(label));$('grid').append(b);lazy.observe(im)
 }
 $('count').textContent=$('grid').childElementCount+' 项 · '+['点击换图','只在本机读取',native?'替换为原片段':'替换为参考静帧'][tab]
 $('grid').scrollTop=0;settings()
}
function changeTab(i){tab=i;$('search').value='';Array.from($('tabs').children).forEach((b,j)=>b.classList.toggle('active',j===i));library()}
Array.from($('tabs').children).forEach((b,i)=>b.onclick=()=>changeTab(i))
$('search').oninput=library
$('pick').onclick=()=>$('files').click();$('single').onclick=()=>$('images').click()
let counter=0
for(let id of ['files','images'])$(id).onchange=e=>{
 let n=0
 for(let file of e.target.files)if(/\.(jpe?g|png|webp|avif|gif)$/i.test(file.name)&&file.size<=40*1024*1024){
  local.set('user-'+(++counter),{name:file.webkitRelativePath||file.name,url:URL.createObjectURL(file),file});n++
 }
 e.target.value='';changeTab(1);setStatus('已读取 '+n+' 张本地图片。仅支持 40 MB 内的 JPG、PNG、WebP、AVIF、GIF。')
}
function download(blob,name){
 const a=make('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),60000)
}
function savePng(el,name){el.toBlob(b=>{if(b)download(b,name+'.png');else setStatus('无法导出图片')})}
$('png').onclick=async()=>{stop();try{savePng(await render(S(),where(pos)[1]),'MAD-'+pos)}catch(e){fail(e)}}
$('cutout').onclick=async()=>{try{savePng(await panel(currentKey(S()),S(),rightSide(S())),'cutout')}catch(e){fail(e)}}
let draft,penDown=false,paintJob=0,points=[]
const polygon=()=>['keep','add','hole'].includes($('pen').value)
function pathTools(){
 const n=points.length,poly=polygon()
 $('closePath').disabled=n<3
 $('undoPaint').disabled=!n&&!draft.strokes.length
 $('pen').disabled=n>0
 $('radius').hidden=poly
 $('apply').disabled=n>0&&n<3
 $('paintHint').textContent=poly?
  '已选 '+n+' 点 · 沿轮廓依次点选，至少 3 点。点起点或按回车闭合。'+
  ({keep:'只保留内部会替换此前蒙版。',add:'补回区域可添加第二段轮廓。',hole:'挖空区域变为透明。'})[$('pen').value]:
  '按住拖动画笔。需要逐点勾边时，请在上方选择轮廓工具。'
}
function finishPath(){
 if(points.length<3)return
 draft.strokes.push({shape:$('pen').value,r:0,p:points})
 points=[];paint()
}
$('closePath').onclick=finishPath
$('undoPaint').onclick=()=>{if(points.length)points.pop();else draft.strokes.pop();paint()}
$('pen').onchange=()=>paint()
$('painter').onkeydown=e=>{
 if(e.key==='Enter'&&points.length&&e.target.tagName!=='BUTTON'){e.preventDefault();finishPath()}
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'){e.preventDefault();$('undoPaint').click()}
}
async function paint(){
 pathTools();let job=++paintJob
 const a=await panel(draft.a,draft),p=$('paint')
 if(job!==paintJob)return
 p.width=a.width;p.height=a.height
 const g=p.getContext('2d')
 if(polygon()&&($('pen').value!=='hole')&&(points.length||$('pen').value==='add')){
  const original=await imageFor(draft.a)
  if(job!==paintJob)return
  g.globalAlpha=.35;g.drawImage(original,0,0,p.width,p.height);g.globalAlpha=1
 }
 g.drawImage(a,0,0)
 if(!points.length)return
 const scale=p.width/Math.max(1,p.getBoundingClientRect().width)
 g.beginPath()
 points.forEach(([x,y],i)=>i?g.lineTo(x*p.width,y*p.height):g.moveTo(x*p.width,y*p.height))
 g.lineWidth=4*scale;g.strokeStyle='#121728';g.stroke()
 g.lineWidth=2*scale;g.strokeStyle='#43e4ff';g.stroke()
 if(points.length>2){g.setLineDash([5*scale,4*scale]);g.closePath();g.stroke();g.setLineDash([]);g.fillStyle='#33ccff30';g.fill('evenodd')}
 points.forEach(([x,y],i)=>{
  g.beginPath();g.arc(x*p.width,y*p.height,(i?3:6)*scale,0,Math.PI*2)
  g.fillStyle=i?'#fff':'#ef204d';g.fill();g.strokeStyle='#141725';g.lineWidth=scale;g.stroke()
 })
}
$('brush').onclick=async()=>{stop();points=[];penDown=false;$('pen').value='erase';draft=structuredClone(S())
 if(rightSide(draft)){Object.assign(draft,matteFor(draft,true));draft.a=draft.b;draft.mode='panel'}
 try{await paint();$('painter').showModal()}catch(e){fail(e)}}
function point(e){
 let r=$('paint').getBoundingClientRect()
 return [nearest((e.clientX-r.x)/r.width),nearest((e.clientY-r.y)/r.height)]
}
$('paint').onpointerdown=e=>{
 let el=$('paint')
 if(polygon()){
  const [x,y]=point(e),r=el.getBoundingClientRect()
  if(points.length>=3&&Math.hypot((x-points[0][0])*r.width,(y-points[0][1])*r.height)<10)return finishPath()
  if(points.some(([u,v])=>Math.hypot((x-u)*r.width,(y-v)*r.height)<2))return
  points.push([x,y]);paint();return
 }
 el.setPointerCapture(e.pointerId);penDown=true
 draft.strokes.push({undo:$('pen').selectedIndex===1,r:+$('radius').value/el.getBoundingClientRect().width,p:[point(e)]});paint()
}
$('paint').onpointermove=e=>{if(penDown){draft.strokes.at(-1).p.push(point(e));paint()}}
$('paint').onlostpointercapture=()=>penDown=false
$('resetMask').onclick=()=>{points=[];draft.strokes=[];paint()}
$('apply').onclick=()=>{if(points.length)finishPath();matteFor(S(),rightSide(S())).strokes=draft.strokes;$('painter').close();$('proof').value='check';settings();update()}
$('cancelPaint').onclick=()=>$('painter').close()
$('help').onclick=()=>$('manual').showModal()
function asData(file){return new Promise((ok,bad)=>{let r=new FileReader();r.onload=()=>ok(r.result);r.onerror=bad;r.readAsDataURL(file)})}
$('save').onclick=async()=>{
 stop();try{
 const list=structuredClone(shots),assets=[]
 for(let k of new Set(list.flatMap(s=>['ref','original','card'].includes(s.mode)?[]:s.mode==='split'?[s.a,s.b]:[s.a]))){
  if(!local.has(k))continue
  let item=local.get(k)
  assets.push({k,name:item.name.split('/').at(-1),url:item.file?await asData(item.file):item.url})
 }
 for(let s of list){if(s.mode!=='split')s.b='face';if(['ref','original','card'].includes(s.mode))s.a='pair'}
 download(new Blob([JSON.stringify({format:'asa-yoru-1',shots:list,assets})],{type:'application/json'}),'朝与夜.mad.json')
 setStatus('工程已导出 · 内含 '+assets.length+' 张本地图片')
 }catch(e){fail(e)}
}
$('open').onclick=()=>$('project').click()
function check(ok){if(!ok)throw Error('工程格式不匹配，请使用本工作台保存的 JSON')}
function validate(o,sample){
 check(o&&typeof o==='object')
 for(const [k,v] of Object.entries(sample)){
  if(typeof v==='number')check(Number.isFinite(o[k])&&Math.abs(o[k])<10000)
  if(typeof v==='string')check(typeof o[k]==='string'&&o[k].length<=500)
  if(typeof v==='boolean')check(typeof o[k]==='boolean')
 }
}
$('project').onchange=async e=>{
 let file=e.target.files[0];if(!file)return;e.target.value='';stop()
 try{
  const data=JSON.parse(await file.text()),incoming=new Map()
  check(data.format==='asa-yoru-1'&&Array.isArray(data.shots)&&data.shots.length>0&&data.shots.length<=1000&&Array.isArray(data.assets))
  for(let a of data.assets){
   check(/^user-\d+$/.test(a.k)&&typeof a.name==='string'&&typeof a.url==='string'&&/^data:image\/(png|jpe?g|webp|avif|gif);base64,/i.test(a.url))
   await loadImg(a.url);incoming.set(a.k,a)
  }
  for(let s of data.shots){
   if(s.card){
    s.card.reading??=''
    validate(s.card,CardStudio.make('留白短句'))
    check(CardStudio.styles.includes(s.card.layout)&&Number.isInteger(s.card.number)&&s.card.number>0&&s.card.number<=999)
   }
   if(s.palette){
    const p=s.palette
    check(Object.hasOwn(MadTools.schemes,p.scheme)&&Number.isInteger(p.hue)&&p.hue>=0&&p.hue<360&&Number.isInteger(p.sat)&&p.sat>=0&&p.sat<=100&&typeof p.dark==='boolean')
   }
   validate(s,shot());check(Object.hasOwn(modes,s.mode)&&Number.isInteger(s.frames)&&s.frames>0&&s.frames<=1440&&Number.isInteger(s.ref)&&refs[s.ref]&&Array.isArray(s.fx)&&Array.isArray(s.strokes))
   for(let k of [s.a,s.b])check(incoming.has(k)||Object.hasOwn(panels,k))
   for(let f of s.fx){validate(f,effect('text'));check(Object.hasOwn(effects,f.name)&&f.start>=0&&f.end<=100&&f.start<f.end)}
   // Migrate only the original template's fixed-position badges.
   for(const f of s.fx){
    if(s.mode==='split'&&f.name==='text'&&f.badge&&!f.side&&f.y===85&&f.size===147&&
       ((f.x===8&&f.text==='夜')||(f.x===92&&f.text==='朝'))){
     f.side=f.x===8?'left':'right';f.x=f.x===8?16:84
     f.bg=f.side==='left'?s.accent:'#365775'
    }
    if(f.side)check(f.name==='text'&&['left','right'].includes(f.side)&&/^#[a-f0-9]{6}$/i.test(f.bg)&&s.split>=10&&s.split<=90)
   }
   for(const o of [s,matteFor(s,true)]){
    check(['auto','white','black','none'].includes(o.mask)&&Array.isArray(o.strokes)&&Number.isInteger(o.trim)&&o.trim>=0&&o.trim<=8&&Number.isFinite(o.threshold)&&Number.isFinite(o.feather)&&o.feather>=0&&o.feather<=8)
    for(let l of o.strokes)check((!l.shape||['keep','hole','add'].includes(l.shape)&&l.p?.length>=3)&&Number.isFinite(l.r)&&Array.isArray(l.p)&&l.p.length&&l.p.every(p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)))
   }
   if(!native&&s.mode==='original')s.mode='ref'
   if(offline&&(['ref','original'].includes(s.mode)||[s.a,s.b].some(k=>!incoming.has(k)&&!names.includes(k))))throw Error('该工程需要在线版或本地服务的素材库')
  }
  for(let a of local.values())if(a.file)URL.revokeObjectURL(a.url)
  local.clear();processed.clear();counter=0
  for(let [k,v] of incoming){local.set(k,v);counter=Math.max(counter,Number(k.slice(5)))}
  shots=data.shots;select(0,true);changeTab(0);setStatus('已打开 '+file.name+(native?'':' · 原工程演出按参考静帧读取'))
 }catch(e){fail(e)}
}
$('abort').onclick=()=>stopExport=true
$('progress').oncancel=e=>{e.preventDefault();stopExport=true}
$('export').onclick=async()=>{
 stop();busy=true;stopExport=false;serial++
 const d=$('progress'),n=total();$('meter').max=n;$('meter').value=0;$('encoding').textContent='准备画面…';d.showModal()
 try{
  const out=canvas(),g=out.getContext('2d')
  let result=await encode(out,n,async i=>{let [j,t]=where(i);let frame=await render(shots[j],t);g.drawImage(frame,0,0);frame.width=1},()=>stopExport,(i,type)=>{$('meter').value=i;$('encoding').textContent=type+'  '+(i+1)+' / '+n+' 帧'})
  if(result&&!stopExport){download(result[0],'朝与夜.'+result[1]);setStatus('视频已导出 · '+n+' 帧 · '+result[1].toUpperCase())}
  else setStatus('已取消导出')
 }catch(e){fail(e)}finally{busy=false;d.close();preview()}
}
async function main(){
 if(location.hostname==='127.0.0.1'||location.hostname==='localhost'){
  try{native=(await (await fetch('studio-info')).text())==='chainsawman-local-1'}catch{}
 }
 let choices={...modes};if(!native)delete choices.original
 if(offline){delete choices.ref;$('tabs').lastChild.disabled=true}
 option($('mode'),choices);option($('effect'),effects)
 $('version').textContent=native?'本地引擎已连接。原镜头可按原工程逐帧生成，播放时可能跳帧，MP4 导出逐帧处理。':offline?'双击模式 · 12 张示例与本地图片。访问在线版或运行 python studio.py 使用完整素材库。':'在线版 · 178 张图和 120 张参考静帧。专用原镜头逐帧重放需本地运行 python studio.py。'
 shots=initial();select(0,true);library()
}
main().catch(fail)
