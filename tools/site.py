"""Writes every page of the site from one header, one footer and one product list.

    python3 tools/site.py

Pages are plain HTML afterwards; edit the parts here and run again so all pages agree.
botanicals.html keeps its own body: only its header and footer are refreshed.
"""
import re

PRODUCTS = [
    {
        'id': 'green-tea', 'name': 'Green Tea', 'latin': 'Camellia sinensis', 'moment': 'Morning', 'goal': 'Focus',
        'tint': 'sage', 'img': 'pack-green-tea.webp', 'w': 430, 'h': 690, 'badge': '',
        'alt': 'A sage green paper pack of Green Tea with a drawn tea sprig on the front.',
        'line': 'A clean, refreshing green tea with a naturally smooth, lightly grassy flavour.',
        'taste': 'Smooth and lightly grassy, with a faint sweetness that lingers.',
        'aroma': 'Fresh-cut grass, steamed greens and a little warm hay.',
        'ingredients': 'Organic green tea leaf (Camellia sinensis). Nothing else.',
        'grams': 2, 'temp': '70 to 80 °C', 'mins': '2 to 3 minutes', 'caffeine': 'A little, less than a cup of coffee',
        'when': 'The first cup of the morning, or a clear-headed afternoon.',
        'variants': [('10', '10 g box', 225, 'about 5 cups'), ('40', '40 g pack', 545, 'about 20 cups')],
        'plate': 'tea', 'sketch': 'sketch-tea.svg',
    },
    {
        'id': 'chamomile-tea', 'name': 'Chamomile Tea', 'latin': 'Matricaria chamomilla', 'moment': 'Bedtime', 'goal': 'Sleep',
        'tint': 'kraft', 'img': 'pack-chamomile-tea.webp', 'w': 501, 'h': 781, 'badge': 'Bestseller',
        'alt': 'A kraft paper pack of Chamomile Tea with drawn chamomile flowers climbing the front.',
        'line': 'A calming, floral infusion to help you relax and unwind naturally.',
        'taste': 'Honeyed and soft, with a hint of apple at the end.',
        'aroma': 'Apple, hay and warm honey.',
        'ingredients': 'Organic whole chamomile flowers (Matricaria chamomilla). Nothing else.',
        'grams': 2, 'temp': '90 to 95 °C', 'mins': '3 to 5 minutes', 'caffeine': 'None',
        'when': 'The last cup before bed, or any hour that needs settling.',
        'variants': [('10', '10 g box', 245, 'about 5 cups'), ('40', '40 g pack', 595, 'about 20 cups')],
        'plate': 'chamomile', 'sketch': 'sketch-chamomile.svg',
    },
    {
        'id': 'lavender-tea', 'name': 'Lavender Tea', 'latin': 'Lavandula angustifolia', 'moment': 'Evening', 'goal': 'Calm',
        'tint': 'rose', 'img': 'pack-lavender-tea.webp', 'w': 443, 'h': 692, 'badge': 'New',
        'alt': 'A dusty rose paper pack of Lavender Tea with drawn lavender stems on the front.',
        'line': 'A soothing, aromatic infusion with delicate floral notes for calm, restful moments.',
        'taste': 'Pale, perfumed and faintly sweet, with a clean finish.',
        'aroma': 'Lavender first, then a cool, almost minty freshness.',
        'ingredients': 'Organic lavender flowers (Lavandula angustifolia). Nothing else.',
        'grams': 1, 'temp': '90 to 95 °C', 'mins': '5 to 7 minutes', 'caffeine': 'None',
        'when': 'The hour after work, when the day needs a line drawn under it.',
        'variants': [('10', '10 g box', 265, 'about 10 cups'), ('40', '40 g pack', 645, 'about 40 cups')],
        'plate': 'lavender', 'sketch': 'sketch-lavender.svg',
    },
]
BY_ID = {p['id']: p for p in PRODUCTS}

NAV = [('shop.html', 'Shop'), ('gifting.html', 'Gifting'), ('botanicals.html', 'The botanicals'), ('index.html#ritual', 'The ritual'), ('story.html', 'Our story')]


def head(title, description, body_class=''):
    full = 'The Soothing Mug' if title == 'home' else f'{title} | The Soothing Mug'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{full}</title>
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#2C3A32">
  <link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="css/fonts.css">
  <link rel="stylesheet" href="css/styles.css">
</head>
<body{' class="' + body_class + '"' if body_class else ''}>
  <a class="skip" href="#main">Skip to content</a>

  <div class="notice" aria-label="Announcements">
    <ul class="notice__list" id="notice">
      <li>Complimentary delivery on orders above ₹999</li>
      <li>Three teas, each pack drawn with its plant</li>
      <li>Questions? We reply within two working days</li>
    </ul>
  </div>
'''


def header(current):
    CUR = ' aria-current="page"'
    links = ''.join(
        '\n        <a href="%s"%s>%s</a>' % (href, CUR if href.split('#')[0] == current else '', label)
        for href, label in NAV)
    return f'''
  <header class="masthead" data-menu="closed">
    <div class="wrap masthead__row">
      <a class="brand" href="index.html" aria-label="The Soothing Mug, home">
        <svg class="brand__mark" aria-hidden="true"><use href="assets/img/logo.svg#mark"/></svg>
        <svg class="brand__word" aria-hidden="true"><use href="assets/img/logo.svg#wordmark"/></svg>
      </a>

      <nav class="menu" id="menu" aria-label="Main">{links}
      </nav>

      <div class="masthead__tools">
        <button class="menu-toggle" id="menu-toggle" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
        <button class="basket-button" id="basket-open" type="button" aria-haspopup="dialog" aria-label="Open basket, 0 items">
          <span class="basket-button__word">Basket</span>
          <svg class="basket-button__icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8.5h14l-1 11.5H6L5 8.5Z"/><path d="M9 8.5V7a3 3 0 0 1 6 0v1.5"/></svg>
          <span class="basket-button__count" id="basket-count">0</span>
        </button>
      </div>
    </div>
  </header>
