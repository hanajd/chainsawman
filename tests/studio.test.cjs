const assert = require('node:assert/strict')
const fs = require('node:fs')
const tools = require('../studio/tools.js')
const cards = require('../studio/cards.js')
const panels = require('../assets/index.json')
const config = {panels,cards,shot:(mode,a,b,frames)=>({mode,a,b,frames,ink:'#171523',paper:'#fff8e9'}),effect:name=>({name})}
const load = v => tools.convert(JSON.stringify(v),config)
const sample = load(require('../examples/afterglow.json'))
assert.equal(sample.reduce((n,s)=>n+s.frames,0),288)
assert.equal(sample.at(-1).fx[0].text,'残光')
assert.equal(load([{mode:'split',assets:['direct','face'],frames:24,paper:'#171523'}])[0].ink,'#fff8e9')
for(const bad of [{assets:['unknown']},{frames:-1},{effects:[{name:'break',start:1}]},{mode:'split'},{url:'remote'}]){
 assert.throws(()=>load([{mode:'panel',frames:12,assets:['face'],...bad}]))
}
const prompt=fs.readFileSync(__dirname+'/../PROMPTS.md','utf8')
assert.equal(tools.convert(prompt.match(/```json[\s\S]*?```/)[0],config)[0].card.reading,'あさとよる')
assert.equal(tools.presets.length,12)
for(const scheme of Object.keys(tools.schemes))for(const hue of [0,97,359])for(const dark of [true,false]){
 const p=tools.formula({scheme,hue,sat:90,dark})
 for(const c of Object.values(p))assert.match(c,/^#[0-9a-f]{6}$/)
 assert.notEqual(p.ink,p.paper)
}
assert.equal(cards.styles.length,16)
for(const layout of cards.styles){
 const s=load([{mode:'card',frames:48,card:{layout,title:'世界が終わる夜に',sub:'一夜',reading:'よる'}}])[0]
 const ctx=new Proxy({},{get:()=> (...args)=>args.forEach(n=>{if(typeof n==='number')assert(Number.isFinite(n))})})
 for(const t of [0,.3,.51,.88,1])cards.draw(ctx,s,t)
}
console.log('OK: AI import, rejection, palettes and 16 card layouts')
