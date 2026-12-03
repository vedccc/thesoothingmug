(() => {
  'use strict';

  /* Product page: the small photographs swap the large one, and the quantity
     buttons step the number. Sizes and the basket itself are handled in main.js. */

  const main = document.getElementById('gallery-main');
  const img = document.getElementById('gallery-img');
  const thumbs = [...document.querySelectorAll('.pdp__thumb')];
  const tint = [...main.classList].find((c) => c.startsWith('product__photo--'));

  thumbs.forEach((thumb) => {
    thumb.addEventListener('click', () => {
      img.src = thumb.dataset.src;
      img.alt = thumb.querySelector('img').alt;
      main.dataset.kind = thumb.dataset.kind;
      main.classList.toggle(tint, thumb.dataset.kind === 'pack');
      thumbs.forEach((t) => t.setAttribute('aria-pressed', String(t === thumb)));
    });
  });

  const qty = document.getElementById('qty');
  document.querySelectorAll('[data-qty]').forEach((button) => {
    button.addEventListener('click', () => {
      const n = parseInt(qty.value, 10) || 1;
      qty.value = Math.min(20, Math.max(1, n + Number(button.dataset.qty)));
    });
  });

  document.getElementById('buy').addEventListener('submit', (event) => event.preventDefault());
})();
