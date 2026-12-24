// Piezas con el logo 2027: historia del 31 de diciembre de 2026 y post del 1 de enero de 2027.
// Conserva nombres, textos, horas y aprobaciones. Las demás piezas usan el logo normal.
// Los otros generadores no tocan estas dos imágenes (marcadas con "arte_propio").
// Uso: node programados/temporada/generar.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=path.join(__dirname,'..'),R=path.join(D,'..'),SAL=process.env.SALIDA;
const svg=n=>'data:image/svg+xml;base64,'+fs.readFileSync(path.join(__dirname,n)).toString('base64');
const logo=svg('logo_2027_blanco.svg');
const listo=p=>p.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.join(D,'campana','plantilla.html'));
 const src=fs.readFileSync(path.join(D,'avisos','generar.js'),'utf8'),fn=src.slice(src.indexOf('function pagina('),src.indexOf('(async()=>'));
 const d=JSON.parse(fs.readFileSync(path.join(D,'avisos','avisos.json'),'utf8')).find(a=>a.fecha==='2026-12-31');
 await p.evaluate(s=>{document.getElementById('root').innerHTML=eval('('+s+')')},`(${fn.trim()})(${JSON.stringify(d)})`);
 await listo(p);
 await p.evaluate(logo=>{for(const im of document.querySelectorAll('img')){if(im.closest('.arcw')) continue;
   im.src=logo;im.style.cssText='position:absolute;left:50%;width:420px;height:auto;margin-left:-210px;bottom:342px';}
  const pn=[...document.querySelectorAll('.p.h>div')].pop();pn.style.marginTop='38px';pn.style.padding='28px 44px 30px';
  document.querySelector('.bar').style.margin='30px auto 26px';},logo);
 await listo(p);await p.waitForTimeout(150);
 await p.screenshot({path:path.join(SAL||path.join(D,'2026-12','avisos'),`${d.fecha}_${d.id}.jpg`),type:'jpeg',quality:93});
 // Post del 1 de enero: 2027 grande arriba y logo normal abajo
 await p.setViewportSize({width:1080,height:1350});await p.goto('file://'+path.join(R,'festivos','plantilla.html'));
 const n=JSON.parse(fs.readFileSync(path.join(R,'festivos','festivos.json'),'utf8')).find(f=>f.id==='ano-nuevo');
 await p.evaluate(d=>render(d),{categoria:n.categoria,fecha:'1 de enero',numero:'',titulo:n.titulo,mensaje:n.mensaje.replace('{anio}','2027')});
 await p.evaluate(src=>{const c=document.getElementById('post'),o=c.getBoundingClientRect();
  document.querySelectorAll('svg.deco > rect, svg.deco > circle').forEach(e=>{const r=e.getBoundingClientRect();
   if(r.right-o.left>70&&r.left-o.left<770&&r.bottom-o.top>165&&r.top-o.top<600)e.remove();});  // confeti que chocaría con el 2027
  const x=document.createElement('img');x.src=src;x.style.cssText='position:absolute;left:93px;top:182px;width:640px';c.appendChild(x);},svg('logo_2027_color.svg'));
 await listo(p);
 await (await p.$('#post')).screenshot({path:path.join(SAL||path.join(R,'publicaciones','2027'),'2027-01-01_ano-nuevo.jpg'),type:'jpeg',quality:92});
 await b.close();})();
