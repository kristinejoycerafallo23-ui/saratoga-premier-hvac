"""Build the Saratoga Premier Heating & Cooling static site from the approved mockup.
Usage: python3 -I build.py <mockup.html> <logo_dir> <out_dir>
"""
import re, sys, os, shutil, json

src, logo_dir, out = sys.argv[1:4]
s = open(src).read()
os.makedirs(out + '/assets', exist_ok=True)

PHONE = '518-633-3308'
TEL = '+15186333308'
EMAIL = 'sales@saratogapremierbuilders.com'
DOMAIN = 'https://saratogapremierheatingandcooling.com/'

# ---------- CSS ----------
css = re.search(r'<style>\n(.*?)</style>', s, re.S).group(1)
# light-only site: drop the dark-theme blocks
css = re.sub(r'@media \(prefers-color-scheme: dark\)\{:root:not\(\[data-theme="light"\]\)\{.*?\}\}\n', '', css, flags=re.S)
css = re.sub(r':root\[data-theme="dark"\]\{.*?\}\n', '', css, flags=re.S)
css = re.sub(r'@media \(prefers-color-scheme: dark\)\{:root:not\(\[data-theme="light"\]\) [^\n]*\n', '', css)
css = re.sub(r':root\[data-theme="dark"\] [^\n]*\n', '', css)
css = css.replace('--gold:#e8b321', '--gold:#e8a90c').replace('accent-color:#e8b321', 'accent-color:#e8a90c').replace('stroke="#e8b321"', 'stroke="#e8a90c"')
css = css.replace('body::before{content:"";position:fixed;inset:0 0 auto;height:env(safe-area-inset-top,0px);z-index:60;background:var(--surface)}\n', '')
css += '''
.brand img{display:block;height:40px;width:auto}
.brand .icon{display:none}
@media (max-width:560px){.brand .full{display:none}.brand .icon{display:block;height:44px}}
.page-head{padding-block:clamp(40px,6vw,72px) 8px}
.page-head h1{font-size:clamp(1.9rem,3.4vw,2.6rem)}
.page-head .lead{margin-top:14px}
.cta-band{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.contact-list{display:grid;gap:18px;margin-top:28px}
.contact-list div{display:grid;gap:2px}
.contact-list span{font-size:.8rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.contact-list a,.contact-list p{font:500 1.15rem var(--display);text-decoration:none}
.notice{background:var(--copper-soft);border-radius:8px;padding:18px 20px;color:var(--ink)}
.calendly-inline-widget{min-width:280px;height:720px}
.nav a[aria-current="page"]{color:var(--ink);font-weight:600}
footer .wrap.legal{display:block}
div.act::after{content:none}
'''
open(out + '/assets/styles.css', 'w').write(css.replace('"Space Grotesk", "Inter"', '"Montserrat", "Poppins"').replace('--body:"Inter"', '--body:"Poppins"').replace('"Space Grotesk"', '"Montserrat"').replace('"Inter"', '"Poppins"') + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motion.css')).read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extras.css')).read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'learn.css')).read())

# ---------- JS ----------
js = re.search(r'<script>\n\(function\(\)\{\n(.*?)\}\)\(\);\n</script>', s, re.S).group(1)
season, rest = js.split('  // savings', 1)
savings, rest = rest.split('  // booking mock', 1)
site_js = '''/* Saratoga Premier Heating & Cooling */
(function(){
  var $ = function(id){ return document.getElementById(id); };

  // Season switch on the ground-loop drawing
  var earth = $('earth');
  if (earth) {
    var w = $('bWinter'), s = $('bSummer');
    var season = function(x){
      earth.dataset.season = x; w.setAttribute('aria-pressed', x === 'winter'); s.setAttribute('aria-pressed', x === 'summer');
      $('tOut').textContent = x === 'winter' ? '\\u22128\\u00b0F' : '91\\u00b0F';
      $('tIn').textContent = x === 'winter' ? '70\\u00b0F' : '72\\u00b0F';
      $('seasonText').innerHTML = x === 'winter' ? 'Winter: the loop pulls heat <b>up</b> from the ground.' : 'Summer: the loop sends heat <b>down</b> into the ground.';
    };
    w.onclick = function(){ season('winter'); }; s.onclick = function(){ season('summer'); };
  }

  // Savings estimator
  if ($('fuel')) {
''' + savings.split('\n', 1)[1] + '''  }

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
  if (payBox && (window.SP_CONFIG || {}).paymentUrl) { payBox.hidden = false; $('payBtn').href = window.SP_CONFIG.paymentUrl; var pn = $('payNotice'); if (pn) pn.hidden = true; }
})();
'''
open(out + '/assets/site.js', 'w').write(site_js + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'motion.js')).read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extras.js')).read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'learn.js')).read())
open(out + '/assets/config.js', 'w').write('''/* Fill these in to switch on online booking and payments. */
window.SP_CONFIG = {
  calendlyUrl: "https://calendly.com/saratogapremierbuilders-sales/book-a-service-visit",
  paymentUrl: ""     // the secure payment page link from your payment provider
};
''')

