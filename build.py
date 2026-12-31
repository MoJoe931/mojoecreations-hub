#!/usr/bin/env python3
"""Build the static Mojoe Creations hub from data/*.json."""
from __future__ import annotations

import json
from html import unescape as html_unescape
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guides_build  # noqa: E402  (SEO guide pages, added Dec 22, 2026)

ROOT = Path(__file__).resolve().parent


def check_indexnow_key() -> None:
    """IndexNow key file (<32 lowercase hex chars>.txt at the site root) must survive rebuilds.
    The build never deletes root files; this only warns if the key file went missing."""
    import re
    keys = [f for f in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", f.stem)]
    if not keys:
        print("WARNING: IndexNow key file missing from site root")
    for f in keys:
        if f.read_text(encoding="utf-8").strip() != f.stem:
            print(f"WARNING: IndexNow key file {f.name} does not contain its key")
DATA = ROOT / "data"
SITE = "https://mojoecreations.com"
TITLE = "Funny Trucker, Cryptid & Gamer Shirts | Mojoe Creations"
DESCRIPTION = (
    "Funny trucker, cryptid and Tennessee folklore tees, gamer and tabletop RPG shirts, "
    "shop and welding humor, printable wall art, and books by Mojoe D."
)
TODAY = "2026-12-29"
SITEMAP_UPDATES = {loc: "2026-12-31" for loc in ['https://mojoecreations.com/bigfoot-trucker-shirts/', 'https://mojoecreations.com/cryptid-shirts/', 'https://mojoecreations.com/gamer-shirts/', 'https://mojoecreations.com/new-year-2027-winter-guide/', 'https://mojoecreations.com/scifi-space-shirts/', 'https://mojoecreations.com/tabletop-rpg-shirts/', 'https://mojoecreations.com/tennessee-folklore/']}
STATIC_PAGES = [
    # (file, canonical path, description or None to leave as is)
    ("privacy.html", "/privacy.html", "Privacy policy for the Mojoe Creations website and Zoe, a private home assistant app run by Mojoe D."),
    ("terms.html", "/terms.html", "Terms of service for the Mojoe Creations website, which points visitors to the Mojoe Creations stores."),
    ("sunday-drive-privacy.html", "/sunday-drive-privacy.html", "Privacy policy for Sunday Drive, an Android scenic road trip navigation app from Family Business Creations and Mojoe Creations: no account, no ads, no analytics."),
    ("vehicle-retriever-privacy.html", "/vehicle-retriever-privacy.html", "Privacy policy for Vehicle Retriever, an offline Android app from Mojoe Creations for vehicle inspections, trip cost estimates, and bill-of-sale PDFs."),
]
GA_MEASUREMENT_ID = "G-E5HN730LGJ"


def gtag_snippet() -> str:
    mid = GA_MEASUREMENT_ID
    return f"""  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id={mid}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', '{mid}');
  </script>
  <!-- Outbound store/product click tracking -->
  <script src="/assets/outbound-clicks.js?v=3" defer></script>
"""


def load(name: str):
    return json.loads((DATA / name).read_text())


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_index(stores, sweaters, seo=None) -> str:
    store_btns = []
    for s in stores["stores"]:
        store_btns.append(
            f'      <a class="store-btn" href="{esc(s["url"])}" rel="noopener noreferrer" data-store="{esc(s["name"])}" data-item="{esc(s["name"])} store">'
            f'<span class="name">{esc(s["name"])}</span>'
            f'<span class="blurb">{esc(s["blurb"])}</span></a>'
        )
    book_cards = []
    for b in stores["books"]:
        # One card per book/freebie; every store for it is a button inside the card.
        links = b.get("links")
        if not links:  # legacy one-entry-per-store format
            links = [{"label": b["where"], "store": b["where"], "url": b["url"]}]
        btns = []
        for ln in links:
            rel = "" if ln.get("internal") else ' rel="noopener noreferrer"'
            btns.append(
                f'<a class="book-buy" href="{esc(ln["url"])}"{rel} data-store="{esc(ln.get("store", ln["label"]))}" '
                f'data-item="{esc(b["title"])}">{esc(ln["label"])}</a>'
            )
        book_cards.append(
            f'      <article class="book-card"><h3>{esc(b["title"])}</h3><p>{esc(b["blurb"])}</p>'
            f'<div class="book-buys">{"".join(btns)}</div></article>'
        )
    live = [d for d in sweaters["designs"] if d.get("live") and d.get("slug")]
    upcoming = [d for d in sweaters["designs"] if not d.get("live")]
    cards = []
    for d in live:
        url = f"https://www.teepublic.com/t-shirt/{d['slug']}"
        img = f"assets/sweaters/{d['id']}.webp"
        cards.append(
            "        <a class=\"card\" href=\"{url}\" rel=\"noopener noreferrer\" data-store=\"TeePublic\" data-item=\"{title}\">"
            "<img src=\"{img}\" width=\"480\" height=\"639\" alt=\"{alt}\" loading=\"lazy\" />"
            "<span class=\"caption\">{title}</span></a>".format(
                url=esc(url),
                img=esc(img),
                alt=esc(d["alt"]),
                title=esc(d["title"]),
            )
        )
    more = ""
    if upcoming:
        n = len(upcoming)
        more = (
            f'      <p class="more-note">More Christmas sweaters are on the way '
            f"— {n} design{'s' if n != 1 else ''} still heading to the shop.</p>"
        )

    social = []
    same_as = []
    for s in stores["social"]:
        social.append(
            f'<li><a href="{esc(s["url"])}" rel="noopener noreferrer me">{esc(s["name"])}</a></li>'
        )
        same_as.append(s["url"])
    for s in stores["stores"]:
        same_as.append(s["url"].rstrip("/"))

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE}/#organization",
                "name": "Mojoe Creations",
                "url": f"{SITE}/",
                "email": "hellomojoe@mojoecreations.com",
                "founder": {"@type": "Person", "name": "Mojoe D"},
                "logo": f"{SITE}/assets/logo.webp?v=3",
                "sameAs": same_as,
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE}/#website",
                "url": f"{SITE}/",
                "name": "Mojoe Creations",
                "description": DESCRIPTION,
                "inLanguage": "en-US",
                "publisher": {"@id": f"{SITE}/#organization"},
            },
            {
                "@type": "Store",
                "@id": f"{SITE}/#store",
                "name": "Mojoe Creations",
                "url": f"{SITE}/",
                "image": f"{SITE}/assets/og-image.jpg",
                "description": DESCRIPTION,
                "parentOrganization": {"@id": f"{SITE}/#organization"},
            },
        ],
    }
    collections_nav = ""
    featured_section = ""
    footer_collections = ""
    hero_collections = ""
    if seo:
        json_ld["@graph"].append(homepage_itemlist(seo))
        collections_nav = collections_nav_html(seo, heading="Browse the collections")
        featured_section = featured_html(seo)
        footer_collections = footer_collections_html(seo)
        items = "".join(
            f'<li><a href="/{c["slug"]}/">{esc(c["nav"])}</a></li>' for c in seo["collections"]
        )
        hero_collections = (
            '      <nav class="collections hero-collections" aria-label="Shop collections">'
            f'<ul class="coll-list">{items}</ul></nav>' + chr(10)
        )
    guides = guides_build.load_guides()
    guides_section = ""
    if guides:
        guides_section = guides_build.guides_nav_html(guides, "Free guides and road trip reading") + "\n"
        footer_collections += "\n      " + guides_build.guides_footer_html(guides)
        json_ld["@graph"].append({
            "@type": "ItemList",
            "@id": f"{SITE}/#guides",
            "name": "Free guides from Mojoe Creations",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": nav, "url": f"{SITE}{href}"}
                for i, (href, nav) in enumerate(guides_build.guide_links(guides), start=1)
            ],
        })
    ld = json.dumps(json_ld, indent=2, ensure_ascii=False)
    gtag = gtag_snippet()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{esc(DESCRIPTION)}" />
  <meta name="author" content="Mojoe D" />
  <meta name="theme-color" content="#133249" />
  <link rel="canonical" href="{SITE}/" />

  <meta name="google-site-verification" content="DWoXRtWZLIh3gU4fiVzgtWda3dy-JZQvwA-jHTWsIMQ" />
  <meta name="p:domain_verify" content="9c6b79dd0eca15c027de91debbe2626f"/>
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Mojoe Creations" />
  <meta property="og:title" content="{esc(TITLE)}" />
  <meta property="og:description" content="{esc(DESCRIPTION)}" />
  <meta property="og:url" content="{SITE}/" />
  <meta property="og:image" content="{SITE}/assets/og-image.jpg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="Mojoe Creations logo" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(TITLE)}" />
  <meta name="twitter:description" content="{esc(DESCRIPTION)}" />
  <meta name="twitter:image" content="{SITE}/assets/og-image.jpg" />

  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="assets/favicon.ico" sizes="any" />
  <link rel="apple-touch-icon" href="assets/apple-touch-icon.png" />
  <link rel="stylesheet" href="styles.css?v=5" />
  <link rel="stylesheet" href="collections.css?v=4" />
  <!-- Seasonal theme: New Year's / Winter override. Swap holiday.css for the next season. -->
  <link rel="stylesheet" href="holiday.css?v=5" />
  <link rel="stylesheet" href="free.css?v=1" />

  <script type="application/ld+json">
{ld}
  </script>
{gtag}</head>
<body>
  <a class="skip" href="#stores">Skip to shops</a>

