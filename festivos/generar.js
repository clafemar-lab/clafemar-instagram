// Genera las imágenes y textos de los posts festivos de un año.
// Lo ya corregido no se pisa: conserva los textos del calendario existente (con --textos los rehace)
// y no toca las imágenes marcadas con "arte_propio" para ese año en festivos.json.
// Uso: node festivos/generar.js 2027  -> crea publicaciones/2027/*.jpg y publicaciones/2027/calendario.json
const fs=require('fs'), path=require('path'), {chromium}=require('playwright');
const anio=parseInt(process.argv[2]||new Date().getFullYear(),10);
const dir=__dirname, out=path.join(dir,'..','publicaciones',String(anio)); fs.mkdirSync(out,{recursive:true});
const MESES=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'];
function pascua(y){const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mes=Math.floor((h+l-7*m+114)/31),dia=((h+l-7*m+114)%31)+1;return new Date(Date.UTC(y,mes-1,dia));}
const fill=(s,v)=>s.replace(/\{anio\}/g,v.anio).replace(/\{n\}/g,v.n);
(async()=>{
  const fest=JSON.parse(fs.readFileSync(path.join(dir,'festivos.json'),'utf8'));
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
  await p.goto('file://'+path.join(dir,'plantilla.html')); await p.evaluate(()=>document.fonts.ready);
  const cf=path.join(out,'calendario.json'), previo=fs.existsSync(cf)&&!process.argv.includes('--textos')?JSON.parse(fs.readFileSync(cf,'utf8')):[];
  const cal=[];
  for(const f of fest){
    let fecha;
    if(f.fechas&&f.fechas[anio]){const [y,m,dd]=f.fechas[anio].split('-').map(Number);fecha=new Date(Date.UTC(y,m-1,dd));}
    else if(/^primer-(domingo|lunes)-/.test(f.regla)){const [,dn,mn]=f.regla.split('-');const wd={domingo:0,lunes:1}[dn];fecha=new Date(Date.UTC(anio,MESES.indexOf(mn),1));while(fecha.getUTCDay()!==wd)fecha=new Date(fecha.getTime()+864e5);}
    else if(f.regla){const e=pascua(anio),off=parseInt(f.regla.replace('pascua',''),10);fecha=new Date(e.getTime()+off*864e5);}
    else fecha=new Date(Date.UTC(anio,f.mes-1,f.dia));
    const n=f.desde?anio-f.desde:null, v={anio,n};
    const datos={categoria:f.categoria,fecha:`${fecha.getUTCDate()} de ${MESES[fecha.getUTCMonth()]}`,numero:n?String(n):'',titulo:fill(f.titulo,v),mensaje:fill(f.mensaje,v)};
    await p.evaluate(d=>render(d),datos); await p.evaluate(()=>Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>i.onload=r))));
    await p.evaluate(()=>document.fonts.ready);
    const iso=fecha.toISOString().slice(0,10), archivo=`${iso}_${f.id}.jpg`;
    const propio=f.arte_propio&&f.arte_propio[anio];
    if(propio&&fs.existsSync(path.join(out,archivo))) console.log(`imagen conservada: ${archivo} (se genera con ${propio})`);
    else await (await p.$('#post')).screenshot({path:path.join(out,archivo),type:'jpeg',quality:92});
    const texto=fill(f.caption,v)+'\n\n'+f.hashtags, viejo=previo.find(x=>x.id===f.id&&x.fecha===iso);
    if(viejo&&viejo.texto!==texto) console.log(`texto conservado: ${iso} ${f.id}`);
    cal.push({...viejo,fecha:iso,id:f.id,categoria:f.categoria,imagen:archivo,texto:viejo?viejo.texto:texto});
  }
  await b.close();
  cal.sort((a,b)=>a.fecha.localeCompare(b.fecha));
  fs.writeFileSync(path.join(out,'calendario.json'),JSON.stringify(cal,null,1));
  fs.writeFileSync(path.join(out,'textos.txt'),cal.map(c=>`=== ${c.fecha} · ${c.id} ===\n${c.texto}\n`).join('\n'));
  console.log(`${cal.length} posts generados en ${out}`);
})();
