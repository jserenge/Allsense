"""Shared HTML for the ALLSENSE storefront and its generated catalogue routes."""

from html import escape
import json
from urllib.parse import quote


COLLECTIONS = (
    ("all-fragrances", "All Fragrances"),
    ("new-arrivals", "New Arrivals"),
    ("designer", "Designer"),
    ("niche", "Niche"),
    ("inspired", "Inspired"),
)
BRAND_LOGOS = {
    "dark": ("Elegant Allsense Monogram Logo-1.png", 1476, 1065),
    "light": ("Ivory Allsense Memory Logo-2.png", 1254, 1254),
}
ICONS = {
    "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4"/>',
    "bag": '<path d="M5 8h14l1 13H4z"/><path d="M9 10V6a3 3 0 0 1 6 0v4"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "close": '<path d="m5 5 14 14M19 5 5 19"/>',
    "left": '<path d="m15 6-6 6 6 6"/>',
    "right": '<path d="m9 6 6 6-6 6"/>',
    "plus": '<path d="M5 12h14M12 5v14"/>',
    "minus": '<path d="M5 12h14"/>',
    "zoom": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 4 4M7.5 10.5h6m-3-3v6"/>',
    "message": '<path d="M20 11a8 8 0 0 1-11 7.4L4 20l1.6-4.7A8 8 0 1 1 20 11Z"/><path d="M8.5 11h7"/>',
    "phone": '<path d="m8 3 2 5-2.4 2.2a13 13 0 0 0 6.2 6.2L16 14l5 2-1 4c-.1.6-.6 1-1.2 1C10.1 21 3 13.9 3 5.2c0-.6.4-1.1 1-1.2L8 3Z"/>',
}


def e(value):
    return escape(str(value), quote=True)


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'


def icon_button(name, label, attrs=""):
    return f'<button type="button" class="icon-button" aria-label="{e(label)}" {attrs}>{icon(name)}</button>'


def uri(value):
    return quote(value, safe="/")


def currency(cents):
    return f"KSh {cents / 100:,.2f}" if cents % 100 else f"KSh {cents // 100:,}"


def size_label(size):
    return f"{size:g} ml"


