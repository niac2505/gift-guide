# "The Art of Gifting" overrides: an old-web, deliberately overwhelming version of the
# Nordstrom article (styled after arngren.net / 2004 Zappos) plus annoying product pages.
# Called from build.py after the Refinery29 section is copied into art-of-gifting/.
import json, os, random, re, html

B = os.path.dirname(os.path.abspath(__file__))
e = lambda s: html.escape(str(s or ''), quote=True)
SLUG = 'best-nordstrom-gifts-sale'


# low-resolution copies: Refinery29's image server resizes with ?width=N; the pages scale them up with chunky pixels
lo = lambda url, w: f'{url}?width={w}'


def money(x):
    return f'${float(x):,.2f}'


def was_price(name, price):
    m = re.match(r'(\d+)% off', name)
    if not m:
        return None
    return float(price) / (1 - int(m.group(1)) / 100)


# made-up, over-the-top customer reviews for the fake store's product pages
REVIEW_POOL = [
    ('Changed my life. Literally.', 'I was a different person before this arrived. Worse. Sadder. My therapist says I don\'t need her anymore.'),
    ('Bought 11', 'One for everyone I know, two for me, and one for the mail carrier who saw me carrying the other ten.'),
    ('My family finally respects me', 'Gave this at Thanksgiving. My uncle cried. My aunt cried. The dog cried. Nobody talked about politics.'),
    ('10/10 would panic-buy again', 'Saw "only 7 left!", blacked out, woke up with three of these in my cart. Zero regrets. Some regrets.'),
    ('Better than my wedding', 'My spouse asked which day was happier. I hesitated. We are in counseling now, but the counselor also bought one.'),
    ('It came in a box', 'And the box was SO nice. I kept the box. I gave away the gift. I keep the box by my bed.'),
    ('Exactly like the photo', 'Unbelievable. It looks just like the picture. Five stars just for that, honestly.'),
    ('Everyone at work is jealous', 'Brought it to the office. Three people asked where I got it. I said "a website." They were stunned.'),
    ('Works great so far', 'Haven\'t opened it yet but I can tell. You just know.'),
    ('Arrived in 2-3 business weeks', 'Worth every single one of those weeks. I have never been so excited to check a tracking number 40 times a day.'),
    ('The gift that keeps on giving', 'Gave it to my sister. She regifted it to me for my birthday. I regifted it back. Best holiday tradition ever.'),
    ('Better than therapy', 'Cheaper too, if you don\'t count the gift protection plan, the newsletters, or the second one I bought.'),
    ('Influencer-approved (me)', 'I have 212 followers and all of them need this. I told them. Most of them unfollowed, but the ones who stayed get it.'),
    ('Is it a gift? Is it a lifestyle?', 'Yes.'),
    ('Wish I could give 6 stars', 'The site wouldn\'t let me so I gave 4. Please read this as 6.'),
    ('My dog approves', 'He sniffed it for a full minute. He has never sniffed anything for a full minute. Five stars from both of us.'),
    ('Bought it for my boss', 'Got promoted the next day. Coincidence? My lawyer says I can\'t say. But no.'),
    ('Not a scam!!', 'I was worried it was too good to be true. It was exactly as good to be true. Maybe even a little more.'),
    ('Ate dinner next to it', 'Didn\'t want it to feel lonely on its first night. We had pasta. It was the best date I\'ve been on in years.'),
    ('Returned it, bought it again', 'Panicked and sent it back. Missed it immediately. Paid the restocking fee with a smile.'),
    ('Grandma cried', 'She is 94 and has seen everything. She had not seen this. She has now. She cried.'),
    ('Ruined other gifts for me', 'Everything else I own now looks cheap and sad next to it. I had to buy more of these to balance the room.'),
    ('Do not buy this', 'Unless you want to be the favorite. Then buy two.'),
    ('Fits perfectly', 'I don\'t know what size I ordered or what it was supposed to fit, but it fits. Into my life.'),
    ('The packaging alone', 'I opened it slowly, like a movie. My neighbors watched through the window. Nobody looked away.'),
    ('Exceeded my expectations', 'My expectations were already unreasonably high because of the ads. It met them. It shook their hand.'),
    ('Instant classic', 'Wrapped it at 9am. By noon it was a family heirloom. By dinner my cousins were fighting over the will.'),
    ('A little too perfect', 'Honestly suspicious how much I love it. One star off in case it\'s a trick.'),
    ('Told everyone at the gym', 'Now nobody talks to me at the gym, but that\'s their loss.'),
    ('Worth the 3am purchase', 'Couldn\'t sleep, added to cart, woke up to a confirmation email and a feeling of peace.'),
]
REVIEWERS = ['GiftGuru_99', 'Brenda (Ohio)', 'xXshopaholicXx', 'A Verified Buyer', 'mom of 4', 'Kevin', 'TotallyRealCustomer', 'Deb in Accounting', 'holidayhero2001', 'J.', 'Someone\'s Aunt', 'gifted_and_talented', 'dad_who_grills', 'Marcy K.', 'not_a_bot_42', 'Tina (verified-ish)', 'BigGiftEnergy', 'Uncle Rob', 'ShopTilYouDrop', 'Pat from IT']