# ---------- logos ----------
for f in ['logo-horizontal-light.svg', 'logo-horizontal-dark.svg', 'icon-light.svg', 'favicon.svg', 'favicon.ico',
          'favicon-32.png', 'favicon-16.png', 'apple-touch-icon-180.png', 'app-icon-512.png']:
    shutil.copy(os.path.join(logo_dir, f), out + '/assets/' + f)

# ---------- sections ----------
sec = {}
for x in re.findall(r'(  <section .*?\n  </section>)', s, re.S):
    m = re.search(r'id="([^"]+)"', x.split('>', 1)[0])
    sec[m.group(1) if m else 'process'] = x

LINKS = [('#top', 'index.html'), ('#geothermal', 'geothermal.html'), ('#how', 'geothermal.html#how'),
         ('#savings', 'geothermal.html#savings'), ('#services', 'services.html'), ('#plans', 'care-plans.html'),
         ('#customers', 'care-plans.html'), ('#areas', 'contact.html'), ('#book', 'book.html'), ('#pay', 'pay.html')]
def relink(h):
    for a, b in LINKS:
        h = h.replace('href="%s"' % a, 'href="%s"' % b)
    return h

hero = sec['geothermal'].replace('id="geothermal"', 'id="top"')
hero = hero.replace('<p class="hero-note">', '<p class="hero-note">Call <a href="tel:%s">%s</a>. ' % (TEL, PHONE), 1)
faq = sec['areas']
cta = '''  <section class="section band">
    <div class="wrap">
      <p class="eyebrow">Get started</p>
      <h2 style="margin-top:12px">Book a geothermal assessment</h2>
      <p class="lead" style="margin-top:12px">We visit your home, look at your current heating costs and your yard, and give you a written estimate with available incentives.</p>
      <p class="price-note">First visit: <b>$99.99</b> · 30 min</p>
      <div class="cta-band">
        <a class="btn btn-heat" href="#book">Book online</a>
        <a class="btn btn-line" href="tel:%s">Call %s</a>
      </div>
    </div>
  </section>''' % (TEL, PHONE)

def head_sec(eyebrow, h1, lead):
    return '''  <section class="page-head">
    <div class="wrap">
      <p class="eyebrow">%s</p>
      <h1 style="margin-top:12px">%s</h1>
      <p class="lead">%s</p>
    </div>
  </section>''' % (eyebrow, h1, lead)

book_types = re.search(r'(<div class="types" id="types">.*?</div>)', sec['book'], re.S).group(1)
book_types = re.sub(r'<button type="button" aria-pressed="(true|false)">(.*?)</button>', r'<div class="act" style="cursor:default">\2</div>', book_types)
book_types = book_types.replace('<small>', '<span>').replace('</small>', '</span>').replace('class="types" id="types"', 'class="acts"')
book_main = head_sec('Book service', 'Book an appointment', 'Pick a time that works for you. You get a confirmation and a reminder by email.') + '''
  <section class="section" style="padding-top:28px">
    <div class="wrap bp" style="margin-top:0">
      <div class="panel">
        <div id="calendly"></div>
        <p class="notice" id="bookNotice">Online booking opens soon. To book now, call <a href="tel:%s"><b>%s</b></a> or email <a href="mailto:%s">%s</a>.</p>
      </div>
      <div class="panel">
        <p style="font-weight:700">What you can book</p>
        %s
      </div>
    </div>
  </section>''' % (TEL, PHONE, EMAIL, EMAIL, book_types)