'''


FOOTER = '''
  <footer class="colophon">
    <div class="wrap colophon__grid">
      <div class="colophon__brand">
        <a class="brand" href="index.html" aria-label="The Soothing Mug, home">
          <svg class="brand__mark" aria-hidden="true"><use href="assets/img/logo.svg#mark"/></svg>
          <svg class="brand__word" aria-hidden="true"><use href="assets/img/logo.svg#wordmark"/></svg>
        </a>
        <p class="colophon__line">Three teas for a calmer day.</p>
        <p class="colophon__small">Organic chamomile, lavender and green tea, grown in India and packed in paper.</p>
      </div>
      <nav class="colophon__col" aria-labelledby="foot-shop">
        <h3 id="foot-shop">Shop</h3>
        <a href="product-chamomile-tea.html">Chamomile Tea</a>
        <a href="product-lavender-tea.html">Lavender Tea</a>
        <a href="product-green-tea.html">Green Tea</a>
        <a href="shop.html">All teas</a>
        <a href="gifting.html">Gifting</a>
      </nav>
      <nav class="colophon__col" aria-labelledby="foot-about">
        <h3 id="foot-about">About</h3>
        <a href="story.html">Our story</a>
        <a href="botanicals.html">The botanicals</a>
        <a href="index.html#ritual">The ritual</a>
        <a href="index.html#letter">The slow letter</a>
      </nav>
      <nav class="colophon__col" aria-labelledby="foot-help">
        <h3 id="foot-help">Help</h3>
        <a href="contact.html">Contact us</a>
        <a href="contact.html#questions">Questions</a>
        <a href="policies.html#shipping">Shipping</a>
        <a href="policies.html#returns">Returns</a>
        <a href="policies.html#privacy">Privacy</a>
      </nav>
    </div>
    <div class="wrap colophon__legal">
      <p>© 2026 The Soothing Mug</p>
      <p class="colophon__pay"><span class="label">We accept</span> UPI · Cards · Net banking · Cash on delivery</p>
    </div>
  </footer>

  <dialog class="basket" id="basket" aria-labelledby="basket-title">
    <div class="basket__inner">
      <div class="basket__head">
        <h2 id="basket-title">Your basket</h2>
        <button class="link" id="basket-close" type="button">Close</button>
      </div>

      <div class="basket__body">
        <div class="basket__empty" id="basket-empty">
          <p>Your basket is empty.</p>
          <p>Not sure where to begin? Chamomile is the one most people start with.</p>
          <a class="link" href="shop.html" id="basket-browse">Shop the teas</a>
        </div>
        <ul class="basket__lines" id="basket-lines" role="list"></ul>
      </div>

      <div class="basket__foot" id="basket-foot" hidden>
        <p class="basket__subtotal"><span class="label">Subtotal</span> <strong id="basket-subtotal">₹0</strong></p>
        <p class="basket__delivery" id="basket-delivery"></p>
        <button class="button button--wide" id="basket-checkout" type="button">Go to checkout</button>
        <p class="basket__note" id="basket-note" role="status" hidden>Checkout isn't open yet. <a href="index.html#letter" id="basket-letter">Join the slow letter</a> and we'll tell you the day it opens.</p>
      </div>
    </div>
  </dialog>

  <template id="basket-line">
    <li class="line">
      <div class="line__top">
        <span class="line__name"></span>
        <span class="line__total"></span>
      </div>
      <div class="line__controls">
        <button class="line__step" type="button" data-step="-1">−</button>
        <span class="line__count"></span>
        <button class="line__step" type="button" data-step="1">+</button>
        <button class="link line__remove" type="button" data-remove>Remove</button>
      </div>
    </li>
  </template>

  <p class="visually-hidden" id="basket-live" role="status"></p>

  <script src="js/main.js" defer></script>
