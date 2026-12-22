'use strict'
// Pure conversion functions are also tested with Node, without a browser.
const MadTools=(()=>{
 const presets=[
 ['夜墨','#171523','#fff8e9','#ba1233'],['朝蓝','#12293e','#fff6df','#375c82'],
 ['朱染','#220f1b','#f79d97','#bd1238'],['金箔','#151a31','#f3c96e','#b61236'],
 ['浅青','#372335','#cee2dd','#346d70'],['苔庭','#172e29','#ece7bb','#b74628'],
 ['暮紫','#2e1a40','#f5dfec','#8f398a'],['铁锈','#311e1b','#e7c399','#952e19'],
 ['雪夜','#dcecff','#101f34','#e7a746'],['残霞','#ffddb9','#341429','#fa655c'],
 ['深海','#b2f4e5','#092532','#ff8360'],['黑白','#111111','#f6f6f6','#555555']]
 const schemes={'单色':[0,0],'同类色':[-32,32],'互补色':[180,0],'分裂互补':[150,210],'三等分色':[120,240]}
 function color(h,s,l){
  s/=100;l/=100
  const channel=n=>{
   const k=(n+h/30+12)%12
   return Math.round(255*(l-s*Math.min(l,1-l)*Math.max(-1,Math.min(k-3,9-k,1)))).toString(16).padStart(2,'0')
  }
  return '#'+[0,8,4].map(channel).join('')
 }
 function formula({scheme,hue,sat,dark}){
  const [i,p]=schemes[scheme]
  return {ink:color(hue+i,sat*.55,dark?90:13),paper:color(hue+p,sat*.62,dark?11:93),accent:color(hue,sat,dark?65:39)}
 }
 function convert(input,{panels,shot,effect,allowed,cards}){
  const rows=JSON.parse(input.trim().replace(/^```(?:json)?\s*/i,'').replace(/\s*```$/,''))
  if(!Array.isArray(rows)||!rows.length||rows.length>1000)throw Error('请提供 1 至 1000 个镜头组成的 JSON 数组')
  return rows.map((r,i)=>{
   function require(ok,msg){if(!ok)throw Error('镜头 '+(i+1)+' · '+msg)}
   function fields(obj,keys){
    require(obj&&typeof obj==='object'&&!Array.isArray(obj),'需要一个对象')
    for(const k of Object.keys(obj))require(keys.split(' ').includes(k),'不支持字段 '+k)
   }
   function num(x,l,h){require(Number.isFinite(x)&&x>=l&&x<=h,'需要 '+l+' 到 '+h+' 之间的数字');return x}
   function hex(c){require(typeof c==='string'&&/^#[a-f0-9]{6}$/i.test(c),'颜色应为 #RRGGBB');return c}
   fields(r,'mode assets frames paper ink split effects card')
   require(['panel','split','light','door','kaleido','figure','dissolve','card'].includes(r.mode),'此模式需改用本地渲染或换为支持的构图')
   const keys=r.assets??[]
   require(Array.isArray(keys)&&keys.length===(r.mode==='card'?0:r.mode==='split'?2:1),'素材数量不符')
   for(const k of keys)require(typeof k==='string'&&Object.hasOwn(panels,k)&&(!allowed||allowed.includes(k)),'素材不可用 '+k)
   require(Number.isInteger(r.frames),'frames 必须是整数')
   const s=shot(r.mode,keys[0],keys[1],num(r.frames,1,1440))
   for(const k of ['ink','paper'])if(k in r)s[k]=hex(r[k])
   if(!('ink' in r)&&[1,3,5].reduce((a,j,i)=>a+parseInt(s.paper.slice(j,j+2),16)*[.299,.587,.114][i],0)<128)s.ink='#fff8e9'
   if('card' in r){
    fields(r.card,'layout title sub mark reading')
    require(r.mode==='card'&&cards.styles.includes(r.card.layout),'未知整卡版式')
    require(typeof r.card.title==='string'&&r.card.title.trim(),'缺少主文')
    for(const v of Object.values(r.card))require(typeof v==='string'&&v.length<=100,'每栏最多 100 字')
    s.card={...cards.make(r.card.layout),sub:'',mark:'',reading:'',...r.card}
   }
   if('split' in r)s.split=Math.round(100*num(r.split,.1,.9))
   if(['figure','dissolve'].includes(r.mode))s.mask='auto'
   require(!('effects' in r)||Array.isArray(r.effects)&&r.effects.length<=32,'effects 应为最多 32 层的数组')
   s.fx=(r.effects||[]).map(v=>{
    fields(v,'name start end x y text size color vertical')
    require(['text','sand','break','invert'].includes(v.name),'未知叠加效果')
    const f=effect(v.name)
    f.start=Math.round(100*num(v.start??0,0,1));f.end=Math.round(100*num(v.end??1,0,1))
    require(f.start<f.end,'效果区间至少相隔 1%')
    if('x' in v)f.x=num(v.x,0,1920)/19.2
    if('y' in v)f.y=num(v.y,0,1080)/10.8
    if(v.name==='text'){
     require(typeof v.text==='string'&&v.text.trim()&&v.text.length<=100,'文字须为 1 至 100 字')
     require(!('vertical' in v)||typeof v.vertical==='boolean','vertical 需要布尔值')
     f.text=v.text;f.vertical=!!v.vertical;f.color=hex(v.color??s.ink);f.size=num(v.size??164,18,500)
    }
    return f
   })
   return s
  })
 }
 return {presets,schemes,formula,convert}
})()
if(typeof module!=='undefined')module.exports=MadTools
