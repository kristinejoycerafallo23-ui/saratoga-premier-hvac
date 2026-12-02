
/* Mobile menu */
(function(){
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('mnav');
  if (!btn || !nav) return;
  function set(open){ btn.setAttribute('aria-expanded', open ? 'true' : 'false'); btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); nav.hidden = !open; }
  btn.addEventListener('click', function(){ set(nav.hidden); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !nav.hidden) { set(false); btn.focus(); } });
  document.addEventListener('click', function(e){ if (!nav.hidden && !nav.contains(e.target) && !btn.contains(e.target)) set(false); });
  window.addEventListener('resize', function(){ if (innerWidth > 1240 && !nav.hidden) set(false); });
})();

/* Weather across the whole page: window.SPWeather('snow' | 'sun' | 'off') */
(function(){
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cv = null, ctx = null, sun = null, flakes = [], sprites = [], raf = 0, mode = 'off', W = 0, H = 0, dpr = 1, last = 0, wind = 0;

  // Flake colours: white, brand blue, gold, and clear (outline only)
  var COLS = [{f:'255,255,255', sh:'rgba(40,70,100,.55)'}, {f:'120,170,215', sh:'rgba(30,70,110,.35)'}, {f:'240,196,70', sh:'rgba(120,90,20,.35)'}, {f:'255,255,255', sh:'rgba(40,70,100,.5)', clear:true}];
  var rects = [], rectT = 0;
  function sprite(r, crystal, col){
    var pad = 6, s = Math.ceil((r + pad) * 2), c = document.createElement('canvas'); c.width = c.height = s * 2;
    var g = c.getContext('2d'); g.scale(2, 2); g.translate(s / 2, s / 2);
    g.shadowColor = col.sh; g.shadowBlur = crystal ? 2 : 3;
    if (crystal) {
      g.strokeStyle = 'rgba(' + col.f + ',.95)'; g.lineWidth = Math.max(.9, r / 6); g.lineCap = 'round';
      for (var i = 0; i < 6; i++) {
        g.save(); g.rotate(i * Math.PI / 3);
        g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -r);
        g.moveTo(0, -r * .45); g.lineTo(-r * .28, -r * .68); g.moveTo(0, -r * .45); g.lineTo(r * .28, -r * .68);
        g.moveTo(0, -r * .72); g.lineTo(-r * .18, -r * .88); g.moveTo(0, -r * .72); g.lineTo(r * .18, -r * .88);
        g.stroke(); g.restore();
      }
      g.beginPath(); g.arc(0, 0, r * .16, 0, 7); g.fillStyle = 'rgb(' + col.f + ')'; g.fill();
    } else if (col.clear) {
      g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 1.1; g.fillStyle = 'rgba(255,255,255,.18)';
      g.beginPath(); g.arc(0, 0, r * .8, 0, 7); g.fill(); g.stroke();
    } else {
      var gr = g.createRadialGradient(0, 0, 0, 0, 0, r);
      gr.addColorStop(0, 'rgba(' + col.f + ',1)'); gr.addColorStop(.55, 'rgba(' + col.f + ',.85)'); gr.addColorStop(1, 'rgba(' + col.f + ',0)');
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
    }
    return {c: c, s: s, cr: crystal};
  }
  function setup(){
    cv = document.createElement('canvas'); cv.id = 'wx'; cv.setAttribute('aria-hidden', 'true'); document.body.appendChild(cv);
    ctx = cv.getContext('2d');
    sun = document.createElement('div'); sun.className = 'wx-sun'; sun.setAttribute('aria-hidden', 'true');
    sun.innerHTML = '<div class="bloom"></div><div class="rays"></div><div class="rays b"></div><div class="disc"></div><i class="flare f1"></i><i class="flare f2"></i><i class="flare f3"></i>';
    document.body.appendChild(sun);
    sprites = COLS.map(function(col){ return [sprite(2.8, false, col), sprite(4.4, false, col), sprite(6.2, false, col), sprite(9, true, col), sprite(13, true, col)]; });
    resize(); addEventListener('resize', resize);
    document.addEventListener('visibilitychange', function(){ if (!document.hidden && mode === 'snow') loop(); });
  }
  // Text, buttons and labels that flakes must never cover
  var TXT = 'h1,h2,h3,h4,p,li,small,.btn,.eyebrow,header.top,.mbar,.hs-tag,.hs-k,#scene .call,#scene text,.hl,label,.hero-note';
  function measure(){
    rects = [];
    var els = document.querySelectorAll(TXT);
    for (var i = 0; i < els.length; i++) {
      var r = els[i].getBoundingClientRect();
      if (r.bottom < -20 || r.top > H + 20 || r.width === 0) continue;
      if (els[i].tagName === 'P' || els[i].tagName === 'LI' || /^H\d$/.test(els[i].tagName)) {
        // use the text's own line boxes, not the full block width
        var rg = document.createRange(); rg.selectNodeContents(els[i]);
        var cr = rg.getClientRects();
        for (var j = 0; j < cr.length; j++) if (cr[j].width) rects.push([cr[j].left - 8, cr[j].top - 6, cr[j].right + 8, cr[j].bottom + 6]);
      } else rects.push([r.left - 8, r.top - 6, r.right + 8, r.bottom + 6]);
    }
  }
  function blocked(x, y, d){
    for (var i = 0; i < rects.length; i++) { var r = rects[i]; if (x > r[0] - d && x < r[2] + d && y > r[1] - d && y < r[3] + d) return true; }
    return false;
  }
  function resize(){
    dpr = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.round(Math.min(170, Math.max(50, W * H / 7000)));
    while (flakes.length < n) flakes.push(make(true)); flakes.length = n;
    rectT = 0;
  }
  function make(any){
    var z = Math.pow(Math.random(), 1.7), big = z > .82, k = Math.random(), set = sprites[k < .4 ? 0 : k < .62 ? 1 : k < .82 ? 2 : 3];
    return {x: Math.random() * W, y: any ? Math.random() * H : -20, z: z,
      sp: big ? set[3 + (Math.random() < .5 ? 0 : 1)] : set[z < .3 ? 0 : z < .6 ? 1 : 2],
      v: 22 + z * 75, a: .45 + z * .55, ph: Math.random() * 6.28, f: .4 + Math.random() * .9, rot: Math.random() * 6.28, vr: (Math.random() - .5) * .8, vis: 1};
  }
  addEventListener('scroll', function(){ rectT = 0; }, {passive: true});
  function loop(){
    cancelAnimationFrame(raf); last = 0;
    raf = requestAnimationFrame(function step(t){
      var dt = last ? Math.min((t - last) / 1000, .05) : 0; last = t;
      if (t - rectT > 250) { measure(); rectT = t; }
      wind = Math.sin(t / 4000) * 14 + Math.sin(t / 1700) * 6;
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < flakes.length; i++) {
        var p = flakes[i];
        p.y += p.v * dt; p.ph += p.f * dt; p.rot += p.vr * dt;
        p.x += (Math.sin(p.ph) * 18 * (.4 + p.z) + wind * (.3 + p.z)) * dt;
        if (p.y > H + 20) { flakes[i] = make(false); continue; }
        if (p.x > W + 20) p.x = -20; else if (p.x < -20) p.x = W + 20;
        var hide = blocked(p.x, p.y, p.sp.s / 2);
        p.vis += ((hide ? 0 : 1) - p.vis) * Math.min(1, dt * 14);
        if (p.vis < .02) continue;
        ctx.globalAlpha = p.a * p.vis;
        var s = p.sp.s;
        if (p.sp.cr) { ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.drawImage(p.sp.c, -s / 2, -s / 2, s, s); ctx.restore(); }
        else ctx.drawImage(p.sp.c, p.x - s / 2, p.y - s / 2, s, s);
      }
      ctx.globalAlpha = 1;
      if (mode === 'snow' && !document.hidden) raf = requestAnimationFrame(step);
    });
  }
  window.SPWeather = function(m){
    if (m === mode) return;
    if (!cv) setup();
    mode = m;
    sun.classList.toggle('on', m === 'sun');
    if (reduce) return;
    cv.classList.toggle('on', m === 'snow');
    if (m === 'snow') loop();
    else setTimeout(function(){ if (mode !== 'snow') { cancelAnimationFrame(raf); ctx.clearRect(0, 0, W, H); } }, 1300);
  };

  // Home: follow the scroll story (steps 0-5 winter, step 6 summer)
  var scene = document.getElementById('scene');
  if (scene) {
    var story = scene.closest('.hs-story') || scene.closest('section') || scene, storyIn = true;
    var syncS = function(){ var st = scene.getAttribute('data-s'); window.SPWeather(!storyIn || st === '0' ? 'off' : st === '6' ? 'sun' : 'snow'); };
    new MutationObserver(syncS).observe(scene, {attributes: true, attributeFilter: ['data-s']});
    if ('IntersectionObserver' in window) new IntersectionObserver(function(en){ storyIn = en[0].isIntersecting; syncS(); }, {rootMargin: '-70% 0px 0px 0px'}).observe(story);
    syncS();
  }
  // Geothermal page: follow the winter/summer drawing while it is on screen
  var earth = document.getElementById('earth');
  if (earth && !scene && 'IntersectionObserver' in window) {
    var inView = false;
    var sync = function(){ window.SPWeather(!inView ? 'off' : earth.dataset.season === 'summer' ? 'sun' : 'snow'); };
    new MutationObserver(sync).observe(earth, {attributes: true, attributeFilter: ['data-season']});
    new IntersectionObserver(function(en){ inView = en[0].isIntersecting; sync(); }, {threshold: 0.25}).observe(earth);
  }
})();

/* Services bento entrance */
(function(){
  var sv = document.querySelector('.sv'); if (!sv) return;
  if (!('IntersectionObserver' in window)) { sv.classList.add('in'); return; }
  var o = new IntersectionObserver(function(e){ if (e[0].isIntersecting) { sv.classList.add('in'); o.disconnect(); } }, {threshold: .15}); o.observe(sv);
})();
