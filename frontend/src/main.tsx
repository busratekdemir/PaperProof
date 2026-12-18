import { useState, useCallback, useEffect, Suspense, lazy } from 'react'
import { createRoot } from 'react-dom/client'
import { Layers, House, SquarePlus, ScanLine, Camera, Image, ChartNoAxesColumnIncreasing, BrainCircuit, Box, FlaskConical, FileText, BookOpen, Menu, ChevronDown } from 'lucide-react'
import { Sheet, SheetContent, SheetTrigger, SheetTitle, SheetDescription } from '@/components/ui/sheet'
import { Button } from '@/components/ui/button'
import { api, errorText, type Overview, type Mode } from './api'
import { Note } from './common'
import Home from './Home'
import '@fontsource-variable/inter'
import './index.css'
const Capture=lazy(()=>import('./Capture'))
const Library=lazy(()=>import('./Library'))
const Research=lazy(()=>import('./Research'))
const pages=[
 ['genel','Genel Bakış',House],['kayit','Yeni Belge Kaydet',SquarePlus],['dogrula','Belge Doğrula',ScanLine],
 ['kutuphane','Belge Kütüphanesi',Layers],['kamera','Kamera Kalibrasyonu',Camera],
 ['analiz','Görüntü Analizi',Image],['algoritma','Algoritma Karşılaştırma',ChartNoAxesColumnIncreasing],
 ['automl','AutoML Merkezi',BrainCircuit],['zincir','Blockchain Explorer',Box],
 ['deney','Deney Yönetimi',FlaskConical],['rapor','Akademik Raporlar',FileText],['kilavuz','Çekim Kılavuzu',BookOpen]
] as const
const current=()=>pages.find(p=>p[0]===location.hash.slice(1))??pages[0]
function App(){
 const [mode,setMode]=useState<Mode>(localStorage.getItem('paperproof-mode')==='real'?'real':'demo')
 const [[page,title],navigate]=useState(current)
 const [open,toggle]=useState(false)
 const [selected,select]=useState('')
 const [data,set]=useState<Overview>()
 const [error,fail]=useState('')
 const [rev,reload]=useState(0)
 const refresh=useCallback(()=>reload(n=>n+1),[])
 useEffect(()=>{const change=()=>{navigate(current());window.scrollTo(0,0)};window.addEventListener('hashchange',change);return()=>window.removeEventListener('hashchange',change)},[])
 useEffect(()=>{let active=true;api<Overview>(mode,'overview').then(d=>{
  if(!active)return
  set(d);fail('');select(id=>d.documents.some(doc=>doc.id===id)?id:d.documents.find(doc=>!doc.revoked)?.id||'')
 }).catch(e=>{if(active)fail(errorText(e))});return()=>{active=false}},[mode,rev])
 const nav=<nav><a className="brand" href="#genel" onClick={e=>openPage(e,"genel")}><Layers/>PaperProof</a>
 {pages.map(([id,label,Icon],i)=><div key={id}>{(i===1||i===5)&&<h3>{i===1?'BELGELER':'ARAŞTIRMA'}</h3>}
 <a aria-current={page===id?'page':undefined} href={'#'+id} onClick={e=>openPage(e,id)}><Icon/>{label}</a></div>)}
 </nav>
 const props={data:data!,mode,refresh,selected,select,page}
 function openPage(event: React.MouseEvent<HTMLAnchorElement>, id: string) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  event.preventDefault()
  location.hash = id
  toggle(false)
 }
 const camera=['kayit','dogrula','kamera','analiz','kilavuz'].includes(page)
 return <><aside>{nav}</aside><main><header>
 <Sheet open={open} onOpenChange={toggle}><SheetTrigger asChild><Button aria-label="Menüyü aç" className="hamburger" variant="ghost" size="icon"><Menu/></Button></SheetTrigger>
 <SheetContent side="left"><SheetTitle className="sr-only">PaperProof</SheetTitle><SheetDescription className="sr-only">Araştırma menüsü</SheetDescription>{nav}</SheetContent></Sheet>
 <strong>{title}</strong>
 <span className="network"><i className={data?.chain.available?'online':''}/>{data?.chain.available?'Yerel ağ':'Zincir çevrimdışı'}</span>
 <label className="switch"><FlaskConical/><select aria-label="Veri kümesi" value={mode} onChange={e=>{const v=e.target.value as Mode;localStorage.setItem('paperproof-mode',v);setMode(v);set(undefined);select('');fail('')}}>
 <option value="demo">DEMO</option><option value="real">GERÇEK</option></select><ChevronDown/></label>
 </header>
 <div className="work" key={page+mode}>{error&&<Note error>{error}<Button onClick={refresh}>Tekrar dene</Button></Note>}
 <Suspense fallback={<p>Yükleniyor…</p>}>{!data?(!error&&'Bağlanıyor…'):page==='genel'?<Home {...props}/>:camera?<Capture {...props}/>:page==='kutuphane'?<Library {...props}/>:<Research {...props}/>}</Suspense></div>
 </main></>
}
createRoot(document.getElementById('root')!).render(<App/>)
