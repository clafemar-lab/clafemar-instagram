// Genera las imágenes de los posts programados de un mes.
// Uso: node programados/generar.js 2027-01
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const mes=process.argv[2]; if(!/^\d{4}-\d{2}$/.test(mes||'')){console.error('Uso: node programados/generar.js AAAA-MM');process.exit(1);}
const dir=path.join(__dirname,mes), posts=JSON.parse(fs.readFileSync(path.join(dir,'calendario.json'),'utf8'));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});
 await p.goto('file://'+path.join(__dirname,'plantilla.html'));
 for(const d of posts){await p.evaluate(d=>render(d),d);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
  await p.screenshot({path:path.join(dir,d.imagen),type:'jpeg',quality:92});console.log('ok',d.imagen);}
 await b.close();})();
