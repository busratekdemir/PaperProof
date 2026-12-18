import { useEffect,useRef,useState } from 'react'
import { Camera as CameraIcon, Upload, Aperture } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Note,Choose } from './common'
import { light,conditions,errorText,type Props } from './api'

export function Camera({mode,data,files,pick,lighting,multiple=false,disabled=false}:
 Pick<Props,'mode'|'data'>&{files:File[],pick:(files:File[])=>void,lighting?:(v:string)=>void,multiple?:boolean,disabled?:boolean}){
 const vid=useRef<HTMLVideoElement>(null)
 const input=useRef<HTMLInputElement>(null)
 const [stream,set]=useState<MediaStream>()
 const [preview,show]=useState('')
 const [error,fail]=useState('')
 const [index,choose]=useState('')
 const active=useRef(true)
 useEffect(()=>()=>{active.current=false},[])
 useEffect(()=>{
  const url=files.length?URL.createObjectURL(files[0]):''
  show(url);return()=>URL.revokeObjectURL(url)
 },[files])
 useEffect(()=>{if(!stream)return
  if(vid.current)vid.current.srcObject=stream
  return()=>stream.getTracks().forEach(t=>t.stop())
 },[stream])
 function select(f:File[]){set(undefined);pick(f);choose('');fail('')}
 async function camera(){
  fail('')
  try{
   const feed=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:4096},height:{ideal:3072}},audio:false})
   if(!active.current){feed.getTracks().forEach(t=>t.stop());return}
   set(feed)
  }catch{fail('Kamera açılamadı. HTTPS bağlantısını ve izni kontrol edin veya dosya seçin.')}
 }
 function snap(){
  const el=vid.current!
  if(!el.videoWidth){fail('Kamera hazırlanıyor.');return}
  const canvas=document.createElement('canvas');canvas.width=el.videoWidth;canvas.height=el.videoHeight
  canvas.getContext('2d')!.drawImage(el,0,0)
  canvas.toBlob(b=>{if(b)select([new File([b],'cekim.jpg',{type:'image/jpeg'})])},'image/jpeg',0.98)
 }
 async function sample(i:string){
  if(!i){select([]);return}
  try{
   const r=await fetch('/api/demo/samples/'+i)
   if(!r.ok)throw new Error('Örnek açılamadı.')
   select([new File([await r.blob()],'DEMO-'+i+'.jpg',{type:'image/jpeg'})]);choose(i)
   lighting?.(data.samples.find(s=>String(s.index)===i)!.lighting)
  }catch(e){fail(errorText(e))}
 }
 return <div className="stack">
 <div className="viewfinder">
 {stream?<><video autoPlay muted playsInline ref={vid}/><span className="target"/></>:preview?<img src={preview} alt="Çekim önizlemesi"/>:<><Aperture/><strong>Dört işareti kadraja alın</strong><small>JPEG, PNG veya WebP · En fazla 32 MB</small></>}
 </div>
 {error&&<Note error>{error}</Note>}
 <div className="actions">
 {stream?<><Button onClick={snap}><CameraIcon data-icon="inline-start"/>Fotoğraf çek</Button><Button variant="outline" onClick={()=>set(undefined)}>Kapat</Button></>:<Button disabled={disabled} variant="secondary" onClick={camera}><CameraIcon data-icon="inline-start"/>Kamerayı aç</Button>}
 <Button variant="outline" disabled={disabled} onClick={()=>input.current?.click()}><Upload data-icon="inline-start"/>{multiple?'Dosyaları seç':'Dosya seç'}</Button>
 <input aria-label="Görsel yükle" type="file" accept="image/jpeg,image/png,image/webp" hidden multiple={multiple} ref={input} onChange={e=>{const f=Array.from(e.target.files||[]);if(f.length)select(f);e.target.value=''}}/>
 </div>
 {files.length>0&&<small className="truncate">{files.length>1?files.length+' dosya · İlk görüntü gösteriliyor':files[0].name}</small>}
 {mode==='demo'&&<Choose label="Sentetik DEMO örneği" id="ornek" value={index} set={sample} options={{'':'Örnek seçin',...Object.fromEntries(data.samples.map(s=>[s.index,s.paper_id+' · '+(Number(s.sequence)+1)+'. çekim · '+light(s.lighting)+' · '+conditions[s.condition]]))}}/>}
 </div>
}
