(function(){
  var STILL = /[?&]still\b/.test(location.search);
  if (STILL) document.documentElement.classList.add('still');
  document.documentElement.classList.add('ready');
  var RM = STILL || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var KEY = 'md-known';
  function known(){ try { return localStorage.getItem(KEY) === '1'; } catch(e){ return false; } }
  function remember(){ try { localStorage.setItem(KEY, '1'); } catch(e){} }

  var top = document.querySelector('.top');
  var bar = document.querySelector('.progress i');
  var cards = [].slice.call(document.querySelectorAll('.reveal'));

  /* Count-up for figures like 54.3, 6,911 or 1.4 */
  function countUp(el){
    var raw = el.getAttribute('data-count') || '';
    var m = raw.match(/^([^0-9]*)([0-9][0-9,]*\.?[0-9]*)(.*)$/);
    if (!m || RM) return;
    var pre = m[1], num = m[2], post = m[3];
    var dec = (num.split('.')[1] || '').length, commas = num.indexOf(',') > -1;
    var target = parseFloat(num.replace(/,/g, ''));
    if (!isFinite(target)) return;
    var t0 = null, dur = 1400;
    function fmt(v){
      var s = v.toFixed(dec);
      if (commas) { var p = s.split('.'); p[0] = p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ','); s = p.join('.'); }
      return pre + s + post;
    }
    function step(ts){
      if (!t0) t0 = ts;
      var k = Math.min(1, (ts - t0) / dur), e = 1 - Math.pow(1 - k, 4);
      el.textContent = fmt(target * e);
      if (k < 1) requestAnimationFrame(step); else el.textContent = raw;
    }
    el.textContent = fmt(0);
    requestAnimationFrame(step);
  }

  /* Cards drift in once. */
  function show(el){ el.classList.add('in'); el.querySelectorAll('[data-count]').forEach(countUp); }
  if (cards[0]) requestAnimationFrame(function(){ show(cards[0]); });
  if ('IntersectionObserver' in window && !RM) {
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){ if (en.isIntersecting) { show(en.target); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.06 });
    cards.forEach(function(c){ io.observe(c); });
  } else {
    cards.forEach(function(c){ c.classList.add('in'); });
  }

  /* As a card scrolls past the top it softens and settles back; header turns to glass; reading progress. */
  var ticking = false;
  function onScroll(){
    var y = window.scrollY;
    if (top) top.classList.toggle('scrolled', y > 8);
    if (bar) {
      var h = document.documentElement.scrollHeight - innerHeight;
      bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, y / h) : 0) + ')';
    }
    if (!RM) {
      /* Read every position first, then write, so the browser lays out once per frame. */
      var act = document.activeElement, rows = [];
      cards.forEach(function(c){
        if (!c.classList.contains('in')) return;
        if (c.classList.contains('gate') || (act && act !== document.body && c.contains(act))) { rows.push([c, 0]); return; }
        var r = c.getBoundingClientRect();
        if (r.bottom < -40 || r.top > innerHeight) return;
        /* A card only softens once its last stretch is leaving the top of the screen. */
        var over = y > 4 ? Math.max(0, 260 - r.bottom) : 0;
        rows.push([c, Math.min(1, over / 260)]);
      });
      rows.forEach(function(row){
        var c = row[0], k = row[1];
        c.style.setProperty('--fade', (1 - k * 0.6).toFixed(3));
        c.style.setProperty('--shrink', (1 - k * 0.035).toFixed(4));
        c.classList.toggle('leaving', k > 0);
      });
    }
    ticking = false;
  }
  window.addEventListener('scroll', function(){ if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* The section after the interrupt stays softly locked until the visitor leaves details. */
  var zones = document.querySelectorAll('[data-lock]');
  function unlock(){ zones.forEach(function(z){ z.classList.remove('locked'); }); }
  if (!known()) zones.forEach(function(z){ z.classList.add('locked'); });

  /* City filter on the reports list. */
  var tabs = document.querySelectorAll('[data-city-tab]');
  tabs.forEach(function(tab){
    tab.addEventListener('click', function(){
      var c = tab.getAttribute('data-city-tab');
      tabs.forEach(function(t){ t.setAttribute('aria-pressed', String(t === tab)); });
      document.querySelectorAll('.list li[data-city]').forEach(function(li){ li.hidden = !(c === 'all' || li.getAttribute('data-city') === c); });
      document.querySelectorAll('.card.month').forEach(function(m){ m.hidden = !m.querySelector('li[data-city]:not([hidden])'); });
    });
  });
  var hash = location.hash.replace('#', '');
  if (hash === 'dubai' || hash === 'abudhabi') { var t = document.querySelector('[data-city-tab="' + hash + '"]'); if (t) t.click(); }

  /* Tiles tilt toward the pointer and catch the light. */
  if (!RM && window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('.tilt').forEach(function(t){
      t.addEventListener('pointermove', function(ev){
        var r = t.getBoundingClientRect();
        var x = (ev.clientX - r.left) / r.width, yy = (ev.clientY - r.top) / r.height;
        t.style.setProperty('--ry', ((x - 0.5) * 8).toFixed(2) + 'deg');
        t.style.setProperty('--rx', ((0.5 - yy) * 6).toFixed(2) + 'deg');
        t.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
        t.style.setProperty('--my', (yy * 100).toFixed(1) + '%');
      });
      t.addEventListener('pointerleave', function(){ t.style.setProperty('--rx', '0deg'); t.style.setProperty('--ry', '0deg'); });
    });
  }

  /* Country code guess from time zone. */
  var CC = {'Asia/Dubai':'+971','Asia/Kolkata':'+91','Asia/Calcutta':'+91','Europe/London':'+44','Asia/Riyadh':'+966','Asia/Qatar':'+974','Asia/Kuwait':'+965','Asia/Bahrain':'+973','Asia/Muscat':'+968','Asia/Karachi':'+92','Europe/Moscow':'+7','Asia/Shanghai':'+86','Asia/Singapore':'+65','Europe/Berlin':'+49','Europe/Paris':'+33','Africa/Johannesburg':'+27','Australia/Sydney':'+61','Africa/Lagos':'+234'};
  var guess = null;
  try { var tz = Intl.DateTimeFormat().resolvedOptions().timeZone; guess = CC[tz] || (tz.indexOf('America/') === 0 ? '+1' : null); } catch(e){}

  function download(href){
    var a = document.createElement('a'); a.href = href; a.download = href.split('/').pop();
    document.body.appendChild(a); a.click(); a.remove();
  }

  document.querySelectorAll('.gate').forEach(function(g){
    var form = g.querySelector('form');
    if (!form) return;
    var pdf = g.getAttribute('data-pdf');
    if (guess) { var sel = form.querySelector('[name=cc]'); if (sel) sel.value = guess; }
    if (known() && pdf) { g.classList.add('is-done'); var h = g.querySelector('.done h3'); if (h) h.textContent = 'Welcome back.'; }
    form.addEventListener('submit', function(ev){
      ev.preventDefault();
      var err = g.querySelector('.form-err');
      err.classList.remove('show');
      if (!form.checkValidity()) {
        form.classList.add('tried');
        err.textContent = 'Please fill in your name, phone and email, and tick the box.';
        err.classList.add('show');
        form.reportValidity();
        return;
      }
      err.textContent = err.getAttribute('data-msg');
      var num = form.querySelector('[name=num]').value.replace(/[^0-9]/g,'').replace(/^0+/,'');
      form.querySelector('[name=phone]').value = form.querySelector('[name=cc]').value + ' ' + num;
      var btn = form.querySelector('button[type=submit]');
      var label = btn.innerHTML;
      btn.disabled = true; btn.textContent = 'Sending…';
      var data = new FormData(form); data.delete('num'); data.delete('cc');
      fetch('/', { method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body:new URLSearchParams(data).toString() })
        .then(function(r){ if (!r.ok) throw new Error(r.status); remember(); g.classList.add('is-done'); unlock(); var h = g.querySelector('.done h3'); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: false }); } if (pdf) download(pdf); })
        .catch(function(){ err.classList.add('show'); })
        .then(function(){ btn.disabled = false; btn.innerHTML = label; });
    });
  });
})();

