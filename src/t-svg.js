await page.setViewportSize({width:300,height:380});
await page.goto(BASE+'/_t.html'); await wait(300); await shot('svgtest');