{free_badge_html()}

  <header class="hero">
    <div class="wrap">
      <img class="logo" src="assets/logo.webp?v=3" width="763" height="630" alt="Mojoe Creations" />
      <h1 class="tag sr-only">Funny Trucker, Cryptid &amp; Gamer Shirts by Mojoe Creations</h1>
      <p class="intro">Art and designs from a Tennessee truck driver. Cryptid and paranormal tees, retro gaming humor, Tennessee field guides, and winter and New Year's shirts — all in one place.</p>
      <p class="byline">Made by <strong>Mojoe D</strong></p>
      <hr class="rule" />
{hero_collections}    </div>
  </header>

  <main>
    <section id="stores" aria-labelledby="stores-title">
      <div class="wrap">
        <h2 class="section-title" id="stores-title">Shop the stores</h2>
        <p class="section-lede">Every live shop, one tap away.</p>
        <div class="stores">
{chr(10).join(store_btns)}
        </div>
      </div>
    </section>

    <section id="books" aria-labelledby="books-title">
      <div class="wrap">
        <h2 class="section-title" id="books-title">Books</h2>
        <p class="section-lede">Field guides, journals, and free printables by Mojoe D.</p>
        <div class="books">
{chr(10).join(book_cards)}
        </div>
      </div>
    </section>

{newsletter_html()}

{collections_nav}

{guides_section}
{featured_section}

  </main>

  <footer>
    <div class="wrap">
      <ul class="social">
        {"".join(social)}
      </ul>
      {footer_collections}
      <p class="contact">Say hello at <a href="mailto:hellomojoe@mojoecreations.com">hellomojoe@mojoecreations.com</a></p>
      <p class="legal"><a href="/privacy.html">Privacy</a> &middot; <a href="/terms.html">Terms</a></p>
      <p class="copy">&copy; 2026 Mojoe Creations. All designs by Mojoe D.</p>
    </div>
  </footer>
  <script src="/assets/newsletter.js?v=2" defer></script>