pay_main = head_sec('Pay my bill', 'Pay an invoice', 'Pay online by card or bank account, or by wire transfer.') + '''
  <section class="section" style="padding-top:28px">
    <div class="wrap stack" style="max-width:640px;gap:18px">
      <div class="panel pay stack" id="payOnline">
        <p class="eyebrow">Card or bank account</p>
        <p class="notice" id="payNotice">Online payments open soon. To pay an invoice now, call <a href="tel:%s"><b>%s</b></a>.</p>
        <div id="payReady" class="stack" hidden>
          <p class="muted">Enter your invoice number and amount on the next page. Payments are processed securely by Stripe.</p>
          <a class="btn btn-heat" id="payBtn" href="#" rel="noopener">Pay online</a>
        </div>
      </div>
      <div class="panel pay stack">
        <p class="eyebrow">Wire transfer</p>
        <p class="muted">For wire instructions, call <a href="tel:%s"><b>%s</b></a> or email <a href="mailto:%s">%s</a>. Always confirm wire details by phone before sending. We never change our bank details by email.</p>
      </div>
    </div>
  </section>''' % (TEL, PHONE, TEL, PHONE, EMAIL, EMAIL)

contact_main = head_sec('Contact', 'Contact Saratoga Premier Heating &amp; Cooling', 'Geothermal and HVAC service for Saratoga County and the New York Capital Region.') + '''
  <section class="section" style="padding-top:12px">
    <div class="wrap split">
      <div class="contact-list">
        <div><span>Phone</span><a href="tel:%s">%s</a></div>
        <div><span>Email</span><a href="mailto:%s">%s</a></div>
        <div><span>Address</span><p>3031 State Route 40<br>Greenwich, NY 12834</p></div>
      </div>
      <div class="stack">
        <p class="eyebrow">Ready when you are</p>
        <h2>Book service online</h2>
        <p class="lead">Schedule a geothermal assessment, a tune-up or a repair visit.</p>
        <div class="cta-band" style="margin-top:8px"><a class="btn btn-heat" href="#book">Book service</a><a class="btn btn-line" href="#pay">Pay my bill</a></div>
      </div>
    </div>
  </section>''' % (TEL, PHONE, EMAIL, EMAIL)


