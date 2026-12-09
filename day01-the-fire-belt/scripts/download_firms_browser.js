// Day 1 download step, run in a browser tab on firms.modaps.eosdis.nasa.gov (the cloud workspace could not reach FIRMS).
// Fetches VIIRS_SNPP_SP for all of 2025 in 5-day chunks over the Africa bounding box and saves each chunk as a CSV.
// Set MAP_KEY before running. Keeps: latitude, longitude, acq_date, acq_time, confidence, frp, daynight, type.
window.FJ = {done:[], failed:[], rows:{}, status:'running', log:[]};
(async () => {
  const K = 'YOUR_MAP_KEY';
  const sleep = ms => new Promise(r=>setTimeout(r,ms));
  const start = new Date(Date.UTC(2025,0,1)), end = new Date(Date.UTC(2025,11,31));
  let i = 0;
  for (let d=new Date(start); d<=end; d=new Date(d.getTime()+5*864e5), i++) {
    const ds = d.toISOString().slice(0,10);
    const range = Math.min(5, Math.round((end-d)/864e5)+1);
    if (i % 15 === 0) {  // respect 5,000 transactions / 10 min
      for (let k=0;k<20;k++){ try{ const s=await fetch('/mapserver/mapkey_status/?MAP_KEY='+K).then(r=>r.json()); FJ.log.push(ds+' tx='+s.current_transactions); if (s.current_transactions<4000) break; }catch(e){} await sleep(30000); }
    }
    let ok = false;
    for (let a=0; a<4 && !ok; a++) {
      try {
        const t = await fetch(`/api/area/csv/${K}/VIIRS_SNPP_SP/-20,-36,52,38/${range}/${ds}`).then(r=>r.text());
        if (t.startsWith('latitude,longitude')) {
          const L = t.trim().split('\n');
          const out = ['latitude,longitude,acq_date,acq_time,confidence,frp,daynight,type'];
          for (let j=1;j<L.length;j++){ const c=L[j].split(','); out.push([c[0],c[1],c[5],c[6],c[9],c[12],c[13],c[14]].join(',')); }
          const el=document.createElement('a'); el.href=URL.createObjectURL(new Blob([out.join('\n')+'\n'],{type:'text/csv'}));
          el.download=`firms2025_${ds}_${range}d.csv`; document.body.appendChild(el); el.click(); el.remove();
          FJ.rows[ds]=L.length-1; FJ.done.push(ds); ok=true;
        } else { FJ.log.push(ds+' bad:'+t.slice(0,80)); await sleep(5000*(a+1)); }
      } catch(e) { FJ.log.push(ds+' err:'+e); await sleep(5000*(a+1)); }
    }
    if (!ok) FJ.failed.push(ds);
    await sleep(5000);
  }
  FJ.status = 'finished';
})();
