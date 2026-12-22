// Original typographic compositions. Glyphs are placed before timing is applied.
const CardStudio=(()=>{
 const styles=['留白短句','中央反色','横竖交读','双列对照','密排纵列','汉字索引','窄带横排','对角断句','分离双字','清单标记','巨字出框','终章署名','输入转换','横竖换轴','图解拆句','句末空场']
 const han=c=>/\p{Script=Han}/u.test(c)
 function make(layout){
  return {layout,title:'朝と夜のあいだ',sub:'朝与夜之间',mark:'夜',reading:'あさとよるのあいだ',number:1,
   numbered:layout==='汉字索引',reveal:!['终章署名','输入转换','横竖换轴'].includes(layout),flash:layout==='中央反色'}
 }
 function draw(g,s,t){
  const a=s.card,style=a.layout,chars=Array.from(a.title),n=chars.length
  const frames=Math.round(t*(s.frames-1))
  const inverse=a.flash&&frames>=4&&frames<Math.min(24,s.frames*.65)&&Math.floor(frames/4)%2
  const [ink,paper]=inverse?[s.paper,s.ink]:[s.ink,s.paper]
  const accent=s.accent
  const visible=a.reveal?Math.min(n,Math.floor(t*n/.78)+1):n
  let counter=a.number
  const numbers=chars.map(c=>han(c)?counter++:null)
  g.save();g.textAlign='center';g.textBaseline='middle'
  function rect(x,y,w,h,col){g.fillStyle=col;g.fillRect(x,y,w,h)}
  function glyph(c,x,y,size,col,latin=false){
   g.fillStyle=col;g.font=size+'px '+(latin?'Georgia,serif':'"Hiragino Mincho ProN","Songti SC","Noto Serif CJK JP",serif')
   g.fillText(c,x,y)
  }
  function run(start,len,x,y,limit,size,v=false,col=ink,space=1.22){
   if(!len)return
   size=Math.min(size,limit/(len*space))
   for(let j=0;j<len&&start+j<visible;j++){
    const i=start+j,d=(j-(len-1)/2)*size*space,X=x+(v?0:d),Y=y+(v?d:0)
    glyph(chars[i],X,Y,size,col)
    if(a.numbered&&numbers[i]!==null)glyph(String(numbers[i]).padStart(2,'0'),X+(v?.67*size:0),Y+(v?0:.69*size),size*.21,col,true)
   }
  }
  const mark=Array.from(a.mark)[0]||chars[0]||''
  function columns(count,x,y,width,height,size,step=0){
   count=Math.min(count,n)
   const per=Math.ceil(n/count)
   for(let j=0;j<count;j++){
    const begin=Math.floor(n*j/count),end=Math.floor(n*(j+1)/count)
    run(begin,end-begin,x+((count-1)/2-j)*width/count,y+step*(j-(count-1)/2),height,Math.min(size,width/count*.58,height/(per*1.23)),true)
   }
  }
  rect(0,0,1920,1080,paper)
  switch(style){
   case '输入转换':{
    const pending=Array.from(a.reading||'')
    if(t<.44&&pending.length){
     const size=Math.min(148,1540/(pending.length*1.1)),len=Math.min(pending.length,Math.floor(t/.36*pending.length)+1)
     const x=960-(pending.length-1)*size*.55
     for(let i=0;i<len;i++)glyph(pending[i],x+i*size*1.1,498,size,ink)
     rect(x-size*.48,498+size*.65,size*1.1*len,5,accent)
     g.restore();return
    }
    run(0,n,960,498,1570,220);break
   }
   case '横竖换轴':
    if(t<.44)run(0,n,960,485,796,150,true)
    else run(0,n,960,485,1650,172)
    break
   case '图解拆句':{
    if(n<3){run(0,n,960,485,1530,286);break}
    const mid=Math.floor(n/2),size=Math.min(124,645/(mid*1.22))
    if(visible>mid){rect(692,470,532,3,accent);rect(691,470,3,130,accent);rect(1221,470,3,130,accent);rect(958,340,3,132,accent)}
    run(0,mid,507,688,735,size);run(mid,1,960,226,335,155,false,accent)
    run(mid+1,n-mid-1,1413,688,735,size);break
   }
   case '句末空场':
    if(t>=.90){g.restore();return}
    run(0,n,960,493,1530,196)
    if(t>=.78)rect(937,785,46,46,accent)
    break
   case '留白短句':run(0,n,960,502,1230,64,false,ink,1.65);break
   case '中央反色':run(0,n,960,504,1660,318);break
   case '横竖交读':{
    const m=Math.ceil(n/2)
    run(0,m,1440,484,800,148,true)
    run(m,n-m,680,573,1160,152)
    rect(1286,137,3,694,accent);break
   }
   case '双列对照':columns(2,960,485,640,696,164,145);break
   case '密排纵列':columns(Math.max(3,Math.min(8,Math.ceil(n/5))),1010,486,1340,798,115);break
   case '汉字索引':columns(3,960,464,905,670,152,70);break
   case '窄带横排':rect(0,385,1920,243,ink);run(0,n,960,495,1700,115,false,paper,1.44);break
   case '对角断句':{
    const m=Math.ceil(n/2)
    run(0,m,595,280,1000,196);run(m,n-m,1325,725,1000,196)
    g.beginPath();g.moveTo(1170,126);g.lineTo(750,887);g.lineWidth=5;g.strokeStyle=accent;g.stroke();break
   }
   case '分离双字':{
    const m=Math.ceil(n/2)
    run(0,m,465,465,760,490);run(m,n-m,1455,465,760,490)
    rect(958,298,4,372,accent);break
   }
   case '清单标记':{
    const rows=Math.min(n,Math.min(6,Math.max(3,Math.ceil(n/8))))
    for(let j=0;j<rows;j++){
     const i=Math.floor(n*j/rows),end=Math.floor(n*(j+1)/rows),y=496+(j-(rows-1)/2)*132
     if(i<visible){rect(413,y-13,26,26,accent);glyph(String(j+1).padStart(2,'0'),365,y,34,ink,true)}
     run(i,end-i,1000,y,1030,73)
    }break
   }
   case '巨字出框':glyph(mark,310,487,1220,accent);run(0,n,1480,498,810,156,true);break
   case '终章署名':glyph(mark,960,173,85,accent);rect(782,297,356,3,ink);run(0,n,960,536,1670,210);break
  }
  const sub=Array.from(a.sub),size=Math.min(44,1500/Math.max(1,sub.length)/1.15)
  const count=a.reveal?Math.floor(sub.length*visible/Math.max(1,n)):sub.length
  sub.slice(0,count).forEach((c,j)=>glyph(c,960+(j-(sub.length-1)/2)*size*1.15,985,size,ink))
  g.restore()
 }
 return {styles,make,draw}
})()
if(typeof module!=='undefined')module.exports=CardStudio
