for (const [w,h] of [[1440,900],[390,844]]) {
  await page.setViewportSize({width:w,height:h});
  await page.goto(BASE+'/', {waitUntil:'load'}); await page.evaluate(()=>document.fonts.ready); await wait(1500);
  out(w, 'overflow', JSON.stringify(await page.evaluate(()=>[innerWidth,document.documentElement.scrollWidth])));
  const H = await page.evaluate(()=>{const h=document.querySelector('.hero');return h.offsetHeight-innerHeight;});
  for (const q of [0, .3, .55, .68, .74, .9]) {
    await page.evaluate(y=>scrollTo(0,y), Math.round(H*q)); await wait(700);
    await shot(`home-${w}-q${q}`);
  }
  await page.evaluate(async()=>{document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');for(let y=0;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,60));}});
  await wait(1200);
  await shot(`home-${w}-full`, {fullPage:true, quality:50});
}