SERVICES_BENTO = """  <section class="section sv-wrap" id="services">
    <div class="wrap">
      <div class="sv">
        <a class="sv-card sv-geo" href="geothermal.html">
          <div class="sv-scene">
            <img src="assets/house-summer.webp" width="1000" height="500" alt="" loading="lazy">
            <svg class="sv-ground" viewBox="0 0 400 150" preserveAspectRatio="none" aria-hidden="true">
              <rect width="400" height="150" fill="#0b3554"/><path d="M0 40H400M0 95H400" stroke="#27577c" stroke-dasharray="3 5"/>
              <path d="M188 0V118Q188 134 200 134Q212 134 212 118V0" fill="none" stroke="#1d4a6d" stroke-width="12" stroke-linecap="round"/>
              <path class="sv-fl c" d="M188 0V118Q188 134 200 134"/><path class="sv-fl w" d="M200 134Q212 134 212 118V0"/>
              <g class="sv-wv"><path d="M120 70H170"/><path d="M280 70H230"/><path d="M120 112H170"/><path d="M280 112H230"/></g>
            </svg>
          </div>
          <div class="sv-body">
            <small>OUR SPECIALTY</small>
            <h3>Geothermal systems</h3>
            <p>Design, drilling coordination, installation and lifetime care for ground-source heat pumps.</p>
            <ul><li>New installs and system replacements</li><li>Loop and pump diagnostics</li><li>Annual geothermal tune-ups</li></ul>
            <span class="sv-go">Explore geothermal <i>→</i></span>
          </div>
        </a>
        <a class="sv-card sv-heat" href="book.html">
          <div class="sv-scene"><span class="glow"></span>
            <svg viewBox="0 0 120 80" aria-hidden="true"><path class="hw" d="M40 78q-8-10 0-20t0-20 0-20"/><path class="hw" d="M60 78q-8-10 0-20t0-20 0-20"/><path class="hw" d="M80 78q-8-10 0-20t0-20 0-20"/></svg></div>
          <div class="sv-body"><h3>Heating</h3><p>Heating installation, repairs and replacements.</p><span class="sv-go">Book heating <i>→</i></span></div>
        </a>
        <a class="sv-card sv-cool" href="book.html">
          <div class="sv-scene">""" + ''.join('<i style="left:%d%%;animation-delay:-%.1fs;animation-duration:%.1fs;--s:%.2f"></i>' % (l, d, t, z) for l, d, t, z in [(8,1.2,5.5,1),(20,3.1,6.5,.7),(33,.4,5,1.2),(46,2.2,7,.8),(58,4,5.8,1),(70,1.7,6.2,.6),(82,3.5,5.2,1.1),(92,.9,6.8,.7),(14,4.6,6,.9),(64,5.1,5.4,.8)]) + """<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v20M3.3 7l17.4 10M20.7 7 3.3 17M12 2l-2.5 2.5M12 2l2.5 2.5M12 22l-2.5-2.5M12 22l2.5-2.5"/></svg></div>
          <div class="sv-body"><h3>Cooling</h3><p>Air conditioning installation and repairs.</p><span class="sv-go">Book cooling <i>→</i></span></div>
        </a>
        <a class="sv-card sv-maint" href="book.html">
          <div class="sv-scene">
            <svg viewBox="0 0 160 80" aria-hidden="true">
              <g class="gear" transform="translate(40 40)"><path d="M-4 -26h8l1.5 7 6 2.5 6-4 5.7 5.7-4 6 2.5 6 7 1.5v8l-7 1.5-2.5 6 4 6-5.7 5.7-6-4-6 2.5-1.5 7h-8l-1.5-7-6-2.5-6 4-5.7-5.7 4-6-2.5-6-7-1.5v-8l7-1.5 2.5-6-4-6 5.7-5.7 6 4 6-2.5z"/><circle r="8"/></g>
              <g class="list"><rect x="86" y="14" width="10" height="10" rx="2"/><rect x="86" y="35" width="10" height="10" rx="2"/><rect x="86" y="56" width="10" height="10" rx="2"/>
                <path d="M102 19h44M102 40h38M102 61h42"/>
                <path class="tk t1" d="M88 19l2.5 2.5 4.5-5"/><path class="tk t2" d="M88 40l2.5 2.5 4.5-5"/><path class="tk t3" d="M88 61l2.5 2.5 4.5-5"/></g>
            </svg></div>
          <div class="sv-body"><h3>Maintenance</h3><p>Seasonal tune-ups that keep systems efficient.</p><span class="sv-go">Book a tune-up <i>→</i></span></div>
        </a>
        <a class="sv-card sv-up" href="book.html">
          <div class="sv-scene">
            <svg viewBox="0 0 160 80" aria-hidden="true">
              <defs><linearGradient id="svm" x1="0" x2="1"><stop offset="0" stop-color="#5a9a5a"/><stop offset=".5" stop-color="#e8b321"/><stop offset="1" stop-color="#c8553a"/></linearGradient></defs>
              <path d="M30 70a50 50 0 0 1 100 0" fill="none" stroke="url(#svm)" stroke-width="8" stroke-linecap="round"/>
              <path d="M30 70a50 50 0 0 1 100 0" fill="none" stroke="#fff" stroke-width="1" stroke-dasharray="1 9" opacity=".8"/>
              <g class="needle"><path d="M80 70L80 30"/><circle cx="80" cy="70" r="5"/></g>
            </svg></div>
          <div class="sv-body"><h3>Energy-efficient upgrades</h3><p>Replace aging equipment with high-efficiency systems.</p><span class="sv-go">Book a visit <i>→</i></span></div>
        </a>
      </div>
    </div>
  </section>"""

# Home page: short teasers only; full content lives on each menu page.
explore = '''  <section class="section" id="explore" style="padding-top:0">
    <div class="wrap">
      <div class="svc" style="margin-top:0">
        <a class="card rise" href="geothermal.html"><h3>Geothermal</h3><p>How it works, what it could save you, and our installation process.</p><span class="more">Learn more →</span></a>
        <a class="card rise" href="services.html"><h3>Services</h3><p>Geothermal systems, heating, cooling, maintenance and energy-efficient upgrades.</p><span class="more">View services →</span></a>
        <a class="card rise" href="care-plans.html"><h3>Care plans</h3><p>Yearly tune-ups, priority scheduling and repair discounts. From $69.99 a month.</p><span class="more">Compare plans →</span></a>
      </div>
    </div>
  </section>'''

# ---------- home page: engineering-drawing scroll story (source in tools/preview-src/c.*) ----------
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preview-src')
HS = ['story','stage','sheet','steps','rail','step','first','k','tag','go','cold','heat','spec','more','end','grid','c','acts','hint','big','rise','sink','chev','slide']
def hs_html(h):
    def fix(m):
        toks = [('hs-' + t if t in HS else t) for t in m.group(1).split()]
        toks = [{'btn-bronze': 'btn-heat', 'btn-ghost': 'btn-line', 'rv': None}.get(t, t) for t in toks]
        return 'class="%s"' % ' '.join(t for t in toks if t)
    return re.sub(r'class="([^"]*)"', fix, h)
