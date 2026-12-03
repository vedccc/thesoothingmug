(() => {
  'use strict';

  /* Shop filters: one moment of day and one need at a time. The chosen pair also
     lives in the address, so a link like shop.html?goal=Sleep opens filtered. */

  const cards = [...document.querySelectorAll('.products--shop .product')];
  const buttons = [...document.querySelectorAll('#filters [data-filter]')];
  const count = document.getElementById('filter-count');
  const empty = document.getElementById('shop-empty');
  if (!cards.length) return;

  const choice = { moment: 'All', goal: '' };

  const apply = () => {
    let shown = 0;
    cards.forEach((card) => {
      const ok = (choice.moment === 'All' || card.dataset.moment === choice.moment)
        && (!choice.goal || card.dataset.goal === choice.goal);
      card.hidden = !ok;
      if (ok) shown += 1;
    });
    buttons.forEach((b) => {
      const on = b.dataset.filter === 'moment' ? b.dataset.value === choice.moment : b.dataset.value === choice.goal;
      b.setAttribute('aria-pressed', String(on));
    });
    count.textContent = `${shown} ${shown === 1 ? 'tea' : 'teas'}`;
    empty.hidden = shown > 0;

    const params = new URLSearchParams();
    if (choice.moment !== 'All') params.set('moment', choice.moment);
    if (choice.goal) params.set('goal', choice.goal);
    const query = params.toString();
    history.replaceState(null, '', query ? `?${query}` : location.pathname);
  };

  buttons.forEach((b) => {
    b.addEventListener('click', () => {
      if (b.dataset.filter === 'moment') choice.moment = b.dataset.value;
      else choice.goal = choice.goal === b.dataset.value ? '' : b.dataset.value;   // a second press clears it
      apply();
    });
  });

  const params = new URLSearchParams(location.search);
  const wantMoment = params.get('moment');
  const wantGoal = params.get('goal');
  if (wantMoment && buttons.some((b) => b.dataset.filter === 'moment' && b.dataset.value === wantMoment)) choice.moment = wantMoment;
  if (wantGoal && buttons.some((b) => b.dataset.filter === 'goal' && b.dataset.value === wantGoal)) choice.goal = wantGoal;
  apply();
})();