</body>
</html>
"""


def build_404() -> str:
    # GitHub Pages serves this file (HTTP 404) for every unknown path.
    # 1. /go/<slug>  -> hand off to the tracked redirector (/go/go.js).
    # 2. /product/<id>[/...] -> old Printify product URLs on the apex domain
    #    (e.g. from a Pinterest pin) -> same product on shop.mojoecreations.com.
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Page not found | Mojoe Creations</title>
  <meta name="robots" content="noindex" />
  <link rel="stylesheet" href="/styles.css?v=5" />
  <!-- Seasonal theme: New Year's / Winter override. Swap holiday.css for the next season. -->
  <link rel="stylesheet" href="/holiday.css?v=5" />
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <script>
    (function () {{
      var path = window.location.pathname;
      if (/^\/go\/[a-z0-9][a-z0-9-]*\/?$/i.test(path)) {{
        window.__MC_GO_PAGE = true;
        var s = document.createElement('script');
        s.src = '/go/go.js';
        document.head.appendChild(s);
        return;
      }}
      var m = path.match(/^\/product(?:\/(\\d+)(\/[^?#]*)?)?\/?$/i);
      if (m) {{
        var dest = m[1]
          ? 'https://shop.mojoecreations.com/product/' + m[1] + (m[2] || '')
          : 'https://shop.mojoecreations.com/';
        if (window.location.search) dest += window.location.search;
        window.__MC_REDIRECT = dest;
        window.dataLayer = window.dataLayer || [];
        window.gtag = window.gtag || function () {{ window.dataLayer.push(arguments); }};
        var done = false;
        var leave = function () {{ if (!done) {{ done = true; window.location.replace(dest); }} }};
        try {{
          window.gtag('event', 'shop_product_redirect', {{
            item: m[1] || '(shop home)',
            store: 'Merch Shop (Printify)',
            destination_url: dest,
            page_path: path,
            transport_type: 'beacon',
            event_callback: leave
          }});
        }} catch (e) {{}}
        window.setTimeout(leave, 400);
      }}
    }})();
  </script>
{gtag_snippet()}</head>
<body>
  <header class="hero">
    <div class="wrap">
      <img class="logo" src="/assets/logo.webp?v=3" width="763" height="630" alt="Mojoe Creations" />
      <div id="nf-default">
        <h1 class="tag">That page is not here</h1>
        <p class="intro">The link may be old. Head back to the Mojoe Creations home page to find the shops.</p>
        <p class="byline"><a href="/" style="color:var(--navy);font-weight:700">Back to Mojoe Creations</a></p>
      </div>
      <div id="go-redirect" hidden>
        <h1 class="tag" id="go-status">Opening the shop&hellip;</h1>
        <p class="byline"><a id="go-link" href="https://mojoecreations.com/" style="color:var(--navy);font-weight:700">Continue to Mojoe Creations</a></p>
      </div>
    </div>
  </header>
  <script>
    (function () {{
      var dest = window.__MC_REDIRECT;
      if (!dest && !window.__MC_GO_PAGE) return;
      document.getElementById('nf-default').hidden = true;
      document.getElementById('go-redirect').hidden = false;
      if (dest) {{
        document.getElementById('go-status').textContent = 'Taking you to the merch shop\\u2026';
        var a = document.getElementById('go-link');
        a.href = dest;
        a.textContent = 'Continue to the merch shop';
      }}
    }})();
  </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# SEO collection pages (added Dec 18, 2026). Data: data/seo-collections.json
# ---------------------------------------------------------------------------

def go_href(slug: str) -> str:
    return f"{SITE}/go/{slug}/"


def price_str(price) -> str:
    return f"{float(price):.2f}"


def _qty_days(lo: int, hi: int) -> dict:
    return {"@type": "QuantitativeValue", "minValue": lo, "maxValue": hi, "unitCode": "DAY"}


def _shipping(rate: dict | None, handling: tuple | None, transit: tuple | None) -> dict:
    """US OfferShippingDetails. rate is None when the store sets shipping at checkout
    and publishes no fixed price; Google treats shippingRate as optional."""
    d: dict = {"@type": "OfferShippingDetails"}
    if rate is not None:
        d["shippingRate"] = {"@type": "MonetaryAmount", "currency": "USD", **rate}
    d["shippingDestination"] = {"@type": "DefinedRegion", "addressCountry": "US"}
    if handling or transit:
        dt: dict = {"@type": "ShippingDeliveryTime"}
        if handling:
            dt["handlingTime"] = _qty_days(*handling)
        if transit:
            dt["transitTime"] = _qty_days(*transit)
        d["deliveryTime"] = dt
    return d


def _returns(category: str, days: int | None = None, fees: str | None = None) -> dict:
    d: dict = {
        "@type": "MerchantReturnPolicy",
        "applicableCountry": "US",
        "returnPolicyCategory": f"https://schema.org/{category}",
    }
    if days is not None:
        d["merchantReturnDays"] = days
    if fees:
        d["returnFees"] = f"https://schema.org/{fees}"
    return d


# Shipping and return terms per store, from each store's own published policies (checked Dec 20, 2026).
# Print-on-demand stores (TeePublic, Printful, Printify) replace or refund misprinted, damaged, or
# defective items reported within 30 days and do not take change-of-mind returns.
STORE_TERMS = {
    "TeePublic": {
        # TeePublic: US shipping "typically starting at around $6.99"; TeePublic Guarantee covers
        # size exchanges, reshipments, and replacements free for 30 days.
        "shipping": lambda p: _shipping({"value": 6.99}, None, None),
        "returns": lambda p: _returns("MerchantReturnFiniteReturnWindow", 30, "FreeReturn"),
    },
    "Printful Shop": {
        # Printful US flat rate for one t-shirt $4.95 (+$0.40 US holiday surcharge Oct 15, 2026-Jan 17, 2027);
        # fulfillment 2-5 business days, standard US shipping 3-4 business days; claims within 30 days.
        "shipping": lambda p: _shipping({"value": 5.35}, (2, 5), (3, 4)),
        "returns": lambda p: _returns("MerchantReturnFiniteReturnWindow", 30, "FreeReturn"),
    },
    "Merch Shop (Printify)": {
        # Printify Pop-Up Store: Printify policy, reprint or refund for defects reported within 30 days;
        # shipping is calculated at checkout.
        "shipping": lambda p: _shipping(None, None, (3, 8) if p["kind"] == "poster" else (2, 5)),
        "returns": lambda p: _returns("MerchantReturnFiniteReturnWindow", 30, "FreeReturn"),
    },
    "Gumroad": {
        # Digital download: nothing is shipped. No refund policy is published, so returns are not claimed.
        "shipping": lambda p: _shipping({"value": 0}, (0, 0), (0, 0)),
        "returns": lambda p: _returns("MerchantReturnNotPermitted"),
    },
    "Google Play Books": {
        # Ebook: instant digital delivery. Google Play refunds ebooks within 7 days of purchase.
        "shipping": lambda p: _shipping({"value": 0}, (0, 0), (0, 0)),
        "returns": lambda p: _returns("MerchantReturnFiniteReturnWindow", 7),
    },
    "Amazon": {
        # Amazon: most items returnable within 30 days of delivery; free shipping on orders over $35 or
        # with Prime, otherwise shipping is shown at checkout.
        "shipping": lambda p: _shipping(None, None, None),
        "returns": lambda p: _returns("MerchantReturnFiniteReturnWindow", 30),
    },
    "Lulu": {
        # Lulu: printed in 3-5 business days; replacement for damaged/defective books reported within
        # 30 days of shipment; shipping calculated at checkout.
        "shipping": lambda p: _shipping(None, (3, 5), None),
        "returns": lambda p: _returns("MerchantReturnFiniteReturnWindow", 30, "FreeReturn"),
    },
}


def product_schema(p: dict) -> dict:
    node = {
        "@type": "Product" if p["kind"] != "book" else ["Product", "Book"],
        "name": p["name"],
        "image": f"{SITE}{p['image']}",
        "brand": {"@type": "Brand", "name": "Mojoe Creations"},
        "category": p["format"],
    }
    if p.get("description"):
        node["description"] = p["description"]
    if p["kind"] == "book":
        node["author"] = {"@type": "Person", "name": "Mojoe D"}
    if p.get("price") is not None:
        node["offers"] = {
            "@type": "Offer",
            "url": go_href(p["slug"]),
            "price": price_str(p["price"]),
            "priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "itemCondition": "https://schema.org/NewCondition",
            "seller": {"@type": "Organization", "name": p["store"]},
        }
        terms = STORE_TERMS.get(p["store"])
        if terms:
            node["offers"]["shippingDetails"] = terms["shipping"](p)
            node["offers"]["hasMerchantReturnPolicy"] = terms["returns"](p)
    return node


def product_card(pid: str, seo: dict) -> str:
    p = seo["products"][pid]
    price = f'<span class="price">${price_str(p["price"])}</span>' if p.get("price") is not None else ""
    return (
        '        <a class="card seo-card" href="{url}" data-store="{store}" data-item="{name}">'
        '<span class="thumb"><img src="{img}" width="{w}" height="{h}" alt="{name}" loading="lazy" /></span>'
        '<span class="caption">{name}</span>'
        '<span class="meta">{fmt} &middot; {store} {price}</span>'
        '<span class="shop-link">Shop it &rarr;</span></a>'.format(
            url=esc(go_href(p["slug"])),
            store=esc(p["store"]),
            name=esc(p["name"]),
            img=esc(p["image"]),
            w=p.get("w", 640),
            h=p.get("h", 640),
            fmt=esc(p["format"]),
            price=price,
        )
    )


def collections_nav_html(seo: dict, heading: str, current: str | None = None) -> str:
    items = []
    for c in seo["collections"]:
        if c["slug"] == current:
            items.append(f'        <li><span class="coll-current" aria-current="page">{esc(c["nav"])}</span></li>')
        else:
            items.append(f'        <li><a href="/{c["slug"]}/">{esc(c["nav"])}</a></li>')
    return f"""    <nav class="collections" aria-label="Shop collections">
      <div class="wrap">
        <h2 class="section-title">{esc(heading)}</h2>
        <ul class="coll-list">
{chr(10).join(items)}
        </ul>
      </div>
    </nav>"""


def footer_collections_html(seo: dict) -> str:
    links = [f'<a href="/{c["slug"]}/">{esc(c["nav"])}</a>' for c in seo["collections"]]
    links.append('<a href="/free/">Free Stuff</a>')
    return '<p class="footer-collections"><a href="/">Home</a> &middot; ' + " &middot; ".join(links) + "</p>"


def featured_html(seo: dict) -> str:
    cards = "\n".join(product_card(pid, seo) for pid in seo["homepage_featured"])
    return f"""    <section id="featured" aria-labelledby="featured-title">
      <div class="wrap-wide">
        <h2 class="section-title" id="featured-title">New Year's and winter picks</h2>
        <p class="section-lede">New Year's and winter picks: cozy cryptid sweaters, snowy Tennessee designs, and cold-weather shirts live in the shops now.</p>
        <div class="grid seo-grid">
{cards}
        </div>
      </div>
    </section>"""


def homepage_itemlist(seo: dict) -> dict:
    elements = []
    for i, pid in enumerate(seo["homepage_featured"], start=1):
        elements.append({"@type": "ListItem", "position": i, "item": product_schema(seo["products"][pid])})
    return {
        "@type": "ItemList",
        "@id": f"{SITE}/#featured",
        "name": "Featured Mojoe Creations designs and prints",
        "numberOfItems": len(elements),
        "itemListElement": elements,
    }


RELATED_GUIDES = {
    "tennessee-folklore": "Plan a trip: free Tennessee guides",
    "cryptid-shirts": "Free guides for cryptid fans",
    "trucker-shirts": "Free guides for truck drivers",
    "printable-wall-art": "Free Tennessee guides",
    "gamer-shirts": "Free guides",
}



def newsletter_args(c: dict) -> dict:
    n = c.get("newsletter") or {}
    return {"heading": n.get("heading"), "text": n.get("text"), "interest": n.get("interest")}


def related_html(c: dict) -> str:
    rel = c.get("related") or []
    if not rel:
        return ""
    items = " ".join(f'<a href="{esc(slug if slug.startswith("/") else "/" + slug + "/")}">{esc(label)}</a>' for slug, label in rel)
    return f"""    <section class="related-cats" aria-labelledby="related-title">
      <div class="wrap">
        <h2 class="section-title" id="related-title">Related collections</h2>
        <p class="section-lede related-links">{items}</p>
      </div>
    </section>"""

def build_collection(c: dict, seo: dict, stores: dict) -> str:
    url = f"{SITE}/{c['slug']}/"
    title = c["title"]
    desc = c["description"]
    pids = [pid for sec in c["sections"] for pid in sec["products"]]
    first = seo["products"][pids[0]]
    og_image = f"{SITE}/assets/og-image.jpg"

    sections = []
    for n, sec in enumerate(c["sections"], start=1):
        cards = "\n".join(product_card(pid, seo) for pid in sec["products"])
        sections.append(
            f"""    <section aria-labelledby="sec-{n}">
      <div class="wrap-wide">
        <h2 class="section-title" id="sec-{n}">{esc(sec['h2'])}</h2>
        <p class="section-lede">{esc(sec['text'])}</p>
        <div class="grid seo-grid">
{cards}
        </div>
      </div>
    </section>"""
        )

    callout_html = ""
    if c.get("callout"):
        co = c["callout"]
        callout_html = f"""    <section class="free-callout" aria-labelledby="{esc(co['id'])}-title">
      <div class="wrap">
        <div class="free-callout-box">
          <h2 class="section-title" id="{esc(co['id'])}-title">{esc(co['h2'])}</h2>
          <p>{esc(co['text'])}</p>
          <p><a class="free-callout-btn" href="{esc(co['href'])}">{esc(co['label'])} &rarr;</a></p>
        </div>
      </div>
    </section>
