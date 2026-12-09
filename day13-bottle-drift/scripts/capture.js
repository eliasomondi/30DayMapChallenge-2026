const {chromium}=require('playwright');const http=require('http'),fs=require('fs'),path=require('path');
const dir='/home/claude/day13/cap', out='/home/claude/day13/frames';
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);const f=path.join(dir,u==='/'?'index.html':u);
 fs.readFile(f,(e,d)=>{if(e){r.statusCode=404;r.end();return;}r.setHeader('content-type',{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png','.jpg':'image/jpeg','.json':'application/json','.woff2':'font/woff2'}[path.extname(f)]||'application/octet-stream');r.end(d);});}).listen(8139);
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:864,height:1080}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('http://localhost:8139/'); await p.waitForFunction(()=>window._cap&&window._sim&&window._sim.map&&window._sim.map.loaded(),{timeout:120000});
 await p.evaluate(()=>{_cap.stop();document.fonts.ready;
   const r=document.createElement('div');r.id='rip';r.style.cssText='position:absolute;z-index:3;border:1.5px solid #fff;border-radius:50%;pointer-events:none;opacity:0';document.body.appendChild(r);
   window._rip=(lo,la,t)=>{const pt=_sim.map.project([lo,la]);const s=8+t*60;Object.assign(r.style,{left:(pt.x-s/2)+'px',top:(pt.y-s/2)+'px',width:s+'px',height:s+'px',opacity:String(Math.max(0,1-t))});};
   _sim.map.jumpTo({center:[52,-8],zoom:2.05});});
 await p.waitForTimeout(4000);
 let fi=0; const shot=async()=>{await p.screenshot({path:`${out}/f${String(fi++).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});};
 const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2;
 // 1. idle globe 1.2 s
 for(let i=0;i<24;i++){await p.evaluate(i=>_sim.map.jumpTo({center:[52+i*0.05,-8],zoom:2.05}),i);await p.waitForTimeout(30);await shot(); if(fi%20==0)console.log('frame',fi,new Date().toISOString());}
 // 2. Kenya drop with ripple, then drift; second drop off Java at frame 75
 const KEN=[40.9,-3.6], JAV=[112,-9.8];
 await p.evaluate(([lo,la])=>_cap.drop(lo,la),KEN);
 for(let i=0;i<165;i++){
   if(i===50) await p.evaluate(([lo,la])=>_cap.drop(lo,la),JAV);
   await p.evaluate(([i,K,J])=>{_sim.map.jumpTo({center:[53.2+i*0.07,-8],zoom:2.05});
     if(i<16)_rip(K[0],K[1],i/16); else if(i>=50&&i<66)_rip(J[0],J[1],(i-50)/16); else _rip(0,0,1);
     _cap.step(i<8?1:6);},[i,KEN,JAV]);
   await p.waitForTimeout(25); await shot(); if(fi%20==0)console.log('frame',fi,new Date().toISOString());}
 // hold 1 s
 for(let i=0;i<20;i++){await shot(); if(fi%20==0)console.log('frame',fi,new Date().toISOString());}
 // 3. switch to flat world, release 3,000 bottles
 await p.evaluate(()=>{_cap.clear();_cap.stop();document.getElementById('globe').click();_sim.map.jumpTo({center:[-170,8],zoom:0.82});});
 await p.waitForTimeout(3000);
 await p.evaluate(()=>_cap.swarm());
 for(let i=0;i<12;i++){await shot(); if(fi%20==0)console.log('frame',fi,new Date().toISOString());}
 for(let i=0;i<180;i++){await p.evaluate(()=>_cap.step(10)); await p.waitForTimeout(20); await shot(); if(fi%20==0)console.log('frame',fi,new Date().toISOString());}
 await p.evaluate(()=>_cap.step(10));
 for(let i=0;i<70;i++){await p.waitForTimeout(10);await shot(); if(fi%20==0)console.log('frame',fi,new Date().toISOString());}
 console.log('frames',fi); await b.close(); srv.close();
})();
