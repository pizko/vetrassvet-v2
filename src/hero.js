  /* ---------- HERO: рассвет из трёх фотокадров ---------- */
  const hero = document.querySelector('.hero');
  let heroP = RM ? .72 : 0, heroQ = 0;
  const SUN_END = .68; // доля прокрутки сцены на рассвет; дальше — вспышка и логотип
  if (hero) {
    const canvas = hero.querySelector('.hero__sky');
    const ctx = canvas.getContext('2d');
    const copy = hero.querySelector('.hero__copy');
    const phrase = hero.querySelector('.hero__phrase');
    const bar = hero.querySelector('.hero__progress');
    const wash = hero.querySelector('.hero__wash');
    const flash = hero.querySelector('.hero__flash');
    const brand = hero.querySelector('.hero__brand');
    const mark = hero.querySelector('.hero__mark');
    const line = hero.querySelector('.hero__line');
    const bname = hero.querySelector('.hero__name'), btag = hero.querySelector('.hero__tag');
    const bottom = hero.querySelector('.hero__bottom'), credit = hero.querySelector('.hero__credit');
    const portrait = () => innerWidth / innerHeight < .82;
    let mode = null, plates = [], sun = [.5, .6], focus = .5;
    let W = 0, Hh = 0, dpr = 1, fit = null, visible = true;
    function load() {
      const m = portrait() ? 'm' : 'd';
      if (m === mode) return;
      mode = m;
      const list = (m === 'm' ? canvas.dataset.framesM : canvas.dataset.frames).split(' ');
      sun = (m === 'm' ? canvas.dataset.sunM : canvas.dataset.sun).split(' ').map(Number);
      focus = m === 'm' ? Number(canvas.dataset.focusM || .5) : .5;
      plates = list.map((src, i) => { const im = new Image(); im.decoding = 'async'; if (i === 0) im.fetchPriority = 'high'; im.src = src; im.onload = () => { layout(); kick(); }; return im; });
    }
    function layout() {
      dpr = Math.min(devicePixelRatio || 1, 2);
      W = canvas.clientWidth; Hh = canvas.clientHeight;
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(Hh * dpr);
      const p0 = plates[0];
      if (!p0 || !p0.naturalWidth) { fit = null; return; }
      const ir = p0.naturalWidth / p0.naturalHeight, cr = W / Hh;
      let dw, dh, dy;
      if (cr > ir) { dw = W; dh = W / ir; } else { dh = Hh; dw = Hh * ir; }
      if (mode === 'm' && W / dw < .8) { dw = W / .8; dh = dw / ir; }   // телефон: шире кадр, небо достраиваем сверху
      let dx = W * .5 - dw * focus; dx = Math.min(0, Math.max(W - dw, dx));
      dy = dh < Hh ? Hh - dh : (Hh - dh) * (mode === 'm' ? .5 : .62);
      fit = { dx, dy, dw, dh, sx: dx + dw * sun[0], sy: dy + dh * sun[1] };
      hero.classList.add('is-ready');
    }
    function render() {
      if (!fit) return;
      const p = heroP;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.globalAlpha = 1;
      // медленный наезд камеры к точке восхода
      const zoom = 1 + .07 * ease(seg(p, 0, 1));
      ctx.save();
      ctx.translate(fit.sx, fit.sy); ctx.scale(zoom, zoom); ctx.translate(-fit.sx, -fit.sy);
      const a2 = ease(seg(p, .06, .5)), a3 = ease(seg(p, .5, .92));
      const draw = im => {
        ctx.drawImage(im, fit.dx, fit.dy, fit.dw, fit.dh);
        if (fit.dy > 0) ctx.drawImage(im, 0, 0, im.naturalWidth, 6, fit.dx, -Hh * .2, fit.dw, fit.dy + Hh * .2 + 1);
      };
      draw(plates[0]);
      if (a2 > 0 && plates[1].complete && plates[1].naturalWidth) { ctx.globalAlpha = a2; draw(plates[1]); }
      if (a3 > 0 && plates[2].complete && plates[2].naturalWidth) { ctx.globalAlpha = a3; draw(plates[2]); }
      ctx.restore(); ctx.globalAlpha = 1;
      if (copy) {
        const out = ease(seg(p, .84, .98));
        copy.style.opacity = (1 - out).toFixed(3);
        copy.style.transform = `translate3d(0,${(-60 * out).toFixed(1)}px,0)`;
      }
      if (phrase) {
        const a = seg(p, .58, .7) * (1 - seg(p, .86, .95));
        phrase.style.opacity = a.toFixed(3);
        phrase.style.transform = `translate3d(0,${(24 * (1 - seg(p, .58, .72))).toFixed(1)}px,0)`;
      }
      const q = heroQ;
      if (bar) bar.style.transform = `scaleX(${q.toFixed(4)})`;
      // вспышка из солнца заливает кадр светом
      const r0 = Math.min(W, Hh) * .03;
      const fUp = ease(seg(q, SUN_END - .04, SUN_END + .09));
      const fOut = ease(seg(q, SUN_END + .1, SUN_END + .17));
      if (flash) {
        flash.style.setProperty('--fx', `${fit.sx.toFixed(1)}px`);
        flash.style.setProperty('--fy', `${fit.sy.toFixed(1)}px`);
        flash.style.setProperty('--fr', `${(r0 * (1.2 + Math.pow(fUp, 2.2) * 60)).toFixed(1)}px`);
        flash.style.opacity = (Math.min(1, fUp * 1.4) * (1 - fOut)).toFixed(3);
      }
      if (wash) wash.style.opacity = seg(q, SUN_END + .08, SUN_END + .1).toFixed(3);
      const fadeUi = 1 - seg(q, SUN_END - .06, SUN_END + .02);
      if (bottom) bottom.style.opacity = fadeUi.toFixed(3);
      if (credit) credit.style.opacity = fadeUi.toFixed(3);
      // логотип и название
      if (brand) {
        const b0 = SUN_END + .1;
        const sIn = ease(seg(q, b0, b0 + .08)), nIn = ease(seg(q, b0 + .03, b0 + .12)), tIn = ease(seg(q, b0 + .07, b0 + .15));
        brand.style.opacity = seg(q, b0 - .01, b0 + .01).toFixed(3);
        if (mark) { mark.style.transform = `translateY(${lerp(30, 0, sIn).toFixed(2)}px) scale(${lerp(.9, 1, sIn).toFixed(3)})`; mark.style.opacity = sIn.toFixed(3); }
        if (bname) { bname.style.opacity = nIn.toFixed(3); bname.style.letterSpacing = `${lerp(.12, -.05, nIn).toFixed(3)}em`; bname.style.filter = `blur(${lerp(8, 0, nIn).toFixed(2)}px)`; }
        if (line) line.style.transform = `scaleX(${ease(seg(q, b0 + .06, b0 + .14)).toFixed(3)})`;
        if (btag) { btag.style.opacity = tIn.toFixed(3); btag.style.transform = `translateY(${lerp(12, 0, tIn).toFixed(1)}px)`; }
      }
      const isLit = q > SUN_END + .045;
      if (isLit !== hero.classList.contains('is-lit')) { hero.classList.toggle('is-lit', isLit); onHeader(); }
    }
    const progress = () => {
      if (RM) return;
      const r = hero.getBoundingClientRect();
      heroQ = clamp(-r.top / Math.max(1, hero.offsetHeight - innerHeight));
      heroP = clamp(heroQ / SUN_END);
    };
    let raf = 0, lastQ = -1;
    const loop = () => {
      raf = 0;
      if (!visible) return;
      progress();
      if (heroQ !== lastQ) { lastQ = heroQ; render(); }
    };
    const kick = () => { lastQ = -1; if (!raf && visible) raf = requestAnimationFrame(loop); };
    addEventListener('scroll', () => { if (!raf && visible) raf = requestAnimationFrame(loop); }, { passive: true });
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; kick(); }).observe(hero);
    let rz; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { load(); layout(); kick(); }, 120); });
    load(); layout(); kick();
    window.__hero = { get p() { return heroP; }, get q() { return heroQ; }, sun: () => fit };
  }