def review_html(rnd):
    out = ''
    for (title, body), who in zip(rnd.sample(REVIEW_POOL, 8), rnd.sample(REVIEWERS, 8)):   # 8 per page
        stars = rnd.choice(['★★★★★', '★★★★★', '★★★★☆'])
        out += (f'<div class="review">{stars}<br><b>{e(title)}</b><br>By {e(who)}, {rnd.randint(2, 28)} days ago &nbsp;|&nbsp; '
                f'{rnd.randint(3, 900)} people found this helpful<br>{e(body)}</div>')
    return out


ALL_PRODUCTS = []   # every product page written, for the cart page's suggestions


def write_product_pages(d, folder, slug, title, items, descs, was_for, rnd):
    """An annoying old-web product page per item (pop-ups, upsells, 3-5x Add to Cart, sarcastic reviews)."""
    os.makedirs(f'{d}/{folder}', exist_ok=True)
    tpl = open(os.path.join(B, 'aog_product_template.html'), encoding='utf-8').read()
    tpl = tpl.replace('../best-nordstrom-gifts-sale.html', f'../{slug}.html').replace('Nordstrom Gifts On Sale', e(title))
    tpl = tpl.replace('__FOLDER__', folder)
    ALL_PRODUCTS.extend({'n': html.unescape(x['name']), 'i': lo(x['img'], 250), 'p': money(x['price']), 'h': f'{folder}/{k:02d}.html'} for k, x in enumerate(items, 1))
    pdata = json.dumps([{'n': x['name'], 'i': lo(x["img"], 70), 'p': money(x['price']), 'h': f'{k:02d}.html'}
                        for k, x in enumerate(items, 1)], ensure_ascii=False).replace('</', '<\\/')
    for i, it in enumerate(items, 1):
        wp = was_for(it)
        recs = rnd.sample([j for j in range(1, len(items) + 1) if j != i], min(6, len(items) - 1))
        rec_html = ''.join(
            f'<a href="{j:02d}.html" class="rec"><img src="{e(lo(items[j-1]["img"], 70))}" alt=""><br>{e(items[j-1]["name"])}<br><b>{money(items[j-1]["price"])}</b></a>'
            for j in recs)
        reviews = f'{rnd.randint(12, 2400):,}'   # made-up count for the fake store
        page = (tpl.replace('__NAME__', e(it['name'])).replace('__BRAND__', e(it.get('brand') or ''))
                .replace('__IMG__', e(lo(it["img"], 150))).replace('__PRICE__', money(it['price']))
                .replace('__WAS__', money(wp) if wp else '').replace('__URL__', e(it['url']))
                .replace('__DESC__', f'<p>{e(descs.get(it["name"]))}</p>' if descs.get(it['name']) else '').replace('__RECS__', rec_html).replace('__REVIEWS__', reviews).replace('__REVIEWLIST__', review_html(rnd)).replace('__ITEMS__', pdata)
                .replace('__PREV__', f'{(i - 2) % len(items) + 1:02d}.html').replace('__NEXT__', f'{i % len(items) + 1:02d}.html'))
        open(f'{d}/{folder}/{i:02d}.html', 'w', encoding='utf-8').write(page)


