(() => {
  'use strict';

  /* The botanicals page. Each plant draws itself as the reader scrolls through its story,
     and a few loose leaves, petals and buds drift down the section at the same time. */

  const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  const sections = [...document.querySelectorAll('.plant')];
  if (!sections.length) return;

  // Which loose pieces fall for which plant, and how big each kind is drawn.
  const PIECES = {
    tea: [['leaf', 80, 40]],
    chamomile: [['petal', 42, 16], ['petal', 42, 16], ['daisy', 48, 48]],
    lavender: [['floret', 40, 18], ['floret', 40, 18], ['sprig', 96, 44]],
  };

  // A small repeatable random, so the page looks the same on every visit.
  let seed = 7;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };

  const plants = sections.map((section) => {
    const plate = section.querySelector('.sketch');
    const fall = section.querySelector('.fall');
    const kinds = PIECES[section.dataset.plant] || [];
    const bits = [];

    if (fall && kinds.length && !calm.matches) {
      for (let i = 0; i < 14; i += 1) {
        const [name, w, h] = kinds[i % kinds.length];
        const depth = 0.45 + rand() * 0.55;              // nearer pieces are bigger, faster, darker
        const el = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        el.setAttribute('class', 'bit');
        el.setAttribute('viewBox', `0 0 ${w} ${h}`);
        el.style.width = `${Math.round(w * (0.75 + depth * 0.75))}px`;
        el.style.left = `${4 + rand() * 90}%`;
        el.style.opacity = (0.3 + depth * 0.5).toFixed(2);
        const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
        use.setAttribute('href', `#bit-${name}`);
        el.append(use);
        fall.append(el);
        bits.push({ el, depth, phase: rand(), spin: (rand() - 0.5) * 540, tilt: rand() * 360, sway: 2 + rand() * 4 });
      }
    }
    return { section, plate, bits, top: 0, height: 0 };
  });

  const measure = () => {
    plants.forEach((p) => {
      const box = p.section.getBoundingClientRect();
      p.top = box.top + window.scrollY;
      p.height = box.height;
    });
  };

  const paint = () => {
    const y = window.scrollY;
    const vh = window.innerHeight;
    plants.forEach((p) => {
      // Nothing to do for a section that is nowhere near the screen.
      if (p.top > y + vh * 1.5 || p.top + p.height < y - vh * 0.5) return;

      // Blank when the section arrives, complete a little before the pack at its end.
      const drawn = (y - p.top + vh * 0.12) / Math.max(1, (p.height - vh) * 0.88);
      p.plate.style.setProperty('--p', Math.min(1, Math.max(0, drawn)).toFixed(4));

      // The loose pieces travel down the section as it passes through the viewport.
      const through = (y + vh - p.top) / (p.height + vh);
      p.bits.forEach((b) => {
        const t = (through * (0.9 + b.depth * 1.6) + b.phase) % 1;
        const topPct = -12 + t * 124;
        const drift = Math.sin(t * Math.PI * b.sway) * (2 + b.depth * 3);
        b.el.style.transform = `translate(${drift}vw, ${topPct * p.height / 100}px) rotate(${b.tilt + t * b.spin}deg)`;
      });
    });
  };

  if (calm.matches) {
    plants.forEach((p) => p.plate.style.setProperty('--p', '1'));
    return;
  }

  let waiting = false;
  const onScroll = () => {
    if (waiting) return;
    waiting = true;
    requestAnimationFrame(() => {
      paint();
      waiting = false;
    });
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', () => { measure(); paint(); });
  window.addEventListener('load', () => { measure(); paint(); });
  measure();
  paint();
})();
