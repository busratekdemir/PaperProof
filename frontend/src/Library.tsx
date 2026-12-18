import { useState,useEffect } from 'react'
import { ShieldCheck,ScanLine } from 'lucide-react'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { DocList } from './Home'
import { Note, Versions } from './common'
import { api, date, light, errorText, pct, decisions, type Props, type Detail } from './api'

export function RecordView({mode,selected,refresh,explorer=false}:Props&{explorer?:boolean}){
 const [detail,set]=useState<Detail>()
 const [error,fail]=useState('')
 const [busy,wait]=useState(false)
 const [check,audit]=useState(0)
 const path='documents/'+selected
 useEffect(()=>{
  if(!selected)return
  let active=true
  fail('')
  api<Detail>(mode,path+(explorer||check?'?check=true':'')).then(r=>{if(active)set(r)}).catch(e=>{if(active)fail(errorText(e))})
  return()=>{active=false}
 },[path,mode,check,explorer,selected])
 async function perform(action:string,message:string){
  if(busy||!window.confirm(message))return
  fail('');wait(true)
  try{await api(mode,path+'/'+action,new FormData());audit(x=>x+1);refresh()}
  catch(e){fail(errorText(e))}finally{wait(false)}
 }
 const d=detail?.document
 return <div className="stack">
 {error&&<Note error>{error}</Note>}
 {d&&detail&&<><section className="stack">
 <h2>{d.name}</h2><div>{light(d.lighting)} · {date(d.created)} · {d.revoked?'İptal edildi':'Aktif'}</div>
 <code>{d.id}</code>
 {d.chained?<>{detail.remote&&<Note>Zincir geçmişi ile {detail.remote.version} yerel sürüm tutarlı. Bu kontrol fiziksel kimliği belirlemez.</Note>}
 <Button variant="outline" onClick={()=>{set(undefined);audit(x=>x+1)}}><ShieldCheck data-icon="inline-start"/>Bütünlüğü denetle</Button></>:<Note>Yalnız yerel kayıt.</Note>}
 {!d.revoked&&!explorer&&<div className="actions"><Button asChild><a href="#dogrula"><ScanLine data-icon="inline-start"/>Doğrula</a></Button>
 <Button disabled={busy} variant="outline" onClick={()=>perform('revoke','Bu kaydı kalıcı olarak iptal etmek istiyor musunuz?')}>Kaydı iptal et</Button></div>}
 {d.revoke_tx&&<code>İptal işlemi {d.revoke_tx.tx_hash}</code>}
 </section>
 <Versions rows={detail.history} rollback={explorer||d.revoked||busy?undefined:v=>perform('rollback/'+v,'v'+v+' bir sonraki sürüm olarak yüklensin mi?')}/>
 {!!detail.attempts.length&&<section><h2>Son doğrulamalar</h2>{detail.attempts.map(a=><div className="version" key={a.id}><strong>{decisions[a.decision]} · {pct(a.score)}</strong><p>{a.reason}</p><small>{date(a.created)} · {a.latency_ms} ms · v{a.version}</small></div>)}</section>}
 </>}
 </div>
}
export default function Library(p:Props){
 const [query,search]=useState('')
 return <div className="columns"><section><h2>Kayıtlar ({p.data.documents.length})</h2>
 <Input type="search" placeholder="Belge ara" aria-label="Belge ara" value={query} onChange={e=>search(e.target.value)}/>
 <DocList rows={p.data.documents.filter(d=>d.name.toLocaleLowerCase('tr').includes(query.toLocaleLowerCase('tr')))} choose={p.select}/></section>
 {p.selected&&<RecordView {...p} key={p.selected}/>}</div>
}
