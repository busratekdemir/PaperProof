import { useState,useEffect } from 'react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Field,FieldLabel } from '@/components/ui/field'
import { Note, Choose, DownloadLink } from './common'
import { Collection } from './Capture'
import { RecordView } from './Library'
import { api, date, format, pct, errorText, type Props, type Metric,type Reports } from './api'
const titles:Record<string,string>={methods:'Yöntemler',ablations:'Bileşen katkıları',algorithms:'Algoritmalar',chain:'Blokzincir maliyeti',drift:'Referans kayması',leaderboard:'Model sıralaması',roc:'ROC eğrileri'}
const papers:Record<string,string>={ACADEMIC_ABSTRACT:'Akademik özet',LITERATURE_REVIEW:'Literatür taraması',ARCHITECTURE:'Sistem mimarisi',FUTURE_WORK:'Gelecek çalışmalar',LIMITATIONS:'Sınırlılıklar',METHODOLOGY:'Yöntem',RESEARCH_QUESTION:'Araştırma sorusu',RESULTS:'Bulgular',EXPERIMENT_PROTOCOL:'Deney protokolü',DATA_COLLECTION_GUIDE:'Veri toplama kılavuzu',PAPER_DRAFT:'Makale taslağı'}
const features:Record<string,string>={blur:'Netlik',contrast:'Yerel kontrast',entropy:'Entropi',uniformity:'Işık homojenliği',keypoints:'Anahtar nokta sayısı',texture_variance:'Doku varyansı',registration:'Hizalama kalitesi',gabor_similarity:'Gabor benzerliği',lbp_distance:'LBP uzaklığı',historical_stability:'Geçmiş kararlılık'}
function Metrics({rows,title}:{rows:Metric[],title:string}){
 return <section><h2>{title}</h2><div className="scroll"><table><thead><tr>
 {['Ad','Çift','FAR','FRR','Belirsiz','Düşük kalite','EER','ROC-AUC','Kesinlik','Duyarlılık','F1','Kayma','Güncelleme','Süre (ms)','Bellek (MB)'].map(x=><th key={x}>{x}</th>)}</tr></thead>
 <tbody>{rows.map(m=><tr key={m.name}><td>{m.name}</td><td>{m.n}</td>{[m.far,m.frr,m.inconclusive,m.low_quality,m.eer,m.auc,m.precision,m.recall,m.f1,m.drift].map((v,i)=><td key={i}>{pct(v)}</td>)}<td>{m.updates??'—'}</td><td>{format(m.latency_ms)}</td><td>{format(m.memory_mb)}</td></tr>)}</tbody></table></div></section>
}
export default function Research(p:Props&{page:string}){
 const {page,mode,refresh,data}=p
 const [reports,load]=useState<Reports>()
 const [error,fail]=useState('')
 const [seed,set]=useState('42')
 const [pending,wait]=useState(false)
 const [rev,tick]=useState(0)
 const [graph,choose]=useState('methods')
 useEffect(()=>{
  let active=true,timer:number|undefined
  async function fetchReport(){
   try{
    const res=await api<Reports>(mode,'reports')
    if(!active)return
    load(res)
    if(res.job.state==='running')timer=window.setTimeout(fetchReport,2000)
    else if(res.job.state==='done')refresh()
   }catch(e){if(active)fail(errorText(e))}
  }
  fetchReport()
  return()=>{active=false;window.clearTimeout(timer)}
 },[mode,refresh,rev])
 async function run(){
  fail('');wait(true)
  const body=new FormData();body.append('seed',seed)
  try{await api(mode,'experiment',body);tick(v=>v+1)}catch(e){fail(errorText(e))}finally{wait(false)}
 }
 if(!reports)return <Note error={!!error}>{error||'Raporlar yükleniyor…'}</Note>
 const {summary:s,benchmark:b,job,files}=reports
 const root='/api/'+mode+'/reports/'
 const chain=data.chain
 const docs=data.documents.filter(d=>d.chained)
 const key=docs.find(d=>d.id===p.selected)?.id||docs[0]?.id
 if(page==='zincir')return <div className="stack">
 <div className="columns"><section className="stack"><h2>Yerel Ethereum</h2>
 {chain.available?<><p>Hardhat · Ağ {chain.chain_id} · Blok {chain.block}</p>
 <strong>Sözleşme</strong><code>{chain.address}</code><strong>Yetkili hesap</strong><code>{chain.issuer}</code>
 {!!docs.length?<Choose id="chain-doc" label="Zincir kaydı" options={Object.fromEntries(docs.map(d=>[d.id,d.name]))} value={key} set={p.select}/>:<Note>Zincir kaydı yok.</Note>}</>:<Note error>{chain.error}</Note>}</section>
 {key&&<RecordView {...p} selected={key} key={key} explorer/>}</div>
 {b&&<section><h2>İşlem maliyeti · DEMO</h2><p>{b.method} · {b.n} tekrar</p><p>{b.baseline}</p>
 <div className="scroll"><table><thead><tr><th>İşlem</th><th>Yerel (ms)</th><th>Zincirli (ms)</th><th>Fark (ms)</th><th>Gas</th></tr></thead><tbody>
 {b.operations.map(o=><tr key={o.operation}><td>{o.operation}</td><td>{format(o.without_ms,3)}</td><td>{format(o.with_ms,3)}</td><td>{format(o.delta_ms,3)}</td><td>{format(o.gas_used)}</td></tr>)}</tbody></table></div></section>}
 </div>
 const busy=pending||job.state==='running'
 const options=Object.fromEntries(files.filter(f=>f.endsWith('.png')).map(f=>[f.slice(0,-4),titles[f.slice(0,-4)]||f]))
 const g=options[graph]?graph:Object.keys(options)[0]
 const experiment=<section className="stack">
 <h2>Deney çalıştır</h2><p>Veri setinde {Object.keys(data.dataset.papers).length} kâğıt ve {data.dataset.images} fotoğraf var. Aynı fiziksel kâğıdın çekimleri bir arada tutulur. Eğitim ve değerlendirme için en az 10 bağımsız kâğıt gerekir.</p>
 <details><summary>Kâğıt başına görüntü sayısı</summary><div className="actions">{Object.entries(data.dataset.papers).map(([id,n])=><Badge key={id} variant="secondary">{id} · {n}</Badge>)}</div></details>
 <Field><FieldLabel htmlFor="seed">Rastgelelik tohumu</FieldLabel><Input id="seed" type="number" min="0" value={seed} onChange={e=>set(e.target.value)}/></Field>
 <div className="actions"><Button disabled={busy||!seed||!data.dataset.images} onClick={run}>{busy?'Deney sürüyor…':'Eğit ve deneyi başlat'}</Button>
 <Button asChild variant="outline"><a href="#kilavuz">Çekim Kılavuzu</a></Button></div>
 {job.state==='error'&&<Note error>{job.error}</Note>}{error&&<Note error>{error}</Note>}
 {job.state==='done'&&<Note>Deney tamamlandı. <a href="#rapor">Raporları aç</a></Note>}
 </section>
 return <div className="stack">
 {mode==='demo'&&<Note>DEMO · Sentetik sonuçlar fiziksel kâğıtlar için başarı kanıtı sunmaz.</Note>}
 {page==='deney'&&<>{mode==='real'&&<Collection {...p}/>}{experiment}</>}
 {page==='rapor'&&<section><h2>Akademik belgeler</h2><div className="actions">{reports.papers.map(f=><DownloadLink key={f} href={'/api/paper/'+f}>{papers[f.replace('.md','')]||f}</DownloadLink>)}</div></section>}
 {!s?<Note>Bu veri kümesinde tamamlanmış deney bulunmuyor. <a href="#deney">Deney Yönetimi</a></Note>:<>
 <section><div className="spread"><h2>Son deney</h2><span>{date(s.created_at)}</span></div>
 <p>{s.papers} kâğıt · {s.images} çekim · Tohum {s.seed}</p>
 <div className="actions">{Object.entries({train:'Eğitim',tune:'Model seçimi',calibration:'Kalibrasyon',test:'Test'}).map(([k,l])=><Badge key={k} variant="secondary">{l} · {s.splits[k]}</Badge>)}</div>
 {s.warnings.filter(t=>!t.startsWith('DEMO')).map(t=><p key={t}>{t}</p>)}
 {!data.calibrated&&<Note>Yayımlanmış model bu ortamda yüklenemiyor. Yeniden eğitim gerekli.</Note>}
 </section>
 {page==='automl'&&<>
 <section><h2>AutoGluon Tabular · {s.best_model}</h2><p>Seçim ölçütü ayrı model seçimi bölümündeki ROC-AUC değeridir.</p>
 <div className="scroll"><table><thead><tr><th>Model</th><th>ROC-AUC</th><th>Eğitim (s)</th><th>Tahmin (s)</th></tr></thead>
 <tbody>{s.leaderboard.map(m=><tr key={m.model}><td>{m.model}</td><td>{format(m.score_val,4)}</td><td>{format(m.fit_time,4)}</td><td>{format(m.pred_time_val,4)}</td></tr>)}</tbody></table></div>
 <h2>Bölge özellikleri</h2><div className="actions">{s.features.map(f=><Badge variant="secondary" key={f}>{features[f]||f}</Badge>)}</div></section>{experiment}</>}
 {page==='algoritma'&&<>
 <Metrics rows={s.algorithms} title="Doku algoritmaları"/>
 <Metrics rows={s.methods} title="Doğrulama yöntemleri"/>
 <Metrics rows={s.ablations} title="D yöntemi · bileşen çıkarma"/>
 <section><h2>Kalibre edilmiş karar sınırları</h2><div className="scroll"><table><thead><tr><th>Yöntem</th><th>Ret</th><th>Kabul</th><th>Güncelleme</th><th>En yüksek kayma</th></tr></thead><tbody>
 {Object.entries(s.thresholds).filter(([k])=>k.length===1).map(([k,v])=><tr key={k}><td>{k}</td><td>{format(v.reject,4)}</td><td>{format(v.accept,4)}</td><td>{k==='D'?format(v.update,4):'—'}</td><td>{k==='D'?format(v.max_drift,4):'—'}</td></tr>)}</tbody></table></div></section></>}
 {page==='rapor'&&g&&<section className="stack"><Choose id="graph" label="Deney grafiği" options={options} value={g} set={choose}/>
 <img src={root+g+'.png'} alt={options[g]}/><div className="actions">{['csv','png','svg'].filter(ext=>files.includes(g+'.'+ext)).map(ext=><DownloadLink key={ext} href={root+g+'.'+ext}>{ext.toUpperCase()}</DownloadLink>)}</div></section>}
 </>}
 {page==='rapor'&&!!files.length&&<section><h2>Deney dosyaları</h2><div className="actions">{files.filter(f=>/csv|json/.test(f)).map(f=><DownloadLink key={f} href={root+f}>{f}</DownloadLink>)}</div></section>}
 </div>
}
