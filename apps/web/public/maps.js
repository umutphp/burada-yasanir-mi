function parseMaps(text){
  let u
  try{u=new URL(text)}catch{return null}
  if(u.protocol!=='https:'||u.port||u.username||u.password||
    !['maps.google.com','www.google.com','google.com','www.google.com.tr','maps.google.com.tr'].includes(u.hostname))return null
  if(!u.hostname.startsWith('maps.')&&!/^\/maps(?:\/|$)/.test(u.pathname))return null
  const pin=u.pathname.match(/!3d(-?[\d.]+)!4d(-?[\d.]+)/)
  const value=pin?pin[1]+','+pin[2]:u.searchParams.get('query')||u.searchParams.get('q')||u.pathname.match(/^\/maps\/@(-?[\d.]+,-?[\d.]+)/)?.[1]
  if(!value||!/^[-+]?\d+(?:\.\d+)?,\s*[-+]?\d+(?:\.\d+)?$/.test(value))return null
  const [lat,lon]=value.split(',').map(Number)
  return Math.abs(lat)<=90&&Math.abs(lon)<=180?{lat,lon}:null
}
if(typeof module!=='undefined')module.exports=parseMaps
else window.linkInput=text=>{
  if(!/^(?:[a-z]+:|\/\/|(?:www\.|maps\.)?goo\S*\/)/i.test(text))return false
  const p=parseMaps(text)
  if(p)select(p)
  el('list').textContent=p?'Harita noktasını kontrol et.':'Bağlantıdan koordinat okunamadı. Haritadan elle seç.'
  if(!p)el('ok').disabled=true
  return true
}
