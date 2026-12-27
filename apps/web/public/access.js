let routes=[]
window.resetLayers=()=>{routes=[]}
window.overlay=()=>routes.forEach(([r,c])=>line(r.shape,c,4))
window.analyze=async(p,t)=>{
 const box=el('report')
 box.textContent='Yaya rotaları hesaplanıyor…'
 try{
 const res=await fetch('/v1/access',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(p)})
 if(!res.ok)throw Error()
 const {results,graph}=await res.json()
 if(seq!==t)return
 routes=[]
 box.textContent='İncelenen adaylar · 2 km içinde kategori başına en yakın 10 aday · Graf '+graph.slice(0,10)
 const labels={rail:'M4 Kadıköy',bus:'Otobüs',park:'Olası park girişi',grocery:'Market',pharmacy:'Eczane'}
 Object.entries(results).forEach(([k,r],i)=>{
 const c=['#91295c','#213eb0','#267156','#913a09','#603a96'][i]
 const row=document.createElement('p')
 row.style.color=c
 row.textContent=labels[k]+' · '+(r?r.label+' · '+r.meters+' m · '+r.minutes.toFixed(1)+' dk':'Rota doğrulanamadı')
 if(r)routes.push([r,c])
 box.append(row)
 })
 draw()
 }catch{if(seq===t)box.textContent='Ölçüm tamamlanamadı. Tekrar onaylayarak dene.'}
}
