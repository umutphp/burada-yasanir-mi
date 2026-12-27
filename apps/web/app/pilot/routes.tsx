'use client';
import {useEffect,useRef,useState} from 'react';
import 'maplibre-gl/dist/maplibre-gl.css';
import type {Map as StreetMap} from 'maplibre-gl';
type Route = {meters:number;minutes:number;shape:[number,number][]};
type Pilot = {station:string;graph:string;rail:string;routes:(Route|null)[]};
const colors=['#006353','#af3b18'];
export default function Routes({data}:{data:Pilot}){
 const el=useRef<HTMLDivElement>(null);
 const [failed,setFailed]=useState(false);
 useEffect(()=>{
  let map:StreetMap|undefined,closed=false;
  import('maplibre-gl').then(({Map,Marker,LngLatBounds})=>{
   if(closed||!el.current)return;
   const m=new Map({container:el.current,style:{version:8,sources:{},layers:[{id:'paper',type:'background',paint:{'background-color':'#edece4'}}]}});
   map=m;
   m.on('load',()=>{
    const bounds=new LngLatBounds();
    data.routes.forEach((r,i)=>{
     if(!r)return;
     const id='walk'+i;
     r.shape.forEach(c=>bounds.extend(c));
     m.addSource(id,{type:'geojson',data:{type:'LineString',coordinates:r.shape}});
     m.addLayer({id,type:'line',source:id,paint:{'line-color':colors[i],'line-width':5}});
     [0,r.shape.length-1].forEach(k=>{
       const node=document.createElement('b');
       node.textContent=k?'M4':i?'B':'A';
       node.style.cssText='background:white;border:2px solid;padding:6px;border-radius:20px';
       new Marker({element:node}).setLngLat(r.shape[k]).addTo(m);
     });
    });
    if(!bounds.isEmpty())m.fitBounds(bounds,{padding:40,duration:0});
   });
  }).catch(()=>setFailed(true));
  return ()=>{closed=true;map?.remove()};
 },[data]);
 return <main style={{maxWidth:760,margin:'auto',padding:20,fontFamily:'system-ui',color:'#163f39'}}>
 <a href="/">← Örnek evler</a><h1>{data.station}</h1>
 <p>İki sabit noktadan tahmini yürüyüş · Şematik rota haritası</p>
 {data.routes.map((r,i)=><h2 key={i} style={{color:colors[i]}}>{i?'B':'A'} · {r?r.meters+' m · '+r.minutes.toFixed(1)+' dk':'Rota bulunamadı'}</h2>)}
 {failed?'Harita açılamadı':<div ref={el} style={{height:'48vh'}}/>}
 <p>Giriş konumu OSM kaydına dayanır. Sahada doğrulanmadı.</p>
 <small><a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a> · {data.graph.slice(0,12)} · <a href="https://data.ibb.gov.tr/license">İBB Açık Veri</a> · {data.rail.slice(0,12)}</small></main>
}
