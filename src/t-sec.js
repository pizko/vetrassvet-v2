await page.setViewportSize({width:1440,height:900});
await page.goto(BASE+'/', {waitUntil:'load'});
for (const id of ['about','services','diagnostics','principles']) {
  await page.evaluate(id=>document.getElementById(id).scrollIntoView({block:'start',behavior:'instant'}), id); await wait(1800);
  await shot('sec-'+id);
  out(id, JSON.stringify(await page.evaluate(id=>[...document.getElementById(id).querySelectorAll('img')].map(i=>[i.currentSrc.split('/').pop(),i.complete,i.naturalWidth, Math.round(i.getBoundingClientRect().width)]), id)));
}
