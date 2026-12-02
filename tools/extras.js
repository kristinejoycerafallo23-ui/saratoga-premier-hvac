
/* Mobile menu */
(function(){
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('mnav');
  if (!btn || !nav) return;
  function set(open){ btn.setAttribute('aria-expanded', open ? 'true' : 'false'); btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); nav.hidden = !open; }
  btn.addEventListener('click', function(){ set(nav.hidden); });
  document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && !nav.hidden) { set(false); btn.focus(); } });
  document.addEventListener('click', function(e){ if (!nav.hidden && !nav.contains(e.target) && !btn.contains(e.target)) set(false); });
  window.addEventListener('resize', function(){ if (innerWidth > 1100 && !nav.hidden) set(false); });
})();

/* Weather across the whole page: window.SPWeather('snow' | 'sun' | 'off') */
(function(){
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cv = null, ctx = null, sun = null, flakes = [], sprites = [], raf = 0, mode = 'off', W = 0, H = 0, dpr = 1, last = 0, wind = 0;

  function sprite(r, crystal){
    var pad = 6, s = Math.ceil((r + pad) * 2), c = document.createElement('canvas'); c.width = c.height = s * 2;
    var g = c.getContext('2d'); g.scale(2, 2); g.translate(s / 2, s / 2);
    g.shadowColor = 'rgba(40,70,100,.5)'; g.shadowBlur = crystal ? 2 : 3;
    if (crystal) {
      g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = Math.max(.8, r / 6); g.lineCap = 'round';
      for (var i = 0; i < 6; i++) {
        g.save(); g.rotate(i * Math.PI / 3);
        g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -r);
        g.moveTo(0, -r * .45); g.lineTo(-r * .28, -r * .68); g.moveTo(0, -r * .45); g.lineTo(r * .28, -r * .68);
        g.moveTo(0, -r * .72); g.lineTo(-r * .18, -r * .88); g.moveTo(0, -r * .72); g.lineTo(r * .18, -r * .88);
        g.stroke(); g.restore();
      }
      g.beginPath(); g.arc(0, 0, r * .16, 0, 7); g.fillStyle = '#fff'; g.fill();
    } else {
      var gr = g.createRadialGradient(0, 0, 0, 0, 0, r);
      gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.55, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
    }
    return {c: c, s: s};
  }
  function setup(){
    cv = document.createElement('canvas'); cv.id = 'wx'; cv.setAttribute('aria-hidden', 'true'); document.body.appendChild(cv);
    ctx = cv.getContext('2d');
    sun = document.createElement('div'); sun.className = 'wx-sun'; sun.setAttribute('aria-hidden', 'true');
    sun.innerHTML = '<div class="bloom"></div><div class="rays"></div><div class="rays b"></div><div class="disc"></div><i class="flare f1"></i><i class="flare f2"></i><i class="flare f3"></i>';
    document.body.appendChild(sun);
    sprites = [sprite(2.6, false), sprite(4.2, false), sprite(6, false), sprite(9, true), sprite(13, true)];
    resize(); addEventListener('resize', resize);
    document.addEventListener('visibilitychange', function(){ if (!document.hidden && mode === 'snow') loop(); });
  }
  function resize(){
    dpr = Math.min(devicePixelRatio || 1, 2); W = innerWidth; H = innerHeight;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.round(Math.min(170, Math.max(50, W * H / 7000)));
    while (flakes.length < n) flakes.push(make(true)); flakes.length = n;
  }
  function make(any){
    var z = Math.pow(Math.random(), 1.7), big = z > .82;
    return {x: Math.random() * W, y: any ? Math.random() * H : -20, z: z,
      sp: big ? sprites[3 + (Math.random() < .5 ? 0 : 1)] : sprites[z < .3 ? 0 : z < .6 ? 1 : 2],
      v: 22 + z * 75, a: .35 + z * .6, ph: Math.random() * 6.28, f: .4 + Math.random() * .9, rot: Math.random() * 6.28, vr: (Math.random() - .5) * .8};
  }
  function loop(){
    cancelAnimationFrame(raf); last = 0;
    raf = requestAnimationFrame(function step(t){
      var dt = last ? Math.min((t - last) / 1000, .05) : 0; last = t;
      wind = Math.sin(t / 4000) * 14 + Math.sin(t / 1700) * 6;
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < flakes.length; i++) {
        var p = flakes[i];
        p.y += p.v * dt; p.ph += p.f * dt; p.rot += p.vr * dt;
        p.x += (Math.sin(p.ph) * 18 * (.4 + p.z) + wind * (.3 + p.z)) * dt;
        if (p.y > H + 20) { flakes[i] = make(false); continue; }
        if (p.x > W + 20) p.x = -20; else if (p.x < -20) p.x = W + 20;
        ctx.globalAlpha = p.a;
        var s = p.sp.s;
        if (p.sp === sprites[3] || p.sp === sprites[4]) { ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.drawImage(p.sp.c, -s / 2, -s / 2, s, s); ctx.restore(); }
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
    var syncS = function(){ window.SPWeather(!storyIn ? 'off' : scene.getAttribute('data-s') === '6' ? 'sun' : 'snow'); };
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
