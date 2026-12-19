const pages = ['', 'surgery/','services/','price/','specialists/','review/','contacts/','promotions/','therapy/','diagnostics/','anesthesia/','narrow-specialists/','hospital/','prevention/','cardiology/','grooming/','preparation-for-analyzes/','preparation-for-ultrasound/','services/kastraciya/','services/kastraciya/sobaki/','services/konsultaciya-veterinarnogo-vracha/','services/stacionarnoe-lechenie-zhivotnih/','services/vakcinaciya-zhivotnih/','privacy-police/'];
const bad=[];
for (const w of [390, 768, 1280]) {
  await page.setViewportSize({width:w,height:844});
  for (const p of pages) {
    await page.goto(BASE+'/'+p, {waitUntil:'load'}); await page.evaluate(()=>document.fonts.ready);
    const r = await page.evaluate(()=>({sw:document.documentElement.scrollWidth, iw:innerWidth, broken:[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.loading!=='lazy').map(i=>i.src), links:[...document.querySelectorAll('a[href]')].map(a=>a.href).filter(h=>h.startsWith('https://preview.test'))}));
    if (r.sw>r.iw) bad.push([w,p,'overflow',r.sw]);
    if (r.broken.length) bad.push([w,p,'img',r.broken]);
    if (w===1280) for (const h of new Set(r.links)) { const u=new URL(h); if(!globalThis.__seen) globalThis.__seen=new Set(); globalThis.__seen.add(u.pathname); }
  }
}
const resp=[];
for (const pth of globalThis.__seen) { const res = await page.request.get('https://preview.test'+pth).catch(e=>null); if(!res||res.status()!==200) resp.push(pth+' '+(res&&res.status())); }
out('BAD', JSON.stringify(bad)); out('LINKS', globalThis.__seen.size, 'broken', JSON.stringify(resp));