"""

    for co in c.get("freebie_callouts", []):
        callout_html += f"""    <section class="free-callout free-callout-extra" aria-labelledby="{esc(co['id'])}-title">
      <div class="wrap">
        <div class="free-callout-box">
          <h2 class="section-title" id="{esc(co['id'])}-title">{esc(co['h2'])}</h2>
          <p>{esc(co['text'])}</p>
          <p><a class="free-callout-btn" href="{esc(co['href'])}">{esc(co['label'])} &rarr;</a> <a class="free-callout-pdf" href="{esc(co['pdf'])}" download>{esc(co['pdf_label'])}</a></p>
        </div>
      </div>
    </section>
"""

    faq_html = ""
    faq_schema = None
    if c.get("faq"):
        qs = "\n".join(
            f"        <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in c["faq"]
        )
        faq_html = f"""    <section class="faq" aria-labelledby="faq-title">
      <div class="wrap">
        <h2 class="section-title" id="faq-title">Quick answers</h2>
{qs}
      </div>
    </section>"""
        faq_schema = {
            "@type": "FAQPage",
            "@id": f"{url}#faq",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in c["faq"]
            ],
        }

    item_list = {
        "@type": "ItemList",
        "@id": f"{url}#items",
        "name": c["h1"],
        "numberOfItems": len(pids),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "item": product_schema(seo["products"][pid])}
            for i, pid in enumerate(pids, start=1)
        ],
    }
    graph = [
        {
            "@type": "Organization",
            "@id": f"{SITE}/#organization",
            "name": "Mojoe Creations",
            "url": f"{SITE}/",
            "logo": f"{SITE}/assets/logo.webp?v=3",
        },
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Mojoe Creations"},
        {
            "@type": "CollectionPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": title,
            "description": desc,
            "inLanguage": "en-US",
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": f"{SITE}/#organization"},
            "primaryImageOfPage": og_image,
            "mainEntity": {"@id": f"{url}#items"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
        },
        item_list,
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Mojoe Creations", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": c["nav"], "item": url},
            ],
        },
    ]
    if faq_schema:
        graph.append(faq_schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)

    social = "".join(
        f'<li><a href="{esc(s["url"])}" rel="noopener noreferrer me">{esc(s["name"])}</a></li>'
        for s in stores["social"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="author" content="Mojoe D" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#133249" />
  <link rel="canonical" href="{url}" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Mojoe Creations" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="Mojoe Creations logo" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />
  <meta name="twitter:image" content="{og_image}" />

  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/assets/favicon.ico" sizes="any" />
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
  <link rel="stylesheet" href="/styles.css?v=5" />
  <link rel="stylesheet" href="/collections.css?v=5" />
  <!-- Seasonal theme: New Year's / Winter override. Swap holiday.css for the next season. -->
  <link rel="stylesheet" href="/holiday.css?v=5" />
  <link rel="stylesheet" href="/free.css?v=3" />

  <script type="application/ld+json">
{ld}
  </script>
{gtag_snippet()}</head>
<body>
  <a class="skip" href="#collection">Skip to products</a>

{free_badge_html()}

  <header class="hero coll-hero">
    <div class="wrap">
      <a class="logo-link" href="/" aria-label="Mojoe Creations home"><img class="logo" src="/assets/logo.webp?v=3" width="763" height="630" alt="Mojoe Creations" /></a>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">&rsaquo;</span> <span>{esc(c['nav'])}</span></nav>
      <h1 class="tag">{esc(c['h1'])}</h1>
      <p class="intro">{esc(c['intro'])}</p>
      <p class="byline">Designs by <strong>Mojoe D</strong>, a Tennessee truck driver</p>
      <hr class="rule" />
    </div>
  </header>

  <main id="collection">
{callout_html}
{chr(10).join(sections)}

{faq_html}

{related_html(c)}
{newsletter_html("newsletter", **newsletter_args(c))}

{collections_nav_html(seo, "More collections", current=c['slug'])}

{guides_build.guides_nav_html(guides_build.load_guides(), RELATED_GUIDES.get(c['slug'], "Free guides")) if guides_build.load_guides() else ""}

    <section aria-labelledby="stores-title">
      <div class="wrap">
        <h2 class="section-title" id="stores-title">All Mojoe Creations shops</h2>
        <p class="section-lede"><a href="/#stores">See every live store on the home page</a>, or browse <a href="/go/store-gumroad/">printable downloads on Gumroad</a> and <a href="/go/store-printful/">the Printful shop</a>.</p>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <ul class="social">
        {social}
      </ul>
      {footer_collections_html(seo)}
      {guides_build.guides_footer_html(guides_build.load_guides()) if guides_build.load_guides() else ""}
      <p class="contact">Say hello at <a href="mailto:hellomojoe@mojoecreations.com">hellomojoe@mojoecreations.com</a></p>
      <p class="legal"><a href="/privacy.html">Privacy</a> &middot; <a href="/terms.html">Terms</a></p>
      <p class="copy">&copy; 2026 Mojoe Creations. All designs by Mojoe D. Prices were checked on December 23, 2026 and can change on each store.</p>
    </div>
  </footer>
  <script src="/assets/newsletter.js?v=2" defer></script>
</body>
</html>
"""