'''


def money(n):
    return '₹' + format(n, ',')


def variant_select(p):
    opts = ''.join(
        f'<option value="{p["id"]}-{code}" data-price="{price}"{" selected" if code == "40" else ""}>{label} · {money(price)}</option>'
        for code, label, price, cups in p['variants'])
    return f'<label class="size"><span class="visually-hidden">Size</span><select data-variant>{opts}</select></label>'


def product_card(p):
    badge = f'<span class="badge">{p["badge"]}</span>' if p['badge'] else ''
    price40 = [v for v in p['variants'] if v[0] == '40'][0][2]
    return f'''<li class="product" data-id="{p['id']}" data-moment="{p['moment']}" data-goal="{p['goal']}">
            <a class="product__photo product__photo--pack product__photo--{p['tint']}" href="product-{p['id']}.html">
              {badge}
              <img src="assets/img/{p['img']}" width="{p['w']}" height="{p['h']}" loading="lazy" decoding="async" alt="{p['alt']}">
            </a>
            <p class="label product__moment">{p['moment']} · {p['goal']}</p>
            <div class="product__title">
              <h3 class="product__name"><a href="product-{p['id']}.html">{p['name']}</a></h3>
              <span class="product__price" data-price-out>{money(price40)}</span>
            </div>
            <p class="product__note">{p['line']}</p>
            <div class="product__buy">
              {variant_select(p)}
              <button class="button button--line" type="button" data-add>Add to basket</button>
            </div>
          </li>'''


def product_grid(products, extra_class=''):
    return f'<ul class="products {extra_class}" role="list">\n          ' + '\n\n          '.join(product_card(p) for p in products) + '\n        </ul>'


FAQ = '''<div class="faq">
          <details>
            <summary>Is there any caffeine in these teas?</summary>
            <p>Chamomile and Lavender are made only from flowers, with no tea leaf, so there is no caffeine in either. Green Tea is real tea leaf and carries some caffeine, a good deal less than a cup of coffee, which is why we suggest it for the morning.</p>
          </details>
          <details>
            <summary>How do I brew loose leaf without a teapot?</summary>
            <p>Put the leaves or flowers in a strainer or infuser, set it in your mug and pour over the water. Cover the mug with a saucer while it steeps so the aroma stays in. Each pack says how much to use and for how long.</p>
          </details>
          <details>
            <summary>Which size should I start with?</summary>
            <p>The 10 g box is a taster, enough for a few cups. The 40 g pack is the everyday size and works out cheaper per cup.</p>
          </details>
          <details>
            <summary>Can I drink them cold?</summary>
            <p>Yes. Brew a cup at double strength, let it cool, then pour it over ice. Green Tea with a slice of lemon is the one we make this way most.</p>
          </details>
          <details>
            <summary>How should I store the tea?</summary>
            <p>Fold the top of the pack down after each use and keep it somewhere dry and out of direct sunlight. Each pack carries its own best-before date.</p>
          </details>
          <details>
            <summary>Can I drink herbal tea while pregnant or on medication?</summary>
            <p>Herbs are not right for everyone. If you are pregnant, nursing or taking medication, ask your doctor before drinking herbal teas regularly.</p>
          </details>
        </div>'''

LETTER = '''
    <section class="band letter" id="letter" aria-labelledby="letter-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <p class="label">The slow letter</p>
          <h2 id="letter-title">A quiet note, once a month</h2>
          <p>A recipe, a small ritual worth trying, and news of new teas. Nothing else.</p>
        </div>

        <form class="field" id="letter-form" novalidate>
          <label class="visually-hidden" for="letter-email">Your email address</label>
          <div class="field__row">
            <input type="email" id="letter-email" name="email" autocomplete="email" placeholder="Your email address" required aria-describedby="letter-status">
            <button class="button" type="submit">Send me the letter</button>
          </div>
          <p class="form-status" id="letter-status" role="status"></p>
        </form>
      </div>
    </section>
