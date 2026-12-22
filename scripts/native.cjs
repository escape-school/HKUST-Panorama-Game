// KTX2 -> RGBA8 via the original project's local Three.js Basis Universal transcoder.
const fs=require('fs'), path=require('path')
const root=path.resolve(__dirname,'..'), dir=path.join(root,'check','native'), original=path.join(root,'check','tex')
const lib=process.env.BASIS_LIB||'D:/AI游戏设计/AI游戏设计/Game/OceanFleet/浏览器自动测试和三维图形库（node_modules）/three/examples/jsm/libs/basis'
const wrapper=path.join(root,'check','basis_transcoder.cjs')
fs.copyFileSync(path.join(lib,'basis_transcoder.js'),wrapper)
const BASIS=require(wrapper)
;(async()=>{
 const B=await BASIS({wasmBinary:fs.readFileSync(path.join(lib,'basis_transcoder.wasm'))})
 B.initializeBasis()
 for(const f of fs.readdirSync(original).filter(f=>f.endsWith('.ktx2'))){
  const name=path.join(dir,f.slice(0,-5))
  if(fs.existsSync(name+'.jpg')||fs.existsSync(name+'.png')||fs.existsSync(name+'.rgba')) continue
  const tex=new B.KTX2File(new Uint8Array(fs.readFileSync(path.join(original,f))))
  if(!tex.isValid()||!tex.startTranscoding())throw Error(name)
  const w=tex.getWidth(),h=tex.getHeight(),format=13
  const data=new Uint8Array(tex.getImageTranscodedSizeInBytes(0,0,0,format))
  if(!tex.transcodeImage(data,0,0,0,format,0,-1,-1))throw Error(f)
  const header=Buffer.alloc(8);header.writeUInt32LE(w);header.writeUInt32LE(h,4)
  fs.writeFileSync(name+'.rgba',Buffer.concat([header,data]))
  tex.close();tex.delete()
 }
})().catch(e=>{console.error(e);process.exit(1)})