/* ---------- Investor cost calculator ---------- */
(function(){
  var root = document.querySelector('[data-calc]');
  if (!root) return;
  var f = root.querySelector('.calc-form');
  var out = function(k){ return root.querySelector('[data-out="' + k + '"]'); };
  var PEG = 3.6725;                                   /* AED per USD, fixed peg */
  var RATES = { USD: 1, GBP: 0.76596, INR: 92.5, EUR: 0.91684 }, ratesNote = 'Rates of 1 December 2026';
  var SYM = { AED: 'AED ', USD: '$', GBP: '£', INR: '₹', EUR: '€' };
  var mode = 'dxb-off';
  var R = {}; try { R = JSON.parse(document.getElementById('rates-data').textContent); } catch(e){}
  function pmt(P, annual, n){ var r = annual / 1200; if (n <= 0) return 0; return r === 0 ? P / n : P * r / (1 - Math.pow(1 + r, -n)); }
  window.__mdPmt = pmt;
  var q = new URLSearchParams(location.search);
  if (q.get('price')) f.price.value = q.get('price');
  if (q.get('e')) mode = q.get('e');

  fetch('https://api.frankfurter.dev/v1/latest?base=USD&symbols=GBP,INR,EUR')
    .then(function(r){ return r.json(); })
    .then(function(j){ if (j && j.rates) { RATES = Object.assign({ USD: 1 }, j.rates); ratesNote = 'Live rates, ' + j.date + ' (ECB via Frankfurter)'; calc(); } })
    .catch(function(){});

  function v(n){ var x = parseFloat(f[n].value); return isFinite(x) ? x : 0; }
  function money(aed){
    var c = f.ccy.value, x = c === 'AED' ? aed : aed / PEG * RATES[c];
    return SYM[c] + Math.round(x).toLocaleString('en-US');
  }
  function addMonths(d, m){ var r = new Date(d); r.setMonth(r.getMonth() + m); return r; }
  function fmtDate(d){ return d.toLocaleDateString('en-GB', { month: 'short', year: 'numeric' }); }

  function setMode(m){
    mode = m;
    root.querySelectorAll('[data-set]').forEach(function(b){ b.setAttribute('aria-pressed', String(b.getAttribute('data-set') === m)); });
    f.fee.value = m === 'auh' ? 2 : 4;
    if (typeof pickCat === 'function') pickCat();
    var ready = m === 'dxb-ready';
    ['booking','during','months','handover','post','postMonths'].forEach(function(n){ f[n].closest('.field').hidden = ready; });
    calc();
  }

  function calc(){
    var price = v('price'), fees = [], ready = mode === 'dxb-ready';
    var reg = price * v('fee') / 100;
    fees.push([mode === 'auh' ? 'Registration fee (' + v('fee') + '%, often split with the seller on resale)' : (ready ? 'DLD transfer fee (' + v('fee') + '%)' : 'DLD Oqood registration (' + v('fee') + '%)'), reg]);
    if (ready) {
      fees.push(['Title deed (typical)', 580]);
      fees.push(['Trustee office (typical, incl. VAT)', price < 500000 ? 2100 : 4200]);
      fees.push(['Agency fee (typical 2% + VAT)', price * 0.02 * 1.05]);
    } else if (mode !== 'auh') {
      fees.push(['Oqood admin fees', null]);
    }
    var loan = 0, bank = R.bank || {};
    if (f.mortgage.checked) {
      loan = price * v('ltv') / 100;
      fees.push(['Mortgage registration (0.25% of the loan + AED 290, typical)', loan * 0.0025 + 290]);
      fees.push(['Loan processing (up to ' + (bank.processing_pct || 1) + '% + VAT, ' + (bank.name || 'bank') + ')', loan * (bank.processing_pct || 1) / 100 * (1 + (bank.processing_vat || 5) / 100)]);
      fees.push(['Valuation (' + (bank.name || 'bank') + ', incl. VAT)', bank.valuation || 3150]);
    }
    var feeTotal = fees.reduce(function(s, x){ return s + (x[1] || 0); }, 0);
    out('fees').innerHTML = fees.map(function(x){ return '<div><dt>' + x[0] + '</dt><dd>' + (x[1] === null ? 'Small, confirm' : money(x[1])) + '</dd></div>'; }).join('') +
      '<div class="tot"><dt>All fees</dt><dd>' + money(feeTotal) + '</dd></div>';

    var rows = [], now = new Date(), before;
    if (ready) {
      if (loan > 0) {
        rows.push([fmtDate(now), 'Your part of the price at transfer', price - loan]);
        rows.push([fmtDate(now), 'Paid by the bank (mortgage)', loan]);
      } else rows.push([fmtDate(now), 'Full price at transfer', price]);
      before = price - loan + feeTotal;
    } else {
      var bk = v('booking'), du = v('during'), mo = Math.max(1, Math.round(v('months'))), ho = v('handover'), po = v('post'), pm = Math.max(1, Math.round(v('postMonths')));
      var sum = bk + du + ho + po;
      rows.push([fmtDate(now), 'Booking (' + bk + '%) plus fees', price * bk / 100 + feeTotal]);
      if (du > 0) rows.push([fmtDate(addMonths(now, 1)) + ' to ' + fmtDate(addMonths(now, mo)), du + '% over ' + mo + ' months, about ' + money(price * du / 100 / mo) + ' a month', price * du / 100]);
      rows.push([fmtDate(addMonths(now, mo)), 'On handover (' + ho + '%)', price * ho / 100]);
      if (po > 0) rows.push([fmtDate(addMonths(now, mo + 1)) + ' to ' + fmtDate(addMonths(now, mo + pm)), po + '% after handover over ' + pm + ' months', price * po / 100]);
      before = price * (bk + du) / 100 + feeTotal;
      if (Math.abs(sum - 100) > 0.01) rows.push(['', 'Check the plan: it adds up to ' + sum + '%, not 100%', null]);
    }
    out('sched').innerHTML = rows.map(function(r){ return '<li><time>' + r[0] + '</time><span>' + r[1] + '</span><b>' + (r[2] === null ? '' : money(r[2])) + '</b></li>'; }).join('');

    var rent = v('rent'), svc = v('service') * v('size');
    function put(k, val){
      var el = out(k);
      if (el.textContent === val) return;
      el.textContent = val;
      el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash');
    }
    put('total', money(price + feeTotal));
    put('before', money(before));
    put('gross', price ? (rent / price * 100).toFixed(1) + '%' : '–');
    put('net', price ? ((rent - svc) / price * 100).toFixed(1) + '%' : '–');
    var mo = root.querySelector('.mort-out');
    if (mo) mo.hidden = !f.mortgage.checked;
    if (f.mortgage.checked) {
      var cap = parseFloat(f.cat.value) || 100, years = Math.min(25, Math.max(1, v('years'))), n = Math.round(years * 12);
      var k = Math.min(n, Math.round(v('fixedYears') * 12)), eib = (R.eibor && R.eibor.m1) || 0, rev = eib + v('margin');
      var emi1 = pmt(loan, v('fixed'), n), r1 = v('fixed') / 1200;
      var bal = r1 === 0 ? loan - emi1 * k : loan * Math.pow(1 + r1, k) - emi1 * (Math.pow(1 + r1, k) - 1) / r1;
      var emi2 = k < n ? pmt(bal, rev, n - k) : 0, emi3 = k < n ? pmt(bal, rev + (R.stress_pp || 3), n - k) : 0;
      var interest = emi1 * k + emi2 * (n - k) - loan;
      emi1 = Math.ceil(emi1); emi2 = Math.ceil(emi2); emi3 = Math.ceil(emi3);
      var mrows = [
        ['Loan', money(loan) + ' (' + v('ltv') + '% of price)'],
        ['Monthly payment, first ' + (k / 12) + ' years at ' + v('fixed') + '%', money(emi1)],
        ['Monthly payment after that, at 1-month EIBOR ' + eib.toFixed(2) + '% + ' + v('margin') + '%', k < n ? money(emi2) : 'Not applicable'],
        ['If rates rise ' + (R.stress_pp || 3) + ' points after the fixed period (Central Bank stress test)', k < n ? money(emi3) : 'Not applicable'],
        ['Total interest over ' + years + ' years, if EIBOR stays where it is', money(interest)],
        ['Monthly income the bank will look for (payment under 50% of income at the stressed rate)', 'At least ' + money(Math.max(emi1, emi3) * 2)]
      ];
      var warn = v('ltv') > cap ? '<div class="warn"><dt>Above the Central Bank limit</dt><dd>' + cap + '% maximum for this case</dd></div>' : '';
      if (mode !== 'dxb-ready') warn += '<div class="note"><dt>Off-plan: the bank only lends up to 50% and pays after your own instalments, usually from handover.</dt><dd></dd></div>';
      out('mort').innerHTML = warn + mrows.map(function(x){ return '<div><dt>' + x[0] + '</dt><dd>' + x[1] + '</dd></div>'; }).join('');
    }
    out('fx').textContent = (f.ccy.value === 'AED' ? '' : ratesNote + '. AED is pegged at 3.6725 to the US dollar. ') + 'Typical fees from published schedules; I confirm exact figures for your unit. Not financial advice.';

    var bd = document.querySelector('input[name="breakdown"]');
    if (bd) bd.value = [mode, 'price AED ' + price, 'fees AED ' + Math.round(feeTotal), 'before keys AED ' + Math.round(before), 'rent AED ' + rent, f.mortgage.checked ? 'mortgage ' + v('ltv') + '% over ' + v('years') + 'y at ' + v('fixed') + '% fixed ' + v('fixedYears') + 'y then EIBOR+' + v('margin') + '%' : 'no mortgage'].join(' | ');
  }

  root.querySelectorAll('[data-set]').forEach(function(b){ b.addEventListener('click', function(){ setMode(b.getAttribute('data-set')); }); });
  f.addEventListener('input', calc);
  f.mortgage.addEventListener('change', function(){ root.querySelector('.mort').hidden = !f.mortgage.checked; calc(); });
  f.cat.addEventListener('change', function(){ f.ltv.value = f.cat.value; calc(); });
  function pickCat(){ if (!f.cat) return; var want = mode === 'dxb-ready' ? (v('price') > 5000000 ? '70' : '80') : '50'; f.cat.value = want; f.ltv.value = want; }
  if (q.get('m') === '1') { f.mortgage.checked = true; root.querySelector('.mort').hidden = false; }
  setMode(mode);
})();
