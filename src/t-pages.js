const pages = ['surgery/','services/','price/','specialists/','review/','contacts/','services/kastraciya/sobaki/','promotions/'];
for (const [w,h] of [[1440,900],[390,844]]) {
  await page.setViewportSize({width:w,height:h});
  for (const p of pages) {
    await page.goto(BASE+'/'+p, {waitUntil:'load'}); await page.evaluate(()=>document.fonts.ready); await wait(900);
    const ov = await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth ? [...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,5).map(e=>e.tagName+'.'+e.className) : 'ok');
    out(w, p, JSON.stringify(ov));
    const n = p.replace(/\//g,'_');
    await shot(`p-${w}-${n}top`);
    await page.evaluate(()=>scrollTo(0, innerHeight*1.1)); await wait(900); await shot(`p-${w}-${n}2`);
  }
  if (w===390) {
    await page.goto(BASE+'/', {waitUntil:'load'}); await wait(1500);
    const H = await page.evaluate(()=>{const h=document.querySelector('.hero');return h.offsetHeight-innerHeight;});
    for (const q of [0,.55,.66,.9]) { await page.evaluate(y=>scrollTo(0,y), Math.round(H*q)); await wait(700); await shot(`m-hero-q${q}`); }
    await page.click('.burger'); await wait(800); await shot('m-menu');
  }
}
