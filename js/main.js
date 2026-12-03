(() => {
  'use strict';

  /* Fill these in once the accounts exist. Until then the site says so honestly. */
  const CHECKOUT_URL = '';     // a checkout link from your shop or payment provider
  const LETTER_ENDPOINT = '';  // a sign-up address from your mailing service
  const FREE_DELIVERY_FROM = 999;

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const money = (amount) => '₹' + amount.toLocaleString('en-IN');

  /* ---------- Menu on small screens ---------- */

  const masthead = $('.masthead');
  const menuToggle = $('#menu-toggle');

  const setMenu = (open) => {
    masthead.dataset.menu = open ? 'open' : 'closed';
    menuToggle.setAttribute('aria-expanded', String(open));
  };

  menuToggle.addEventListener('click', () => {
    setMenu(menuToggle.getAttribute('aria-expanded') !== 'true');
  });

  $('#menu').addEventListener('click', (event) => {
    if (event.target.closest('a')) setMenu(false);
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') setMenu(false);
  });

  /* ---------- Basket ---------- */

  const STORE_KEY = 'soothing-mug-basket';

  // One catalogue for every page, so a basket filled on one page is still there on the next.
  const catalogue = new Map();
  [['green-tea', 'Green Tea', 225, 545], ['chamomile-tea', 'Chamomile Tea', 245, 595], ['lavender-tea', 'Lavender Tea', 265, 645]]
    .forEach(([id, name, box, pack]) => {
      catalogue.set(`${id}-10`, { name: `${name}, 10 g box`, price: box });
      catalogue.set(`${id}-40`, { name: `${name}, 40 g pack`, price: pack });
    });

  const readBasket = () => {
    try {
      const saved = JSON.parse(localStorage.getItem(STORE_KEY)) || {};
      const clean = {};
      for (const [id, qty] of Object.entries(saved)) {
        if (catalogue.has(id) && Number.isInteger(qty) && qty > 0 && qty < 100) clean[id] = qty;
      }
      return clean;
    } catch {
      return {};
    }
  };

  const saveBasket = () => {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(basket));
    } catch {
      /* Private browsing or a full disk: the basket still works for this visit. */
    }
  };

  let basket = readBasket();

  const drawer = $('#basket');
  const openButton = $('#basket-open');
  const countBadge = $('#basket-count');
  const linesList = $('#basket-lines');
  const lineTemplate = $('#basket-line');
  const emptyState = $('#basket-empty');
  const foot = $('#basket-foot');
  const subtotalEl = $('#basket-subtotal');
  const deliveryEl = $('#basket-delivery');
  const checkoutNote = $('#basket-note');
  const live = $('#basket-live');

  const itemCount = () => Object.values(basket).reduce((sum, qty) => sum + qty, 0);
  const subtotal = () =>
    Object.entries(basket).reduce((sum, [id, qty]) => sum + catalogue.get(id).price * qty, 0);
  const plural = (n) => `${n} ${n === 1 ? 'item' : 'items'}`;

  function renderBasket() {
    const count = itemCount();
    countBadge.textContent = count;
    openButton.setAttribute('aria-label', `Open basket, ${plural(count)}`);

    linesList.replaceChildren(
      ...Object.entries(basket).map(([id, qty]) => {
        const item = catalogue.get(id);
        const line = lineTemplate.content.firstElementChild.cloneNode(true);
        line.dataset.line = id;
        $('.line__name', line).textContent = item.name;
        $('.line__total', line).textContent = money(item.price * qty);
        $('.line__count', line).textContent = qty;
        $('[data-step="-1"]', line).setAttribute('aria-label', `One fewer ${item.name}`);
        $('[data-step="1"]', line).setAttribute('aria-label', `One more ${item.name}`);
        $('[data-remove]', line).setAttribute('aria-label', `Remove ${item.name}`);
        return line;
      })
    );

    emptyState.hidden = count > 0;
    foot.hidden = count === 0;
    const total = subtotal();
    subtotalEl.textContent = money(total);
    deliveryEl.textContent = total >= FREE_DELIVERY_FROM
      ? 'Delivery is complimentary.'
      : `Add ${money(FREE_DELIVERY_FROM - total)} more for complimentary delivery.`;
    if (count === 0) checkoutNote.hidden = true;
  }

  function setQuantity(id, qty) {
    if (qty <= 0) delete basket[id];
    else basket[id] = Math.min(qty, 99);
    saveBasket();
    renderBasket();
  }

  // A product block holds its own size choice (a select or radios) and quantity, if any.
  const chosenVariant = (holder) => {
    const select = $('[data-variant]', holder);
    if (select) return select.value;
    const radio = $('input[name="size"]:checked', holder);
    if (radio) return radio.value;
    return `${holder.dataset.id}-40`;
  };

  const chosenQty = (holder) => {
    const input = $('input[name="qty"]', holder);
    const n = input ? parseInt(input.value, 10) : 1;
    return Number.isInteger(n) && n > 0 ? Math.min(n, 20) : 1;
  };

  $$('[data-add]').forEach((button) => {
    const holder = button.closest('[data-id]');
    const label = button.textContent;
    let revert = 0;

    button.addEventListener('click', () => {
      const id = chosenVariant(holder);
      const qty = chosenQty(holder);
      setQuantity(id, (basket[id] || 0) + qty);
      live.textContent = `${catalogue.get(id).name} added. ${plural(itemCount())} in your basket.`;
      button.textContent = 'Added';
      clearTimeout(revert);
      revert = setTimeout(() => {
        button.textContent = label;
      }, 1600);
    });
  });

  // The shown price follows the chosen size.
  $$('[data-id]').forEach((holder) => {
    const out = $('[data-price-out]', holder);
    if (!out) return;
    holder.addEventListener('change', (event) => {
      const field = event.target.closest('[data-variant], input[name="size"]');
      if (!field) return;
      const price = field.tagName === 'SELECT' ? field.selectedOptions[0].dataset.price : field.dataset.price;
      out.textContent = money(Number(price));
    });
  });

  linesList.addEventListener('click', (event) => {
    const line = event.target.closest('[data-line]');
    if (!line) return;
    const id = line.dataset.line;
    const step = event.target.closest('[data-step]');

    if (step) {
      const direction = Number(step.dataset.step);
      setQuantity(id, (basket[id] || 0) + direction);
      // The list is rebuilt, so put the keyboard back where it was.
      const again = $(`[data-line="${id}"] [data-step="${direction}"]`, linesList);
      (again || $('#basket-close')).focus();
    } else if (event.target.closest('[data-remove]')) {
      setQuantity(id, 0);
      $('#basket-close').focus();
    }
  });

  openButton.addEventListener('click', () => drawer.showModal());
  $('#basket-close').addEventListener('click', () => drawer.close());

  // A click on the dimmed area outside the drawer closes it.
  drawer.addEventListener('click', (event) => {
    if (event.target === drawer) drawer.close();
  });

  // Links inside the drawer lead back into the site, so close the drawer first.
  ['#basket-browse', '#basket-letter'].forEach((selector) => {
    const link = $(selector);
    if (link) link.addEventListener('click', () => drawer.close());
  });

  $('#basket-checkout').addEventListener('click', () => {
    if (CHECKOUT_URL) {
      window.location.href = CHECKOUT_URL;
    } else {
      checkoutNote.hidden = false;
    }
  });

  renderBasket();

  /* ---------- Steep timer ---------- */

  const ritual = $('#ritual');
  if (ritual) {
    const cup = $('#steep-cup');
    const ring = $('#steep-ring');
    const timeEl = $('#steep-time');
    const statusEl = $('#steep-status');
    const mainButton = $('#steep-main');
    const resetButton = $('#steep-reset');
    const teaField = $('#steep-teas');
    const teaInputs = $$('input[name="steep-tea"]');
    const chimeToggle = $('#steep-chime');
    const thoughts = $$('#thoughts li');
    const pageTitle = document.title;

    const MAIN_LABEL = { idle: 'Start steeping', running: 'Pause', paused: 'Carry on', done: 'Steep another cup' };
    const STATUS = {
      idle: 'Water just off the boil for the herbal teas, a little cooler for green tea, and a saucer over the mug to keep the aroma in.',
      running: 'Steeping. Read one thought at a time; there is no need to hurry to the next.',
      paused: 'Paused. The tea is still steeping in your mug, so carry on when you are ready.',
      done: 'Your tea is ready. Lift the leaves out and sip slowly.',
    };

    const steep = { state: 'idle', duration: 0, remaining: 0, endsAt: 0 };
    let ticker = 0;
    let audio = null;

    const clock = (ms) => {
      const seconds = Math.ceil(ms / 1000);
      return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
    };

    function paint() {
      const progress = steep.duration ? 1 - steep.remaining / steep.duration : 0;
      const steeping = steep.state === 'running' || steep.state === 'paused';
      const current = Math.min(thoughts.length - 1, Math.floor(progress * thoughts.length));

      timeEl.textContent = clock(steep.remaining);
      cup.style.setProperty('--steep', progress.toFixed(3));
      ring.style.strokeDasharray = `${(progress * 100).toFixed(2)} 100`;

      thoughts.forEach((thought, index) => {
        if (steeping && index === current) thought.setAttribute('aria-current', 'step');
        else thought.removeAttribute('aria-current');
      });

      document.title = steep.state === 'running' ? `${clock(steep.remaining)} steeping | ${pageTitle}` : pageTitle;
    }

    function setState(state) {
      steep.state = state;
      ritual.dataset.steep = state;
      mainButton.textContent = MAIN_LABEL[state];
      resetButton.hidden = !(state === 'running' || state === 'paused');
      teaField.disabled = state === 'running' || state === 'paused';
      statusEl.textContent = STATUS[state];
      paint();
    }

    function chooseTea(input) {
      steep.duration = Number(input.dataset.minutes) * 60000;
      steep.remaining = steep.duration;
      cup.style.setProperty('--tea', input.dataset.colour);
      setState('idle');
    }

    // The timer counts down to a fixed moment on the clock, so a sleeping tab
    // or a slow frame can never make it drift.
    function tick() {
      steep.remaining = Math.max(0, steep.endsAt - Date.now());
      if (steep.remaining === 0) {
        clearInterval(ticker);
        setState('done');
        chime();
      } else {
        paint();
      }
    }

    function run() {
      steep.endsAt = Date.now() + steep.remaining;
      setState('running');
      clearInterval(ticker);
      ticker = setInterval(tick, 250);
    }

    function hold() {
      clearInterval(ticker);
      steep.remaining = Math.max(0, steep.endsAt - Date.now());
      setState('paused');
    }

    function startOver() {
      clearInterval(ticker);
      steep.remaining = steep.duration;
      setState('idle');
    }

    // Browsers only allow sound that begins with a click, so the audio is
    // switched on when the timer starts and used when it ends.
    function prepareChime() {
      if (audio || !chimeToggle.checked) return;
      try {
        const Context = window.AudioContext || window.webkitAudioContext;
        audio = new Context();
      } catch {
        audio = null;
      }
    }

    function chime() {
      if (!audio || !chimeToggle.checked) return;
      try {
        audio.resume();
        const now = audio.currentTime;
        [[523.25, 0], [783.99, 0.5]].forEach(([pitch, delay]) => {
          const tone = audio.createOscillator();
          const volume = audio.createGain();
          tone.type = 'sine';
          tone.frequency.value = pitch;
          volume.gain.setValueAtTime(0.0001, now + delay);
          volume.gain.exponentialRampToValueAtTime(0.2, now + delay + 0.04);
          volume.gain.exponentialRampToValueAtTime(0.0001, now + delay + 2.6);
          tone.connect(volume).connect(audio.destination);
          tone.start(now + delay);
          tone.stop(now + delay + 2.7);
        });
      } catch {
        /* No sound available. The words on screen still say the tea is ready. */
      }
    }

    mainButton.addEventListener('click', () => {
      if (steep.state === 'idle') {
        prepareChime();
        run();
      } else if (steep.state === 'running') {
        hold();
      } else if (steep.state === 'paused') {
        prepareChime();
        run();
      } else {
        startOver();
      }
    });

    resetButton.addEventListener('click', () => {
      startOver();
      mainButton.focus();
    });

    chimeToggle.addEventListener('change', prepareChime);
    teaInputs.forEach((input) => input.addEventListener('change', () => chooseTea(input)));
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden && steep.state === 'running') tick();
    });

    chooseTea(teaInputs.find((input) => input.checked) || teaInputs[0]);
  }

  /* ---------- The slow letter ---------- */

  const letterForm = $('#letter-form');
  if (!letterForm) return;
  const letterEmail = $('#letter-email');
  const letterStatus = $('#letter-status');

  const say = (message, kind = 'info') => {
    letterStatus.textContent = message;
    letterStatus.dataset.kind = kind;
    letterEmail.setAttribute('aria-invalid', String(kind === 'error'));
  };

  letterEmail.addEventListener('input', () => {
    if (letterStatus.dataset.kind === 'error') say('');
  });

  letterForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const address = letterEmail.value.trim();

    if (!address) {
      say('Enter your email address so we know where to send the letter.', 'error');
      letterEmail.focus();
      return;
    }

    if (!letterEmail.validity.valid) {
      say('That address looks incomplete. Check it and try again.', 'error');
      letterEmail.focus();
      return;
    }

    if (!LETTER_ENDPOINT) {
      say("The letter isn't open for sign-ups yet, so we have not saved your address. Please come back soon.");
      return;
    }

    try {
      const response = await fetch(LETTER_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: address }),
      });
      if (!response.ok) throw new Error(String(response.status));
      letterForm.reset();
      say("You're on the list. The next letter will find you.");
    } catch {
      say("We couldn't add you just now. Check your connection and try again.", 'error');
    }
  });
})();