def hs_sel(t):
    for n in sorted(HS, key=len, reverse=True):
        t = re.sub(r'\.%s(?![\w-])' % re.escape(n), '.hs-' + n, t)
    return t
hb = open(SRC + '/c.body').read()
hb = hb.split('<main>', 1)[1].rsplit('</main>', 1)[0].replace('href="../', 'href="')
home_main = '<div class="hs">\n' + hs_html(hb) + '\n</div>\n<script src="assets/home.js?v=29"></script>'
hc = '\n'.join(l for l in open(SRC + '/c.css').read().split('\n') if not l.startswith(('.hdr', 'body{')))
hc = hs_sel(hc).replace('padding-top:68px}', 'padding-top:0}').replace('top:68px;height:calc(100svh - 68px)', 'top:72px;height:calc(100svh - 72px)').replace('order:1;top:60px;', 'order:1;top:72px;')
HS_HEAD = (".hs{--navy:#032b4a;--deep:#021d30;--bronze:#8b6f47;--gold:#e8b321;--cream:#f5f2ec;--sand:#e3ddd1;--muted:#5d6670}\n"
           ".hs .btn-gold{background:var(--gold);color:var(--deep)}\n.hs-end .btn-line{color:#fff}\n.hs h1,.hs h2,.hs h3{font-weight:500}\n")
open(out + '/assets/home.css', 'w').write('/* Home page scroll story */\n' + HS_HEAD + hc)
open(out + '/assets/home.js', 'w').write(re.sub(r"'[^']*'", lambda m: hs_sel(m.group(0)), open(SRC + '/c.js').read()))

PLANS_HTML = """  <section class="section pc" id="plans">
    <div class="wrap">
      <p class="eyebrow">Premier Care Membership Program</p>
      <h1 style="margin-top:12px">Premier Care plans</h1>
      <p class="lead" style="margin-top:10px">Regular maintenance that keeps your system efficient and catches problems early. Pay monthly or save by prepaying for the year.</p>
      <div class="pc-plans">
        <article class="pc-plan rise">
          <p class="pc-tag">Furnace, boiler &amp; AC</p>
          <h3>Premier Comfort Care</h3>
          <p class="pc-price"><b>$69.99</b>/month</p>
          <p class="pc-pre">$799 a year when prepaid</p>
          <ul>
            <li>Two annual maintenance visits</li>
            <li>Heating and cooling system tune-ups</li>
            <li>Safety and carbon monoxide inspections</li>
            <li>Standard system cleaning</li>
            <li>Priority scheduling</li>
            <li class="pc-off">5% off eligible repairs</li>
          </ul>
          <a class="btn btn-line" href="book.html">Join Comfort Care</a>
        </article>
        <article class="pc-plan pc-feat rise">
          <p class="pc-tag">Geothermal</p>
          <h3>Premier Geothermal Care</h3>
          <p class="pc-price"><b>$89.99</b>/month</p>
          <p class="pc-pre">$999 a year when prepaid</p>
          <ul>
            <li>Comprehensive annual geothermal maintenance</li>
            <li>Loop pressure and flow testing</li>
            <li>Antifreeze testing</li>
            <li>Refrigerant and electrical inspections</li>
            <li>Standard filter replacement</li>
            <li>Priority scheduling</li>
            <li>Waived standard diagnostic fees</li>
            <li class="pc-off">7.5% off eligible repairs</li>
          </ul>
          <a class="btn btn-heat" href="book.html">Join Geothermal Care</a>
        </article>
        <article class="pc-plan pc-elite rise">
          <p class="pc-tag">Our most complete plan</p>
          <h3>Premier Elite Care</h3>
          <p class="pc-price"><b>$129.99</b>/month</p>
          <p class="pc-pre">$1,449 a year when prepaid</p>
          <ul>
            <li>Two comprehensive annual maintenance visits</li>
            <li>Highest scheduling priority</li>
            <li>Waived standard diagnostic fees</li>
            <li>Standard filter replacements</li>
            <li>Water heater inspection</li>
            <li>Indoor air quality assessment</li>
            <li>Annual system performance report</li>
            <li>No after-hours surcharge for eligible service calls</li>
            <li class="pc-off">10% off eligible repairs</li>
          </ul>
          <a class="btn btn-heat" href="book.html">Join Elite Care</a>
        </article>
      </div>
      <div class="pc-terms">
        <p class="pc-th">Membership terms</p>
        <ul>
          <li>Monthly memberships require a 12-month commitment.</li>
          <li>Repair discounts cannot be combined with other promotions.</li>
          <li>Additional equipment requires additional coverage.</li>
          <li>Replacement parts, refrigerant and specialty filters are not included.</li>
          <li>Equipment replacement and new installations are excluded from repair discounts.</li>
        </ul>
      </div>
    </div>
  </section>"""

