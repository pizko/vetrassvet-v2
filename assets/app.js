/* ВетРассВет — рассвет по прокрутке и интерактив. Без зависимостей. */
(() => {
  const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const seg = (p, a, b) => clamp((p - a) / (b - a));
  const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (c1, c2, t) => c1.map((v, i) => Math.round(lerp(v, c2[i], t)));
  const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

  /* ---------- header & menu ---------- */
  const hdr = document.querySelector('.hdr');
  const lightZones = [...document.querySelectorAll('[data-light]')];
  const onHeader = () => {
    const y = scrollY;
    hdr && hdr.classList.toggle('is-compact', y > 40);
    if (hdr) {
      const probe = 40;
      const lit = document.querySelector('.hero.is-lit');
      const light = (lit && lit.getBoundingClientRect().bottom > probe) || lightZones.some(el => { const r = el.getBoundingClientRect(); return r.top <= probe && r.bottom > probe; });
      hdr.classList.toggle('is-light', light);
    }
  };
  const burger = document.querySelector('.burger');
  if (burger) {
    burger.addEventListener('click', () => {
      const open = document.body.classList.toggle('menu-open');
      burger.setAttribute('aria-expanded', open);
    });
    document.querySelectorAll('.mmenu a').forEach(a => a.addEventListener('click', () => {
      document.body.classList.remove('menu-open'); burger.setAttribute('aria-expanded', 'false');
    }));
    addEventListener('keydown', e => { if (e.key === 'Escape' && document.body.classList.contains('menu-open')) burger.click(); });
  }

  /* ---------- reveal on view ---------- */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  document.querySelectorAll('[data-reveal]').forEach(el => io.observe(el));

  /* ---------- magnetic buttons ---------- */
  if (!RM && matchMedia('(hover:hover) and (pointer:fine)').matches) {
    document.querySelectorAll('[data-magnetic]').forEach(b => {
      b.addEventListener('pointermove', e => {
        const r = b.getBoundingClientRect();
        b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .18}px,${(e.clientY - r.top - r.height / 2) * .28}px)`;
      });
      b.addEventListener('pointerleave', () => { b.style.transform = ''; });
    });
  }

  /* ---------- HERO: рассвет из трёх фотокадров ---------- */
  const hero = document.querySelector('.hero');
  let heroP = RM ? .72 : 0, heroQ = 0;
  const SUN_END = .68; // доля прокрутки сцены на рассвет; дальше — вспышка и логотип
  if (hero) {
    const wrap = hero.querySelector('.hero__frames');
    const pin = hero.querySelector('.hero__pin');
    const f2 = wrap.querySelector('.f2'), f3 = wrap.querySelector('.f3');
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
    const mq = matchMedia('(max-aspect-ratio: 82/100)');
    let fit = { sx: 0, sy: 0, diag: 1000 }, visible = true, top0 = 0, total = 1, lastW = 0;
    const set = (el, k, v) => { if (el && el.__s !== undefined && el.__s[k] === v) return; if (el) { (el.__s = el.__s || {})[k] = v; el.style[k] = v; } };
    function layout() {
      const W = pin.clientWidth, H = pin.clientHeight, m = mq.matches;
      const ir = Number(m ? wrap.dataset.ratioM : wrap.dataset.ratio);
      const [sx, sy] = (m ? wrap.dataset.sunM : wrap.dataset.sun).split(' ').map(Number);
      let dw, dh, dx, dy;
      if (m) { dw = W * 1.25; dh = dw / ir; dx = -W * .1625; dy = H - dh; }   // телефон: кадр шире экрана, небо сверху — цветом
      else { if (W / H > ir) { dw = W; dh = W / ir; } else { dh = H; dw = H * ir; } dx = (W - dw) * .5; dy = (H - dh) * .62; }
      fit = { sx: dx + dw * sx, sy: dy + dh * sy, diag: Math.hypot(W, H) };
      wrap.style.transformOrigin = `${fit.sx.toFixed(1)}px ${fit.sy.toFixed(1)}px`;
      if (flash) { flash.style.left = fit.sx.toFixed(1) + 'px'; flash.style.top = fit.sy.toFixed(1) + 'px'; }
      top0 = hero.getBoundingClientRect().top + scrollY;
      total = Math.max(1, hero.offsetHeight - H);
      lastW = W;
    }
    function render() {
      const p = heroP, q = heroQ;
      set(wrap, 'transform', `scale(${(1 + .07 * ease(seg(p, 0, 1))).toFixed(4)})`);
      set(f2, 'opacity', ease(seg(p, .06, .5)).toFixed(3));
      set(f3, 'opacity', ease(seg(p, .5, .92)).toFixed(3));
      if (copy) { const out = ease(seg(p, .84, .98)); set(copy, 'opacity', (1 - out).toFixed(3)); set(copy, 'transform', `translate3d(0,${(-60 * out).toFixed(1)}px,0)`); }
      if (phrase) { set(phrase, 'opacity', (seg(p, .58, .7) * (1 - seg(p, .86, .95))).toFixed(3)); set(phrase, 'transform', `translate3d(0,${(24 * (1 - seg(p, .58, .72))).toFixed(1)}px,0)`); }
      if (bar) set(bar, 'transform', `scaleX(${q.toFixed(4)})`);
      const fUp = ease(seg(q, SUN_END - .04, SUN_END + .09)), fOut = ease(seg(q, SUN_END + .1, SUN_END + .17));
      if (flash) {
        const k = .12 + Math.pow(fUp, 2.2) * (fit.diag / 34);   // элемент 200px, сплошной белый центр ~35px
        set(flash, 'transform', `translate3d(-50%,-50%,0) scale(${k.toFixed(3)})`);
        set(flash, 'opacity', (Math.min(1, fUp * 1.4) * (1 - fOut)).toFixed(3));
      }
      if (wash) set(wash, 'opacity', seg(q, SUN_END + .08, SUN_END + .1).toFixed(3));
      const fadeUi = (1 - seg(q, SUN_END - .06, SUN_END + .02)).toFixed(3);
      set(bottom, 'opacity', fadeUi); set(credit, 'opacity', fadeUi);
      if (brand) {
        const b0 = SUN_END + .1;
        const sIn = ease(seg(q, b0, b0 + .08)), nIn = ease(seg(q, b0 + .03, b0 + .12)), tIn = ease(seg(q, b0 + .07, b0 + .15));
        set(brand, 'opacity', seg(q, b0 - .01, b0 + .01).toFixed(3));
        set(mark, 'transform', `translate3d(0,${lerp(30, 0, sIn).toFixed(1)}px,0) scale(${lerp(.9, 1, sIn).toFixed(3)})`); set(mark, 'opacity', sIn.toFixed(3));
        set(bname, 'opacity', nIn.toFixed(3)); set(bname, 'transform', `translate3d(0,${lerp(18, 0, nIn).toFixed(1)}px,0) scale(${lerp(1.06, 1, nIn).toFixed(3)})`);
        set(line, 'transform', `scaleX(${ease(seg(q, b0 + .06, b0 + .14)).toFixed(3)})`);
        set(btag, 'opacity', tIn.toFixed(3)); set(btag, 'transform', `translate3d(0,${lerp(12, 0, tIn).toFixed(1)}px,0)`);
      }
      const isLit = q > SUN_END + .045;
      if (isLit !== hero.classList.contains('is-lit')) { hero.classList.toggle('is-lit', isLit); onHeader(); }
    }
    const progress = () => {
      if (RM) return;
      heroQ = clamp((scrollY - top0) / total);
      heroP = clamp(heroQ / SUN_END);
    };
    let raf = 0, lastQ = -1;
    const loop = () => { raf = 0; if (!visible) return; progress(); if (heroQ !== lastQ) { lastQ = heroQ; render(); } };
    const kick = () => { lastQ = -1; if (!raf) raf = requestAnimationFrame(loop); };
    addEventListener('scroll', () => { if (!raf && visible) raf = requestAnimationFrame(loop); }, { passive: true });
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; kick(); }).observe(hero);
    // на телефоне при прокрутке меняется высота адресной строки — пересчёт только при смене ширины
    let rz; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (pin.clientWidth !== lastW || !mq.matches) { layout(); kick(); } }, 150); });
    mq.addEventListener('change', () => { layout(); kick(); });
    addEventListener('load', () => { layout(); kick(); });
    layout(); kick();
    window.__hero = { get p() { return heroP; }, get q() { return heroQ; }, sun: () => fit };
  }

  /* ---------- services gallery ---------- */
  const svc = document.querySelector('.svc');
  if (svc) {
    const items = [...svc.querySelectorAll('.svc__item')];
    const imgs = [...svc.querySelectorAll('.svc__stage img')];
    const cap = svc.querySelector('.svc__cap');
    const tones = ['#06190F', '#08201A', '#0B2E1E', '#0A2419', '#0C2A20', '#071C14'];
    const set = i => {
      items.forEach((it, k) => { it.classList.toggle('is-active', k === i); it.querySelector('.svc__btn').setAttribute('aria-expanded', k === i); });
      imgs.forEach((im, k) => im.classList.toggle('on', k === i));
      if (cap) cap.textContent = imgs[i] ? imgs[i].alt : '';
      svc.style.background = tones[i % tones.length];
    };
    items.forEach((it, i) => {
      const b = it.querySelector('.svc__btn');
      b.addEventListener('click', () => set(i));
      if (matchMedia('(hover:hover)').matches) b.addEventListener('mouseenter', () => set(i));
    });
    set(0);
  }

  /* ---------- diagnostics scan beam ---------- */
  const dx = document.querySelector('.dx__media');
  if (dx && !RM) {
    const scan = dx.querySelector('.scan'), beam = dx.querySelector('.beam');
    const tick = () => {
      const r = dx.getBoundingClientRect();
      const k = clamp((innerHeight - r.top) / (innerHeight + r.height) * 1.5 - .2);
      scan.style.clipPath = `inset(0 0 ${(100 - k * 100).toFixed(2)}% 0)`;
      beam.style.top = `${(k * 100).toFixed(2)}%`;
      beam.style.opacity = k > .01 && k < .99 ? .9 : 0;
    };
    addEventListener('scroll', tick, { passive: true }); tick();
  } else if (dx) { dx.querySelector('.scan').style.clipPath = 'none'; dx.querySelector('.beam').hidden = true; }

  /* ---------- team carousel ---------- */
  const track = document.querySelector('.team__track');
  if (track) {
    const step = () => track.querySelector('.tcard').getBoundingClientRect().width + 24;
    document.querySelector('[data-team=prev]')?.addEventListener('click', () => track.scrollBy({ left: -step(), behavior: RM ? 'auto' : 'smooth' }));
    document.querySelector('[data-team=next]')?.addEventListener('click', () => track.scrollBy({ left: step(), behavior: RM ? 'auto' : 'smooth' }));
    track.addEventListener('keydown', e => { if (e.key === 'ArrowRight') track.scrollBy({ left: step() }); if (e.key === 'ArrowLeft') track.scrollBy({ left: -step() }); });
    let down = false, sx = 0, sl = 0;
    track.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; down = true; sx = e.clientX; sl = track.scrollLeft; track.style.scrollSnapType = 'none'; });
    addEventListener('pointerup', () => { if (down) { down = false; track.style.scrollSnapType = ''; } });
    track.addEventListener('pointermove', e => { if (down) track.scrollLeft = sl - (e.clientX - sx); });
  }

  /* ---------- eye ---------- */
  const eye = document.querySelector('.eye');
  if (eye) {
    const img = eye.querySelector('.eye__img'), lines = [...eye.querySelectorAll('.eye__q span')];
    const tick = () => {
      const r = eye.getBoundingClientRect();
      const p = clamp(-r.top / Math.max(1, eye.offsetHeight - innerHeight));
      if (!RM && img) {
        img.style.transform = `scale(${(1.02 + .32 * ease(p)).toFixed(4)})`;
        img.style.filter = `brightness(${(.55 + .45 * seg(p, 0, .7)).toFixed(3)})`;
      }
      lines.forEach((l, i) => l.classList.toggle('on', RM || p > .22 + i * .2));
    };
    addEventListener('scroll', tick, { passive: true }); tick();
  }

  /* ---------- lazy map ---------- */
  document.querySelectorAll('[data-map]').forEach(b => b.addEventListener('click', () => {
    const f = document.createElement('iframe');
    f.src = b.dataset.map; f.title = 'Карта: ветеринарная клиника «ВетРассВет»'; f.loading = 'lazy'; f.allowFullscreen = true;
    b.replaceWith(f);
  }));

  /* ---------- price list ---------- */
  const pl = document.querySelector('[data-pricelist]');
  if (pl) {
    const input = document.querySelector('#q'), chips = [...document.querySelectorAll('.chip')], count = document.querySelector('.pl__count');
    const groups = [...pl.querySelectorAll('.pgroup')], empty = pl.querySelector('.pl__empty');
    const norm = s => s.toLowerCase().replace(/ё/g, 'е');
    let cat = 'all';
    const apply = () => {
      const q = norm(input.value.trim()); let n = 0;
      groups.forEach(g => {
        const inCat = cat === 'all' || g.dataset.cat === cat; let gn = 0;
        let sub = null, subN = 0;
        const closeSub = () => { if (sub) sub.hidden = subN === 0; };
        g.querySelectorAll('tbody tr').forEach(tr => {
          if (tr.classList.contains('sub')) { closeSub(); sub = tr; subN = 0; return; }
          const ok = inCat && (!q || norm(tr.textContent + ' ' + (tr.dataset.pre || '')).includes(q) || norm(g.dataset.title).includes(q));
          tr.hidden = !ok; if (ok) { gn++; subN++; }
        });
        closeSub();
        g.hidden = gn === 0; n += gn;
      });
      count.textContent = `Найдено позиций: ${n}`;
      empty.hidden = n !== 0;
    };
    input.addEventListener('input', apply);
    chips.forEach(c => c.addEventListener('click', () => { cat = c.dataset.cat; chips.forEach(x => x.setAttribute('aria-pressed', x === c)); apply(); }));
    const qs = new URLSearchParams(location.search).get('q'); if (qs) input.value = qs;
    apply();
  }

  addEventListener('scroll', onHeader, { passive: true }); onHeader();
})();
