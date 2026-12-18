#!/usr/bin/env python3
"""Build the static Mojoe Creations hub from data/*.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SITE = "https://mojoecreations.com"
TITLE = "Mojoe Creations | Shirts, Prints, and Tennessee Books"
DESCRIPTION = (
    "Shop Mojoe Creations — cryptid and paranormal tees, retro gaming designs, "
    "Tennessee-themed art, ugly Christmas sweaters, and books like Beautiful Tennessee. "
    "Made by Mojoe D, a Tennessee truck driver."
)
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
  <script src="/assets/outbound-clicks.js" defer></script>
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


def build_index(stores, sweaters) -> str:
    store_btns = []
    for s in stores["stores"]:
        store_btns.append(
            f'      <a class="store-btn" href="{esc(s["url"])}" rel="noopener noreferrer" data-store="{esc(s["name"])}" data-item="{esc(s["name"])} store">'
            f'<span class="name">{esc(s["name"])}</span>'
            f'<span class="blurb">{esc(s["blurb"])}</span></a>'
        )
    book_cards = []
    for b in stores["books"]:
        book_cards.append(
            "      <a class=\"book-card\" href=\"{url}\" rel=\"noopener noreferrer\" data-store=\"{where}\" data-item=\"{title}\">"
            "<h3>{title}</h3><p>{blurb}</p>"
            "<span class=\"where\">{where}</span></a>".format(
                url=esc(b["url"]),
                title=esc(b["title"]),
                blurb=esc(b["blurb"]),
                where=esc(b["where"]),
            )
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
                "logo": f"{SITE}/assets/logo.webp",
                "sameAs": same_as,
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
  <link rel="stylesheet" href="styles.css" />
  <!-- Holiday theme: remove this line after the holidays to restore the plain look -->
  <link rel="stylesheet" href="holiday.css?v=2" />

  <script type="application/ld+json">
{ld}
  </script>
{gtag}</head>
<body>
  <a class="skip" href="#stores">Skip to shops</a>

  <header class="hero">
    <div class="wrap">
      <img class="logo" src="assets/logo.webp" width="1400" height="478" alt="Mojoe Creations" />
      <h1 class="tag">Mojoe Creations</h1>
      <p class="intro">Art and designs from a Tennessee truck driver. Cryptid and paranormal tees, retro gaming humor, Tennessee field guides, and ugly Christmas sweaters — all in one place.</p>
      <p class="byline">Made by <strong>Mojoe D</strong></p>
      <hr class="rule" />
    </div>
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
        <p class="section-lede">Field guides and journals by Mojoe D.</p>
        <div class="books">
{chr(10).join(book_cards)}
        </div>
      </div>
    </section>

    <section id="christmas" aria-labelledby="xmas-title">
      <div class="wrap-wide">
        <div class="xmas-head">
          <span class="badge">Christmas 2026</span>
          <h2 class="section-title" id="xmas-title">Ugly Christmas sweaters</h2>
          <p class="section-lede">Live on TeePublic now. Tap a design to shop it.</p>
        </div>
        <div class="grid">
{chr(10).join(cards)}
        </div>
{more}
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <ul class="social">
        {"".join(social)}
      </ul>
      <p class="contact">Say hello at <a href="mailto:hellomojoe@mojoecreations.com">hellomojoe@mojoecreations.com</a></p>
      <p class="copy">&copy; 2026 Mojoe Creations. All designs by Mojoe D.</p>
    </div>
  </footer>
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
  <link rel="stylesheet" href="/styles.css" />
  <!-- Holiday theme: remove this line after the holidays to restore the plain look -->
  <link rel="stylesheet" href="/holiday.css?v=2" />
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
      <img class="logo" src="/assets/logo.webp" width="1400" height="478" alt="Mojoe Creations" />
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


def main() -> None:
    stores = load("stores.json")
    sweaters = load("christmas-sweaters.json")
    (ROOT / "index.html").write_text(build_index(stores, sweaters), encoding="utf-8")
    (ROOT / "404.html").write_text(build_404(), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n",
        encoding="utf-8",
    )
    (ROOT / "sitemap.xml").write_text(
        f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{SITE}/</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
""",
        encoding="utf-8",
    )
    live = sum(1 for d in sweaters["designs"] if d.get("live"))
    print(f"Built index.html with {len(stores['stores'])} stores, {len(stores['books'])} books, {live} live sweaters.")


if __name__ == "__main__":
    main()
