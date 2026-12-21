// Genera la plantilla «Calendario de vencimientos 2027» en PDF (carta) y JPG (para enviar por WhatsApp).
// Uso: node programados/enero/agenda/generar_agenda.js
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:816,height:1056},deviceScaleFactor:2});
 await p.goto('file://'+path.join(__dirname,'plantilla_agenda.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
 await p.pdf({path:path.join(__dirname,'Clafemar_calendario_de_vencimientos_2027.pdf'),format:'Letter',printBackground:true});
 await p.screenshot({path:path.join(__dirname,'Clafemar_calendario_de_vencimientos_2027.jpg'),type:'jpeg',quality:92});
 await b.close();console.log('ok');})();