STATIC_TITLES = {
    "/privacy.html": "Privacy Policy | Mojoe Creations",
    "/terms.html": "Terms of Service | Mojoe Creations",
    "/sunday-drive-privacy.html": "Privacy Policy | Sunday Drive | Mojoe Creations",
    "/vehicle-retriever-privacy.html": "Privacy Policy | Vehicle Retriever | Mojoe Creations",
}


def upgrade_static_page(html: str, path: str) -> str:
    """Add GA, canonical, description, and social tags to hand-written pages (idempotent)."""
    head_add = []
    desc = next((d for _f, pth, d in STATIC_PAGES if pth == path), None)
    if 'property="og:title"' not in html and desc:
        t = esc(STATIC_TITLES.get(path, "Mojoe Creations"))
        head_add += [
            '<meta name="robots" content="index, follow">' if 'name="robots"' not in html else "",
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="Mojoe Creations">',
            f'<meta property="og:title" content="{t}">',
            f'<meta property="og:description" content="{esc(desc)}">',
            f'<meta property="og:url" content="{SITE}{path}">',
            f'<meta property="og:image" content="{SITE}/assets/og-image.jpg">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<meta name="twitter:title" content="{t}">',
            f'<meta name="twitter:description" content="{esc(desc)}">',
            f'<meta name="twitter:image" content="{SITE}/assets/og-image.jpg">',
        ]
        head_add = [h for h in head_add if h]
    if 'rel="canonical"' not in html:
        head_add.append(f'<link rel="canonical" href="{SITE}{path}">')
    for fname, p, desc in STATIC_PAGES:
        if p == path and desc and 'name="description"' not in html:
            head_add.append(f'<meta name="description" content="{esc(desc)}">')
    if "googletagmanager.com/gtag/js" not in html:
        head_add.append(gtag_snippet().rstrip("\n"))
    if not head_add:
        return html
    marker = "</head>"
    i = html.lower().index(marker)
    return html[:i] + "\n".join(head_add) + "\n" + html[i:]



