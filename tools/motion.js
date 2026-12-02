
/* Motion layer: reveals, headline, parallax, counters, scroll progress. Skipped for reduced motion. */
(function(){
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var doc = document.documentElement, header = document.querySelector('header.top');
  var bar = document.createElement('div'); bar.className = 'progress'; bar.setAttribute('aria-hidden', 'true'); document.body.appendChild(bar);
  if (reduce || !('IntersectionObserver' in window)) {
    window.addEventListener('scroll', function(){ if (header) header.classList.toggle('scrolled', scrollY > 8); }, {passive:true});
    return;
  }
  doc.classList.add('motion');

  // Split the hero headline into words that rise in one after another
  var h1 = document.querySelector('.hero h1');
  if (h1) {
    var i = 0;
    (function split(node){
      Array.prototype.slice.call(node.childNodes).forEach(function(n){
        if (n.nodeType === 3) {
          var f = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function(p){
            if (!p) return;
            if (/^\s+$/.test(p)) { f.appendChild(document.createTextNode(p)); return; }
            var s = document.createElement('span'); s.className = 'w'; s.style.setProperty('--d', (i++ * 0.06) + 's'); s.textContent = p; f.appendChild(s);
          });
          n.parentNode.replaceChild(f, n);
        } else if (n.nodeType === 1) split(n);
      });
    })(h1);
    requestAnimationFrame(function(){ requestAnimationFrame(function(){ h1.classList.add('in'); }); });
  }

  // Tag elements to reveal, with a small stagger inside each group
  var sel = 'main .eyebrow, main h2, main .lead, .hero .cta-row, .hero-note, .card, .act, .plan, .steps li, .earth, .welcome, .calc, .incent, .panel, details, .page-head h1, .cta-band, .contact-list > *, .how-grid > *, footer .stack, footer .wrap > div';
  var els = Array.prototype.slice.call(document.querySelectorAll(sel)).filter(function(e){ return !e.closest('.hero h1'); });
  var groups = new Map();
  els.forEach(function(e){
    e.classList.add('rv');
    if (e.matches('.earth')) e.classList.add('rv-r');
    if (e.matches('.welcome, .calc')) e.classList.add('rv-s');
    var p = e.parentElement, n = groups.get(p) || 0; groups.set(p, n + 1);
    if (e.closest('.hero')) e.style.setProperty('--d', (0.35 + n * 0.12) + 's');
    else e.style.setProperty('--d', Math.min(n * 0.09, 0.45) + 's');
  });
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); if (en.target.dataset.count) count(en.target); }
    });
  }, {rootMargin: '0px 0px -8% 0px', threshold: 0.12});
  els.forEach(function(e){ io.observe(e); });

  // Count up prices and readings that hold a plain number, e.g. $19 or 50°F
  function count(el){
    var m = el.dataset.count.match(/^(\D*)(\d+)(.*)$/); if (!m) return;
    var to = +m[2], t0 = null;
    function step(t){ if (!t0) t0 = t; var k = Math.min((t - t0) / 1100, 1), e = 1 - Math.pow(1 - k, 3);
      el.textContent = m[1] + Math.round(to * e) + m[3]; if (k < 1) requestAnimationFrame(step); else el.textContent = el.dataset.count; }
    requestAnimationFrame(step);
  }
  Array.prototype.slice.call(document.querySelectorAll('.price .reading')).forEach(function(r){
    if (/^\$\d+$/.test(r.textContent.trim())) { r.dataset.count = r.textContent.trim(); r.textContent = '$0'; io.observe(r); }
  });

  // Ground-loop drawing: switch seasons on its own until someone uses the toggle
  var earth = document.getElementById('earth'), bw = document.getElementById('bWinter'), bs = document.getElementById('bSummer');
  if (earth && bw && bs) {
    var touched = false, timer = null;
    var tick = function(){ ['tOut','tIn'].forEach(function(id){ var r = document.getElementById(id); if (r) { r.classList.remove('tick'); void r.offsetWidth; r.classList.add('tick'); } }); };
    [bw, bs].forEach(function(b){ b.addEventListener('click', function(e){ if (e.isTrusted) { touched = true; clearInterval(timer); } tick(); }); });
    var vis = new IntersectionObserver(function(en){
      if (en[0].isIntersecting && !touched && !timer) timer = setInterval(function(){ (earth.dataset.season === 'winter' ? bs : bw).click(); }, 5000);
      else if (!en[0].isIntersecting) { clearInterval(timer); timer = null; }
    }, {threshold: 0.4});
    vis.observe(earth);
  }

  // Parallax and scroll progress
  var hero = document.querySelector('.hero, .page-head'), heroArt = document.querySelector('.hero .earth');
  var ticking = false;
  function onScroll(){
    var y = scrollY, h = doc.scrollHeight - innerHeight;
    bar.style.transform = 'scaleX(' + (h > 0 ? y / h : 0) + ')';
    if (header) header.classList.toggle('scrolled', y > 8);
    if (hero && y < innerHeight * 1.5) {
      hero.style.setProperty('--py', (y * 0.25).toFixed(1) + 'px');
      if (heroArt && innerWidth > 860) heroArt.style.translate = '0 ' + (y * -0.06).toFixed(1) + 'px';
    }
    ticking = false;
  }
  window.addEventListener('scroll', function(){ if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, {passive:true});
  onScroll();
})();
