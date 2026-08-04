document.addEventListener('DOMContentLoaded', function () {
  // Nav: fondo al hacer scroll
  var nav = document.querySelector('.site-nav');
  if (nav) {
    window.addEventListener('scroll', function () {
      nav.classList.toggle('is-scrolled', window.scrollY > 16);
    });
  }

  // Nav: menu movil
  var toggle = document.querySelector('.nav-toggle');
  var links = document.querySelector('.nav-links');
  if (toggle && links) {
    toggle.addEventListener('click', function () {
      links.classList.toggle('is-open');
    });
    links.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { links.classList.remove('is-open'); });
    });
  }

  // Revelado al hacer scroll
  var revealables = document.querySelectorAll('.reveal, .schema-diagram');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.18 });
    revealables.forEach(function (el) { io.observe(el); });
  } else {
    revealables.forEach(function (el) { el.classList.add('is-visible'); });
  }

  // Modal de confirmacion de telefono (sin dependencias)
  var form = document.getElementById('form-contacto');
  var phoneInput = document.getElementById('phoneInput');
  var modal = document.getElementById('phoneModal');
  if (form && phoneInput && modal) {
    var allowSubmit = false;
    var openModal = function () { modal.classList.add('is-open'); };
    var closeModal = function () { modal.classList.remove('is-open'); };

    form.addEventListener('submit', function (e) {
      if (allowSubmit) return;
      if (phoneInput.value.trim() === '') {
        e.preventDefault();
        openModal();
      }
    });

    modal.querySelectorAll('[data-modal-skip]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        allowSubmit = true;
        closeModal();
        form.submit();
      });
    });
    modal.querySelectorAll('[data-modal-fill]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        closeModal();
        phoneInput.focus();
      });
    });
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeModal();
    });
  }
});
