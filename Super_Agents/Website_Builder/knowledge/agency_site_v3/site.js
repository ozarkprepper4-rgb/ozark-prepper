/* Ozark AI Foundry v3 — staging, minimal, no dependencies. */
(function () {
  // Reveal on scroll, respecting reduced motion.
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
      });
    }, { threshold: 0.15 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Close the mobile menu after tapping a link (kept from v2 for safety).
  var nav = document.getElementById('nav-links');
  if (nav) {
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') nav.classList.remove('open');
    });
  }

  // Current year.
  var yr = document.querySelector('.yr');
  if (yr) yr.textContent = new Date().getFullYear();
})();
