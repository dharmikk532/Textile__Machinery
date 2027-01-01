(function () {
  'use strict';

  // Accessible mobile navigation drawer toggle
  var toggle = document.querySelector('[data-nav-toggle]');
  var menu = document.getElementById('primary-nav-menu');

  if (toggle && menu) {
    var setOpen = function (isOpen) {
      menu.classList.toggle('is-open', isOpen);
      toggle.setAttribute('aria-expanded', String(isOpen));
      toggle.setAttribute('aria-label', isOpen ? 'Close navigation menu' : 'Open navigation menu');
    };

    toggle.addEventListener('click', function () {
      var expanded = toggle.getAttribute('aria-expanded') === 'true';
      setOpen(!expanded);
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth > 1080 && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
      }
    });
  }

  // Ensure accessible aria-invalid and aria-describedby on fields with server-side errors
  document.querySelectorAll('.form-group.has-error').forEach(function (group) {
    var control = group.querySelector('input, select, textarea');
    var errorEl = group.querySelector('.form-error');
    if (control) {
      control.setAttribute('aria-invalid', 'true');
      if (errorEl) {
        if (!errorEl.id && control.id) {
          errorEl.id = control.id + '-error';
        }
        if (errorEl.id) {
          control.setAttribute('aria-describedby', errorEl.id);
        }
      }
    }
  });

  // Dismissible alert banners
  document.querySelectorAll('[data-dismiss-alert]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var alert = btn.closest('.alert');
      if (alert) {
        alert.remove();
      }
    });
  });

  // Machinery detail gallery image switcher
  var mainImg = document.getElementById('gallery-main-image');
  var thumbBtns = document.querySelectorAll('[data-gallery-src]');
  if (mainImg && thumbBtns.length > 0) {
    thumbBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var newSrc = btn.getAttribute('data-gallery-src');
        var newAlt = btn.getAttribute('data-gallery-alt') || mainImg.alt;
        if (newSrc) {
          mainImg.src = newSrc;
          mainImg.alt = newAlt;
        }
        thumbBtns.forEach(function (b) { b.classList.remove('active'); });
        btn.classList.add('active');
      });
    });
  }

  // Delete confirmation prompt for destructive staff actions
  document.querySelectorAll('form[data-confirm]').forEach(function (form) {
    form.addEventListener('submit', function (event) {
      var msg = form.getAttribute('data-confirm') || 'Are you sure?';
      if (!window.confirm(msg)) {
        event.preventDefault();
      }
    });
  });

  // Auto-disable price field when "Price on request" is checked
  var porCheckbox = document.getElementById('id_price_on_request');
  var priceInput = document.getElementById('id_price');
  if (porCheckbox && priceInput) {
    var syncPriceState = function () {
      priceInput.disabled = porCheckbox.checked;
      if (porCheckbox.checked) {
        priceInput.removeAttribute('required');
      }
    };
    porCheckbox.addEventListener('change', syncPriceState);
    syncPriceState();
  }
})();