# ---------- 1999-shopping-front-page layout: The Data Is In (readers' most-purchased gifts) ----------
DATA_SLUG = 'most-wanted-best-selling-products-holiday-gifts'
CATS = [('Beauty', r'parfum|perfume|fragrance|lip|serum|skin|makeup|mascara|blush|hair|dryer|shampoo|nail|beauty|glow|cream|balm'),
        ('Wellness', r'red light|showerhead|massage|yoga|sleep|wellness|fitness|weighted|walking pad|vibration'),
        ('Tech', r'speaker|headphone|earbud|camera|phone|airpods|kindle|watch|charger|tablet|frame'),
        ('Home', r'candle|blanket|mug|pitcher|throw|pillow|vase|kitchen|cook|towel|sheet|bedding|diffuser|stanley|tumbler|cup'),
        ('Fashion', r'bag|jacket|pants|sweater|cardigan|scarf|boot|slipper|ugg|dress|jean|necklace|earring|bracelet|jewel|hat|sock|coat|robe|legging|tote|top|sneaker|shoe')]


def store_name(url):
    host = re.sub(r'^www\.', '', re.match(r'https?://([^/]+)', url).group(1))
    known = {'nordstrom.com': 'Nordstrom', 'amazon.com': 'Amazon', 'anthropologie.com': 'Anthropologie', 'freepeople.com': 'Free People',
             'depop.com': 'Depop', 'cozyearth.com': 'Cozy Earth', 'higherdose.com': 'HigherDose', 'sephora.com': 'Sephora', 'ulta.com': 'Ulta',
             'quince.com': 'Quince', 'urbanoutfitters.com': 'Urban Outfitters', 'target.com': 'Target', 'walmart.com': 'Walmart'}
    for k, v in known.items():
        if host.endswith(k):
            return v
    return host.split('.')[-2].capitalize() if '.' in host else host


# every guide uses the same 1999-shopping-front-page layout as The Data Is In, with its own product pages
FOLDERS = {SLUG: 'nordstrom', 'best-luxury-gifts-under-50': 'luxury', DATA_SLUG: 'data'}   # older folders keep their names


def guide_items(slug):
    if slug == SLUG:
        return json.load(open(os.path.join(B, 'nordstrom_items.json'), encoding='utf-8'))
    if slug == 'best-luxury-gifts-under-50':
        return json.load(open(os.path.join(B, 'luxury_items.json'), encoding='utf-8'))
    if slug == DATA_SLUG:
        return json.load(open(os.path.join(B, 'data_items.json'), encoding='utf-8'))
    return json.load(open(os.path.join(B, 'guide_items.json'), encoding='utf-8')).get(slug, [])


