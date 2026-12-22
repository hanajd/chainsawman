// One silent AVC track. Every sample is an IDR frame, so decode and presentation order agree.
const join=(...arr)=>{
 let b=new Uint8Array(arr.reduce((n,x)=>n+x.length,0)),off=0
 for(let x of arr){b.set(x,off);off+=x.length}return b
},ascii=s=>new TextEncoder().encode(s),u32=(...a)=>new Uint8Array(a.flatMap(x=>[x>>>24,x>>>16,x>>>8,x])),u16=(...a)=>new Uint8Array(a.flatMap(x=>[x>>>8,x])),zero=n=>new Uint8Array(n)
function box(type,...data){
 return join(u32(8+data.reduce((s,b)=>s+b.length,0)),ascii(type),...data)
}
function movie(chunks,avcc){
 const n=chunks.length,ftyp=box('ftyp',ascii('isom'),u32(512),ascii('isomiso2avc1mp41')),matrix=u32(65536,0,0,0,65536,0,0,0,1073741824)
 const mvhd=box('mvhd',u32(0,0,0,24,n,65536),u16(256),zero(10),matrix,zero(24),u32(2))
 const tkhd=box('tkhd',u32(7,0,0,1,0,n),zero(16),matrix,u32(1920<<16,1080<<16))
 const mdhd=box('mdhd',u32(0,0,0,24,n),u16(21956,0)),hdlr=box('hdlr',zero(8),ascii('vide'),zero(12),ascii('Video\0'))
 const dinf=box('dinf',box('dref',u32(0,1),box('url ',u32(1))))
 const avc=box('avc1',zero(6),u16(1),zero(16),u16(1920,1080),u32(4718592,4718592,0),u16(1),zero(32),u16(24,65535),box('avcC',avcc))
 const sizes=new Uint8Array(n*4),v=new DataView(sizes.buffer)
 chunks.forEach((b,i)=>v.setUint32(i*4,b.length))
 const stbl=box('stbl',box('stsd',u32(0,1),avc),box('stts',u32(0,1,n,1)),box('stsc',u32(0,1,1,n,1)),box('stsz',u32(0,0,n),sizes),box('stco',u32(0,1,ftyp.length+8)))
 const minf=box('minf',box('vmhd',u32(1),zero(8)),dinf,stbl)
 const moov=box('moov',mvhd,box('trak',tkhd,box('mdia',mdhd,hdlr,minf)))
 return new Blob([ftyp,u32(8+chunks.reduce((a,c)=>a+c.length,0)),ascii('mdat'),...chunks,moov],{type:'video/mp4'})
}
async function encode(canvas,total,draw,cancel,progress){
 const config={codec:'avc1.420028',width:1920,height:1080,bitrate:12000000,framerate:24,avc:{format:'avc'},latencyMode:'realtime'}
 let parts=[],desc,failure,bytes=0
 if(window.VideoEncoder && (await VideoEncoder.isConfigSupported(config)).supported){
  const enc=new VideoEncoder({output:(chunk,meta)=>{
   if(meta?.decoderConfig?.description)desc=new Uint8Array(meta.decoderConfig.description)
   let part=zero(chunk.byteLength);chunk.copyTo(part);parts.push(part);bytes+=part.length
  },error:e=>failure=e})
  try{
   enc.configure(config)
   for(let i=0;i<total;i++){
    if(cancel())return
    if(failure)throw failure
    if(bytes>512e6)throw Error('视频超过 512 MB，请分段导出')
    await draw(i)
    const frame=new VideoFrame(canvas,{timestamp:Math.round(i*1e6/24)})
    enc.encode(frame,{keyFrame:true});frame.close()
    if(enc.encodeQueueSize>4)await enc.flush()
    if(i%5===0){progress(i,'MP4');await new Promise(r=>setTimeout(r,0))}
   }
   await enc.flush()
   if(!desc||parts.length!==total)throw Error('编码器丢帧，请缩短序列后重试')
   return [movie(parts,desc),'mp4']
  }finally{if(enc.state!=='closed')enc.close()}
 }
 if(!window.MediaRecorder||!MediaRecorder.isTypeSupported('video/webm'))throw Error('请使用新版桌面 Chrome 或 Edge')
 let stream=canvas.captureStream(24),rec=new MediaRecorder(stream,{mimeType:'video/webm',videoBitsPerSecond:10000000})
 const done=new Promise((ok,bad)=>{rec.ondataavailable=e=>parts.push(e.data);rec.onstop=ok;rec.onerror=bad})
 try{
  await draw(0);rec.start();let start=performance.now()
  for(let i=0;i<total&&!cancel();i++){
   await draw(i);progress(i,'WebM · 实时录制，请保持前台')
   await new Promise(r=>setTimeout(r,Math.max(1,start+(i+1)*1000/24-performance.now())))
  }
 }finally{if(rec.state!=='inactive')rec.stop();stream.getTracks().forEach(t=>t.stop())}
 await done
 if(!cancel())return [new Blob(parts,{type:'video/webm'}),'webm']
}
