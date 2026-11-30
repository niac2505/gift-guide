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


def build(out, data):
    items = json.load(open(os.path.join(B, 'nordstrom_items.json'), encoding='utf-8'))
    art = [a for a in data if a['slug'] == SLUG][0]
    others = [a for a in data if a['slug'] != SLUG]
    d = f'{out}/art-of-gifting'
    os.makedirs(f'{d}/nordstrom', exist_ok=True)
    rnd = random.Random(29)

    # ---------- article page ----------
    side = ''.join(
        f'<a href="{e(a["slug"])}.html" style="color:{"#00f"}">{e(a["title"])}</a><br>'
        for a in others)
    extra_cats = ['Pyjamas', 'Hair Tools!!', 'Lockets', 'Cocottes', 'Jackets', 'Under $50', 'Self-Care', 'For HIM', 'For HER',
                  'Stocking Stuffers', 'Clearance!!!', 'Gift Cards', 'Candles', 'Cozy Stuff', 'Kitchen', 'Bags', 'Beauty', 'Sale Sale']
    side += ''.join(f'<a href="#" class="dead" style="color:{"#00f"}">{c}</a><br>' for c in extra_cats)

    tiles = []
    colors = ['#00f']   # links blue, text black
    badges = ['NEW!', 'HOT!', 'Nyhet!', 'SALE', 'ONLY A FEW LEFT!', '!!!', 'Staff pick', 'WOW']
    for i, it in enumerate(items, 1):
        w = rnd.choice([70, 85, 95, 110, 120, 140, 165])
        fs = rnd.choice([11, 12, 13, 15, 17, 20])
        c = rnd.choice(colors)
        badge = f'<span class="badge">{rnd.choice(badges)}</span>' if rnd.random() < .55 else ''
        wp = was_price(it['name'], it['price'])
        price = f'<span class="price">{money(it["price"])}</span>'
        if wp and rnd.random() < .7:
            price = f'<s class="was">{money(wp)}</s> ' + price
        tilt = rnd.choice([0, 0, 0, -2, 2, -1, 1])
        ml = rnd.choice([0, 0, 2, 4])          # no negative margins, so nothing slides over the text
        mt = rnd.choice([0, 2, 6, 10])
        title_first = rnd.random() < .5
        img = f'<a href="nordstrom/{i:02d}.html"><img src="{e(lo(it["img"], 80))}" style="width:{w}px;height:{int(w * rnd.choice([0.8, 1, 1.15]))}px" alt="{e(it["name"])}"></a>'
        name = f'<a href="nordstrom/{i:02d}.html" class="tn" style="color:{c}">{e(it["name"])}</a>'
        tiles.append(
            f'<div class="tile" style="width:{w + rnd.choice([0, 15, 30])}px;margin:{mt}px 0 0 {ml}px">'
            + name + '<br>' + img + f'{price}{badge}</div>')   # name above the photo, price below

    page = open(os.path.join(B, 'aog_article_template.html'), encoding='utf-8').read()
    page = (page.replace('__TITLE__', e(art['title'])).replace('__SIDE__', side).replace('__TILES__', '\n'.join(tiles)))
    open(f'{d}/{SLUG}.html', 'w', encoding='utf-8').write(page)

    # ---------- product pages ----------
    tpl = open(os.path.join(B, 'aog_product_template.html'), encoding='utf-8').read()
    for i, it in enumerate(items, 1):
        wp = was_price(it['name'], it['price'])
        recs = rnd.sample([j for j in range(1, len(items) + 1) if j != i], 6)
        rec_html = ''.join(
            f'<a href="{j:02d}.html" class="rec"><img src="{e(lo(items[j-1]["img"], 70))}" alt=""><br>{e(items[j-1]["name"])}<br><b>{money(items[j-1]["price"])}</b></a>'
            for j in recs)
        pdata = json.dumps([{'n': x['name'], 'i': lo(x["img"], 70), 'p': money(x['price']), 'h': f'{k:02d}.html'}
                            for k, x in enumerate(items, 1)], ensure_ascii=False).replace('</', '<\\/')
        page = (tpl.replace('__NAME__', e(it['name'])).replace('__BRAND__', e(it['brand']))
                .replace('__IMG__', e(lo(it["img"], 150))).replace('__PRICE__', money(it['price']))
                .replace('__WAS__', money(wp) if wp else '').replace('__URL__', e(it['url']))
                .replace('__RECS__', rec_html).replace('__REVIEWS__', f'{rnd.randint(12, 2400):,}')   # made-up count for the fake store.replace('__ITEMS__', pdata)
                .replace('__PREV__', f'{(i - 2) % len(items) + 1:02d}.html').replace('__NEXT__', f'{i % len(items) + 1:02d}.html'))
        open(f'{d}/nordstrom/{i:02d}.html', 'w', encoding='utf-8').write(page)


# ---------- "tactics pile up" page: Luxury Gifts Under $50 ----------
# Starts as a plain list (name, photo, price); aog_tactics_template.html layers marketing tactics on
# every few seconds / every bit of scrolling.
LUX = 'best-luxury-gifts-under-50'


def build_tactics(out, data):
    items = json.load(open(os.path.join(B, 'luxury_items.json'), encoding='utf-8'))
    art = [a for a in data if a['slug'] == LUX][0]
    others = [a for a in data if a['slug'] != LUX]
    d = f'{out}/art-of-gifting'
    rnd = random.Random(50)
    side = ''.join(f'<a href="{e(a["slug"])}.html">{e(a["title"])}</a><br>' for a in others)
    tiles = []
    for i, it in enumerate(items, 1):
        w = rnd.choice([70, 85, 95, 110, 120, 140, 165])
        price = float(it['price'])
        was = price * rnd.choice([1.25, 1.33, 1.4, 1.5, 1.6])      # an invented "original" price: the anchoring tactic itself
        pct = round((1 - price / was) * 100)
        ml = rnd.choice([0, 0, 2, 4])
        mt = rnd.choice([0, 2, 6, 10])
        link = e(it['url'])
        img = f'<a href="{link}"><img src="{e(lo(it["img"], 80))}" style="width:{w}px;height:{int(w * rnd.choice([0.8, 1, 1.15]))}px" alt="{e(it["name"])}"></a>'
        name = f'<a href="{link}" class="tn">{e(it["name"])}</a>'
        tiles.append(
            f'<div class="tile" data-i="{i}" data-pct="{pct}" data-was="{money(was)}" style="margin:{mt}px 0 0 {ml}px">'
            + name + '<br>' + img + f'<span class="price">{money(price)}</span><div class="tac"></div></div>')
    page = open(os.path.join(B, 'aog_tactics_template.html'), encoding='utf-8').read()
    page = page.replace('__TITLE__', e(art['title'])).replace('__SIDE__', side).replace('__TILES__', '\n'.join(tiles))
    open(f'{d}/{LUX}.html', 'w', encoding='utf-8').write(page)
