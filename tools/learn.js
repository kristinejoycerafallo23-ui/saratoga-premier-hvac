
/* Learn page: reveal rows and clog the filter as you scroll */
(function(){
  var rows = document.querySelectorAll('.lx-row,.lx-tips'); if (!rows.length) return;
  if (!('IntersectionObserver' in window)) { for (var i = 0; i < rows.length; i++) rows[i].classList.add('in'); }
  else {
    var o = new IntersectionObserver(function(en){ en.forEach(function(e){ if (e.isIntersecting) { e.target.classList.add('in'); o.unobserve(e.target); } }); }, {threshold: .2});
    for (var j = 0; j < rows.length; j++) o.observe(rows[j]);
  }
  var f = document.querySelector('.lx-filter'); if (!f) return;
  var tick = 0;
  function upd(){
    tick = 0;
    var r = f.getBoundingClientRect(), h = innerHeight;
    // 0 when the filter enters at the bottom, 1 by the time it reaches the upper third
    var p = Math.max(0, Math.min(1, (h - r.top) / (h * .7)));
    f.style.setProperty('--clog', p.toFixed(3));
    f.parentNode.style.setProperty('--clog', p.toFixed(3));
  }
  addEventListener('scroll', function(){ if (!tick) tick = requestAnimationFrame(upd); }, {passive: true});
  upd();
})();
