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
    ALL_PRODUCTS.extend({'n': html.unescape(x['name']), 'i': lo(x['img'], 100), 'p': money(x['price']), 'h': f'{folder}/{k:02d}.html'} for k, x in enumerate(items, 1))
    pdata = json.dumps([{'n': x['name'], 'i': lo(x["img"], 70), 'p': money(x['price']), 'h': f'{k:02d}.html'}
                        for k, x in enumerate(items, 1)], ensure_ascii=False).replace('</', '<\\/')
    for i, it in enumerate(items, 1):
        wp = was_for(it)
        recs = rnd.sample([j for j in range(1, len(items) + 1) if j != i], 6)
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


def build_store(out, data, slug, items_file, folder, seed, invent_was=False):
    """One cluttered old-web store page for an article, plus an annoying product page per item."""
    items = json.load(open(os.path.join(B, items_file), encoding='utf-8'))
    art = [a for a in data if a['slug'] == slug][0]
    others = [a for a in data if a['slug'] != slug]
    d = f'{out}/art-of-gifting'
    os.makedirs(f'{d}/{folder}', exist_ok=True)
    rnd = random.Random(seed)
    descs = {x['name']: x.get('desc', '') for x in art['items']}   # the article's blurb for each item, if it had one

    def was_for(it):
        if invent_was:      # no sale in the source: invent an "original" price (the anchoring tactic itself)
            return float(it['price']) * random.Random(f'{slug}{it["name"]}').choice([1.25, 1.33, 1.4, 1.5, 1.6])
        return was_price(it['name'], it['price'])

    # ---------- article page ----------
    side = ''.join(
        f'<a href="{e(a["slug"])}.html" style="color:{"#00f"}">{e(a["title"])}</a><br>'
        for a in others)
    # the shouty extra categories now lead to real gift guides too
    extra_cats = [('Pyjamas', 'best-gifts-for-yourself'), ('Hair Tools!!', 'best-hair-products-tools-gifts'), ('Lockets', 'gifts-for-fashion-lovers'),
                  ('Cocottes', 'best-housewarming-home-gifts'), ('Jackets', 'gifts-for-fashion-lovers'), ('Under $50', 'best-luxury-gifts-under-50'),
                  ('Self-Care', 'best-skincare-tools-devices-gifts'), ('For HIM', 'best-gifts-for-men'), ('For HER', 'best-gifts-for-girlfriend'),
                  ('Stocking Stuffers', 'elf-cosmetics-holiday-gift-sets'), ('Clearance!!!', 'best-nordstrom-gifts-sale'), ('Gift Cards', 'most-useful-gifts'),
                  ('Candles', 'best-candle-gifts'), ('Cozy Stuff', 'gifts-for-woman-who-wants-nothing'), ('Kitchen', 'best-housewarming-home-gifts'),
                  ('Bags', 'best-lululemon-gifts'), ('Beauty', 'best-beauty-makeup-skincare-gifts'), ('Sale Sale', 'best-nordstrom-gifts-sale')]
    side += ''.join(f'<a href="{h}.html" style="color:{"#00f"}">{c}</a><br>' for c, h in extra_cats)

    tiles = []
    colors = ['#00f']   # links blue, text black
    badges = ['NEW!', 'HOT!', 'Nyhet!', 'SALE', 'ONLY A FEW LEFT!', '!!!', 'Staff pick', 'WOW']
    for i, it in enumerate(items, 1):
        w = round(rnd.choice([70, 85, 95, 110, 120, 140, 165]) * 1.2)   # photos 20% bigger
        fs = rnd.choice([11, 12, 13, 15, 17, 20])
        c = rnd.choice(colors)
        badge = f'<span class="badge">{rnd.choice(badges)}</span>' if rnd.random() < .55 else ''
        wp = was_for(it)
        price = f'<span class="price">{money(it["price"])}</span>'
        if wp and rnd.random() < .7:
            price = f'<s class="was">{money(wp)}</s> ' + price
        tilt = rnd.choice([0, 0, 0, -2, 2, -1, 1])
        ml = rnd.choice([0, 0, 2, 4])          # no negative margins, so nothing slides over the text
        mt = rnd.choice([0, 2, 6, 10])
        title_first = rnd.random() < .5
        img = f'<a href="{folder}/{i:02d}.html"><img src="{e(lo(it["img"], 80))}" style="width:{w}px;height:{int(w * rnd.choice([0.8, 1, 1.15]))}px" alt="{e(it["name"])}"></a>'
        name = f'<a href="{folder}/{i:02d}.html" class="tn" style="color:{c}">{e(it["name"])}</a>'
        tiles.append(
            f'<div class="tile" style="width:{w + rnd.choice([0, 15, 30])}px;margin:{mt}px 0 0 {ml}px">'
            + name + '<br>' + img + f'{price}{badge}'
            + (f'<div class="desc">{e(descs.get(it["name"]))}</div>' if descs.get(it['name']) else '') + '</div>')   # name above the photo, price below, blurb under that

    page = open(os.path.join(B, 'aog_article_template.html'), encoding='utf-8').read().replace('best-nordstrom-gifts-sale.html', f'{slug}.html')
    page = page.replace('__TITLE__', e(art['title'])).replace('__SIDE__', side).replace('__TILES__', '\n'.join(tiles))
    open(f'{d}/{slug}.html', 'w', encoding='utf-8').write(page)

    # ---------- product pages ----------
    write_product_pages(d, folder, slug, art['title'], items, descs, was_for, rnd)


