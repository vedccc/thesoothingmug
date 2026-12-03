(() => {
  'use strict';

  /* The hero carousel: one slide per tea. It turns on its own every few seconds,
     waits while the pointer or keyboard is on it, and stays still for people who
     asked for less motion. */

  const slides = [...document.querySelectorAll('#slides .slide')];
  const dots = [...document.querySelectorAll('#dots button')];
  const carousel = document.querySelector('.carousel');
  if (!slides.length || !carousel) return;

  const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  let current = 0;
  let timer = 0;

  const show = (index) => {
    current = (index + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.toggleAttribute('aria-hidden', i !== current);
      slide.classList.toggle('slide--on', i === current);
      slide.querySelectorAll('a, button').forEach((el) => { el.tabIndex = i === current && !el.hasAttribute('aria-hidden') ? 0 : -1; });
    });
    dots.forEach((dot, i) => {
      if (i === current) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
  };

  const rest = () => clearInterval(timer);
  const go = () => {
    rest();
    if (!calm.matches) timer = setInterval(() => show(current + 1), 6500);
  };

  carousel.addEventListener('click', (event) => {
    const dot = event.target.closest('[data-go]');
    const arrow = event.target.closest('[data-step]');
    if (dot) show(Number(dot.dataset.go));
    if (arrow) show(current + Number(arrow.dataset.step));
    if (dot || arrow) go();
  });

  carousel.addEventListener('pointerenter', rest);
  carousel.addEventListener('pointerleave', go);
  carousel.addEventListener('focusin', rest);
  carousel.addEventListener('focusout', go);
  document.addEventListener('visibilitychange', () => (document.hidden ? rest() : go()));

  show(0);
  go();
})();
