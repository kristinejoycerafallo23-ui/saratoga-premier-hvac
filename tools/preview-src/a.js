(function(){
  var rm=matchMedia('(prefers-reduced-motion: reduce)').matches, s=document.getElementById('snow');
  if(!rm){for(var i=0;i<70;i++){var f=document.createElement('i');f.style.cssText='left:'+(Math.random()*100)+'%;--s:'+(1+Math.random()*3).toFixed(1)+'px;--t:'+(7+Math.random()*9).toFixed(1)+'s;--dl:-'+(Math.random()*16).toFixed(1)+'s;--x:'+(Math.random()*80-40).toFixed(0)+'px';s.appendChild(f);}}
  var done=false,io=new IntersectionObserver(function(e){if(e[0].isIntersecting&&!done){done=true;document.querySelectorAll('[data-to]').forEach(function(el){var to=+el.dataset.to,t0;function st(t){t0=t0||t;var k=Math.min((t-t0)/1200,1);el.textContent=Math.round(to*(1-Math.pow(1-k,3)));if(k<1)requestAnimationFrame(st)}rm?el.textContent=to:requestAnimationFrame(st)})}},{threshold:.4});
  io.observe(document.querySelector('.stat'));
  var sc=document.querySelector('.scene');addEventListener('scroll',function(){if(scrollY<innerHeight&&!rm)sc.style.transform='translateY('+(scrollY*.25)+'px)'},{passive:true});
})();