PAGES = [
  ('index.html', 'Saratoga Premier Heating & Cooling | Geothermal Heating & Cooling, Saratoga County NY',
   'Geothermal heat pump installation, service and maintenance in Saratoga County and the New York Capital Region. Book online or call 518-633-3308.',
   [home_main], None),
  ('geothermal.html', 'Geothermal Heat Pumps in Saratoga County NY | Saratoga Premier',
   'How geothermal heating and cooling works, what it could save you, New York incentives, and our installation process. Geothermal assessments in Saratoga County.',
   [hero.replace('id="top"', 'id="geothermal"').replace('Heat and cool your home with <em>the earth beneath it.</em>', 'Geothermal heating and cooling <em>for Saratoga County homes.</em>').replace('<p class="eyebrow">Geothermal specialists · Saratoga County</p>', '<p class="eyebrow">Geothermal heat pumps</p>').replace('<a href="#customers">Book maintenance or pay a bill</a>', '<a href="book.html">Book maintenance</a> or <a href="pay.html">pay a bill</a>'), sec['how'], sec['savings'], sec['process'], faq, cta], 'geothermal.html'),
  ('services.html', 'Geothermal & HVAC Services | Saratoga Premier Heating & Cooling',
   'Geothermal systems, heating, cooling, maintenance and energy-efficient upgrades in Saratoga County and the New York Capital Region.',
   [head_sec('Services', 'Geothermal and HVAC services', 'Installation, repairs, maintenance and upgrades, with geothermal as our specialty.'),
    SERVICES_BENTO,
    cta], 'services.html'),
  ('care-plans.html', 'Premier Care Maintenance Plans | Saratoga Premier Heating & Cooling',
   'Premier Care Membership Program: Comfort, Geothermal and Elite maintenance plans with priority scheduling and repair discounts. From $69.99 a month or $799 a year prepaid.',
   [PLANS_HTML, cta], 'care-plans.html'),
  ('learn.html', 'Why HVAC Maintenance Matters | Saratoga Premier Heating & Cooling',
   'What the U.S. Department of Energy and ENERGY STAR say about heating and cooling costs, maintenance, duct leaks, safety and geothermal efficiency.',
   [open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'learn.html')).read().replace('%TEL%', TEL).replace('%PHONE%', PHONE).replace('%EMAIL%', EMAIL)], 'learn.html'),
  ('book.html', 'Book Service Online | Saratoga Premier Heating & Cooling',
   'Book a geothermal assessment, a tune-up or a repair visit online.', [book_main], 'book.html'),
  ('pay.html', 'Pay My Bill | Saratoga Premier Heating & Cooling',
   'Pay your Saratoga Premier Heating & Cooling invoice online.', [pay_main], 'pay.html'),
  ('contact.html', 'Contact Us | Saratoga Premier Heating & Cooling',
   'Call 518-633-3308 or email sales@saratogapremierbuilders.com. 3031 State Route 40, Greenwich, NY 12834.', [contact_main], 'contact.html'),
]

