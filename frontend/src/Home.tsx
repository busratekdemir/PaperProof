import { ArrowUpRight,Check,ChevronRight,CircleCheck,File,Image,Link,Plus,ScanLine } from 'lucide-react'
import { PieChart,Pie,Cell } from 'recharts'
import { Button } from '@/components/ui/button'
import { date, type Props, type DocumentInfo } from './api'
import { Note } from './common'
export function DocList({rows,choose}:{rows:DocumentInfo[],choose:(v:string)=>void}){
 if(!rows.length)return <Note>Gösterilecek kayıt yok.</Note>
 return <div className="doclist">{rows.map(d=><button className="docrow" key={d.id} onClick={()=>choose(d.id)}>
  <img alt="" src={d.thumbnail}/><strong className="truncate">{d.name}</strong><time>{date(d.created)}</time>
  <span className="status">{d.revoked?'İptal':<><Check/>Aktif</>}</span><ChevronRight/>
 </button>)}</div>
}
export default function Home({data,select}:Props){
 const {documents,dataset,attempts}=data
 const values=[{name:'Arka ışık',value:dataset.lighting.backlit||0,color:'#8b62f6'},{name:'Yansıyan ışık',value:dataset.lighting.reflected||0,color:'#1ad5b2'}]
 const stats=[
  {Icon:File,name:'Kayıtlı belge',value:documents.length},{Icon:Image,name:'Görüntü',value:dataset.images},
  {Icon:CircleCheck,name:'Doğrulama',value:attempts},{Icon:Link,name:'Zincir kaydı',value:documents.filter(d=>d.chained).length}]
 return <div className="overview stack">
 <div className="hero">
 <h1>Fiziksel belge doğrulama</h1>
 <p>Kâğıt liflerini analiz edin ve kayıt bütünlüğünü doğrulayın.</p>
 <div className="actions">
 <Button size="lg" asChild><a href="#kayit"><Plus data-icon="inline-start"/>Yeni Belge Kaydet</a></Button>
 <Button size="lg" asChild variant="outline"><a href="#dogrula"><ScanLine data-icon="inline-start"/>Belge Doğrula</a></Button>
 </div>
 </div>
 <section className="stats">{stats.map(({Icon,name,value})=><div key={name}><i><Icon/></i><div>{name}<strong>{value}</strong></div></div>)}</section>
 <div className="homegrid">
 <section><div className="spread"><h2>Son kayıtlar</h2><a href="#kutuphane" className="all">Tümünü gör <ArrowUpRight/></a></div>
 <DocList rows={documents.slice(0,4)} choose={id=>{select(id);location.hash='kutuphane'}}/></section>
 <section className="chart"><h2>Veri seti</h2>
 <div className="dataset-ring">
 {dataset.images>0?<PieChart width={224} height={224} accessibilityLayer={false}><Pie data={values} nameKey="name" dataKey="value" cx="50%" cy="50%" startAngle={90} endAngle={450} innerRadius={80} outerRadius={108} stroke="none" isAnimationActive={false}>
 {values.map(v=><Cell key={v.name} fill={v.color}/>)}</Pie></PieChart>:<div className="emptyring"/>}
 <div><strong>{dataset.images}</strong>görüntü</div></div>
 {values.map(v=><div key={v.name} className="legend"><i style={{background:v.color}}/>{v.name}<b>{v.value}</b></div>)}
 </section>
 </div>
 </div>
}