'''


# ---------------------------------------------------------------- home

def home():
    slides = ''
    for i, p in enumerate(PRODUCTS[::-1] if False else [BY_ID['chamomile-tea'], BY_ID['lavender-tea'], BY_ID['green-tea']]):
        slides += f'''
        <li class="slide slide--{p['tint']}"{'' if i == 0 else ' aria-hidden="true"'}>
          <div class="wrap slide__grid">
            <div class="slide__text">
              <p class="label">{p['moment']} · {p['goal']}</p>
              <h2>{p['name']}</h2>
              <p class="slide__line">{p['line']}</p>
              <div class="hero__actions">
                <a class="button" href="product-{p['id']}.html">Shop {p['name'].split()[0]}</a>
                <a class="link" href="botanicals.html#{p['plate']}">Read its story</a>
              </div>
            </div>
            <a class="slide__photo" href="product-{p['id']}.html" tabindex="-1" aria-hidden="true">
              <img src="assets/img/{p['img']}" width="{p['w']}" height="{p['h']}"{' loading="lazy"' if i else ''} alt="">
            </a>
          </div>
        </li>'''
    dots = ''.join('<button type="button" data-go="%d" aria-label="Show slide %d"%s></button>' % (i, i + 1, ' aria-current="true"' if i == 0 else '') for i in range(3))

    moments = [
        ('Morning', 'Wake gently', 'tea-tulsi.jpg', 1300, 1733, 'A bowl of amber tea among green leaves.', 'shop.html?moment=Morning'),
        ('Afternoon', 'A clear pause', 'hero.jpg', 1250, 1690, 'A white cup of pale tea on a wooden tray.', 'shop.html?moment=Morning'),
        ('Evening', 'Draw a line under the day', 'lavender-field.jpg', 1200, 800, 'Lavender in bloom.', 'shop.html?moment=Evening'),
        ('Bedtime', 'Settle', 'chamomile-tray.jpg', 891, 668, 'A cup of chamomile tea on a tray with a book and candles.', 'shop.html?moment=Bedtime'),
    ]
    tiles = ''.join(f'''
          <li>
            <a class="tile" href="{href}">
              <img src="assets/img/{img}" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{alt}">
              <span class="tile__text"><span class="tile__title">{name}</span><span class="tile__sub">{sub}</span></span>
            </a>
          </li>''' for name, sub, img, w, h, alt, href in moments)

    goals = ''.join(f'''
          <li>
            <a class="goal goal--{p['tint']}" href="shop.html?goal={p['goal']}">
              <img src="assets/img/{p['sketch']}" width="480" height="640" loading="lazy" alt="">
              <span class="goal__text"><span class="label">For</span><span class="goal__title">{p['goal']}</span><span class="goal__sub">{p['name']}</span></span>
            </a>
          </li>''' for p in [BY_ID['chamomile-tea'], BY_ID['lavender-tea'], BY_ID['green-tea']])

    body = head('home', 'Three teas for a calmer day: organic chamomile, lavender and green tea in paper packs drawn with their plant. Shop by moment of day.') + header('index.html') + f'''
  <main id="main">

    <section class="hero carousel" id="top" aria-roledescription="carousel" aria-label="Featured teas">
      <ul class="slides" id="slides">{slides}
      </ul>
      <div class="wrap carousel__controls">
        <button class="carousel__arrow" type="button" data-step="-1" aria-label="Previous slide">←</button>
        <div class="carousel__dots" id="dots">{dots}</div>
        <button class="carousel__arrow" type="button" data-step="1" aria-label="Next slide">→</button>
      </div>
    </section>

    <section class="band band--tight moments" aria-labelledby="moments-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <p class="label">Shop by moment</p>
          <h2 id="moments-title">A cup for every hour</h2>
        </div>
        <ul class="tiles" role="list">{tiles}
        </ul>
      </div>
    </section>

    <section class="band collection" id="collection" aria-labelledby="collection-title">
      <div class="wrap">
        <div class="section-head section-head--row">
          <div>
            <p class="label">The teas</p>
            <h2 id="collection-title">Loved most</h2>
          </div>
          <a class="link" href="shop.html">See all teas</a>
        </div>
        {product_grid(PRODUCTS)}
      </div>
    </section>

    <section class="band band--sage goals" aria-labelledby="goals-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <p class="label">Shop by what you need</p>
          <h2 id="goals-title">Sleep, calm or focus</h2>
          <p>One plant for each. No blends, no flavourings, nothing you cannot see in the pack.</p>
        </div>
        <ul class="goals__list" role="list">{goals}
        </ul>
      </div>
    </section>

    <section class="band band--tight promise" aria-label="Our promise">
      <ul class="wrap promise__list" role="list">
        <li><strong>Certified organic</strong><span>Whole flowers and whole leaf, nothing added</span></li>
        <li><strong>Grown in India</strong><span>One plant per pack, named on the front</span></li>
        <li><strong>Packed in paper</strong><span>Fold-top kraft packs and 10 g boxes, no plastic tin</span></li>
        <li><strong>Drawn by hand</strong><span>Each plant engraved on its own pack</span></li>
      </ul>
    </section>

    <section class="band band--cream teaser" id="botanicals" aria-labelledby="teaser-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <p class="label">The botanicals</p>
          <h2 id="teaser-title">Drawn leaf by leaf</h2>
          <p>The plant on each pack is drawn the old way, in ink. Follow a plant to read how people first came to drink it.</p>
        </div>
        <ul class="sketches" role="list">
          <li>
            <a href="botanicals.html#tea"><img src="assets/img/sketch-tea.svg" width="480" height="640" loading="lazy" alt="Ink drawing of a tea sprig with toothed leaves."></a>
            <h3>The tea plant</h3>
            <p><em>Camellia sinensis</em>, the leaf behind every green tea.</p>
          </li>
          <li>
            <a href="botanicals.html#chamomile"><img src="assets/img/sketch-chamomile.svg" width="480" height="640" loading="lazy" alt="Ink drawing of chamomile flowers, buds and feathery leaves."></a>
            <h3>Chamomile</h3>
            <p><em>Matricaria chamomilla</em>, the earth-apple of the Greeks.</p>
          </li>
          <li>
            <a href="botanicals.html#lavender"><img src="assets/img/sketch-lavender.svg" width="480" height="640" loading="lazy" alt="Ink drawing of lavender stems ending in spikes of buds."></a>
            <h3>Lavender</h3>
            <p><em>Lavandula angustifolia</em>, named for the Roman bath.</p>
          </li>
        </ul>
        <p class="teaser__foot"><a class="button" href="botanicals.html">Read their stories</a></p>
      </div>
    </section>

    <section class="band ritual" id="ritual" aria-labelledby="ritual-title" data-steep="idle">
      <div class="wrap ritual__grid">
        <div class="ritual__text">
          <div class="section-head">
            <p class="label">The ritual</p>
            <h2 id="ritual-title">The art of the pause</h2>
            <p>A well-made cup is a few minutes that belong to you. Start the timer while your tea steeps, and let these five thoughts keep you company.</p>
          </div>

          <ol class="thoughts" id="thoughts">
            <li>Reach for your favourite mug. How it sits warm in both hands is half the pleasure.</li>
            <li>Don't rush the making. Filling the kettle is already the start of resting.</li>
            <li>Sit somewhere quiet, and leave your screens in another room.</li>
            <li>Breathe in the steam before you sip. Watch the colour deepen in the cup.</li>
            <li>Sip slowly. For these few minutes, nothing else is due.</li>
          </ol>
        </div>

        <div class="steep">
          <p class="label">Steep with us</p>

          <div class="cup" id="steep-cup" role="img" aria-label="A porcelain cup on a saucer, seen from above. The tea inside darkens as it steeps.">
            <svg class="cup__ring" viewBox="0 0 200 200" aria-hidden="true">
              <circle class="cup__track" cx="100" cy="100" r="98"/>
              <circle class="cup__progress" id="steep-ring" cx="100" cy="100" r="98" pathLength="100" transform="rotate(-90 100 100)"/>
            </svg>
            <div class="cup__saucer"></div>
            <div class="cup__handle"></div>
            <div class="cup__body">
              <div class="cup__tea">
                <span class="cup__ripple"></span>
                <span class="cup__ripple cup__ripple--late"></span>
              </div>
            </div>
          </div>

          <p class="steep__time" id="steep-time" role="timer" aria-label="Time left to steep">4:00</p>

          <fieldset class="chips" id="steep-teas">
            <legend class="label">Which tea are you making?</legend>
            <div class="chips__row">
              <label class="chip"><input type="radio" name="steep-tea" id="steep-tea-green" value="green-tea" data-minutes="3" data-colour="#C9C66A"><span>Green Tea <small>3 min</small></span></label>
              <label class="chip"><input type="radio" name="steep-tea" id="steep-tea-chamomile" value="chamomile-tea" data-minutes="4" data-colour="#D9A441" checked><span>Chamomile <small>4 min</small></span></label>
              <label class="chip"><input type="radio" name="steep-tea" id="steep-tea-lavender" value="lavender-tea" data-minutes="6" data-colour="#B88FB6"><span>Lavender <small>6 min</small></span></label>
            </div>
          </fieldset>

          <div class="steep__buttons">
            <button class="button" id="steep-main" type="button">Start steeping</button>
            <button class="button button--line" id="steep-reset" type="button" hidden>Start again</button>
          </div>

          <p class="steep__status" id="steep-status" role="status">Water just off the boil for the herbal teas, a little cooler for green tea, and a saucer over the mug to keep the aroma in.</p>

          <label class="check" for="steep-chime">
            <input type="checkbox" id="steep-chime" checked>
            <span>Play a soft chime when it's ready</span>
          </label>
        </div>
      </div>
    </section>

    <section class="band philosophy" id="philosophy" aria-labelledby="philosophy-title">
      <div class="wrap">
        <div class="philosophy__grid">
          <figure class="philosophy__photos">
            <img class="philosophy__main" src="assets/img/slow-morning.jpg" width="1200" height="655" loading="lazy" decoding="async"
                 alt="A woman sits on a floor cushion by an open garden window, holding a cup of tea. A cat sleeps on a cushion beside her.">
            <img class="philosophy__inset" src="assets/img/chamomile-tray.jpg" width="891" height="668" loading="lazy" decoding="async"
                 alt="A cup of chamomile tea on a wooden tray with an open book, candles and fresh chamomile flowers.">
          </figure>

          <div class="philosophy__text">
            <p class="label">Our story</p>
            <h2 id="philosophy-title">Tea is where we begin</h2>
            <p class="philosophy__lead">A calmer day is made of small pauses, and a cup of tea is the easiest pause there is.</p>
            <p>So we keep the tea simple. Whole flowers and whole leaves you can recognise, nothing added for flavour or colour. What you taste is the plant.</p>
            <a class="link" href="story.html">Read our story</a>
          </div>
        </div>
      </div>
    </section>

    <section class="band band--cream gift" aria-labelledby="gift-title">
      <div class="wrap gift__grid">
        <img src="assets/img/boxes.jpg" width="1254" height="836" loading="lazy" decoding="async" alt="Three boxes of The Soothing Mug tea side by side.">
        <div class="gift__text">
          <p class="label">Gifting</p>
          <h2 id="gift-title">Give someone a slower evening</h2>
          <p>The three teas in their 10 g boxes make a quiet, useful gift. For weddings, festivals and offices we pack to order and add a hand-written note.</p>
          <a class="button" href="gifting.html">Explore gifting</a>
        </div>
      </div>
    </section>
{LETTER}
    <section class="band band--tight questions" id="questions" aria-labelledby="questions-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <h2 id="questions-title">Good things to know</h2>
        </div>
        {FAQ}
      </div>
    </section>

    <section class="band band--tight feed" aria-labelledby="feed-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <p class="label">Follow along</p>
          <h2 id="feed-title">Slow mornings, shared</h2>
        </div>
      </div>
      <ul class="feed__grid" role="list">
        <li><img src="assets/img/packs.jpg" width="1536" height="1024" loading="lazy" alt="Three paper packs of tea standing together."></li>
        <li><img src="assets/img/slow-morning.jpg" width="1200" height="655" loading="lazy" alt="A woman with a cup of tea by a garden window."></li>
        <li><img src="assets/img/chamomile-tray.jpg" width="891" height="668" loading="lazy" alt="Chamomile tea on a tray with a book."></li>
        <li><img src="assets/img/lavender-field.jpg" width="1200" height="800" loading="lazy" alt="Lavender in bloom."></li>
        <li><img src="assets/img/boxes.jpg" width="1254" height="836" loading="lazy" alt="Three tea boxes side by side."></li>
        <li><img src="assets/img/hero.jpg" width="1250" height="1690" loading="lazy" alt="A cup of pale tea on a wooden tray."></li>
      </ul>
    </section>

  </main>