ld = {"@context": "https://schema.org", "@type": "HVACBusiness", "name": "Saratoga Premier Heating and Cooling",
      "telephone": "+1-518-633-3308", "email": EMAIL, "logo": DOMAIN + "assets/app-icon-512.png", "url": DOMAIN,
      "address": {"@type": "PostalAddress", "streetAddress": "3031 State Route 40", "addressLocality": "Greenwich", "addressRegion": "NY", "postalCode": "12834", "addressCountry": "US"},
      "areaServed": ["Saratoga County, NY", "New York Capital Region"],
      "parentOrganization": {"@type": "Organization", "name": "Saratoga Premier Builders", "url": "https://saratogapremierbuilders.com/"},
      "makesOffer": {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Geothermal heat pump installation and service"}}}
faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
    for q, a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', faq)]}

CLEAN_JS = '\n<script>if (/\\/index\\.html$/.test(location.pathname)) history.replaceState(null, \'\', location.pathname.replace(/index\\.html$/, \'\') + location.search + location.hash)</script>'
NAV = [('geothermal.html', 'Geothermal'), ('services.html', 'Services'), ('care-plans.html', 'Care plans'), ('learn.html', 'Learn'), ('contact.html', 'Contact'), ('pay.html', 'Pay my bill')]


HL = ['near 50°F all year', 'stays near 50°F', 'no oil or propane deliveries', 'three to five units of heat', 'comfortable 70°F',
      'written estimate', 'available incentives', 'incentives applied', '20 to 25 years', '50 years or more',
      'priority scheduling', 'repair discounts', 'From $69.99 a month', '12-month commitment', 'Geothermal assessment']
def highlight(h):
    def para(m):
        t = m.group(2)
        for ph in HL:
            if ph in t and 'class="hl"' not in t.split(ph)[0][-40:]:
                t = t.replace(ph, '<strong class="hl">%s</strong>' % ph, 1)
        return m.group(1) + t + '</p>'
    return re.sub(r'(<p(?: [^>]*)?>)(.*?)</p>', para, h, flags=re.S)

def page(fn, title, desc, body, cur):
    nav = '\n      '.join('<a%s href="%s"%s>%s</a>' % (' class="geo"' if h == 'geothermal.html' else '', h, ' aria-current="page"' if h == cur else '', t) for h, t in NAV)
    mnav = '\n    '.join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == cur else '', t) for h, t in [('index.html', 'Home')] + NAV + [('book.html', 'Book service')]) + '\n    <a class="mnav-tel" href="tel:%s">Call %s</a>' % (TEL, PHONE)
    lds = '<script type="application/ld+json">%s</script>' % json.dumps(ld)
    if fn == 'index.html':
        lds += '\n<link rel="stylesheet" href="assets/home.css?v=29">'
    if '<details>' in ''.join(body):
        lds += '\n<script type="application/ld+json">%s</script>' % json.dumps(faq_ld)
    main = highlight(relink('\n\n'.join(body)))
    return '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">%s
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<meta name="description" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="website">
<meta property="og:image" content="%sassets/app-icon-512.png">
<link rel="canonical" href="%s">
<meta name="theme-color" content="#032b4a">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="assets/apple-touch-icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Poppins:wght@300;400;500;600&family=JetBrains+Mono:wght@500&display=swap">
<link rel="stylesheet" href="assets/styles.css?v=29">
%s
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Saratoga Premier Heating and Cooling home">
      <img class="full" src="assets/logo-horizontal-light.svg" width="313" height="40" alt="Saratoga Premier Heating &amp; Cooling">
      <img class="icon" src="assets/icon-light.svg" width="29" height="44" alt="Saratoga Premier Heating &amp; Cooling">
    </a>
    <nav class="nav" aria-label="Main">
      %s
    </nav>
    <div class="top-cta">
      <a class="phone" href="tel:%s" style="text-decoration:none">%s</a>
      <a class="btn btn-heat" href="book.html">Book service</a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mnav" aria-label="Open menu"><span></span><span></span><span></span></button>
    </div>
  </div>
  <nav class="mnav" id="mnav" aria-label="Menu" hidden>
    %s
  </nav>
</header>

<main>
%s
</main>

<footer>
  <div class="wrap">
    <div class="stack" style="gap:14px">
      <img src="assets/logo-horizontal-dark.svg" width="282" height="36" alt="Saratoga Premier Heating &amp; Cooling" style="max-width:100%%;height:auto">
      <p>Geothermal heating and cooling for Saratoga County and the New York Capital Region.</p>
      <p style="color:var(--band-ink)"><a href="tel:%s">%s</a><br><a href="mailto:%s">%s</a><br>3031 State Route 40, Greenwich, NY 12834</p>
    </div>
    <div><h4>Geothermal</h4><ul><li><a href="geothermal.html#how">How it works</a></li><li><a href="geothermal.html#savings">Savings &amp; incentives</a></li><li><a href="book.html">Geothermal assessment</a></li><li><a href="geothermal.html#areas">FAQ</a></li></ul></div>
    <div><h4>Customers</h4><ul><li><a href="book.html">Book service</a></li><li><a href="pay.html">Pay my bill</a></li><li><a href="care-plans.html">Premier Care plans</a></li><li><a href="services.html">Services</a></li><li><a href="learn.html">Why maintenance matters</a></li><li><a href="contact.html">Contact</a></li></ul></div>
  </div>
  <div class="wrap legal">&copy; 2026 Saratoga Premier Heating and Cooling. A sister company of <a class="spb-link" href="https://saratogapremierbuilders.com/">Saratoga Premier Builders</a>.</div>
