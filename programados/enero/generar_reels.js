// Genera los reels de la campaña «Enero en orden» (MP4 1080×1920, 30 fps, sin audio: la música se elige en Instagram).
// Uso: node programados/enero/generar_reels.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process'),os=require('os');
const reels=JSON.parse(fs.readFileSync(path.join(__dirname,'reels.json'),'utf8'));
const out=path.join(__dirname,'..','2027-01','reels');fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.join(__dirname,'..','campana','reel.html'));await p.evaluate(()=>document.fonts.ready);
 for(const r of reels){const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'reel-'));await p.evaluate(r=>{R=r;document.getElementById('e').dataset.k='';},r);
  const fps=30;for(let i=0;i<r.dur*fps;i++){await p.evaluate(t=>frame(t),i/fps);await p.screenshot({path:path.join(tmp,`f${String(i).padStart(4,'0')}.jpg`),type:'jpeg',quality:92});}
  await p.evaluate(()=>frame(1.6));await p.screenshot({path:path.join(out,`${r.fecha}_${r.id}_portada.jpg`),type:'jpeg',quality:93});
  execFileSync('ffmpeg',['-y','-loglevel','error','-framerate',String(fps),'-i',path.join(tmp,'f%04d.jpg'),'-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-crf','18','-movflags','+faststart',path.join(out,`${r.fecha}_${r.id}.mp4`)]);
  fs.rmSync(tmp,{recursive:true,force:true});console.log('ok',r.id);}
 await b.close();})();
