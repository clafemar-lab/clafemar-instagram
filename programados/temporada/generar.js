// Versión de temporada de las piezas del 24 al 31 de diciembre de 2026:
// gorro navideño en el logo (24 al 30) y logo 2027 (31). Conserva nombres, textos, horas y aprobaciones.
// Uso: node programados/temporada/generar.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const R=path.join(__dirname,'..','..'),D=path.join(R,'programados');
const leer=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const svg=n=>'data:image/svg+xml;base64,'+fs.readFileSync(path.join(__dirname,n)).toString('base64');
const S={iso:svg('isotipo_gorro_blanco.svg'),blanco:svg('logo_gorro_blanco.svg'),color:svg('logo_gorro_color.svg'),n27:svg('logo_2027_blanco.svg')};
const listo=p=>p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))});
// Cambia los logos de la página (la marca de agua .arcw no se toca)
const vestir=(p,modo)=>p.evaluate(([S,modo])=>{
 for(const im of document.querySelectorAll('img')){
  if(im.closest('.arcw')) continue; const f=im.getAttribute('src');
  if(modo==='2027'){im.src=S.n27;im.style.cssText='position:absolute;left:50%;width:420px;height:auto;margin-left:-210px;bottom:342px';
   const pn=[...document.querySelectorAll('.p.h>div')].pop();pn.style.marginTop='38px';pn.style.padding='28px 44px 30px';
   document.querySelector('.bar').style.margin='30px auto 26px';continue;}
  if(f.includes('isotipo')){im.src=S.iso;im.style.width='400px';im.style.marginLeft='-200px';im.style.top='880px';}
  else if(f.includes('logo_color')){im.src=S.color;im.style.height='auto';im.style.width='420px';document.querySelector('.mensaje').style.marginBottom='128px';}
  else if(im.closest('.pie')){im.src=S.blanco;im.style.height='auto';im.style.width='290px';}
  else{im.src=S.blanco;im.style.height='auto';im.style.width='330px';im.style.marginLeft='-165px';im.style.bottom='350px';}
 }},[S,modo]);
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 const foto=async(f,modo,q=93)=>{await listo(p);if(modo) await vestir(p,modo);await listo(p);await p.waitForTimeout(150);
  fs.mkdirSync(path.dirname(f),{recursive:true});await p.screenshot({path:f,type:'jpeg',quality:q});console.log('ok',path.basename(f));};
 const SAL=process.env.SALIDA||R, sinCambio=!!process.env.ORIGINAL;const m=x=>sinCambio?null:x;
 // Historias del 24
 await p.goto('file://'+path.join(D,'campana','plantilla.html'));
 for(const h of leer(path.join(D,'campana','piezas.json')).historias.filter(h=>h.fecha==='2026-12-24')){
  await p.evaluate(d=>render({...d,h:1}),h);
  const f=`${h.fecha}_${h.orden}_${h.nombre.normalize('NFD').replace(/[^\w ]/g,'').trim().toLowerCase().replace(/ +/g,'-')}.jpg`;
  await foto(path.join(SAL,'programados/2026-12/historias',f),m('gorro'));}
 // Avisos del 24, 30 y 31 (misma función del generador de avisos)
 const src=fs.readFileSync(path.join(D,'avisos','generar.js'),'utf8');const fn=src.slice(src.indexOf('function pagina('),src.indexOf('(async()=>'));
 for(const d of leer(path.join(D,'avisos','avisos.json')).filter(a=>['2026-12-24','2026-12-30','2026-12-31'].includes(a.fecha))){
  await p.setViewportSize({width:1080,height:d.formato==='historia'?1920:1350});
  await p.evaluate(s=>{document.getElementById('root').innerHTML=eval('('+s+')')},`(${fn.trim()})(${JSON.stringify(d)})`);
  await foto(path.join(SAL,'programados/2026-12/avisos',`${d.fecha}_${d.id}.jpg`),m(d.fecha==='2026-12-31'?'2027':'gorro'));}
 // Post de Navidad
 await p.setViewportSize({width:1080,height:1350});await p.goto('file://'+path.join(R,'festivos','plantilla.html'));
 const n=leer(path.join(R,'festivos','festivos.json')).find(f=>f.id==='navidad');
 await p.evaluate(d=>render(d),{categoria:n.categoria,fecha:'25 de diciembre',numero:'',titulo:n.titulo,mensaje:n.mensaje});
 await foto(path.join(SAL,'publicaciones/2026/2026-12-25_navidad.jpg'),m('gorro'),92);
 await b.close();})();
