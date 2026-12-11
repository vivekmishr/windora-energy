/* FASTag Service — main.js */
(function () {
  // Loader
  // Navbar scroll state + back-to-top
  var navbar = document.getElementById('navbar');
  var toTop = document.getElementById('toTop');
  function onScroll() {
    var y = window.scrollY;
    if (navbar) navbar.classList.toggle('scrolled', y > 40);
    if (toTop) toTop.classList.toggle('show', y > 500);
    spyNav();
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  if (toTop) toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });

  // Mobile menu
  var burger = document.getElementById('hamburger');
  var menu = document.getElementById('navMenu');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      burger.classList.toggle('active');
      menu.classList.toggle('open');
    });
    menu.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () {
        burger.classList.remove('active');
        menu.classList.remove('open');
      });
    });
  }

  // Mark the menu item for the section this page belongs to.
  if (menu) {
    var path = location.pathname;
    var section = { '/services': '/services/', '/banks': '/banks/', '/pricing': '/pricing', '/blog': '/blog/', '/help': '/blog/' };
    var current = path === '/' ? '/' : null;
    Object.keys(section).forEach(function (prefix) { if (path.indexOf(prefix) === 0) current = section[prefix]; });
    menu.querySelectorAll('a:not(.nav-cta)').forEach(function (a) {
      if (current && a.getAttribute('href') === current) { a.classList.add('active'); a.setAttribute('aria-current', 'page'); }
    });
  }

  // Scroll-spy active nav link
  var sections = document.querySelectorAll('section[id]');
  var links = document.querySelectorAll('.nav-menu a[href^="#"]');
  function spyNav() {
    var cur = '';
    sections.forEach(function (s) {
      if (window.scrollY >= s.offsetTop - 130) cur = s.getAttribute('id');
    });
    links.forEach(function (a) {
      a.classList.toggle('active', a.getAttribute('href') === '#' + cur);
    });
  }

  // Typing effect
  var typeEl = document.getElementById('typing');
  if (typeEl) {
    var words = (typeEl.dataset.words || 'cars,bikes,trucks,fleets').split(',');
    var wi = 0, ci = 0, del = false;
    (function tick() {
      var w = words[wi];
      typeEl.textContent = w.substring(0, ci);
      if (!del && ci < w.length) { ci++; setTimeout(tick, 90); }
      else if (del && ci > 0) { ci--; setTimeout(tick, 45); }
      else {
        if (!del) { del = true; setTimeout(tick, 1300); }
        else { del = false; wi = (wi + 1) % words.length; setTimeout(tick, 220); }
      }
    })();
  }

  // Reveal on scroll
  var revs = document.querySelectorAll('.reveal');
  var ro = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); ro.unobserve(e.target); }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -50px 0px' });
  revs.forEach(function (el) { ro.observe(el); });

  // Content must never be stuck invisible. If the observer does not report --
  // an occluded tab, a zero-size viewport, a blocked script -- reveal
  // everything anyway. Also reveal at once for anyone who prefers no motion.
  function revealAll() { revs.forEach(function (el) { el.classList.add('in'); }); }
  try {
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) revealAll();
  } catch (e) { /* older browsers */ }
  setTimeout(revealAll, 1200);

  // Counters
  var counters = document.querySelectorAll('[data-count]');
  var co = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting && !e.target.dataset.done) {
        e.target.dataset.done = '1';
        var target = parseFloat(e.target.dataset.count);
        var suffix = e.target.dataset.suffix || '';
        var dur = 1600, start = performance.now();
        (function step(now) {
          var p = Math.min((now - start) / dur, 1);
          var eased = 1 - Math.pow(1 - p, 3);
          var val = target * eased;
          e.target.textContent = (target % 1 === 0 ? Math.floor(val) : val.toFixed(1)).toLocaleString() + suffix;
          if (p < 1) requestAnimationFrame(step);
          else e.target.textContent = target.toLocaleString() + suffix;
        })(start);
      }
    });
  }, { threshold: 0.5 });
  counters.forEach(function (el) { co.observe(el); });

  // Same failsafe for the stat counters.
  setTimeout(function () {
    counters.forEach(function (el) {
      if (!el.dataset.done) { el.dataset.done = '1'; el.textContent = el.dataset.count; }
    });
  }, 1400);

  // Vehicle number -> pre-filled WhatsApp message.
  // Deliberately no network call and no form action: the registration number
  // never leaves this page except inside the message the user chooses to send.
  // That is the whole point of the design -- an open server-side lookup would
  // mean processing other people's vehicle data on our side.
  document.querySelectorAll('form.vchk').forEach(function (f) {
    var input = f.querySelector('input[name="vrn"]');
    var err = f.querySelector('.vchk-err');
    if (!input || !err) return;
    // MH12AB1234, DL1CAB1234, UP16A1234 ... and the BH series 22BH1234AA
    var STD = /^[A-Z]{2}[0-9]{1,2}[A-Z]{0,3}[0-9]{4}$/;
    var BH = /^[0-9]{2}BH[0-9]{4}[A-Z]{1,2}$/;

    input.addEventListener('input', function () {
      var pos = input.selectionStart, up = input.value.toUpperCase();
      if (up !== input.value) { input.value = up; input.setSelectionRange(pos, pos); }
      err.hidden = true;
    });

    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = input.value.toUpperCase().replace(/[^A-Z0-9]/g, '');
      if (!STD.test(v) && !BH.test(v)) {
        err.textContent = f.getAttribute('data-err');
        err.hidden = false;
        input.focus();
        return;
      }
      var msg = f.getAttribute('data-msg').replace('{v}', v);
      window.open('https://wa.me/' + f.getAttribute('data-wa') + '?text=' + encodeURIComponent(msg),
                  '_blank', 'noopener');
    });
  });

  // FAQ accordion
  document.querySelectorAll('.faq-q').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var item = btn.closest('.faq-item');
      var ans = item.querySelector('.faq-a');
      var open = item.classList.contains('open');
      document.querySelectorAll('.faq-item.open').forEach(function (o) {
        o.classList.remove('open');
        o.querySelector('.faq-a').style.maxHeight = null;
      });
      if (!open) { item.classList.add('open'); ans.style.maxHeight = ans.scrollHeight + 'px'; }
    });
  });

  // The same enquiry, as a WhatsApp message. FormSubmit answers success:true
  // whether or not the destination address has been confirmed, so a "sent"
  // response is not proof of delivery -- and email is otherwise the only path
  // an enquiry can take. This gives every submission a second one.
  function enquiryWa(form) {
    var lines = ['FASTag enquiry from fasttagservice.in'];
    ['Name', 'Phone', 'Vehicle', 'Service', 'Message'].forEach(function (n) {
      var el = form.querySelector('[name="' + n + '"]');
      if (!el) return;
      var v = el.tagName === 'SELECT'
        ? (el.options[el.selectedIndex] || {}).text || ''
        : el.value;
      v = (v || '').trim();
      if (v) lines.push(n + ': ' + v);
    });
    lines.push('Page: ' + location.pathname);
    return 'https://wa.me/919452181700?text=' + encodeURIComponent(lines.join('\n'));
  }

  // Contact form -> email (FormSubmit). Email is the only delivery path,
  // so failures must surface rather than silently losing the enquiry.
  var form = document.getElementById('contactForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var honey = form.querySelector('[name="_honey"]');
      if (honey && honey.value) return;

      var btn = form.querySelector('button[type="submit"]');
      var original = btn ? btn.innerHTML : '';
      var note = form.querySelector('.form-note');
      if (btn) { btn.disabled = true; btn.textContent = 'Sending…'; }

      fetch(form.getAttribute('action'), {
        method: 'POST',
        headers: { 'Accept': 'application/json' },
        body: new FormData(form)
      })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (d) {
          if (d.success !== true && d.success !== 'true') throw new Error('not sent');
          var wa = document.getElementById('formWa');
          if (wa) wa.href = enquiryWa(form);
          form.classList.add('is-sent');
          var done = document.getElementById('formDone');
          if (done) done.classList.add('show');
        })
        .catch(function () {
          if (btn) { btn.disabled = false; btn.innerHTML = original; }
          if (note) {
            note.textContent = 'Sorry — that didn’t go through. Send it to us on WhatsApp instead, it is already filled in.';
            note.style.color = '#B91C1C';
          }
          var fail = document.getElementById('formWaFail');
          if (fail) { fail.href = enquiryWa(form); fail.hidden = false; }
        });
    });
  }

  // Year
  var y = document.getElementById('year');
  if (y) y.textContent = new Date().getFullYear();
})();
