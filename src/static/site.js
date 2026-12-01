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