class Storefront:
    def __init__(self, data, thumbnails, preview, base_url=""):
        self.products = data["products"]
        self.store = data["store"]
        self.campaigns = data["campaigns"]
        self.thumbnails = thumbnails
        self.preview = preview
        self.base_url = base_url

    def img(self, path, alt, prefix, kind="card", eager=False):
        if not path:
            return '<span class="image-placeholder">Photo coming soon</span>'
        variants = self.thumbnails.get(path, {})
        target_width = 192 if kind == "note" else (480 if kind in ("card", "thumb") else 960)
        fallback = variants.get(target_width, path)
        alt_text = e(alt)
        display = "loading=\"eager\" fetchpriority=\"high\"" if eager else 'loading="lazy"'
        square = 'width="2048" height="2048"' if path.startswith("media/Product_Photography/") else ""
        sizes = {
            "card": "(max-width: 639px) 47vw, (max-width: 1000px) 31vw, 25vw",
            "feature": "(max-width: 740px) 100vw, 55vw",
            "gallery": "(max-width: 740px) 100vw, 49vw",
        }
        source_set = ", ".join(f"{prefix}{uri(value)} {width}w" for width, value in variants.items())
        responsive = f' srcset="{source_set}" sizes="{sizes[kind]}"' if source_set and kind in sizes else ""
        return f'<img src="{prefix}{uri(fallback)}"{responsive} alt="{alt_text}" {square} {display} decoding="async">'

    def link(self, prefix, path):
        return prefix + path if prefix or path else "./"

    def collection_links(self, prefix, current=None):
        result = []
        for slug, label in COLLECTIONS:
            state = ' aria-current="page"' if current == slug else ""
            result.append(f'<a href="{prefix}collections/{slug}/"{state}>{label}</a>')
        return "".join(result)

    def logo(self, prefix, tone="dark"):
        filename, width, height = BRAND_LOGOS[tone]
        return f'<a href="{self.link(prefix, "")}" class="brand-mark brand-mark--{tone}" aria-label="ALLSENSE homepage"><img src="{prefix}media/brand/{uri(filename)}" alt="ALLSENSE. A memory in every note." width="{width}" height="{height}"></a>'

    def announcement_bar(self):
        return f"""
<section class="announcement" aria-label="Store announcements" hidden>
  {icon_button("left", "Previous announcement", 'data-announcement-step="-1" hidden')}
  <div class="announcement-message">
    <span data-announcement-text></span>
    <a data-announcement-link hidden></a>
  </div>
  {icon_button("right", "Next announcement", 'data-announcement-step="1" hidden')}
</section>"""

    def header(self, prefix, current):
        return f"""
<header class="site-header">
  {self.announcement_bar()}
  <div class="utility wrap">
    <div class="mobile-menu">{icon_button("menu", "Open menu", 'data-open-dialog="mobile-menu"')}</div>
    {self.logo(prefix)}
    <div class="utility-actions">
      {icon_button("search", "Search fragrances", 'data-open-dialog="search-dialog"')}
      <button type="button" class="icon-button bag-button" data-open-dialog="bag-dialog" aria-label="Shopping bag">
        {icon("bag")}<span class="bag-count" data-cart-count hidden>0</span>
      </button>
    </div>
  </div>
  <nav class="collection-nav" aria-label="Collections">{self.collection_links(prefix, current)}</nav>
</header>"""

    def footer(self, prefix):
        phone = self.store["telephone"]
        number = self.store["whatsapp"]
        return f"""
<footer class="site-footer">
  <div class="footer-grid wrap">
    <div>{self.logo(prefix, "light")}</div>
    <div><h2>Collections</h2>{self.collection_links(prefix)}</div>
    <div><h2>Assistance</h2><a href="{prefix}contact/">Contact Us</a><a href="{prefix}cart/">Shopping bag</a></div>
    <div><h2>WhatsApp concierge</h2><a href="https://wa.me/{e(number)}" target="_blank" rel="noopener noreferrer">{e(phone or "Chat with ALLSENSE")}</a></div>
  </div>
  <div class="footer-end wrap"><small>© ALLSENSE</small><small>A memory in every note.</small></div>
</footer>"""

    def dialogs(self, prefix):
        close = icon_button("close", "Close", "data-close-dialog")
        return f"""
<dialog id="mobile-menu" class="drawer drawer-left" aria-labelledby="menu-title">
  <div class="dialog-head mobile-menu-head"><h2 id="menu-title">Browse</h2>{self.logo(prefix)}{close}</div>
  <nav class="drawer-nav" aria-label="Mobile collections">{self.collection_links(prefix)}<a href="{prefix}contact/">Contact Us</a></nav>
</dialog>
<dialog id="search-dialog" class="search-dialog" aria-labelledby="search-title">
  <div class="dialog-head"><h2 id="search-title">Search fragrances</h2>{close}</div>
  <label class="visually-hidden" for="shop-search">Search fragrances, brands, and notes</label>
  <input id="shop-search" type="search" placeholder="Search fragrances, brands, and notes" autocomplete="off" autofocus>
  <div id="search-results" class="search-results" aria-live="polite"></div>
</dialog>
<dialog id="bag-dialog" class="drawer" aria-labelledby="bag-title">
  <div class="dialog-head"><h2 id="bag-title">Your shopping bag</h2>{close}</div>
  <div class="cart-mount" data-cart-view="drawer"></div>
</dialog>
<dialog id="zoom-dialog" class="zoom-dialog" aria-label="Product photo zoom">
  <div class="dialog-head"><h2>Product photo</h2>{close}</div>
  <div class="zoom-image"></div>
</dialog>
{self.personalization_dialog(prefix)}
<div class="visually-hidden" id="store-status" role="status"></div>"""

    def personalization_dialog(self, prefix):
        filename, width, height = BRAND_LOGOS["dark"]
        limit = self.store["personalizationLimit"]
        suggestions = (
            "Forever yours.", "To my favourite person.", "Happy anniversary, my love.",
            "To my daughter, keep shining. Love, Dad.", "A little reminder of my love.",
        )
        buttons = "".join(f'<button type="button" data-dedication="{e(message)}">{e(message)}</button>'
                          for message in suggestions if len(message) <= limit)
        return f"""
<dialog id="personalization-dialog" class="personalization-dialog" aria-labelledby="personalization-heading" aria-describedby="personalization-intro">
  {icon_button("close", "Close personalization", "data-close-dialog autofocus")}
  <div class="personalization-layout">
    <figure class="personalization-preview">
      <div class="preview-bottle" aria-hidden="true">
        <img class="preview-glass" src="{prefix}assets/personalization-bottle.svg" alt="" width="284" height="414" loading="lazy">
        <div class="preview-label">
          <div class="preview-brand"><img src="{prefix}media/brand/{uri(filename)}" alt="" width="{width}" height="{height}" loading="lazy"></div>
          <div class="preview-dedication"><span data-dedication-preview>Your dedication</span></div>
          <p class="preview-capacity">Eau de parfum<span data-preview-capacity></span></p>
        </div>
      </div>
      <figcaption>Illustrative live preview</figcaption>
    </figure>
    <form class="personalization-form">
      <p class="eyebrow">ALLSENSE PERSONALIZATION</p>
      <h2 id="personalization-heading">Make it yours.</h2>
      <p id="personalization-intro">Turn a fragrance into a memory.</p>
      <div class="dedication-input">
        <div class="dedication-input-heading"><label for="dedication">Dedication</label><span id="dedication-count" data-dedication-count>0 / {limit}</span></div>
        <textarea id="dedication" name="dedication" maxlength="{limit}" rows="2" placeholder="Write a message of your own" aria-describedby="dedication-count" required></textarea>
      </div>
      <fieldset class="dedication-type">
        <legend>Typography</legend>
        <div class="dedication-type-options">
          <label class="classic-dedication"><input type="radio" name="typography" value="classic-italic" checked><span>Classic italic</span></label>
          <label><input type="radio" name="typography" value="modern-minimal"><span>Modern minimal</span></label>
        </div>
      </fieldset>
      <div class="dedication-suggestions"{' hidden' if not buttons else ''}><p>Suggested messages</p><div>{buttons}</div></div>
      <div class="personalization-actions">
        <button type="submit" class="button">Save personalization</button>
        <button type="button" class="text-link" data-remove-personalization hidden>Remove personalization</button>
      </div>
    </form>
  </div>
</dialog>"""

    def page(self, title, body, route="", collection=None, description="", image="", structured=None):
        prefix = "../" * route.count("/")
        if self.base_url:
            canonical = self.base_url + route
            canonical_tag = f'<link rel="canonical" href="{e(canonical)}">'
            social_image = f'<meta property="og:image" content="{e(self.base_url + uri(image))}">' if image else ""
        else:
            canonical_tag, social_image = "", ""
        robots = '<meta name="robots" content="noindex,nofollow">' if self.preview or title == "Shopping bag" else ""
        description = description or "Explore the ALLSENSE fragrance collection and personalized gifting."
        jsonld = ""
        if structured:
            serialized = json.dumps(structured, ensure_ascii=False).replace("<", "\\u003c")
            jsonld = f'<script type="application/ld+json">{serialized}</script>'
        notice = ""
        if self.store["catalogueMode"] == "demo":
            notice = '<p class="preview-notice"><strong>Demo catalogue.</strong> Prices, stock, scent profiles, and orders are for testing and require approval.</p>'
        elif self.preview and any(p["status"] == "Draft" for p in self.products):
            notice = '<p class="preview-notice">Catalogue preview. Product details and availability are awaiting confirmation.</p>'
        title_tag = "ALLSENSE | A memory in every note." if title == "Home" else f"{title} | ALLSENSE"
        return f"""<!doctype html>
<html lang="en-KE">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#FAF9F6">
  <link rel="icon" type="image/png" href="{prefix}media/brand/{uri(BRAND_LOGOS['dark'][0])}">
  <title>{e(title_tag)}</title>
  <meta name="description" content="{e(description)}">
  <meta property="og:title" content="{e(title_tag)}">
  <meta property="og:description" content="{e(description)}">
  {canonical_tag}{social_image}{robots}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700&family=Montserrat:wght@400;500;600;700&display=swap">
  <link rel="stylesheet" href="{prefix}assets/styles.css">
  <script type="module" src="{prefix}assets/shop.js"></script>
  {jsonld}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  {self.header(prefix, collection)}
  {notice}
  <main id="main">{body}</main>
  {self.footer(prefix)}
  {self.dialogs(prefix)}
</body>
</html>"""

    def select_collection(self, slug):
        if slug == "all-fragrances":
            return self.products
        if slug == "new-arrivals":
            return [product for product in self.products if product["isNew"]]
        return [product for product in self.products if product["collection"].lower() == slug]

    def card(self, product, prefix):
        key = product["id"]
        name = e(product["name"])
        url = f"{prefix}products/{key}/"
        orderable = [variant for variant in product["variants"] if variant["orderable"]]
        priced = [variant for variant in product["variants"] if variant["price"] is not None]
        picking = orderable or priced
        cheapest = min(picking, key=lambda v: v["price"]) if picking else None
        sale = any(v["onSale"] for v in picking)
        discount = max((v["discount"] for v in picking), default=0)
        sold_out = bool(priced) and all(variant["availability"] == "Sold out" for variant in priced)
        status = "Sold out" if sold_out else ("Available" if orderable else "Availability to be confirmed")
        old_price = f'<s>{currency(cheapest["regularPrice"])}</s>' if cheapest and cheapest["onSale"] else ""
        price = ""
        if cheapest:
            from_text = "From " if len({v["price"] for v in picking}) > 1 else ""
            price = f'{old_price}<span>{from_text}{currency(cheapest["price"])}</span>'
        else:
            price = '<span class="muted">Price to be confirmed</span>'
        tags = []
        if product["isNew"]:
            tags.append('<span class="badge">New arrival</span>')
        if sale:
            saving = f' · {"up to " if len(picking) > 1 else ""}{discount:g}% off' if discount else ""
            tags.append(f'<span class="badge badge-dark">Sale{saving}</span>')
        tags.append('<span class="badge" data-promotion-badge hidden></span>')
        variant_sizes = " / ".join(size_label(v["size"]) for v in (orderable or product["variants"]))
        button = f'<a class="button button-outline card-action" href="{url}">View fragrance</a>'
        if len(orderable) == 1:
            button = f'<button type="button" class="button button-outline card-action" data-quick-add="{key}" data-variant="{orderable[0]["id"]}">Add to bag</button>'
        elif len(orderable) > 1:
            button = f'<a class="button button-outline card-action" href="{url}">Choose size</a>'
        brand = f'<p class="muted card-brand">{e(product["brand"])}</p>' if product["brand"] else ""
        short = f'<p class="muted card-brand">{e(product["shortDescription"])}</p>' if product["shortDescription"] else ""
        return f"""
<article class="product-card" data-product-card="{key}" data-name="{name}" data-brand="{e(product["brand"])}" data-price="{cheapest["price"] if cheapest else ''}" data-new="{str(product["isNew"]).lower()}" data-featured="{str(product["featured"]).lower()}" data-available="{str(bool(orderable)).lower()}" data-sale="{str(sale).lower()}">
  <div class="card-image"><a href="{url}" aria-label="View {name}">{self.img(product["image"], product["name"], prefix)}</a><div class="card-badges">{''.join(tags)}</div></div>
  <div class="card-content">
    <h3><a href="{url}">{name}</a></h3>{brand}{short}
    <p class="card-price">{price}</p>
    <p class="card-meta">{e(variant_sizes + " · " if variant_sizes else "")}{e(status)}</p>
    {button}
  </div>
</article>"""

    def grid(self, products, prefix):
        return '<div class="product-grid">' + "".join(self.card(product, prefix) for product in products) + "</div>"

    def home(self):
        spotlight = next((product for product in self.products if product["featured"] and product["image"]), None)
        spotlight = spotlight or next((p for p in self.products if p["image"]), None)
        hero = self.campaigns["hero"] or (spotlight["image"] if spotlight else "")
        hero_alt = self.campaigns["heroAlt"] if self.campaigns["hero"] else (spotlight["name"] + " with the ALLSENSE atomizer" if spotlight else "")
        hero_media = self.img(hero, hero_alt, "", "feature", True) if hero else ""
        featured = [product for product in self.products if product["featured"]][:4]
        curated_title = "Featured fragrances" if featured else "Explore fragrances"
        featured = featured or self.products[:4]
        arrivals = self.select_collection("new-arrivals")[:4]
        selected_collections = []
        for slug, label in COLLECTIONS[2:]:
            cover = next((p for p in self.select_collection(slug) if p["image"]), None)
            panel = self.img(cover["image"], cover["name"], "") if cover else ""
            selected_collections.append(f'<a class="collection-tile" href="collections/{slug}/"><div>{panel}</div><h3>{label}</h3></a>')
        gift_photo = self.campaigns["personalization"] or (next((p["image"] for p in self.products if p["personalization"] and p["image"]), "") if self.preview else "")
        gift_alt = self.campaigns["personalizationAlt"] if self.campaigns["personalization"] else "Fragrance and ALLSENSE atomizer"
        gift_media = f'<div class="gift-image">{self.img(gift_photo, gift_alt, "", "feature")}</div>' if gift_photo else ""
        product_grid = self.grid(featured, "") if featured else '<p class="empty-state">The fragrance catalogue is being prepared.</p>'
        new_grid = self.grid(arrivals, "") if arrivals else '<p class="empty-state">New fragrances will appear here when they’re added to the catalogue.</p>'
        body = f"""
<section class="hero {'hero-with-image' if hero_media else ''} {'hero-campaign' if self.campaigns['hero'] else ''}">
  <div class="hero-inner wrap">
    <div class="hero-copy"><p class="eyebrow">A memory in every note.</p><h1>Find your<br>signature scent.</h1>
      <p>Discover the fragrance that feels like you.</p>
      <a class="button" href="collections/all-fragrances/">Shop fragrances</a>
    </div>
    <div class="hero-image">{hero_media}</div>
  </div>
</section>
<section class="section wrap"><div class="section-heading"><h2>{curated_title}</h2><a class="text-link" href="collections/all-fragrances/">View all fragrances</a></div>{product_grid}</section>
<section class="collection-section" id="shop-by-collection"><div class="section wrap"><div class="section-heading"><h2>Shop by collection</h2></div><div class="collection-grid">{''.join(selected_collections)}</div></div></section>
<section class="section wrap"><div class="section-heading"><h2>New arrivals</h2><a class="text-link" href="collections/new-arrivals/">Shop new arrivals</a></div>{new_grid}</section>
<section class="gifting" id="personalization"><div class="gift-inner wrap">{gift_media}<div class="gift-copy"><h2>Make it personal.</h2><p>Give a fragrance with words of your own. A name, a date, or a dedication can make it theirs.</p><a class="button button-outline" href="contact/?topic=Personalized+gift+bottle+enquiry">Ask about personalization</a></div></div></section>"""
        return self.page("Home", body, image=hero)

    def collection(self, slug, label):
        prefix = "../../"
        products = self.select_collection(slug)
        empty = "New arrivals will appear here when they’re added to the catalogue." if slug == "new-arrivals" else "This collection is being prepared."
        controls = "" if not products else """
<div class="collection-toolbar">
  <label>Availability
    <select id="collection-filter"><option value="all">All fragrances</option><option value="available">Available</option><option value="sale">On sale</option></select>
  </label>
  <label>Sort by
    <select id="collection-sort"><option value="featured">Featured</option><option value="new">New arrivals</option><option value="price-asc">Price: low to high</option><option value="price-desc">Price: high to low</option><option value="name">Name: A to Z</option></select>
  </label>
</div>"""
        grid = self.grid(products, prefix) if products else f'<p class="empty-state">{e(empty)}</p>'
        body = f"""
<section class="section wrap collection-page">
  <header class="collection-title"><h1>{label}</h1><p id="collection-count" aria-live="polite">{len(products)} {'fragrance' if len(products) == 1 else 'fragrances'}</p></header>
  {controls}{grid}
  <p class="empty-state" id="filter-empty" hidden>No fragrances match this filter.</p>
</section>"""
        return self.page(label, body, f"collections/{slug}/", collection=slug)

    def note_groups(self, product, prefix):
        if not any(product["notes"].values()):
            return '<p class="note-empty">Fragrance notes will be added once confirmed.</p>'
        groups = []
        for name, notes in product["notes"].items():
            tiles = []
            for note in notes:
                text = e(note["name"])
                visual = self.img(note["image"], "", prefix, "note") if note["image"] else ""
                tiles.append(f'<li class="note-tile {"note-text-only" if not visual else ""}">{visual}<span>{text}</span></li>')
            records = f'<ul class="note-tiles">{"".join(tiles)}</ul>' if tiles else '<p class="muted">Details to be confirmed.</p>'
            groups.append(f'<div class="note-group"><h3>{e(name)} notes</h3>{records}</div>')
        return '<div class="notes-matrix">' + "".join(groups) + '</div>'

    def photo_gallery(self, product, prefix, notes):
        images = list(dict.fromkeys([product["image"], *product["gallery"]]))
        images.insert(1, None)
        slides, thumbs = [], []
        for index, photo in enumerate(images):
            if photo is None:
                slides.append(f'<div class="gallery-slide notes-slide" hidden role="group" aria-label="Fragrance notes"><h2>Fragrance notes</h2>{notes}</div>')
                thumbs.append(f'<button type="button" class="gallery-thumb notes-thumb" data-slide="{index}" aria-label="Fragrance notes slide" aria-pressed="false">Scent<br>notes</button>')
                continue
            label = "Main photo" if index == 0 else f"Photo {index}"
            photo_alt = f'{product["name"]}, {label.lower()}'
            zoom = icon_button("zoom", f"Zoom {label.lower()}", f'data-zoom="{prefix}{uri(photo)}" data-alt="{e(photo_alt)}"') if photo else ""
            state = " hidden" if index else ""
            slides.append(f'<div class="gallery-slide"{state} role="group" aria-label="{label}">{self.img(photo, photo_alt, prefix, "gallery", not index)}{zoom}</div>')
            thumbs.append(f'<button type="button" class="gallery-thumb" data-slide="{index}" aria-label="{label}" aria-pressed="{str(index == 0).lower()}">{self.img(photo, "", prefix, "thumb") if photo else "Photo"}</button>')
        previous = icon_button("left", "Previous gallery slide", 'data-gallery-step="-1"')
        following = icon_button("right", "Next gallery slide", 'data-gallery-step="1"')
        return f"""
<section class="gallery" aria-label="Product gallery" data-gallery>
  <div class="gallery-thumbs" aria-label="Choose gallery slide">{''.join(thumbs)}</div>
  <div class="gallery-main">
    <div class="gallery-stage">{''.join(slides)}</div>
    <div class="gallery-controls">{previous}<span data-slide-count aria-live="polite">1 / {len(slides)}</span>{following}</div>
  </div>
</section>"""

    def product(self, product):
        prefix = "../../"
        name, key = product["name"], product["id"]
        collection = product["collection"]
        active = product["status"] == "Active"
        variants = product["variants"]
        selected = next((v for v in variants if v["orderable"]), variants[0] if variants else None)
        can_order = bool(selected and selected["orderable"])
        price = currency(selected["price"]) if selected and selected["price"] is not None else "Price to be confirmed"
        status = selected["availability"] if active and selected else ""
        old = currency(selected["regularPrice"]) if selected and selected["onSale"] else ""
        options = []
        for variant in variants:
            checked = " checked" if variant == selected else ""
            out = " · Sold out" if variant["availability"] == "Sold out" else ""
            options.append(f'<label class="option"><input type="radio" name="variant" value="{variant["id"]}"{checked}><span>{size_label(variant["size"])}{out}</span></label>')
        size_controls = '<div class="options">' + "".join(options) + '</div>' if options else '<p class="muted">Bottle sizes to be confirmed.</p>'
        difference = (f'Save {selected["discount"]:g}%' if selected["discount"] else "Sale") if old else ""
        description = f'<p class="product-description">{e(product["description"])}</p>' if product["description"] else '<p class="muted">Product description coming soon.</p>'
        branding = f'<p class="product-brand">{e(product["brand"])}</p>' if product["brand"] else ""
        type_explainer = {
            "Authentic decant": "You’ll receive the selected size in an ALLSENSE atomizer.",
            "Inspired fragrance": "You’ll receive an ALLSENSE inspired fragrance in the selected size.",
            "Decant (demo)": "This test listing represents the selected size in an ALLSENSE atomizer.",
        }.get(product["type"], "The photo illustrates the fragrance. The product format will be confirmed before orders open.")
        product_facts = " / ".join(filter(None, [product["type"], product["concentration"]]))
        facts = f'<p class="product-facts">{e(product_facts)}</p>' if product_facts else ""
        personal = ""
        if product["personalization"] and product["personalizationPrice"] is not None:
            fee = "Included" if product["personalizationPrice"] == 0 else f'{currency(product["personalizationPrice"])} per bottle'
            personal = f"""
<section class="product-personalization">
  <button type="button" class="button button-outline" data-product-personalization aria-haspopup="dialog" aria-controls="personalization-dialog"{' disabled' if not can_order else ''}>Personalize your bottle</button>
  <span class="personalization-fee">{fee}</span>
  <p class="personalization-selection" data-personalization-selection hidden></p>
</section>"""
        notes = self.note_groups(product, prefix)
        accords = f'<p class="muted accords"><strong>Accords</strong> {e(product["accords"])}</p>' if product["accords"] else ""
        actual_ingredients = f'<section class="ingredient-section"><h2>Formulation ingredients</h2><p>{e(product["ingredients"])}</p></section>' if product["ingredients"] else ""
        note_ids = {note["id"] for value in product["notes"].values() for note in value}
        related = []
        for contender in self.products:
            if contender["id"] == key:
                continue
            common = len(note_ids & {note["id"] for value in contender["notes"].values() for note in value})
            if contender["collection"] == collection or common:
                related.append((common, contender))
        related_items = [item for _, item in sorted(related, key=lambda pair: pair[0], reverse=True)[:4]]
        related_section = f'<section class="related"><div class="section-heading"><h2>You may also like</h2></div>{self.grid(related_items, prefix)}</section>' if related_items else ""
        buy_label = "Add to bag" if can_order else "Ordering unavailable"
        add_disabled = "" if can_order else " disabled"
        buy_hint = "" if can_order else ("This size is sold out." if status == "Sold out" else "Ordering opens once product details are confirmed.")
        body = f"""
<div class="section wrap product-page">
  <nav class="breadcrumb" aria-label="Breadcrumb"><a href="{prefix}">Home</a><span aria-hidden="true">/</span><a href="{prefix}collections/{collection.lower()}/">{e(collection)}</a><span aria-hidden="true">/</span><span>{e(name)}</span></nav>
  <div class="product-layout">
    {self.photo_gallery(product, prefix, notes)}
    <section class="product-info" aria-labelledby="product-name">
      <div class="product-title"><p class="eyebrow">{e(collection)}</p><h1 id="product-name">{e(name)}</h1>{branding}</div>
      <div class="product-price"><s data-variant-regular{' hidden' if not old else ''}>{old}</s><span data-variant-price>{price}</span><span class="badge badge-dark" data-variant-discount{' hidden' if not difference else ''}>{difference}</span><span class="badge" data-promotion-badge hidden></span></div>
      {description}{facts}
      <p class="packaging">{e(type_explainer)}</p>
      <p class="stock muted" data-variant-stock>{e(status or "Availability to be confirmed")}</p>
      <p class="stock muted" data-variant-sku{' hidden' if not selected else ''}>{f'SKU {e(selected["sku"])}' if selected else ""}</p>
      <form class="buy-form" data-buy-form="{key}">
        <fieldset><legend>Bottle size</legend>{size_controls}</fieldset>
        {personal}
        <div class="purchase-controls">
          <div class="quantity" aria-label="Quantity controls">{icon_button("minus", "Decrease quantity", 'data-quantity-step="-1"')}<label class="visually-hidden" for="quantity">Quantity</label><input id="quantity" type="number" name="quantity" min="1" max="99" step="1" value="1" required>{icon_button("plus", "Increase quantity", 'data-quantity-step="1"')}</div>
          <button type="submit" class="button buy-button"{add_disabled}>{buy_label}</button>
        </div>
        <p class="muted buy-feedback" data-buy-feedback aria-live="polite">{buy_hint}</p>
      </form>
      <a href="#fragrance-notes" class="text-link note-link">View fragrance notes</a>
    </section>
  </div>
  <section class="notes-section" id="fragrance-notes" aria-labelledby="notes-heading">
    <div class="section-heading"><h2 id="notes-heading">Fragrance notes</h2></div>{accords}
    <p class="muted notes-meaning">Notes and accords describe the scent profile.</p>{notes}
  </section>
  {actual_ingredients}{related_section}
</div>"""
        structured = None
        if active and self.base_url:
            offers = [{
                "@type": "Offer", "priceCurrency": "KES", "price": f'{v["price"] / 100:.2f}',
                "availability": "https://schema.org/InStock" if v["orderable"] else "https://schema.org/OutOfStock",
                "url": f"{self.base_url}products/{key}/", "name": size_label(v["size"]),
            } for v in variants if v["price"] is not None]
            structured = {"@context": "https://schema.org", "@type": "Product", "name": name, "sku": key, "offers": offers}
            if product["image"]:
                structured["image"] = [self.base_url + uri(photo) for photo in dict.fromkeys([product["image"], *product["gallery"]])]
            if product["description"]:
                structured["description"] = product["description"]
            if product["brand"]:
                structured["brand"] = {"@type": "Brand", "name": product["brand"]}
        return self.page(name, body, f"products/{key}/", description=product["description"], image=product["image"], structured=structured)

    def cart(self):
        body = """
<section class="section wrap cart-page">
  <div class="section-heading"><h1>Your shopping bag</h1><a class="text-link" href="../collections/all-fragrances/">Continue shopping</a></div>
  <div class="cart-mount" data-cart-view="page"><p class="empty-state">Loading your shopping bag…</p></div>
  <noscript><p>Enable JavaScript to use the shopping bag and checkout.</p></noscript>
</section>"""
        return self.page("Shopping bag", body, "cart/")

    def contact(self):
        phone = self.store["telephone"]
        tel = "".join(char for char in phone if char.isdigit() or char == "+")
        number = self.store["whatsapp"]
        whatsapp_link = f'<a href="https://wa.me/{number}" target="_blank" rel="noopener noreferrer">{icon("message")}<span><b>WhatsApp</b><small>{e(phone or "Chat with ALLSENSE")}</small></span></a>'
        telephone = f'<a href="tel:{e(tel)}">{icon("phone")}<span><b>Telephone</b><small>{e(phone)}</small></span></a>' if tel else ""
        email = f'<a href="mailto:{e(self.store["email"])}"><span><b>Email</b><small>{e(self.store["email"])}</small></span></a>' if self.store["email"] else ""
        support = "".join(f'<p>{e(self.store[key])}</p>' for key in ("address", "openingHours", "deliveryInformation") if self.store[key])
        social = "".join(f'<a class="text-link" href="{e(s["url"])}" target="_blank" rel="noopener noreferrer">{e(s["label"])}</a>' for s in self.store["socialLinks"])
        body = f"""
<section class="section wrap contact-page">
  <div class="contact-info">
    <p class="eyebrow">Contact Us</p><h1>Let’s find<br>your scent.</h1>
    <p>Ask us about a fragrance, a personalized gift, or your order.</p>
    <div class="contact-links">{whatsapp_link}{telephone}{email}</div>
    <div class="contact-details">{support}{social}</div>
  </div>
  <form id="contact-form" class="contact-form">
    <h2>Send an enquiry</h2>
    <label>Your name<input name="name" autocomplete="name" required maxlength="100"></label>
    <label>Phone or WhatsApp<input name="phone" autocomplete="tel" type="tel" maxlength="35"></label>
    <label>Enquiry topic<select name="topic"><option>Fragrance recommendation enquiry</option><option>Personalized gift bottle enquiry</option><option>General fragrance enquiry</option></select></label>
    <label>Message<textarea name="message" rows="4" required maxlength="1500"></textarea></label>
    <button class="button" type="submit">Open WhatsApp enquiry</button>
    <p class="muted">You can review and send your message in WhatsApp.</p>
  </form>
</section>"""
        return self.page("Contact Us", body, "contact/")

    def not_found(self):
        body = '<section class="section wrap"><h1>Page not found</h1><p>Browse the fragrance catalogue to find what you were looking for.</p><a class="button" href="./collections/all-fragrances/">Browse fragrances</a></section>'
        return self.page("Page not found", body)