</footer>

<div class="mbar">
  <a class="btn btn-line" href="tel:%s" style="color:var(--ink)">Call</a>
  <a class="btn btn-heat" href="book.html">Book service</a>
</div>
<script src="assets/config.js?v=29"></script>
<script src="assets/site.js?v=29"></script>
</body>
</html>
''' % (CLEAN_JS if fn == 'index.html' else '', title.replace('&', '&amp;'), desc.replace('&', '&amp;'), title.replace('&', '&amp;'), desc.replace('&', '&amp;'), DOMAIN, DOMAIN + ('' if fn in ('index.html', '404.html') else fn[:-5] + '/'), lds, nav, TEL, PHONE, mnav, main, TEL, PHONE, EMAIL, EMAIL, TEL)

# Clean addresses: each page lives in its own folder (learn/ instead of learn.html).
# The old .html files stay as small redirects so existing links keep working.
SLUGS = [f[:-5] for f, *_ in PAGES if f != 'index.html']
def clean(h, depth):
    up = '../' * depth
    def rep(m):
        path, sep, frag = m.group(2).partition('#')
        if path == 'index.html': new = up or './'
        elif path.endswith('.html') and path[:-5] in SLUGS: new = up + path[:-5] + '/'
        elif path.startswith('assets/'): new = up + path
        else: return m.group(0)
        return '%s="%s%s%s"' % (m.group(1), new, sep, frag)
    return re.sub(r'\b(href|src)="([^"]*)"', rep, h)
REDIRECT = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Saratoga Premier Heating &amp; Cooling</title>
<meta name="robots" content="noindex"><link rel="canonical" href="%s%s/">
<meta http-equiv="refresh" content="0; url=%s/"><script>location.replace('%s/' + location.hash)</script>
</head><body><a href="%s/">Continue</a></body></html>
'''
for fn, title, desc, body, cur in PAGES:
    html = page(fn, title, desc, body, cur)
    if fn == 'index.html':
        open(out + '/index.html', 'w').write(clean(html, 0))
    else:
        slug = fn[:-5]
        os.makedirs(out + '/' + slug, exist_ok=True)
        open(out + '/' + slug + '/index.html', 'w').write(clean(html, 1))
        open(out + '/' + fn, 'w').write(REDIRECT % (DOMAIN, slug, slug, slug, slug))

open(out + '/404.html', 'w').write(page('404.html', 'Page not found | Saratoga Premier Heating & Cooling', 'This page could not be found.',
    [head_sec('Page not found', 'We couldn&#39;t find that page', 'Try the home page, or call us at %s.' % PHONE)], None)
    )
_nf = open(out + '/404.html').read()
open(out + '/404.html', 'w').write(clean(_nf, 0).replace('href="./"', 'href="/"').replace('href="assets/', 'href="/assets/').replace('src="assets/', 'src="/assets/'))
import re as _re
_nf = open(out + '/404.html').read()
open(out + '/404.html', 'w').write(_re.sub(r'href="(?![/#]|https?:|mailto:|tel:)', 'href="/', _nf))
open(out + '/robots.txt', 'w').write('User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % DOMAIN)
# Live at saratogapremierheatingandcooling.com (GitHub Pages from this repo, CNAME file). Old saratogapremierbuilders.com/heatingandcooling/ links redirect here.
open(out + '/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s%s</loc></url>\n' % (DOMAIN, '' if f == 'index.html' else f[:-5] + '/') for f, *_ in PAGES) + '</urlset>\n')
open(out + '/README.md', 'w').write('''# Saratoga Premier Heating & Cooling website

Static site, hosted the same way as saratogapremierbuilders.com (GitHub Pages).

- To switch on online booking, put the Calendly link in `assets/config.js` (`calendlyUrl`).
- To switch on online payments, put the payment page link in `assets/config.js` (`paymentUrl`).
- Live address: https://saratogapremierheatingandcooling.com/ (GitHub Pages from this repo; see the CNAME file).
''')
open(out + '/CNAME', 'w').write('saratogapremierheatingandcooling.com\n')
print('built', sorted(os.listdir(out)))