FREEBIES = [
    {
        "id": "trucker-pre-trip",
        "pdf": "/free/downloads/trucker-pre-trip-roadside-emergency-card.pdf",
        "preview": "/assets/products/trucker-freebie-preview.webp",
        "tag": "For truck drivers",
        "title": "Free Pre-Trip &amp; Roadside Emergency Quick-Reference Card",
        "alt": "Preview of the free one-page Pre-Trip and Roadside Emergency Quick-Reference Card with pre-trip checklists, breakdown steps, emergency numbers, and a defects box",
        "desc": "A one-page printable card to walk your pre-trip every shift and keep in the cab for the day something goes wrong on the shoulder.",
        "bullets": [
            "Engine compartment, cab and controls, and coupling checks",
            "Walk-around for the tractor and trailer, plus an air brake check",
            "Step-by-step what to do if you break down, and what to keep in the cab",
            "Blank lines for your emergency numbers, breakdown notes, and defects found",
        ],
        "niche": "/trucker-shirts/",
        "niche_label": "See trucker shirts",
    },
    {
        "id": "cryptid-checklist",
        "pdf": "/free/downloads/cryptid-field-spotting-checklist.pdf",
        "preview": "/assets/products/cryptid-freebie-preview.webp",
        "tag": "For cryptid fans",
        "title": "Free US &amp; Appalachian Cryptid Field Spotting Checklist",
        "alt": "Preview of the free one-page Cryptid Field Spotting Checklist with 16 US and Appalachian cryptids, a sighting log, and a field kit list",
        "desc": "A one-page printable field checklist and sighting log for cryptid hunters, from Bigfoot and Mothman to the Squonk, the Skunk Ape, and the Bell Witch.",
        "bullets": [
            "16 US and Appalachian cryptids with their home turf, plus date and place lines",
            "A sighting log with date, location, cryptid, evidence checkboxes, and notes",
            "Evidence boxes for tracks, photos, sounds, and prints or hair",
            "A field kit checklist so you don't forget the camera or flashlight",
        ],
        "niche": "/cryptid-shirts/",
        "niche_label": "See cryptid shirts",
    },
    {
        "id": "cryptid-field-notes",
        "pdf": "/free/downloads/cryptid-field-notes.pdf",
        "page": "/free/cryptid-field-notes",
        "preview": "/assets/products/cryptid-field-notes-preview.webp",
        "caption": "Preview of the printable field notes pages (US Letter)",
        "tag": "For cryptid fans",
        "title": "Free Cryptid Field Notes",
        "alt": "Preview of a free printable Cryptid Field Notes page with date, time, county and location, and weather lines and ruled writing space",
        "desc": "The printable field notes pages from the book <em>Cryptid Tennessee</em>, free to download and print yourself, with lines for the date, time, place, and weather and room to write and sketch what you saw.",
        "bullets": [
            "8 field notes pages on US Letter paper",
            "Date, time, county / location, and weather lines",
            "Ruled space for notes, sketches, tracks, sounds, and witnesses",
        ],
        "niche": "/free/downloads/cryptid-field-notes.pdf",
        "niche_label": "Download free PDF",
        "niche_download": True,
        "niche_item": "Free Cryptid Field Notes PDF",
        "primary_label": "Get the free field notes &rarr;",
    },
    {
        "id": "session-dice-jail",
        "pdf": "/free/downloads/tabletop-rpg-session-dice-jail-tracker.pdf",
        "preview": "/assets/products/gamer-freebie-preview.webp",
        "tag": "For tabletop gamers",
        "title": "Free Tabletop RPG Session &amp; Dice Jail Tracker",
        "alt": "Preview of the free one-page Tabletop RPG Session and Dice Jail Tracker with a quest log, NPCs and clues, loot and gold, party notes, party boxes, and an Official Dice Jail",
        "desc": "A one-page printable session sheet for tabletop RPG players and game masters, so the quest, the clues, and the loot all end up written down.",
        "bullets": [
            "Quest log with checkboxes for finished quests",
            "NPCs and clues, loot and gold, and party notes",
            "Boxes for up to five party members with class, HP, and AC",
            "An Official Dice Jail wall of shame for d20s that rolled one too many natural 1s",
        ],
        "niche": "/gamer-shirts/",
        "niche_label": "See gamer shirts",
    },
    {
        "id": "haunted-field-notes",
        "pdf": "/free/downloads/haunted-tennessee-field-notes.pdf",
        "page": "/free/haunted-tennessee-field-notes",
        "preview": "/assets/products/haunted-tennessee-field-notes-preview.webp",
        "caption": "Preview of the printable pages (US Letter)",
        "tag": "For ghost story and history fans",
        "title": "Free Haunted Tennessee Field Notes",
        "alt": "Preview of a free printable Haunted Tennessee Field Notes page",
        "desc": "The printable field notes pages from the book <em>Haunted Tennessee</em>, free to download and print yourself, with one named page for each of the 38 places plus blank pages.",
        "bullets": [
            "40 pages on US Letter paper",
            "Date, time, weather, who went with you, photos, and a 1 to 5 rating",
            "Space for what you saw, heard, or felt, and notes",
        ],
        "niche": "/free/downloads/haunted-tennessee-field-notes.pdf",
        "niche_label": "Download free PDF",
        "niche_download": True,
        "niche_item": "Free Haunted Tennessee Field Notes PDF",
        "primary_label": "Get the free printable &rarr;",
    },
    {
        "id": "winter-trucker-logs",
        "pdf": "/free/downloads/winter-trucker-logs.pdf",
        "page": "/free/winter-trucker-logs",
        "preview": "/assets/products/winter-trucker-logs-preview.webp",
        "caption": "Preview of the printable pages (US Letter)",
        "tag": "For truck drivers",
        "title": "Free Winter Trucker Log Pages &amp; Checklist",
        "alt": "Preview of the free printable Winter Trucker Log Pages and Checklist",
        "desc": "The printable log pages from <em>The Winter Trucker Survival &amp; Cab Readiness Guide</em>, free to download and print yourself: contact sheets, truck info, kit and service logs, trip logs, notes pages, and the Winter Cab Packing Checklist.",
        "bullets": [
            "17 pages on US Letter paper",
            "Emergency contacts, ICE and medical info, truck and trailer info, state 511 lines",
            "Winter Readiness Master Checklist, trip logs, notes pages, and the 1-page cab checklist",
        ],
        "niche": "/free/downloads/winter-trucker-logs.pdf",
        "niche_label": "Download free PDF",
        "niche_download": True,
        "niche_item": "Free Winter Trucker Log Pages PDF",
        "primary_label": "Get the free printable &rarr;",
    },
]


def freebie_cards_html() -> str:
    cards = []
    for f in FREEBIES:
        bullets = "\n".join(f"              <li>{b}</li>" for b in f["bullets"])
        cards.append(f"""        <div class="free-feature free-feature-more" id="{f['id']}">
          <figure class="free-preview">
            <a href="{f.get('page', f['pdf'])}" data-item="{f['title']} preview">
              <img src="{f['preview']}" width="850" height="1100" alt="{f['alt']}" loading="lazy" />
            </a>
            <figcaption>{f.get('caption', 'Preview of the one-page printable (US Letter)')}</figcaption>
          </figure>
          <div class="free-copy">
            <span class="free-tag">{f['tag']}</span>
            <h3>{f['title']}</h3>
            <p>{f['desc']}</p>
            <ul>
{bullets}
            </ul>
            <div class="free-actions">
              <a class="free-btn free-btn-primary" href="{f.get('page', f['pdf'])}"{'' if 'page' in f else ' download'} data-item="{f['title']}">{f.get('primary_label', 'Download free PDF')} <small>No email needed &middot; US Letter</small></a>
              <a class="free-btn free-btn-secondary" href="{f['niche']}"{' download data-item="' + f.get('niche_item', 'Download free PDF') + '"' if f.get('niche_download') else ''}>{f['niche_label']}{' &rarr;' if not f.get('niche_download') else ''}</a>
            </div>
          </div>
        </div>""")
    return f"""    <section class="free-more" aria-labelledby="more-free-title">
      <div class="wrap-wide">
        <h2 class="section-title" id="more-free-title">More free printables</h2>
        <p class="section-lede">One-page printables for truck drivers, cryptid fans, and tabletop gamers. Download the PDF and print it at home on regular letter paper.</p>
{chr(10).join(cards)}
      </div>
    </section>
"""