''' + FOOTER + '''  <script src="js/home.js" defer></script>
</body>
</html>
'''
    return body


# ---------------------------------------------------------------- shop

def shop():
    moments = ['All', 'Morning', 'Evening', 'Bedtime']
    goals = ['Sleep', 'Calm', 'Focus']
    chips = ''.join('<button type="button" data-filter="moment" data-value="%s" aria-pressed="%s">%s</button>' % (m, 'true' if m == 'All' else 'false', m) for m in moments)
    gchips = ''.join(f'<button type="button" data-filter="goal" data-value="{g}" aria-pressed="false">{g}</button>' for g in goals)
    return head('Shop', 'All three Soothing Mug teas: organic chamomile, lavender and green tea, in 10 g boxes and 40 g packs.') + header('shop.html') + f'''
  <main id="main">
    <section class="page-head">
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>Shop</span></nav>
        <h1>All teas</h1>
        <p>Three plants, two sizes each. Choose by the hour you drink it, or by what you need from the cup.</p>
      </div>
    </section>

    <section class="band band--tight shop" aria-labelledby="shop-title">
      <div class="wrap">
        <h2 id="shop-title" class="visually-hidden">Teas</h2>
        <div class="filters" id="filters">
          <div class="filters__group" role="group" aria-label="Moment of day">{chips}</div>
          <div class="filters__group" role="group" aria-label="What you need">{gchips}</div>
          <p class="filters__count" id="filter-count" role="status">3 teas</p>
        </div>
        {product_grid(PRODUCTS, 'products--shop')}
        <p class="shop__empty" id="shop-empty" hidden>Nothing matches both choices. Try one at a time.</p>
      </div>
    </section>

    <section class="band band--cream promise" aria-label="Our promise">
      <ul class="wrap promise__list" role="list">
        <li><strong>Certified organic</strong><span>Whole flowers and whole leaf, nothing added</span></li>
        <li><strong>Grown in India</strong><span>One plant per pack, named on the front</span></li>
        <li><strong>Packed in paper</strong><span>Fold-top kraft packs and 10 g boxes, no plastic tin</span></li>
        <li><strong>Complimentary delivery</strong><span>On orders above ₹999</span></li>
      </ul>
    </section>
  </main>