# the side box's gift stereotype: a different one on every page, each linked to a real product from the site
STEREOTYPES = [
    ('a dad', 'A wallet', r'wallet'), ('your mom', 'A robe', r'\brobe'), ('your sister', 'A candle', r'candle'),
    ('a coworker', 'A mug', r'\bmug'), ('a boyfriend', 'Socks', r'sock'), ('a girlfriend', 'Perfume', r'parfum|perfume'),
    ('a teacher', 'Hand cream', r'hand cream'), ('a grandma', 'A blanket', r'weighted blanket|\bthrow\b'), ('a grandpa', 'Slippers', r'slipper'),
    ('a best friend', 'A necklace', r'necklace'), ('a brother', 'A speaker', r'speaker'), ('the in-laws', 'A board game', r'board game'),
    ('your boss', 'A scarf', r'\bscarf'), ('a teenager', 'A gift card', r'gift card'), ('a college student', 'A water bottle', r'water bottle'),
    ('newlyweds', 'A cocotte', r'cocotte'), ('a Gen Z cousin', 'A Pop Mart thing', r'pop mart'), ('the skincare friend', 'An LED mask', r'\bLED\b'),
    ('a jet-setter', 'A carry-on', r'carry-on'), ('a bookworm', 'A tote bag', r'tote bag'), ('the host', 'Wine', r'\bwine\b'),
    ('an uncle', 'A puzzle', r'puzzle'), ('the friend who can\'t sleep', 'A silk pillowcase', r'pillowcase'), ('a bride-to-be', 'Earrings', r'earring'),
    ('a dog mom', 'Something with a dog on it', r'\bdog\b'), ('your Secret Santa', 'Pajamas', r'pajama'), ('a neighbor', 'A hat', r'\bhat\b|beanie'),
    ('a stepmom', 'A cardigan', r'cardigan'), ('the hair-obsessed friend', 'A Dyson', r'airwrap'), ('the "creative" friend', 'A film camera', r'camera'),
]


def stereo(n, items, every):
    who, thing, rx = STEREOTYPES[n % len(STEREOTYPES)]
    hit = next((it for it in items if re.search(rx, it['name'], re.I)), None) or next((it for it in every if re.search(rx, it['name'], re.I)), None)
    link = f'<a href="{hit["page"]}">{e(thing)}.</a>' if hit else e(thing) + '.'
    return f'What do you gift {e(who)}? {link} It\'s always {e(thing[0].lower() + thing[1:])}.'


def build_all(out, data):
    d = f'{out}/art-of-gifting'
    guides = []
    # pass 1: product pages for every guide (fills ALL_PRODUCTS, which the search box and cart use)
    for art in data:
        slug = art['slug']
        items = guide_items(slug)
        if not items:
            continue
        folder = FOLDERS.get(slug, 'shop-' + slug)
        descs = {x['name']: x.get('desc', '') for x in art.get('items', [])}
        for it in items:
            it['desc'] = it.get('desc') or descs.get(it['name'], '')
            it['cat'] = next((c for c, rx in CATS if re.search(rx, it['name'], re.I)), None) or \
                        next((c for c, rx in CATS if re.search(rx, it['desc'], re.I)), 'More Gifts')
            it['url'] = it.get('url') or '#'
            it['store'] = store_name(it['url']) if it['url'].startswith('http') else ''
        for n, it in enumerate(items, 1):
            it['page'] = f'{folder}/{n:02d}.html'
        # the "list price" is real where the store had a sale, made up everywhere else (the anchoring tactic itself)
        was = lambda it, slug=slug: was_price(it['name'], it['price']) or float(it['price']) * random.Random(f'{slug}{it["name"]}').choice([1.25, 1.33, 1.4, 1.5, 1.6])
        write_product_pages(d, folder, slug, art['title'], items, {it['name']: it['desc'] for it in items}, was, random.Random(slug))
        guides.append((art, items, was))
    # pass 2: the guide pages
    every = [it for _, items, _ in guides for it in items]
    for n, (art, items, was) in enumerate(guides, 1):
        write_guide(d, data, art, items, was, stereo(n, items, every))
    write_hub(d, data, guides)
    # the shopping cart page (reads the cart the product pages keep in the browser)
    cart = open(os.path.join(B, 'aog_cart_page_template.html'), encoding='utf-8').read()
    cart = cart.replace('__ITEMS__', json.dumps(ALL_PRODUCTS, ensure_ascii=False).replace('</', '<\\/')).replace('__DATA__', DATA_SLUG)
    open(f'{d}/cart.html', 'w', encoding='utf-8').write(cart)