# ---------------------------------------------------------------------------
# Free Stuff + newsletter (added Dec 18, 2026)
# ---------------------------------------------------------------------------
GUMROAD_SUBSCRIBE = "https://mojoecreations.gumroad.com/subscribe"
INTEREST_LABELS = {
    "trucker": "Trucker shirts",
    "gamer": "Gamer shirts",
    "tabletop-rpg": "Tabletop & RPG shirts",
    "shop-welding": "Shop & Welding shirts",
    "scifi-space": "Sci-Fi & Space shirts",
    "cryptids": "Cryptid & Bigfoot shirts",
    "tennessee-haunted": "Tennessee & haunted folklore",
    "wall-art": "Printable wall art",
}
CHECKLIST_GUMROAD = "https://mojoecreations.gumroad.com/l/ocluml"
CHECKLIST_PAYHIP = "https://payhip.com/b/KFLoU"
GUIDE_GUMROAD = "https://mojoecreations.gumroad.com/l/hdhhnp"


def free_badge_html() -> str:
    return (
        '  <div class="free-topbar">'
        '<a class="free-badge" href="/free/" data-item="Free Stuff">'
        '<span class="gift" aria-hidden="true">&#127873;</span>'
        '<span>Free Stuff</span>'
        '<span class="free-badge-sub">Free downloads</span>'
        "</a></div>"
    )


def newsletter_html(section_id: str = "newsletter", heading: str | None = None, text: str | None = None, interest: str | None = None) -> str:
    heading = heading or "Join the Mojoe Creations newsletter"
    text = text or "Free printables, new books, and new designs from Mojoe D, sent now and then. No spam, and you can unsubscribe anytime."
    interest_attr = f' data-interest="{esc(interest)}"' if interest else ""
    return f"""    <section id="{section_id}" class="newsletter" aria-labelledby="{section_id}-title">
      <div class="wrap">
        <div class="newsletter-box">
          <h2 id="{section_id}-title">{esc(heading)}</h2>
          <p>{esc(text)}</p>
          <form class="newsletter-form" action="{GUMROAD_SUBSCRIBE}" method="get"{interest_attr}>
            <label class="visually-hidden" for="{section_id}-email">Email address</label>
            <input id="{section_id}-email" type="email" placeholder="Your email address" autocomplete="email" required />
            <button type="submit">Subscribe free</button>
          </form>
          <p class="newsletter-status" role="status" aria-live="polite"></p>
          <p class="newsletter-note">Sign-ups go to the free Mojoe Creations subscriber list on Gumroad. The button opens Gumroad's subscribe page, where you confirm your email.</p>
        </div>
      </div>
    </section>"""


def freebies_itemlist(url: str) -> dict:
    """ItemList of the 7 free printables on /free/ (added Dec 26, 2026)."""
    items = [{"name": "Free Winter Cab Packing Checklist", "url": CHECKLIST_GUMROAD}]
    for f in FREEBIES:
        items.append({
            "name": html_unescape(f["title"]),
            "url": f"{SITE}{f.get('page', f['pdf'])}",
        })
    return {
        "@type": "ItemList",
        "@id": f"{url}#freebies",
        "name": "Free printables from Mojoe Creations",
        "numberOfItems": len(items),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "name": it["name"], "url": it["url"]}
            for i, it in enumerate(items, 1)
        ],
    }


def build_free(stores: dict, seo: dict | None) -> str:
    url = f"{SITE}/free/"
    title = "Free Stuff & Free Downloads | Mojoe Creations"
    desc = (
        "Free printables by Mojoe D: Winter Cab Packing Checklist, trucker pre-trip card, "
        "cryptid checklist, RPG session tracker and field notes from his books."
    )
    social = "".join(
        f'<li><a href="{esc(x["url"])}" rel="noopener noreferrer me">{esc(x["name"])}</a></li>'
        for x in stores["social"]
    )
    footer_collections = footer_collections_html(seo) if seo else ""
    if guides_build.load_guides():
        footer_collections += "\n      " + guides_build.guides_footer_html(guides_build.load_guides())
    ld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "Mojoe Creations", "url": f"{SITE}/"},
            {
                "@type": "CollectionPage",
                "@id": f"{url}#webpage",
                "url": url,
                "name": title,
                "description": desc,
                "inLanguage": "en-US",
                "isPartOf": {"@id": f"{SITE}/#website"},
                "breadcrumb": {"@id": f"{url}#breadcrumb"},
                "mainEntity": {"@id": f"{url}#freebies"},
            },
            freebies_itemlist(url),
            {
                "@type": "BreadcrumbList", "@id": f"{url}#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Mojoe Creations", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Free Stuff", "item": url},
                ],
            },
        ],
    }, indent=2, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="author" content="Mojoe D" />
  <meta name="robots" content="index, follow, max-image-preview:large" />
  <meta name="theme-color" content="#133249" />
  <link rel="canonical" href="{url}" />

  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Mojoe Creations" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{SITE}/assets/products/winter-cab-checklist-preview.webp" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />

  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/assets/favicon.ico" sizes="any" />
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
  <link rel="stylesheet" href="/styles.css?v=5" />
  <link rel="stylesheet" href="/collections.css?v=5" />
  <!-- Seasonal theme: New Year's / Winter override. Swap holiday.css for the next season. -->
  <link rel="stylesheet" href="/holiday.css?v=5" />
  <link rel="stylesheet" href="/free.css?v=2" />

  <script type="application/ld+json">
{ld}
  </script>
{gtag_snippet()}</head>
<body>
  <a class="skip" href="#free-checklist">Skip to free downloads</a>
{free_badge_html()}

  <header class="hero coll-hero free-hero">
    <div class="wrap">
      <a class="logo-link" href="/" aria-label="Mojoe Creations home"><img class="logo" src="/assets/logo.webp?v=3" width="763" height="630" alt="Mojoe Creations" /></a>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">&rsaquo;</span> <span>Free Stuff</span></nav>
      <span class="free-pill">Free downloads</span>
      <h1 class="tag">Free Stuff from Mojoe Creations</h1>
      <p class="intro">Free printables to download and use. No purchase needed.</p>
      <p class="byline">From <strong>Mojoe D</strong>, a Tennessee truck driver</p>
      <hr class="rule" />
    </div>
  </header>

  <main id="free-checklist">
    <section aria-labelledby="checklist-title">
      <div class="wrap-wide">
        <div class="free-feature">
          <figure class="free-preview">
            <a href="{CHECKLIST_GUMROAD}" rel="noopener noreferrer" data-store="Gumroad (free)" data-item="Winter Cab Packing Checklist preview">
              <img src="/assets/products/winter-cab-checklist-preview.webp" width="850" height="1100" alt="Preview of the free one-page Winter Cab Packing Checklist with sections for truck check, food, clothes and boots, warmth and sleep, water, safety, light and power, and traction" />
            </a>
            <figcaption>Preview of the one-page checklist (US Letter)</figcaption>
          </figure>
          <div class="free-copy">
            <h2 id="checklist-title">Free Winter Cab Packing Checklist</h2>
            <p>A one-page printable checklist to pack your cab before the freeze and check it monthly all winter. Print it on US Letter paper and tape it inside your sleeper cabinet door.</p>
            <ul>
              <li>Truck check, water, and safety, including the CO detector</li>
              <li>Food for 3 days with no kitchen</li>
              <li>Warmth and sleep, clothes and boots</li>
              <li>Light, power, first aid, traction and recovery</li>
              <li>Blank lines for your own extra items</li>
            </ul>
            <div class="free-actions">
              <a class="free-btn free-btn-primary" href="{CHECKLIST_GUMROAD}" rel="noopener noreferrer" data-store="Gumroad (free)" data-item="Winter Cab Packing Checklist (1-Page Printable)">Download free on Gumroad <small>$0 &middot; PDF printable</small></a>
              <a class="free-btn free-btn-secondary" href="{CHECKLIST_PAYHIP}" rel="noopener noreferrer" data-store="Payhip (free)" data-item="Winter Cab Packing Checklist (1-Page Printable)">Or download free on Payhip</a>
            </div>
            <p class="free-email-note">Gumroad and Payhip ask for an email address to deliver the free download.</p>
          </div>
        </div>

        <div class="free-upsell">
          <h3>Want the full winter handbook?</h3>
          <p>The checklist comes from <strong>The Winter Trucker Survival &amp; Cab Readiness Guide</strong> by Mojoe D, a 93-page guide to staying warm, driving ice and mountain grades, chaining up, and keeping cab logs.</p>
          <a class="free-btn free-btn-secondary" href="{GUIDE_GUMROAD}" rel="noopener noreferrer" data-store="Gumroad" data-item="The Winter Trucker Survival &amp; Cab Readiness Guide">Get the guide on Gumroad &middot; $4.99</a>
        </div>

        <p class="free-soon"><strong>More free printables coming soon.</strong> Next up: getting ready for winter power outages and planning to be stuck at home for a few days.</p>
      </div>
    </section>