''' + FOOTER + '''  <script src="js/shop.js" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- product pages

def product(p):
    others = [o for o in PRODUCTS if o['id'] != p['id']]
    variants = ''.join(f'''
                <label class="size-option">
                  <input type="radio" name="size" value="{p['id']}-{code}" data-price="{price}"{' checked' if code == '40' else ''}>
                  <span><strong>{label}</strong><small>{cups} · {money(price)}</small></span>
                </label>''' for code, label, price, cups in p['variants'])
    price40 = [v for v in p['variants'] if v[0] == '40'][0][2]
    return head(p['name'], f"{p['name']} by The Soothing Mug: {p['line']} Organic, grown in India, in 10 g boxes and 40 g paper packs.") + header('shop.html') + f'''
  <main id="main">
    <section class="band band--tight pdp" data-id="{p['id']}">
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><a href="shop.html">Shop</a><span>{p['name']}</span></nav>
        <div class="pdp__grid">
          <div class="pdp__gallery">
            <figure class="pdp__main product__photo--{p['tint']}" id="gallery-main">
              <img src="assets/img/{p['img']}" width="{p['w']}" height="{p['h']}" alt="{p['alt']}" id="gallery-img">
            </figure>
            <div class="pdp__thumbs" role="group" aria-label="More photographs">
              <button type="button" class="pdp__thumb product__photo--{p['tint']}" data-src="assets/img/{p['img']}" data-kind="pack" aria-pressed="true"><img src="assets/img/{p['img']}" width="{p['w']}" height="{p['h']}" alt="The pack"></button>
              <button type="button" class="pdp__thumb" data-src="assets/img/boxes.jpg" data-kind="photo" aria-pressed="false"><img src="assets/img/boxes.jpg" width="1254" height="836" alt="The three boxes together"></button>
              <button type="button" class="pdp__thumb pdp__thumb--sketch" data-src="assets/img/{p['sketch']}" data-kind="sketch" aria-pressed="false"><img src="assets/img/{p['sketch']}" width="480" height="640" alt="The plant, drawn"></button>
            </div>
          </div>

          <div class="pdp__info">
            <p class="label">{p['moment']} · {p['goal']}</p>
            <h1>{p['name']}</h1>
            <p class="pdp__latin"><em>{p['latin']}</em> · organic</p>
            <p class="pdp__price" data-price-out>{money(price40)}</p>
            <p class="pdp__tax">Inclusive of all taxes</p>
            <p class="pdp__line">{p['line']}</p>

            <form class="pdp__buy" id="buy">
              <fieldset class="sizes">
                <legend class="label">Choose a size</legend>{variants}
              </fieldset>
              <div class="pdp__row">
                <div class="qty" role="group" aria-label="Quantity">
                  <button type="button" data-qty="-1" aria-label="One fewer">−</button>
                  <input type="number" id="qty" name="qty" value="1" min="1" max="20" aria-label="Quantity">
                  <button type="button" data-qty="1" aria-label="One more">+</button>
                </div>
                <button class="button pdp__add" type="button" data-add>Add to basket</button>
              </div>
            </form>

            <ul class="pdp__notes" role="list">
              <li><strong>Delivery</strong> Dispatched within two working days. Complimentary above ₹999.</li>
              <li><strong>Caffeine</strong> {p['caffeine']}.</li>
              <li><strong>Best for</strong> {p['when']}</li>
            </ul>

            <div class="faq faq--tight">
              <details open>
                <summary>How to brew</summary>
                <p>{p['grams']} g per cup. Water at {p['temp']}, steep for {p['mins']} with a saucer over the mug. Lift the leaves out and drink while it is warm.</p>
              </details>
              <details>
                <summary>What is inside</summary>
                <p>{p['ingredients']} Origin: India. Fold-top paper pack with a food-safe inner liner, or a 10 g card box.</p>
              </details>
              <details>
                <summary>Delivery and returns</summary>
                <p>Orders are dispatched within two working days and usually arrive in four to seven. Tea is food, so we cannot take it back once opened, but if a pack arrives damaged we will replace it. <a href="policies.html">Read the policies</a>.</p>
              </details>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="band band--cream senses" aria-label="Aroma, taste and brewing">
      <ul class="wrap senses__grid" role="list">
        <li><p class="label">Aroma</p><p>{p['aroma']}</p></li>
        <li><p class="label">Taste</p><p>{p['taste']}</p></li>
        <li><p class="label">Ingredients</p><p>{p['ingredients']}</p></li>
        <li><p class="label">Brewing</p><p>{p['grams']} g per cup · {p['temp']} · {p['mins']}</p></li>
      </ul>
    </section>

    <section class="band plant-link" aria-labelledby="plant-link-title">
      <div class="wrap plant-link__grid">
        <img src="assets/img/{p['sketch']}" width="480" height="640" loading="lazy" alt="">
        <div class="range__text">
          <p class="label">The botanical</p>
          <h2 id="plant-link-title">{p['latin']}</h2>
          <p>{p['when']} Read how people first came to drink it, and watch the plant draw itself as you scroll.</p>
          <a class="button button--line" href="botanicals.html#{p['plate']}">Read the plate</a>
        </div>
      </div>
    </section>

    <section class="band band--tight collection" aria-labelledby="pair-title">
      <div class="wrap">
        <div class="section-head section-head--row">
          <div>
            <p class="label">Goes well with</p>
            <h2 id="pair-title">The other two</h2>
          </div>
          <a class="link" href="shop.html">See all teas</a>
        </div>
        {product_grid(others, 'products--two')}
      </div>
    </section>
  </main>
''' + FOOTER + '''  <script src="js/product.js" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- gifting

def gifting():
    return head('Gifting', 'Gift boxes and corporate gifting from The Soothing Mug: three organic teas in paper boxes, packed to order with a hand-written note.') + header('gifting.html') + '''
  <main id="main">
    <section class="page-hero">
      <img src="assets/img/boxes.jpg" width="1254" height="836" alt="Three boxes of The Soothing Mug tea side by side.">
      <div class="page-hero__text">
        <p class="label">Gifting</p>
        <h1>Give someone a slower evening</h1>
        <p>Three teas, three paper boxes, and a note in your words.</p>
      </div>
    </section>

    <section class="band options" aria-labelledby="options-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <h2 id="options-title">Three ways to give</h2>
        </div>
        <ul class="options__grid" role="list">
          <li>
            <p class="label">For one person</p>
            <h3>The trio</h3>
            <p>All three teas in their 10 g boxes, wrapped in paper with a hand-written card. Enough for a fortnight of better evenings.</p>
            <p class="product__price">₹695</p>
            <a class="button button--line" href="#enquiry">Ask about the trio</a>
          </li>
          <li>
            <p class="label">For a team</p>
            <h3>Office and client gifts</h3>
            <p>From ten boxes to a thousand. Your logo on the card, a mix of teas, delivered to one address or to each person.</p>
            <p class="product__price">From ₹245 a box</p>
            <a class="button button--line" href="#enquiry">Get a quote</a>
          </li>
          <li>
            <p class="label">For an occasion</p>
            <h3>Weddings and festivals</h3>
            <p>Favours and return gifts in your colours, with names or a date printed on the box. Order a month ahead if you can.</p>
            <p class="product__price">From ₹245 a box</p>
            <a class="button button--line" href="#enquiry">Plan an order</a>
          </li>
        </ul>
      </div>
    </section>

    <section class="band band--cream enquiry" id="enquiry" aria-labelledby="enquiry-title">
      <div class="wrap enquiry__grid">
        <div class="range__text">
          <p class="label">Enquiry</p>
          <h2 id="enquiry-title">Tell us what you need</h2>
          <p>We reply within two working days with prices, samples if you want them, and a date we can deliver by.</p>
        </div>
        <form class="form" id="enquiry-form" novalidate>
          <div class="form__row">
            <label>Your name<input type="text" name="name" autocomplete="name" required></label>
            <label>Email<input type="email" name="email" autocomplete="email" required></label>
          </div>
          <div class="form__row">
            <label>Phone<input type="tel" name="phone" autocomplete="tel"></label>
            <label>How many boxes<input type="number" name="quantity" min="1" placeholder="e.g. 50"></label>
          </div>
          <label>What is the occasion<select name="occasion"><option>A gift for one person</option><option>Office or clients</option><option>Wedding</option><option>Festival</option><option>Something else</option></select></label>
          <label>Anything else<textarea name="message" rows="4"></textarea></label>
          <button class="button" type="submit">Send the enquiry</button>
          <p class="form-status" id="enquiry-status" role="status"></p>
        </form>
      </div>
    </section>

    <section class="band band--tight questions" aria-labelledby="gift-q-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <h2 id="gift-q-title">Gifting questions</h2>
        </div>
        <div class="faq">
          <details><summary>Is there a minimum order?</summary><p>No minimum for the trio. For printed cards or boxes with your logo, ten boxes.</p></details>
          <details><summary>Can you deliver to many addresses?</summary><p>Yes. Send us a list and we will pack and post each gift separately, with its own note.</p></details>
          <details><summary>How far ahead should I order?</summary><p>Plain orders go out within two working days. Printed cards need a week; printed boxes need three to four.</p></details>
          <details><summary>Can I add my own note?</summary><p>Yes. Write it in the form and we copy it by hand onto the card.</p></details>
        </div>
      </div>
    </section>
  </main>