def write_guide(d, data, art, items, data_was, stereo_line):
    slug = art['slug']
    others = [a for a in data if a['slug'] != slug]
    cats = [c for c, _ in CATS if any(it['cat'] == c for it in items)] + (['More Gifts'] if any(it['cat'] == 'More Gifts' for it in items) else [])
    cid = lambda c: 'cat-' + re.sub(r'[^a-z]+', '-', c.lower()).strip('-')

    tabs = '<a class="on" href="#top">WELCOME</a>' + ''.join(f'<a href="#{cid(c)}">{e(c.upper())}</a>' for c in cats) + \
           '<a href="best-luxury-gifts-under-50.html">UNDER $50</a><a href="best-nordstrom-gifts-sale.html">SALE</a>'
    searchcats = ''.join(f'<option>{e(c)}</option>' for c in cats)
    browse = ''
    for c in cats:
        sub = [it for it in items if it['cat'] == c][:4]
        browse += f'<b>• <a href="#{cid(c)}">{e(c)}</a></b>' + ', '.join(
            f'<a href="{it["page"]}">{e(html.unescape(it.get("brand") or it["store"]))}</a>' for it in sub) + '...'
    pick = lambda *slugs: ''.join(f'<li><a href="{s}.html">{e(next(a["title"] for a in data if a["slug"] == s))}</a></li>' for s in slugs if s != slug)
    more = (f'<b>Community</b><ul>{pick("gifts-for-woman-who-wants-nothing")}</ul>'
            f'<b>Gift Services</b><ul>{pick("most-useful-gifts", "best-gifts-for-yourself")}</ul>'
            f'<b>Need Help?</b><ul>{pick("best-gifts-for-girlfriend", "best-gifts-for-men")}</ul>'
            f'<b>More to Explore</b><ul>{pick("best-nordstrom-gifts-sale", "best-luxury-gifts-under-50", "best-candle-gifts", "gen-z-holiday-gift-ideas")}</ul>')

    stories = '<a id="stories"></a>\n'
    def price_block(it):
        # early-Amazon style: List Price / Our Price / You Save (the list price is made up, same as on the product page)
        p = float(it['price']); lp = data_was(it); save = lp - p
        return (f'<div class="buy">List Price: <s>{money(lp)}</s><br>'
                f'Our Price: <span class="pr">{money(p)}</span><br>You Save: {money(save)} ({round(100 * save / lp)}%)</div>')
    seen = set()
    for n, it in enumerate(items):
        anchor = f' id="{cid(it["cat"])}"' if it['cat'] not in seen else ''
        seen.add(it['cat'])
        side = ''   # every photo on the left
        stories += (f'<div class="story{side}"{anchor}>'
                    f'<h2><a href="{it["page"]}">{e(it["name"])}</a></h2>'
                    f'<div class="pic"><a href="{it["page"]}"><img src="{e(lo(it["img"], 110))}" alt="{e(it["name"])}"></a></div>'
                    f'{price_block(it)}' + (f'<p class="blurb">{e(it["desc"])}</p>' if it.get('desc') else '') + '</div>\n')

    quips = ['Your group chat bought it last year', 'Sold out by the time you read this', 'Just like the one you already own']
    hot = ''.join(f'<li><a href="{it["page"]}">{e(it["name"])}</a><br>{q}</li>' for it, q in zip(items[:3], quips))
    today = ''
    for c in cats[:3]:
        sub = [it for it in items if it['cat'] == c][:3]
        today += (f'<div class="box"><h4>Today in {e(c)}</h4><div class="in"><b>{e(c)} Top Sellers</b><ol>'
                  + ''.join(f'<li><a href="{it["page"]}">{e(it["name"])}</a><br>{money(it["price"])}</li>' for it in sub)
                  + f'</ol>» <a href="#{cid(c)}">More {e(c)} Top Sellers</a></div></div>\n')

    page = open(os.path.join(B, 'aog_amazon_template.html'), encoding='utf-8').read()
    for k, v in {'__TITLE__': e(art['title']), '__TABS__': tabs, '__SEARCHCATS__': searchcats, '__BROWSE__': browse,
                 '__MORE__': more, '__GUIDES__': '<br>'.join(f'<a href="{e(a["slug"])}.html">{e(a["title"])}</a>' for a in others), '__STORIES__': stories, '__ALLITEMS__': json.dumps(ALL_PRODUCTS, ensure_ascii=False).replace('</', '<\\/'), '__HOT__': hot, '__TODAY__': today, '__STEREO__': stereo_line}.items():
        page = page.replace(k, v)
    page = page.replace('<body>', '<body id="top">', 1)
    open(f'{d}/{slug}.html', 'w', encoding='utf-8').write(page)


