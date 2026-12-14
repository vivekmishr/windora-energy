/* Vehicle services site: menu + vehicle check form.
   Until the payment and provider backend is live, a check request is handed to
   WhatsApp: the vehicle number goes only into the message the customer sends.
   Nothing is posted to this website. */
(function () {
  'use strict';

  var cfg = window.SITE || {};

  // Mobile menu
  var btn = document.getElementById('menuBtn');
  var links = document.getElementById('navLinks');
  if (btn && links) {
    btn.addEventListener('click', function () {
      var open = links.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  // Mark the current section in the menu.
  if (links) {
    var path = location.pathname;
    links.querySelectorAll('a').forEach(function (a) {
      var href = a.getAttribute('href');
      var match = href === '/' ? path === '/' : path.indexOf(href) === 0;
      if (match) a.setAttribute('aria-current', 'page');
    });
  }

  // Indian registration numbers: standard (MH12AB1234, DL3C1234, KA011234)
  // and Bharat series (22BH1234AB). Spaces and dashes are ignored.
  var STANDARD = /^[A-Z]{2}[0-9]{1,2}[A-Z]{0,3}[0-9]{4}$/;
  var BHARAT = /^[0-9]{2}BH[0-9]{4}[A-Z]{1,2}$/;

  function normalise(value) {
    return String(value || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  }

  function isValidPlate(plate) {
    return STANDARD.test(plate) || BHARAT.test(plate);
  }

  function pretty(plate) {
    if (BHARAT.test(plate)) return plate.replace(/^(\d{2})(BH)(\d{4})([A-Z]+)$/, '$1 $2 $3 $4');
    var m = plate.match(/^([A-Z]{2})(\d{1,2})([A-Z]{0,3})(\d{4})$/);
    return m ? [m[1], m[2], m[3], m[4]].filter(Boolean).join(' ') : plate;
  }

  function waLink(text) {
    return 'https://wa.me/' + cfg.wa + '?text=' + encodeURIComponent(text);
  }

  document.querySelectorAll('form.check').forEach(function (form) {
    var input = form.querySelector('.plate');
    var field = input && input.closest('.f');
    var consentBox = form.querySelector('input[name=consent]');
    var consentRow = consentBox && consentBox.closest('.consent');
    var done = form.querySelector('.done');
    if (!input) return;

    input.addEventListener('input', function () {
      if (field) field.classList.remove('bad');
    });
    if (consentBox) consentBox.addEventListener('change', function () {
      if (consentRow) consentRow.classList.remove('bad');
    });

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var plate = normalise(input.value);
      var ok = true;

      if (!isValidPlate(plate)) {
        if (field) field.classList.add('bad');
        input.focus();
        ok = false;
      }
      if (consentBox && !consentBox.checked) {
        if (consentRow) consentRow.classList.add('bad');
        if (ok) consentBox.focus();
        ok = false;
      }
      if (!ok) return;

      var chosen = form.querySelector('input[name=service]:checked');
      var service = chosen ? chosen.value : (form.dataset.service || 'Full vehicle report');
      var price = chosen ? chosen.dataset.price : form.dataset.price;
      var text = 'Hi, I would like a ' + service + ' for vehicle ' + pretty(plate) +
        (price ? ' (Rs ' + price + ')' : '') + '. I consent to this lookup.';

      window.open(waLink(text), '_blank', 'noopener');
      if (done) {
        done.textContent = 'WhatsApp opened with your request for ' + pretty(plate) +
          '. Send the message and we will reply with the payment link.';
        done.classList.add('show');
      }
    });
  });

  // Expose for tests in the browser console.
  window.__plate = { normalise: normalise, isValidPlate: isValidPlate, pretty: pretty };
})();