''' + FOOTER + '''  <script src="js/forms.js" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- story

def story():
    return head('Our story', 'Why The Soothing Mug makes three teas, keeps them whole, and packs them in paper drawn with the plant inside.') + header('story.html') + '''
  <main id="main">
    <section class="page-hero">
      <img src="assets/img/slow-morning.jpg" width="1200" height="655" alt="A woman sits on a floor cushion by an open garden window, holding a cup of tea.">
      <div class="page-hero__text">
        <p class="label">Our story</p>
        <h1>Tea is where we begin</h1>
        <p>A calmer day is made of small pauses. We make the tea for them.</p>
      </div>
    </section>

    <section class="band story" aria-labelledby="why-title">
      <div class="wrap story__grid">
        <div class="story__text">
          <h2 id="why-title">Why a mug, not a cup</h2>
          <p class="philosophy__lead">A cup is for company. A mug is for you.</p>
          <p>We named the brand after the thing you reach for when nobody is watching: the heavy mug with the chipped rim, warm in both hands, that goes with you to the window. Everything we make is meant for that moment, not for a tea ceremony.</p>
          <p>So there are only three teas. One to wake with, one to draw a line under the day, and one to sleep on. Each is a single plant, whole, organic and named on the front of the pack.</p>
        </div>
        <img src="assets/img/chamomile-tray.jpg" width="891" height="668" loading="lazy" alt="A cup of chamomile tea on a wooden tray with an open book and candles.">
      </div>
    </section>

    <section class="band band--cream story" aria-labelledby="pack-title">
      <div class="wrap story__grid story__grid--flip">
        <img src="assets/img/packs.jpg" width="1536" height="1024" loading="lazy" alt="Three paper packs of tea, in sage, kraft and dusty rose.">
        <div class="story__text">
          <h2 id="pack-title">Packed in paper, drawn in ink</h2>
          <p>Our packs are fold-top kraft paper with a food-safe liner, sealed with a paper sticker. No tin, no plastic window. The plant inside is engraved on the outside, so you know what you are holding before you read a word.</p>
          <p>The drawings are made the old way, line by line, and you can watch them being made on <a href="botanicals.html">the botanicals page</a>.</p>
        </div>
      </div>
    </section>

    <section class="band values-band" aria-labelledby="values-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <h2 id="values-title">What we hold to</h2>
        </div>
        <ul class="values" role="list">
          <li><h3>Whole botanicals</h3><p>Flowers and leaves you can recognise when you open the pack.</p></li>
          <li><h3>Nothing added</h3><p>No flavourings, no sweeteners and no colour.</p></li>
          <li><h3>Honest about caffeine</h3><p>Chamomile and lavender have none. Green tea has a little, so we keep it for mornings.</p></li>
        </ul>
      </div>
    </section>
  </main>
''' + FOOTER + '''</body>
</html>
'''


