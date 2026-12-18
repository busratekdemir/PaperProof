import { Info, AlertCircle, Download } from 'lucide-react'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { Field, FieldLabel } from '@/components/ui/field'
import type { ReactNode } from 'react'
import type { Props, Version } from './api'
import { date,format,pct } from './api'
export function Note({children,error=false}:{children:ReactNode,error?:boolean}){
 return <Alert variant={error?'destructive':'default'}>{error?<AlertCircle/>:<Info/>}<AlertDescription>{children}</AlertDescription></Alert>
}
export function DownloadLink({href,children}:{href:string,children:ReactNode}){
 return <Button asChild variant="outline"><a href={href} download><Download data-icon="inline-start"/>{children}</a></Button>
}
export function Choose({options,value,set,label,id}:{options:Record<string,string>,value:string,set:(v:string)=>void,label:string,id:string}){
 return <Field><FieldLabel htmlFor={id}>{label}</FieldLabel><select id={id} value={value} onChange={e=>set(e.target.value)}>{Object.entries(options).sort(([a], [b]) => Number(b === "") - Number(a === "")).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></Field>
}
export function DocSelect({data,selected,select}:Props){
 const rows=data.documents.filter(d=>!d.revoked)
 if(!rows.length) return <Note>Önce <a href="#kayit">belge kaydedin</a>.</Note>
 return <Choose id="doc" label="Kayıtlı belge" options={Object.fromEntries(rows.map(d=>[d.id,d.name]))} value={selected} set={select}/>
}
export function Versions({rows,rollback}:{rows:Version[],rollback?:(v:number)=>void}){
 return <section><h2>Referans geçmişi</h2>{rows.slice().reverse().map(r=><div key={r.version} className="version stack small">
 <div className="spread"><strong>v{r.version} · {r.origin}</strong><span>{date(r.created)}</span></div>
 <code>{r.commitment}</code><span>İlk kayda uzaklık {pct(r.drift)}{r.tx&&' · Blok '+r.tx.block+' · '+format(r.tx.gas_used)+' gas · '+format(r.tx.latency_ms)+' ms'}</span>
 {r.tx&&<details><summary>İşlem özeti</summary><code>{r.tx.tx_hash}</code></details>}
 {rollback&&r.version!==rows.length&&<Button variant="outline" onClick={()=>rollback(r.version)}>v{r.version} sürümünü geri yükle</Button>}
 </div>)}</section>
}
