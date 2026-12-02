(function(){
  var sc=document.getElementById('scene'),g=document.getElementById('snowG'),rm=matchMedia('(prefers-reduced-motion: reduce)').matches,ns='http://www.w3.org/2000/svg';
  for(var i=0;i<45;i++){var c=document.createElementNS(ns,'circle');c.setAttribute('cx',(Math.random()*600).toFixed(0));c.setAttribute('cy',(Math.random()*330-330).toFixed(0));c.setAttribute('r',(1+Math.random()*2).toFixed(1));c.setAttribute('class','flake');c.style.animationDuration=(5+Math.random()*6).toFixed(1)+'s';c.style.animationDelay='-'+(Math.random()*10).toFixed(1)+'s';g.appendChild(c);}
  var steps=document.querySelectorAll('.step');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){steps.forEach(function(s){s.classList.remove('on')});e.target.classList.add('on');sc.setAttribute('data-s',e.target.dataset.step);document.getElementById('tin').textContent=e.target.dataset.step==='5'?'72°F':'70°F';}})},{rootMargin:'-45% 0px -45% 0px'});
  steps.forEach(function(s){io.observe(s)});steps[0].classList.add('on');
})();