# ---------------------------------------------------------------- contact and policies

def contact():
    return head('Contact', 'Get in touch with The Soothing Mug about an order, a gift or a question about the teas.') + header('contact.html') + f'''
  <main id="main">
    <section class="page-head">
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>Contact</span></nav>
        <h1>Say hello</h1>
        <p>Orders, gifts, wholesale, or a question about brewing. We reply within two working days, Monday to Friday.</p>
      </div>
    </section>

    <section class="band band--tight enquiry" aria-labelledby="contact-title">
      <div class="wrap enquiry__grid">
        <div class="range__text">
          <p class="label">Write to us</p>
          <h2 id="contact-title">We read every message</h2>
          <p>Tell us your order number if it is about an order, and the tea you are making if it is about brewing.</p>
        </div>
        <form class="form" id="contact-form" novalidate>
          <div class="form__row">
            <label>Your name<input type="text" name="name" autocomplete="name" required></label>
            <label>Email<input type="email" name="email" autocomplete="email" required></label>
          </div>
          <label>What is it about<select name="topic"><option>An order</option><option>A gift or bulk order</option><option>Brewing or the teas</option><option>Stocking the teas</option><option>Something else</option></select></label>
          <label>Your message<textarea name="message" rows="5" required></textarea></label>
          <button class="button" type="submit">Send the message</button>
          <p class="form-status" id="contact-status" role="status"></p>
        </form>
      </div>
    </section>

    <section class="band band--cream questions" id="questions" aria-labelledby="questions-title">
      <div class="wrap">
        <div class="section-head section-head--center">
          <h2 id="questions-title">Good things to know</h2>
        </div>
        {FAQ}
      </div>
    </section>
  </main>
''' + FOOTER + '''  <script src="js/forms.js" defer></script>
</body>
</html>
'''


def policies():
    return head('Policies', 'Shipping, returns and privacy at The Soothing Mug.') + header('policies.html') + '''
  <main id="main">
    <section class="page-head">
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>Policies</span></nav>
        <h1>The small print</h1>
        <p>Written to be read. If anything here is unclear, <a href="contact.html">ask us</a>.</p>
      </div>
    </section>

    <section class="band band--tight prose">
      <div class="wrap prose__inner">
        <h2 id="shipping">Shipping</h2>
        <p>Orders are dispatched within two working days and usually arrive within four to seven working days anywhere in India. Delivery is complimentary on orders above ₹999; below that the charge is shown at checkout before you pay. We will email you a tracking link when the parcel leaves us.</p>
        <h2 id="returns">Returns and replacements</h2>
        <p>Tea is food, so we cannot take back a pack once it has been opened. If a parcel arrives damaged, or the wrong tea arrives, write to us within seven days with a photograph and we will send a replacement or refund you in full.</p>
        <h2 id="cancellations">Cancellations</h2>
        <p>You can cancel an order up to the moment it is dispatched. Write to us with the order number and we will refund you to the same payment method.</p>
        <h2 id="privacy">Privacy</h2>
        <p>We keep your name, address and email only to deliver your order and, if you ask for it, to send the monthly letter. We do not sell or share your details with anyone, and you can ask us to delete them at any time.</p>
        <p class="prose__note">These policies are a draft and take effect when checkout opens.</p>
      </div>
    </section>
  </main>
''' + FOOTER + '''</body>
</html>
'''


# ---------------------------------------------------------------- write everything

def refresh_botanicals():
    path = 'botanicals.html'
    html = open(path).read()
    html = re.sub(r'<p class="notice">.*?</p>\n', '', html, count=1, flags=re.S)
    html = re.sub(r'  <header class="masthead".*?</header>\n', header('botanicals.html').lstrip('\n'), html, count=1, flags=re.S)
    html = re.sub(r'  <footer class="colophon">.*?<p class="visually-hidden" id="basket-live" role="status"></p>\n\n  <script src="js/main.js" defer></script>\n',
                  FOOTER.lstrip('\n'), html, count=1, flags=re.S)
    new_head = head('The botanicals', 'The tea plant, chamomile and lavender, drawn leaf by leaf, with the story of how people first came to drink each one.', 'page-botanicals')
    html = re.sub(r'\A.*?<header class="masthead"', new_head + '\n  <header class="masthead"', html, count=1, flags=re.S)
    open(path, 'w').write(html)


if __name__ == '__main__':
    pages = {'index.html': home(), 'shop.html': shop(), 'gifting.html': gifting(), 'story.html': story(), 'contact.html': contact(), 'policies.html': policies()}
    for p in PRODUCTS:
        pages[f'product-{p["id"]}.html'] = product(p)
    for name, html in pages.items():
        open(name, 'w').write(html)
    refresh_botanicals()
    print('wrote', ', '.join(pages), 'and refreshed botanicals.html')
