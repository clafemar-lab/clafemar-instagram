// Genera los avisos de oficina cerrada (post del miércoles e historia del jueves en la noche)
// y los agrega a programados/<mes>/calendario.json con "aprobado": false.
// Uso: node programados/avisos/generar.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const A=JSON.parse(fs.readFileSync(path.join(__dirname,'avisos.json'),'utf8'));
const plantilla='file://'+path.join(__dirname,'..','campana','plantilla.html');
function pagina(d){
 const mail='<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linejoin="round"><rect x="8" y="14" width="48" height="36" rx="5"/><path d="M8 18l24 17 24-17"/></svg>';
 const ig='<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="3.4"><rect x="10" y="10" width="44" height="44" rx="13"/><circle cx="32" cy="32" r="10"/><circle cx="45" cy="19" r="1.5" fill="currentColor"/></svg>';
 const h=d.formato==='historia';
 const fila=(ic,txt)=>`<div style="display:flex;align-items:center;gap:22px;${h?'justify-content:center':''}"><span style="width:46px;height:46px;color:#8EABB9;display:inline-block">${ic}</span><span>${txt}</span></div>`;
 const panel=`<div style="margin-top:${h?64:56}px;padding:40px 44px;border-radius:28px;border:2px solid rgba(142,171,185,.45);background:rgba(255,255,255,.05);${h?'text-align:center':''}">
  <div style="font-size:${h?25:25}px;letter-spacing:${h?3:5}px;text-transform:uppercase;color:#8EABB9;margin-bottom:26px">Seguimos trabajando para ti de forma virtual</div>
  <div style="display:flex;flex-direction:column;gap:20px;font-size:${h?44:38}px;color:#fff">
   ${fila(waIco,'<b>809-573-6655</b> · WhatsApp y llamadas')}${fila(mail,'clafemar@gmail.com')}${fila(ig,'@clafemar · Instagram y Facebook')}
  </div></div>`;
 const cuerpo=`<div class="eb" style="${h?'justify-content:center':''}">${chispa}${d.eb}${h?chispa:''}</div>
  <h1 style="font-size:${h?118:(d.id.includes("ano")?100:108)}px;${h?'text-align:center':''}">${d.t}</h1><div class="bar" style="${h?'margin:44px auto 40px':''}"></div>
  <div class="sub" style="${h?'text-align:center;':''}font-size:${h?52:44}px">${d.fechas}<br>${d.vuelta}</div>${panel}`;
 if(h) return `<div class="p h">${arc(0)}${cuerpo}<img src="${L}clafemar_logo_sin_descriptor_blanco.svg" style="position:absolute;left:50%;margin-left:-110px;bottom:360px;height:62px"></div>`;
 return `<div class="p f">${arc(1)}${cuerpo}<div class="pie"><img src="${L}clafemar_logo_sin_descriptor_blanco.svg"><div class="desliza">${d.pie||''}</div></div></div>`;
}
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
 await p.goto(plantilla);
 const porMes={};
 for(const d of A){const h=d.formato==='historia';await p.setViewportSize({width:1080,height:h?1920:1350});
  await p.evaluate(src=>{document.getElementById('root').innerHTML=eval('('+src+')')},`(${pagina.toString()})(${JSON.stringify(d)})`);
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
  const mes=d.fecha.slice(0,7),dir=path.join(__dirname,'..',mes,'avisos');fs.mkdirSync(dir,{recursive:true});
  const f=`${d.fecha}_${d.id}.jpg`;
  if(d.arte_propio&&fs.existsSync(path.join(dir,f))) console.log(`imagen conservada: ${f} (se genera con ${d.arte_propio})`);
  else await p.screenshot({path:path.join(dir,f),type:'jpeg',quality:93});
  (porMes[mes]=porMes[mes]||[]).push(h?{fecha:d.fecha,hora:d.hora,id:d.id,tipo:'historia',imagen:`avisos/${f}`,texto:'',facebook:true,aprobado:false}
   :{fecha:d.fecha,hora:d.hora,id:d.id,imagen:`avisos/${f}`,texto:d.texto,facebook:true,aprobado:false});
  console.log('ok',d.id);}
 for(const [mes,items] of Object.entries(porMes)){const cf=path.join(__dirname,'..',mes,'calendario.json');
  const cal=fs.existsSync(cf)?JSON.parse(fs.readFileSync(cf,'utf8')):[];
  for(const it of items){const v=cal.find(x=>x.id===it.id);if(v){it.aprobado=v.aprobado;Object.assign(v,it);}else cal.push(it);}
  cal.sort((a,b)=>(a.fecha+(a.hora||'')).localeCompare(b.fecha+(b.hora||''))||a.id.localeCompare(b.id));
  fs.writeFileSync(cf,JSON.stringify(cal,null,1)+'\n');}
 await b.close();})();
