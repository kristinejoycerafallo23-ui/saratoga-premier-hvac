(function(){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target);}})},{threshold:.15,rootMargin:'0px 0px -6% 0px'});
  document.querySelectorAll('.rv').forEach(function(e){io.observe(e)});
  var h=document.querySelector('.hdr');
  addEventListener('scroll',function(){h&&h.classList.toggle('solid',scrollY>40)},{passive:true});
})();
