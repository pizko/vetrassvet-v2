await page.setViewportSize({width:1440,height:900});
const fails=[]; page.on('requestfailed', r=>fails.push(r.url())); page.on('response', r=>{ if(r.status()>=400) fails.push(r.status()+' '+r.url()); });
await page.goto(BASE+'/', {waitUntil:'load'});
await page.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,150));}});
await wait(2000);
out(JSON.stringify(await page.evaluate(()=>[...document.images].filter(i=>!i.naturalWidth).map(i=>[i.currentSrc||i.src,i.loading,i.complete]))));
out('FAILS', JSON.stringify(fails.slice(0,20)));