def build(out, data):
    build_store(out, data, SLUG, 'nordstrom_items.json', 'nordstrom', 29)
    build_store(out, data, 'best-luxury-gifts-under-50', 'luxury_items.json', 'luxury', 50, invent_was=True)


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


def build_amazon(out, data):
    items = json.load(open(os.path.join(B, 'data_items.json'), encoding='utf-8'))
    art = [a for a in data if a['slug'] == DATA_SLUG][0]
    others = [a for a in data if a['slug'] != DATA_SLUG]
    d = f'{out}/art-of-gifting'
    for it in items:
        it['cat'] = next((c for c, rx in CATS if re.search(rx, it['name'], re.I)), None) or \
                    next((c for c, rx in CATS if re.search(rx, it['desc'], re.I)), 'More Gifts')
        it['store'] = store_name(it['url'])
    # every item gets its own product page; the page links there instead of straight to the store
    for n, it in enumerate(items, 1):
        it['page'] = f'data/{n:02d}.html'
    data_was = lambda it: float(it['price']) * random.Random(f'{DATA_SLUG}{it["name"]}').choice([1.25, 1.33, 1.4, 1.5, 1.6])
    write_product_pages(d, 'data', DATA_SLUG, art['title'], items, {it['name']: it['desc'] for it in items}, data_was, random.Random(1999))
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
    pick = lambda *slugs: ''.join(f'<li><a href="{s}.html">{e(next(a["title"] for a in others if a["slug"] == s))}</a></li>' for s in slugs)
    more = (f'<b>Community</b><ul>{pick("gifts-for-woman-who-wants-nothing")}</ul>'
            f'<b>Gift Services</b><ul>{pick("most-useful-gifts", "best-gifts-for-yourself")}</ul>'
            f'<b>Need Help?</b><ul>{pick("best-gifts-for-girlfriend", "best-gifts-for-men")}</ul>'
            f'<b>More to Explore</b><ul>{pick("best-nordstrom-gifts-sale", "best-luxury-gifts-under-50", "best-candle-gifts", "gen-z-holiday-gift-ideas")}</ul>')

    stories = '<a id="stories"></a>\n'
    def price_block(it):
        # early-Amazon style: by-line, then List Price / Our Price / You Save (the list price is made up, same as on the product page)
        p = float(it['price']); lp = data_was(it); save = lp - p
        by = html.unescape(it.get('brand') or it['store'])
        return (f'<div class="buy">by {e(by)}<br>List Price: <s>{money(lp)}</s><br>'
                f'Our Price: <span class="pr">{money(p)}</span><br>You Save: {money(save)} ({round(100 * save / lp)}%)</div>')
    seen = set()
    for n, it in enumerate(items):
        anchor = f' id="{cid(it["cat"])}"' if it['cat'] not in seen else ''
        seen.add(it['cat'])
        side = ''   # every photo on the left
        stories += (f'<div class="story{side}"{anchor}>'
                    f'<h2><a href="{it["page"]}">{e(it["name"])}</a></h2>'
                    f'<div class="pic"><a href="{it["page"]}"><img src="{e(lo(it["img"], 110))}" alt="{e(it["name"])}"></a></div>'
                    f'{price_block(it)}<p class="blurb">{e(it["desc"])}</p></div>\n')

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
                 '__MORE__': more, '__GUIDES__': '<br>'.join(f'<a href="{e(a["slug"])}.html">{e(a["title"])}</a>' for a in others), '__STORIES__': stories, '__HOT__': hot, '__TODAY__': today}.items():
        page = page.replace(k, v)
    page = page.replace('<body>', '<body id="top">', 1)
    open(f'{d}/{DATA_SLUG}.html', 'w', encoding='utf-8').write(page)
    # the shopping cart page (reads the cart the product pages keep in the browser)
    cart = open(os.path.join(B, 'aog_cart_page_template.html'), encoding='utf-8').read()
    cart = cart.replace('__ITEMS__', json.dumps(ALL_PRODUCTS, ensure_ascii=False).replace('</', '<\\/')).replace('__DATA__', DATA_SLUG)
    open(f'{d}/cart.html', 'w', encoding='utf-8').write(cart)
