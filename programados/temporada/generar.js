// Historia del 31 de diciembre de 2026 con el logo 2027. Conserva nombre, texto, hora y aprobación.
// Las demás piezas de diciembre usan el logo normal.
// Uso: node programados/temporada/generar.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const D=path.join(__dirname,'..'),SAL=process.env.SALIDA||path.join(D,'2026-12','avisos');
const logo='data:image/svg+xml;base64,'+fs.readFileSync(path.join(__dirname,'logo_2027_blanco.svg')).toString('base64');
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
 await p.screenshot({path:path.join(SAL,`${d.fecha}_${d.id}.jpg`),type:'jpeg',quality:93});
 await b.close();})();