{freebie_cards_html()}
{newsletter_html()}
  </main>

  <footer>
    <div class="wrap">
      <ul class="social">
        {social}
      </ul>
      {footer_collections}
      <p class="contact">Say hello at <a href="mailto:hellomojoe@mojoecreations.com">hellomojoe@mojoecreations.com</a></p>
      <p class="legal"><a href="/privacy.html">Privacy</a> &middot; <a href="/terms.html">Terms</a></p>
      <p class="copy">&copy; 2026 Mojoe Creations. All designs by Mojoe D.</p>
    </div>
  </footer>
  <script src="/assets/newsletter.js?v=2" defer></script>
</body>
</html>
"""


def main() -> None:
    check_indexnow_key()
    stores = load("stores.json")
    sweaters = load("christmas-sweaters.json")
    seo = load("seo-collections.json") if (DATA / "seo-collections.json").exists() else None
    (ROOT / "index.html").write_text(build_index(stores, sweaters, seo), encoding="utf-8")
    (ROOT / "free").mkdir(exist_ok=True)
    (ROOT / "free" / "index.html").write_text(build_free(stores, seo), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: Googlebot\nAllow: /\n\nUser-agent: Googlebot-Image\nAllow: /\n\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n",
        encoding="utf-8",
    )
    pages = [(f"{SITE}/", "1.0")]
    if seo:
        links = json.loads((ROOT / "go" / "links.json").read_text())["links"]
        for c in seo["collections"]:
            for sec in c["sections"]:
                for pid in sec["products"]:
                    slug = seo["products"][pid]["slug"]
                    if slug not in links:
                        raise SystemExit(f"SEO product {pid} uses unknown /go/ slug {slug}")
            d = ROOT / c["slug"]
            d.mkdir(exist_ok=True)
            (d / "index.html").write_text(build_collection(c, seo, stores), encoding="utf-8")
            pages.append((f"{SITE}/{c['slug']}/", "0.8"))
        pages.append((f"{SITE}/free/", "0.8"))
    # Free printable pages from the books' QR codes (added to the live sitemap Dec 25, 2026).
    for fp in ("cryptid-field-notes", "haunted-tennessee-field-notes", "winter-trucker-logs"):
        if (ROOT / "free" / f"{fp}.html").exists():
            pages.append((f"{SITE}/free/{fp}", "0.8"))
    guides = guides_build.load_guides()
    guide_pages = []
    if guides:
        links = json.loads((ROOT / "go" / "links.json").read_text())["links"]
        merged = guides_build.all_products(seo, guides)
        for g in guides["pages"]:
            gpids = list(g.get("products", [])) + [pid for sec in g.get("sections", []) for pid in sec.get("products", [])]
            for pid in gpids:
                if merged[pid]["slug"] not in links:
                    raise SystemExit(f"Guide {g['slug']} product {pid} uses unknown /go/ slug {merged[pid]['slug']}")
            d = ROOT / g["slug"]
            d.mkdir(exist_ok=True)
            (d / "index.html").write_text(guides_build.build_guide_page(g, guides, seo, stores, sys.modules[__name__]), encoding="utf-8")
            guide_pages.append((f"{SITE}/{g['slug']}/", g.get("priority", "0.7")))
    pages.extend(guide_pages)
    for fname, path, _desc in STATIC_PAGES:
        f = ROOT / fname
        if f.exists():
            f.write_text(upgrade_static_page(f.read_text(encoding="utf-8"), path), encoding="utf-8")
    previous_lastmod = {}
    if (ROOT / "sitemap.xml").exists():
        previous_lastmod = __import__("re").findall(
            r"<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>",
            (ROOT / "sitemap.xml").read_text(encoding="utf-8"),
        )
        previous_lastmod = dict(previous_lastmod)
    urls = "".join(
        f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{SITEMAP_UPDATES.get(loc, previous_lastmod.get(loc, TODAY))}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{pri}</priority>
  </url>
"""
        for loc, pri in pages
    )
    (ROOT / "sitemap.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}</urlset>
""",
        encoding="utf-8",
    )
    live = sum(1 for d in sweaters["designs"] if d.get("live"))
    ncols = len(seo["collections"]) if seo else 0
    print(f"Built index.html with {len(stores['stores'])} stores, {len(stores['books'])} books, {live} live sweaters, {ncols} SEO collection pages.")


if __name__ == "__main__":
    main()
