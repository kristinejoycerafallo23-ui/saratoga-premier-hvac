(function(){
  var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
  requestAnimationFrame(function(){requestAnimationFrame(function(){document.getElementById('hero').classList.add('go')})});
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;io.unobserve(e.target);e.target.querySelectorAll('[data-to]').forEach(function(el){var to=+el.dataset.to,t0;function st(t){t0=t0||t;var k=Math.min((t-t0)/1300,1);el.textContent=Math.round(to*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(st)}rm?el.textContent=to:requestAnimationFrame(st)})})},{threshold:.4});
  document.querySelectorAll('.blk').forEach(function(b){io.observe(b)});
  var orb=document.querySelector('.orb');addEventListener('scroll',function(){if(!rm&&scrollY<innerHeight)orb.style.translate='0 '+(scrollY*.3)+'px'},{passive:true});
})();
