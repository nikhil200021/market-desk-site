(function(){
  var RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var KEY = 'md-known';
  function known(){ try { return localStorage.getItem(KEY) === '1'; } catch(e){ return false; } }
  function remember(){ try { localStorage.setItem(KEY, '1'); } catch(e){} }

  /* Line strips: scroll to the current stop, then run the train to it once. */
  document.querySelectorAll('.strip').forEach(function(strip){
    var here = strip.querySelector('.stop.here');
    if (!here) return;
    var target = here.offsetLeft + here.offsetWidth / 2 - strip.clientWidth / 2;
    strip.scrollLeft = Math.max(0, target);
    var train = strip.querySelector('.train');
    if (!train || RM) return;
    /* Centre of a stop's dot, in the strip's scroll coordinates, minus half the train. */
    var dock = function(li){
      var d = li.querySelector('.dot').getBoundingClientRect();
      var s = strip.getBoundingClientRect();
      return d.left - s.left + strip.scrollLeft + d.width / 2 - train.offsetWidth / 2;
    };
    var from = here.previousElementSibling || here;
    var go = function(){
      strip.scrollLeft = Math.max(0, here.offsetLeft + here.offsetWidth / 2 - strip.clientWidth / 2);
      train.classList.remove('run');
      train.style.setProperty('--x', dock(from) + 'px');
      train.getBoundingClientRect();
      train.classList.add('run', 'docked');
      train.style.setProperty('--x', dock(here) + 'px');
    };
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(go);
    var t;
    window.addEventListener('resize', function(){
      clearTimeout(t);
      t = setTimeout(function(){ train.classList.remove('run'); train.style.setProperty('--x', dock(here) + 'px'); }, 120);
    });
  });

  /* City tabs on the editions map. */
  var tabs = document.querySelectorAll('[data-city-tab]');
  tabs.forEach(function(tab){
    tab.addEventListener('click', function(){
      var c = tab.getAttribute('data-city-tab');
      tabs.forEach(function(t){ t.setAttribute('aria-pressed', String(t === tab)); });
      document.querySelectorAll('[data-city-panel]').forEach(function(p){
        p.hidden = !(c === 'all' || p.getAttribute('data-city-panel') === c);
      });
    });
  });

  /* Country code guess from time zone. */
  var CC = {'Asia/Dubai':'+971','Asia/Kolkata':'+91','Asia/Calcutta':'+91','Europe/London':'+44','Asia/Riyadh':'+966','Asia/Qatar':'+974','Asia/Kuwait':'+965','Asia/Bahrain':'+973','Asia/Muscat':'+968','Asia/Karachi':'+92','Europe/Moscow':'+7','Asia/Shanghai':'+86','Asia/Singapore':'+65','Europe/Berlin':'+49','Europe/Paris':'+33','Africa/Johannesburg':'+27','Australia/Sydney':'+61','Africa/Lagos':'+234'};
  var guess = null;
  try { var tz = Intl.DateTimeFormat().resolvedOptions().timeZone; guess = CC[tz] || (tz.indexOf('America/') === 0 ? '+1' : null); } catch(e){}

  function download(href){
    var a = document.createElement('a'); a.href = href; a.download = href.split('/').pop();
    document.body.appendChild(a); a.click(); a.remove();
  }

  document.querySelectorAll('.ticket').forEach(function(t){
    var form = t.querySelector('form');
    var pdf = t.getAttribute('data-pdf');
    if (guess) { var sel = form.querySelector('[name=cc]'); if (sel) sel.value = guess; }
    if (known() && pdf) {
      t.classList.add('is-done');
      var h = t.querySelector('.done h3'); if (h) h.textContent = 'Welcome back';
    }
    form.addEventListener('submit', function(ev){
      ev.preventDefault();
      var err = t.querySelector('.form-err');
      err.classList.remove('show');
      if (!form.checkValidity()) {
        form.classList.add('tried');
        err.textContent = 'Please fill in your name, phone and email, and tick the consent box.';
        err.classList.add('show');
        form.reportValidity();
        return;
      }
      err.textContent = err.getAttribute('data-msg');
      var num = form.querySelector('[name=num]').value.replace(/[^0-9]/g,'').replace(/^0+/,'');
      form.querySelector('[name=phone]').value = form.querySelector('[name=cc]').value + ' ' + num;
      var btn = form.querySelector('button[type=submit]');
      var label = btn.textContent;
      btn.disabled = true; btn.textContent = 'Sending…';
      var data = new FormData(form); data.delete('num'); data.delete('cc');
      fetch('/', { method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body:new URLSearchParams(data).toString() })
        .then(function(r){ if (!r.ok) throw new Error(r.status); remember(); t.classList.add('is-done'); if (pdf) download(pdf); })
        .catch(function(){ err.classList.add('show'); })
        .then(function(){ btn.disabled = false; btn.textContent = label; });
    });
  });
})();