HUB_CSS = """  /* home page only: a store front page instead of a list */
  .note { border: 1px solid #000; padding: 10px; }
  .gotd { margin: 20px 0 28px; }
  .gotd img { float: left; width: 180px; height: 180px; object-fit: contain; margin-right: 16px; filter: brightness(1.12) contrast(1.08); }
  .gotd .in { overflow: hidden; }
  html body .gotd .pr { font-size: 22px !important; font-weight: bold; }
  .tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; margin-bottom: 28px; }
  .tiles .box { margin: 0; }
  .tile img { float: left; width: 70px; height: 70px; object-fit: contain; object-position: left top; margin-right: 8px; filter: brightness(1.12) contrast(1.08); }
  .tile .in { overflow: hidden; } .tile .t { overflow: hidden; }   /* text stays beside the photo, never under it */
  .arrivals { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 16px; margin-bottom: 28px; }
  .arrivals img { width: 110px; height: 110px; object-fit: contain; object-position: left top; filter: brightness(1.12) contrast(1.08); }
"""


def write_hub(d, data, guides):
    """The Art of Gifting home page, in the same store layout: intro, then every guide as a listing."""
    hub = f'{d}/the-art-of-giving.html'
    old = open(hub, encoding='utf-8').read()
    paras = re.findall(r'<p>(.*?)</p>', old, re.S)
    intro = re.sub(r'^The Art of Gifting<br>\s*', '', paras[1]).strip()   # the hub's own intro, then the "About this test" note
    note = next(p for p in paras if p.startswith('About this test'))
    rnd = random.Random('hub')
    every = [it for _, items, _ in guides for it in items]
    cid = lambda c: 'cat-' + re.sub(r'[^a-z]+', '-', c.lower()).strip('-')

    # a front page, not a list: gift of the day, every guide as a tile, then a row of new arrivals
    def buy(it):
        p = float(it['price']); lp = p * rnd.choice([1.25, 1.33, 1.4, 1.5])
        return f'List Price: <s>{money(lp)}</s><br>Our Price: <span class="pr">{money(p)}</span><br>You Save: {money(lp - p)} ({round(100 * (lp - p) / lp)}%)'
    gotd = rnd.choice([it for it in every if it.get('desc')])
    stories = (f'<a id="stories"></a>\n<div class="box gotd"><h4>GIFT OF THE DAY</h4><div class="in">'
               f'<a href="{gotd["page"]}"><img src="{e(lo(gotd["img"], 180))}" alt=""></a>'
               f'<b><a href="{gotd["page"]}">{e(gotd["name"])}</a></b><br>{buy(gotd)}<br>'
               f'<a href="{gotd["page"]}">» Add it to your cart before it\'s gone</a></div></div>\n')
    stories += '<h2>Shop by Guide</h2>\n<div class="tiles">' + ''.join(
        f'<div class="box tile"><div class="in"><a href="{art["slug"]}.html"><img src="{e(lo(items[0]["img"], 90))}" alt=""></a>'
        f'<div class="t"><a href="{art["slug"]}.html">{e(art["title"])}</a><br>{len(items)} gifts, from <b>{money(min(float(it["price"]) for it in items))}</b></div></div></div>'
        for art, items, _ in guides) + '</div>\n'
    stories += '<h2>New Arrivals (Already Selling Out)</h2>\n<div class="arrivals">' + ''.join(
        f'<a href="{it["page"]}"><img src="{e(lo(it["img"], 110))}" alt=""><br>{e(it["name"])}</a><br><b>{money(it["price"])}</b>'
        .join(['<div>', '</div>']) for it in rnd.sample(every, 6)) + '</div>\n'
    cats = [c for c, _ in CATS if any(it['cat'] == c for it in every)]
    browse = ''
    for c in cats:
        sub = rnd.sample([it for it in every if it['cat'] == c], 4)
        browse += f'<b>• {e(c)}</b>' + ', '.join(f'<a href="{it["page"]}">{e(html.unescape(it.get("brand") or it["store"] or it["name"]))}</a>' for it in sub) + '...'
    popular = '<br>'.join(f'<a href="{a["slug"]}.html">{e(a["title"])}</a>' for a, _, _ in guides[:8])
    pick = lambda *slugs: ''.join(f'<li><a href="{x}.html">{e(next(a["title"] for a in data if a["slug"] == x))}</a></li>' for x in slugs)
    more = (f'<b>Community</b><ul>{pick("gifts-for-woman-who-wants-nothing")}</ul>'
            f'<b>Gift Services</b><ul>{pick("most-useful-gifts", "best-gifts-for-yourself")}</ul>'
            f'<b>Need Help?</b><ul>{pick("best-gifts-for-girlfriend", "best-gifts-for-men")}</ul>')
    quips = ['Your group chat bought it last year', 'Sold out by the time you read this', 'Just like the one you already own']
    hot = ''.join(f'<li><a href="{it["page"]}">{e(it["name"])}</a><br>{q}</li>' for it, q in zip(rnd.sample(every, 3), quips))
    today = ''
    for c in cats[:3]:
        sub = rnd.sample([it for it in every if it['cat'] == c], 3)
        today += (f'<div class="box"><h4>Today in {e(c)}</h4><div class="in"><b>{e(c)} Top Sellers</b><ol>'
                  + ''.join(f'<li><a href="{it["page"]}">{e(it["name"])}</a><br>{money(it["price"])}</li>' for it in sub)
                  + '</ol></div></div>\n')

    page = open(os.path.join(B, 'aog_amazon_template.html'), encoding='utf-8').read()
    page = page.replace('<a href="the-art-of-giving.html">Welcome to ArtOfGifting.com</a>', 'Welcome to ArtOfGifting.com')
    page = page.replace('<h1>__TITLE__</h1>', f'<h1>The Art of Gifting</h1>\n<p>{intro}</p>\n<p class="note">{note}</p>')
    page = page.replace('</style>', HUB_CSS + '</style>', 1)
    page = page.replace('<title>ArtOfGifting.com--Earth\'s Biggest Gift Selection</title>', '<title>The Art of Gifting</title>')
    for k, v in {'__SEARCHCATS__': ''.join(f'<option>{e(c)}</option>' for c in cats), '__BROWSE__': browse, '__MORE__': more,
                 '__GUIDES__': popular, '__STORIES__': stories, '__ALLITEMS__': json.dumps(ALL_PRODUCTS, ensure_ascii=False).replace('</', '<\\/'),
                 '__HOT__': hot, '__TODAY__': today, '__STEREO__': stereo(0, [], every)}.items():
        page = page.replace(k, v)
    page = page.replace('<h4>GIFT GUIDES</h4>', '<h4>POPULAR GUIDES</h4>', 1).replace('<body>', '<body id="top">', 1)
    open(hub, 'w', encoding='utf-8').write(page)
