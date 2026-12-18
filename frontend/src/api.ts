export type Mode='demo'|'real'
export type DocumentInfo={name:string,id:string,thumbnail:string,created:string,revoked:boolean,chained:boolean,lighting:string,revoke_tx?:Tx}
export type Overview={
 documents:DocumentInfo[],attempts:number,calibrated:boolean,
 dataset:{images:number,papers:Record<string,number>,lighting:Record<string,number>},
 samples:{index:number,paper_id:string,sequence:string,lighting:string,condition:string}[],
 chain:{available:boolean,address:string,block:number,issuer:string,chain_id:number,deployment_gas:number,error?:string}
}
export type Props={mode:Mode,data:Overview,refresh:()=>void,selected:string,select:(id:string)=>void}
export type Quality={score:number,blur:number,exposure:number,texture:number,uniformity:number,ok:boolean,tips:string[],resolution:number,residual_mm:number|null}
type Tx={gas_used:number,block:number,tx_hash:string,latency_ms:number}
export type Version={version:number,commitment:string,origin:string,tx?:Tx,drift:number,created:string}
export type Detail={history:Version[],document:DocumentInfo,remote?:{active:boolean,version:number,current:string},
 attempts:{id:number,decision:string,version:number,score:number,created:string,reason:string,latency_ms:number}[]}
export type Analysis={quality:Quality,document?:DocumentInfo,images:Record<string,string>,reason?:string,
 decision?:string,score?:number,anchor_score?:number,drift?:number,updated?:boolean,audited?:boolean,latency_ms?:number,
 algorithms?:{name:string,score:number,ms:number}[],history?:Version[],
 regions?:{id:number,quality:number,weight:number,score:number,damaged:boolean,probability?:number}[]}
export type Metric={name:string,n:number,far:number,frr:number,eer:number,auc:number,precision:number,recall:number,
 f1:number,inconclusive:number,low_quality:number,drift:number,latency_ms:number,memory_mb:number,updates:number}
export type Reports={
 summary?:{methods:Metric[],ablations:Metric[],algorithms:Metric[],warnings:string[],images:number,papers:number,
  seed:number,features:string[],splits:Record<string,number>,created_at:string,best_model:string,
  thresholds:Record<string,{reject:number,accept:number,update:number,max_drift:number}>,
  leaderboard:{model:string,score_val:number,fit_time:number,pred_time_val:number}[]},
 job:{state:string,error?:string},files:string[],papers:string[],
 benchmark?:{n:number,baseline:string,method:string,operations:{operation:string,without_ms:number,with_ms:number,delta_ms:number,gas_used:number}[]}
}
export async function api<T>(mode:Mode,path:string,body?:FormData):Promise<T>{
 const r=await fetch('/api/'+mode+'/'+path,body?{method:'POST',body}:{})
 if(!r.ok){
  const info=await r.json().catch(()=>({}))
  throw new Error(typeof info.detail==='string'?info.detail:'İşlem tamamlanamadı. Bilgileri ve bağlantıyı kontrol edin. ('+r.status+')')
 }
 return r.json()
}
export const format=(x?:number|null,d=2)=>x==null?'—':x.toLocaleString('tr-TR',{maximumFractionDigits:d})
export const pct=(x?:number|null)=>x==null?'—':'%'+format(x*100,1)
export const date=(x:string)=>new Date(x).toLocaleString('tr-TR',{day:'numeric',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})
export const light=(v:string)=>v==='backlit'?'Arka ışık':'Yansıyan ışık'
export const conditions:Record<string,string>={clean:'Temiz',folded:'Katlanmış',crumpled:'Buruşturulmuş',marked:'Karalanmış',photocopy:'Fotokopi'}
export const decisions:Record<string,string>={VERIFIED:'Doğrulandı',REJECTED:'Reddedildi',INCONCLUSIVE:'Belirsiz',LOW_IMAGE_QUALITY:'Görüntü kalitesi düşük'}
export const methods:Record<string,string>={A:'Sabit tek bölge',B:'Sabit çok bölge',C:'Kontrolsüz uyarlama',D:'Kaliteye duyarlı uyarlama'}
export const errorText=(e:unknown)=>e instanceof Error?e.message:'İşlem tamamlanamadı.'
