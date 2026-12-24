// Genera las piezas de la campaña «Enero en orden» (carruseles e historias), su calendario y las historias a mano.
// Usa la plantilla de programados/campana. Uso: node programados/enero/generar.js   (salida en programados/2027-01/)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const P=JSON.parse(fs.readFileSync(path.join(__dirname,'piezas.json'),'utf8'));
const out=path.join(__dirname,'..','2027-01'),hdir=path.join(out,'historias');fs.mkdirSync(hdir,{recursive:true});
const slug=s=>s.normalize('NFD').replace(/[^\w ]/g,'').trim().toLowerCase().replace(/ +/g,'-');
(async()=>{const b=await chromium.launch();
 const p=await b.newPage({viewport:{width:1080,height:1350}});
 await p.goto('file://'+path.join(__dirname,'..','campana','plantilla.html'));
 const cal=[],man=[];
 for(const c of P.carruseles){const imgs=[];
  for(const [i,s] of c.slides.entries()){const d={...s,eb:s.eb||c.eb,i:i+1,claro:!!c.claro};
   await p.evaluate(([d,t])=>render(d,t),[d,c.slides.length]);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
   const f=`${c.fecha}_${c.id}_${i+1}.jpg`;await p.screenshot({path:path.join(out,f),type:'jpeg',quality:93});imgs.push(f);}
  cal.push({fecha:c.fecha,hora:c.hora,id:c.id,tipo:'carrusel',imagenes:imgs,texto:c.texto,facebook:true,aprobado:false});console.log('ok',c.id);}
 await p.setViewportSize({width:1080,height:1920});
 for(const h of P.historias){await p.evaluate(d=>render({...d,h:1}),h);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
  const f=`${h.fecha}_${h.orden}_${slug(h.nombre)}.jpg`;await p.screenshot({path:path.join(hdir,f),type:'jpeg',quality:93});
  if(h.auto) cal.push({fecha:h.fecha,hora:h.hora,id:`historia-${h.fecha.slice(5)}-${h.orden}`,tipo:'historia',imagen:`historias/${f}`,texto:'',facebook:true,aprobado:false});
  else man.push({id:`${h.fecha}-${h.orden}`,fecha:h.fecha,hora:h.hora_manual,titulo:h.titulo_manual,instrucciones:h.instrucciones,imagen:`historias/${f}`});}
 const R=JSON.parse(fs.readFileSync(path.join(__dirname,'reels.json'),'utf8'));
 for(const r of R) cal.push({fecha:r.fecha,hora:r.hora,id:r.id,tipo:'reel',video:`reels/${r.fecha}_${r.id}.mp4`,portada:`reels/${r.fecha}_${r.id}_portada.jpg`,texto:r.texto,facebook:true,aprobado:false});
 const cf=path.join(out,'calendario.json'),viejo=fs.existsSync(cf)?JSON.parse(fs.readFileSync(cf,'utf8')):[];
 for(const c of cal){const v=viejo.find(x=>x.id===c.id);if(v) for(const k in v) if(k.startsWith('aprobado')) c[k]=v[k];}
 const otros=viejo.filter(x=>!cal.find(c=>c.id===x.id));
 fs.writeFileSync(cf,JSON.stringify([...otros,...cal].sort((a,b)=>(a.fecha+(a.hora||'')).localeCompare(b.fecha+(b.hora||''))||a.id.localeCompare(b.id)),null,1)+'\n');
 fs.writeFileSync(path.join(out,P.manuales_aprobadas?'manuales.json':'manuales_pendientes.json'),JSON.stringify({manuales:man},null,1)+'\n');
 await b.close();})();
