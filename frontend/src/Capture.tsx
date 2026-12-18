import { useState } from 'react'
import { Download, ArrowRight } from 'lucide-react'
import { Field, FieldGroup, FieldLabel } from '@/components/ui/field'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Camera } from './Camera'
import { DocSelect,Choose,Note,Versions } from './common'
import { api,conditions,decisions,errorText,format,methods,pct,type Props,type Analysis,type Quality } from './api'
const lights={backlit:'Arka ışık',reflected:'Yansıyan ışık'}
const labels:Record<string,string>={original:'Orijinal görüntü',processed:'İşlenmiş görüntü',texture:'Lif dokusu',regions:'Seçilen bölgeler',matches:'Eşleşen özellik noktaları',heatmap:'Benzerlik ısı haritası'}
export function QualityView({q}:{q:Quality}){
 return <section><h2>Çekim kalitesi</h2><div className="facts">
 {Object.entries({'Kalite puanı':pct(q.score),'Netlik (varyans)':format(q.blur),'Kırpılan pikseller':pct(q.exposure),'Işık homojenliği':pct(q.uniformity),'Doku görünürlüğü':format(q.texture),'Ölçek (px/mm)':format(q.resolution),'Hizalama hatası (mm)':format(q.residual_mm)}).map(([k,v])=><div key={k}>{k}<strong>{v}</strong></div>)}
 </div>{q.tips.map(t=><Note error key={t}>{t}</Note>)}</section>
}
function Results({result:r,mode}: {result:Analysis,mode:string}){
 return <div className="stack" aria-live="polite">
 {r.document&&<section><h2>{r.document.name} kaydedildi</h2><p>{r.document.chained?'İlk referans yerel zincire işlendi.':'Yerel kayıt oluşturuldu.'}</p><a href="#kutuphane">Kaydı incele →</a></section>}
 {r.decision&&<section><h2>{mode==='demo'?'DEMO · ':''}{decisions[r.decision]}</h2><p>{r.reason}</p>
 <small>{r.decision}{r.audited?' · Zincir kaydı tutarlı':''}{r.updated?' · Yeni sürüm eklendi':''}</small>
 {r.quality.ok&&<div className="facts">{Object.entries({'Benzerlik':pct(r.score),'İlk kayıtla benzerlik':pct(r.anchor_score),'Önceki kayma':pct(r.drift),'Toplam süre':format(r.latency_ms)+' ms'}).map(([k,v])=><div key={k}>{k}<strong>{v}</strong></div>)}</div>}
 </section>}
 <QualityView q={r.quality}/>
 <section><h2>Görüntü analizi</h2><div className="visuals">{Object.entries(r.images).map(([k,v])=><figure key={k}><img src={v} alt={labels[k]}/><figcaption>{labels[k]}</figcaption></figure>)}</div></section>
 {!!r.regions?.length&&<section><h2>Bölge ağırlıkları</h2><div className="scroll"><table><thead><tr><th>Bölge</th><th>Kalite</th><th>Skor</th><th>Ağırlık</th><th>AutoML</th><th>Hasar</th></tr></thead>
 <tbody>{r.regions.map(x=><tr key={x.id}><td>{x.id}</td><td>{pct(x.quality)}</td><td>{pct(x.score)}</td><td>{pct(x.weight)}</td><td>{pct(x.probability)}</td><td>{x.damaged?'Olası':'—'}</td></tr>)}</tbody></table></div>
 <h2>Algoritmalar</h2><div className="facts">{r.algorithms?.map(a=><div key={a.name}>{a.name}<strong>{pct(a.score)} · {format(a.ms)} ms</strong></div>)}</div></section>}
 {r.history&&<Versions rows={r.history}/>}
 </div>
}
export function Guide(){
 return <section className="guide"><h2>İlk 50 fotoğraf</h2>
 <ol><li>Şablonu A4’e gerçek boyutta basın. Cetvel ölçeğini kontrol edip 44 × 44 mm pencereyi kesin.</li>
 <li>Aynı türden 10 A4 seçin. K01–K10 kodlarını ayrı zarflara yazın. Aynı yüzü ve yönü koruyun.</li>
 <li>Şablon ile kâğıdın kenarlarını çakıştırın. Pencerede yalnız boş kâğıt görünsün.</li>
 <li>Arka kamerayı paralel tutun. Yaklaşık 8 × 8 cm’lik alan, dört tam işaret ve net bir merkez hedefleyin. Flaşı kapatın.</li>
 <li>Her kâğıdı çıkarıp yeniden yerleştirerek beş kez çekin. İlk iki çekimde arka ışık, üçüncüde yansıyan ışık kullanın. Dördüncüde bir kez katlayıp açın. Beşincide hafifçe buruşturup düzleştirin. Son ikisinde arka ışığa dönün.</li>
 <li>Gerçek veri kümesini seçip Deney Yönetimi’nde her çekimi doğru kod, sıra ve koşulla ekleyin. İlk çekim referanstır. Doğrulama kayıtları otomatik olarak eğitim verisi olmaz.</li></ol>
 <div className="actions"><Button asChild variant="outline"><a href="/api/frame.pdf" download><Download data-icon="inline-start"/>A4 şablonunu indir</a></Button>
 <Button asChild><a href="#deney">Deney Yönetimi<ArrowRight data-icon="inline-end"/></a></Button></div>
 </section>
}
export function Collection(p:Props){
 const [files,pick]=useState<File[]>([])
 const [id,enter]=useState('K01')
 const [lighting,set]=useState('backlit')
 const [condition,change]=useState('clean')
 const [msg,say]=useState('')
 const [busy,wait]=useState(false)
 async function submit(form:FormData){
  wait(true);say('')
  for(const f of files)form.append('files',f)
  form.set('lighting',lighting);form.set('condition',condition)
  try{
   const out=await api<{count:number,qualities:Quality[]}>('real','collect',form)
   say(out.count+' çekim eklendi. Düşük kaliteli çekim sayısı '+out.qualities.filter(q=>!q.ok).length+'.')
   pick([]);p.refresh()
  }catch(e){say(errorText(e))}finally{wait(false)}
 }
 const count=p.data.dataset.papers[id]||0
 return <section><h2>Gerçek çekim ekle</h2><p>Aynı kâğıt ve koşula ait dosyaları çekim sırasıyla seçin. İlk dosya ilk kayıt olur. Bağımsız tekrarların düşük kalitesi de raporlanır.</p>
 <div className="columns"><Camera {...p} files={files} pick={pick} multiple disabled={busy}/>
 <form onSubmit={e=>{e.preventDefault();submit(new FormData(e.currentTarget))}}><FieldGroup>
 <Field><FieldLabel htmlFor="paper">Kâğıt kodu · {count} çekim kayıtlı</FieldLabel><Input id="paper" name="paper_id" required pattern="[A-Z][A-Z0-9_\\-]{0,39}" value={id} onChange={e=>enter(e.target.value.toUpperCase())}/></Field>
 <Choose id="light" label="Aydınlatma" options={lights} value={lighting} set={set}/>
 <Choose id="condition" label="Fiziksel durum" options={conditions} value={condition} set={change}/>
 <Field><FieldLabel htmlFor="session">Oturum</FieldLabel><Input id="session" name="session" type="number" min="1" defaultValue={1} required/></Field>
 <Field><FieldLabel htmlFor="angle">Açı (°)</FieldLabel><Input id="angle" name="angle" type="number" step="any" min="-90" max="90" defaultValue={0} required/></Field>
 <Button type="submit" disabled={busy||!files.length}>{busy?'İşleniyor…':'Veri setine ekle'}</Button>
 {msg&&<Note>{msg}</Note>}
 </FieldGroup></form></div></section>
}
export default function Capture(p:Props&{page:string}){
 const {page,mode,data,selected,select}=p
 const [files,pick]=useState<File[]>([])
 const [lighting,set]=useState('backlit')
 const [name,rename]=useState('')
 const [method,change]=useState('D')
 const [chained,link]=useState(true)
 const [busy,wait]=useState(false)
 const [result,show]=useState<Analysis>()
 const [error,fail]=useState('')
 const register=page==='kayit',lab=page==='analiz',verify=page==='dogrula',compare=lab||verify
 const active=data.documents.filter(d=>!d.revoked)
 const key=active.find(d=>d.id===selected)?.id||active[0]?.id||''
 if(page==='kilavuz')return <Guide/>
 async function submit(){
  wait(true);fail('');show(undefined)
  const f=new FormData()
  f.set('file',files[0]);f.set('key',key);f.set('name',name);f.set('lighting',lighting)
  f.set('method',method);f.set('verify',String(verify));f.set('chained',String(chained))
  try{
   const r=await api<Analysis>(mode,register?'documents':compare?'compare':'quality',f)
   show(r)
   if(r.document){select(r.document.id);rename('');pick([])}
   if(register||verify)p.refresh()
  }catch(e){fail(errorText(e))}finally{wait(false)}
 }
 return <div className="columns">
 <section className="stack"><h2>{lab?'Görüntü Analiz Laboratuvarı':register?'İlk referans':verify?'Referansla karşılaştır':'Çekimi değerlendir'}</h2>
 <fieldset disabled={busy}><FieldGroup>
 {compare&&<DocSelect {...p} selected={key} select={v=>{select(v);show(undefined)}}/>}
 {register&&<><Field><FieldLabel htmlFor="name">Belge adı</FieldLabel><Input id="name" placeholder="Belgeye bir ad verin" maxLength={80} value={name} onChange={e=>rename(e.target.value)}/></Field>
 <Choose id="light" label="Aydınlatma" options={lights} value={lighting} set={set}/>
 <label className="check"><input type="checkbox" checked={chained} onChange={e=>link(e.target.checked)}/>Yerel blokzincire kaydet</label></>}
 {lab&&<Choose label="Yöntem · inceleme modu" id="method" value={method} set={v=>{change(v);show(undefined)}} options={Object.fromEntries(Object.entries(methods).map(([k,v])=>[k,k+' · '+v]))}/>}
 <Camera {...p} files={files} pick={v=>{pick(v);show(undefined);fail('')}} lighting={set} disabled={busy}/>
 {mode==='demo'&&<small>DEMO kayıtları ve kararları sentetik deney ortamına aittir. Fiziksel belgeler için GERÇEK modunu seçin.</small>}
 {compare&&!data.calibrated&&<Note>Bu veri kümesinde karar eşikleri kalibre edilmedi. Kesin karar verilmeyecek.</Note>}
 <Button disabled={busy||!files.length||(register&&!name.trim())||(compare&&!key)} onClick={submit}>{busy?'İşleniyor…':register?'Belgeyi kaydet':verify?'Belgeyi doğrula':lab?'Analiz et':'Kaliteyi ölç'}</Button>
 </FieldGroup></fieldset>
 {error&&<Note error>{error}</Note>}
 </section>
 {result?<Results result={result} mode={mode}/>:<Guide/>}
 </div>
}
