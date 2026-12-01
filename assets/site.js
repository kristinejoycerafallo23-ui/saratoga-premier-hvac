/* Saratoga Premier Heating & Cooling */
(function(){
  var $ = function(id){ return document.getElementById(id); };

  // Season switch on the ground-loop drawing
  var earth = $('earth');
  if (earth) {
    var w = $('bWinter'), s = $('bSummer');
    var season = function(x){
      earth.dataset.season = x; w.setAttribute('aria-pressed', x === 'winter'); s.setAttribute('aria-pressed', x === 'summer');
      $('tOut').textContent = x === 'winter' ? '\u22128\u00b0F' : '91\u00b0F';
      $('tIn').textContent = x === 'winter' ? '70\u00b0F' : '72\u00b0F';
      $('seasonText').innerHTML = x === 'winter' ? 'Winter: the loop pulls heat <b>up</b> from the ground.' : 'Summer: the loop sends heat <b>down</b> into the ground.';
    };
    w.onclick = function(){ season('winter'); }; s.onclick = function(){ season('summer'); };
  }

  // Savings estimator
  if ($('fuel')) {
  var perM={oil:3.75/(0.1385*0.85), propane:3.25/(0.0915*0.90), elec:293.07*0.25, gas:1.60/(0.1*0.95)};
  var geoM=293.07*0.25/3.6;
  var fuel=document.getElementById('fuel'), cost=document.getElementById('cost');
  var fmt=function(n){return '$'+Math.round(n).toLocaleString('en-US')};
  function calc(){
    var c=+cost.value, g=c*geoM/perM[fuel.value], sv=c-g;
    document.getElementById('costOut').textContent=fmt(c);
    document.getElementById('now').textContent=fmt(c);
    document.getElementById('geo').textContent=fmt(g);
    var mx=Math.max(c,g);
    document.getElementById('barNow').style.width=(c/mx*100)+'%';
    document.getElementById('barGeo').style.width=(g/mx*100)+'%';
    if(sv>0){
      document.getElementById('saveLabel').textContent='Estimated yearly savings';
      document.getElementById('save').textContent=fmt(sv);
      document.getElementById('note').innerHTML='Over 20 years: <b class="reading" style="color:var(--band-ink)">'+fmt(sv*20)+'</b>';
    } else {
      document.getElementById('saveLabel').textContent='Heating cost about the same';
      document.getElementById('save').textContent='≈ '+fmt(g);
      document.getElementById('note').textContent='With low gas prices, the gain is central cooling, no combustion in the home, and incentives. Ask us to run your numbers.';
    }
  }
  fuel.oninput=calc; cost.oninput=calc; calc();

  }

  // Pay my bill: sends the customer to the payment provider once its link is set in config.js
  var pay = $('pay');
  if (pay) {
    pay.addEventListener('submit', function(e){
      e.preventDefault();
      var url = (window.SP_CONFIG || {}).paymentUrl;
      if (url) { window.location.href = url; }
    });
  }

  // Booking: Calendly inline embed once its link is set in config.js
  var cal = $('calendly');
  if (cal) {
    var curl = (window.SP_CONFIG || {}).calendlyUrl;
    if (curl) {
      cal.innerHTML = '<div class="calendly-inline-widget" data-url="' + curl + '?hide_gdpr_banner=1&primary_color=8b6f47"></div>';
      var sc = document.createElement('script'); sc.src = 'https://assets.calendly.com/assets/external/widget.js'; sc.async = true; document.body.appendChild(sc);
      var n = $('bookNotice'); if (n) n.hidden = true;
    }
  }
  var payBox = $('payReady');
  if (payBox && (window.SP_CONFIG || {}).paymentUrl) { payBox.hidden = false; var pn = $('payNotice'); if (pn) pn.hidden = true; }
})();
