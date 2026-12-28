#!/usr/bin/env python3
"""SEO guide and showcase pages (added Dec 22, 2026). Data: data/seo-guides.json.

Builds /guides/, /tennessee-haunted-cryptid-road-trip/, /winter-trucker-cab-prep/,
/bigfoot-trucker-shirts/ and /android-road-apps/. Called from build.py.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://mojoecreations.com"
DATE_PUBLISHED = "2026-12-22"
DATE_MODIFIED = "2026-12-22"


def esc(text) -> str:
    return (
        str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def load_guides():
    f = ROOT / "data" / "seo-guides.json"
    return json.loads(f.read_text()) if f.exists() else None


def all_products(seo: dict, guides: dict) -> dict:
    merged = dict(seo["products"]) if seo else {}
    merged.update(guides.get("products", {}))
    return merged


def guide_links(guides: dict) -> list[tuple[str, str]]:
    return [(f"/{p['slug']}/", p["nav"]) for p in guides["pages"]]


def guides_nav_html(guides: dict, heading: str = "Free guides", current: str | None = None) -> str:
    items = []
    for href, nav in guide_links(guides):
        if href == f"/{current}/":
            items.append(f'        <li><span class="coll-current" aria-current="page">{esc(nav)}</span></li>')
        else:
            items.append(f'        <li><a href="{href}">{esc(nav)}</a></li>')
    return f"""    <nav class="collections guides-nav" aria-label="Free guides">
      <div class="wrap">
        <h2 class="section-title">{esc(heading)}</h2>
        <ul class="coll-list">
{chr(10).join(items)}
        </ul>
      </div>
    </nav>"""


def guides_footer_html(guides: dict) -> str:
    links = [f'<a href="{href}">{esc(nav)}</a>' for href, nav in guide_links(guides)]
    out = '<p class="footer-collections footer-guides">Guides: ' + " &middot; ".join(links) + "</p>"
    # Free printable landing pages (book QR codes) linked sitewide, added Dec 26, 2026.
    free = [
        ("/free/cryptid-field-notes", "Free Cryptid Field Notes"),
        ("/free/haunted-tennessee-field-notes", "Free Haunted Tennessee Field Notes"),
        ("/free/winter-trucker-logs", "Free Winter Trucker Logs"),
    ]
    out += '\n      <p class="footer-collections footer-free">Free printables: <a href="/free/">All free stuff</a> &middot; ' + " &middot; ".join(
        f'<a href="{href}">{esc(name)}</a>' for href, name in free
    ) + "</p>"
    return out


def _places_table(rows: list) -> str:
    body = "\n".join(
        f"          <tr><th scope=\"row\">{esc(n)}</th><td>{esc(w)}</td><td>{esc(t)}</td></tr>" for n, w, t in rows
    )
    return f"""      <div class="table-scroll"><table class="places">
        <thead><tr><th scope="col">Place</th><th scope="col">Where</th><th scope="col">What to know</th></tr></thead>
        <tbody>
{body}
        </tbody>
      </table></div>"""


def _card(pid: str, products: dict, go_href, price_str) -> str:
    p = products[pid]
    price = ""
    if p.get("price") is not None:
        price = '<span class="price">Free</span>' if float(p["price"]) == 0 else f'<span class="price">${price_str(p["price"])}</span>'
    return (
        '        <a class="card seo-card" href="{url}" data-store="{store}" data-item="{name}">'
        '<span class="thumb"><img src="{img}" width="{w}" height="{h}" alt="{name}" loading="lazy" /></span>'
        '<span class="caption">{name}</span>'
        '<span class="meta">{fmt} &middot; {store} {price}</span>'
        '<span class="shop-link">{cta} &rarr;</span></a>'.format(
            url=esc(go_href(p["slug"])), store=esc(p["store"]), name=esc(p["name"]), img=esc(p["image"]),
            w=p.get("w", 640), h=p.get("h", 640), fmt=esc(p["format"]), price=price,
            cta="Get it free" if p.get("kind") == "freebie" else "Shop it",
        )
    )


def _freebie_schema(p: dict, go_href) -> dict:
    return {
        "@type": "DigitalDocument",
        "name": p["name"],
        "description": p.get("description", ""),
        "url": go_href(p["slug"]),
        "image": f"{SITE}{p['image']}",
        "encodingFormat": "application/pdf",
        "author": {"@type": "Person", "name": "Mojoe D"},
        "publisher": {"@type": "Organization", "name": "Mojoe Creations"},
        "isAccessibleForFree": True,
    }


def build_guide_page(page: dict, guides: dict, seo: dict, stores: dict, B) -> str:
    """B is the build.py module (shared helpers)."""
    url = f"{SITE}/{page['slug']}/"
    title, desc = page["title"], page["description"]
    products = all_products(seo, guides)
    og_image = f"{SITE}/assets/og-image.jpg"
    if page.get("hero_image") == "winter-guide":
        og_image = f"{SITE}/assets/products/winter-trucker-guide.webp"
    elif page.get("hero_image"):
        og_image = f"{SITE}{products[page['hero_image']]['image']}"

    body = []
    if page.get("disclaimer"):
        body.append(f"""    <section class="guide-note"><div class="wrap"><p><strong>Please read:</strong> {esc(page['disclaimer'])}</p></div></section>""")

    if page["type"] == "hub":
        cards = "\n".join(
            f'        <a class="guide-card" href="{esc(c["href"])}"><span class="guide-card-title">{esc(c["title"])}</span>'
            f'<span class="guide-card-text">{esc(c["text"])}</span><span class="shop-link">Read the guide &rarr;</span></a>'
            for c in page["cards"]
        )
        body.append(f"""    <section aria-labelledby="guide-list-title">
      <div class="wrap-wide">
        <h2 class="section-title" id="guide-list-title">Pick a guide</h2>
        <div class="guide-cards">
{cards}
        </div>
      </div>
    </section>""")

    for n, sec in enumerate(page.get("sections", []), start=1):
        inner = ""
        if "html" in sec:
            inner = f"        <div class=\"guide-prose\">{sec['html']}</div>"
        if sec.get("places"):
            inner += "\n" + _places_table(sec["places"])
        if sec.get("after"):
            inner += f"\n        <div class=\"guide-prose\">{sec['after']}</div>"
        if sec.get("products"):
            cards = "\n".join(_card(pid, products, B.go_href, B.price_str) for pid in sec["products"])
            inner += f"\n        <div class=\"grid seo-grid\">\n{cards}\n        </div>"
        lede = f"\n        <p class=\"section-lede\">{esc(sec['text'])}</p>" if sec.get("text") else ""
        wide = "-wide" if sec.get("products") else ""
        body.append(f"""    <section aria-labelledby="sec-{n}">
      <div class="wrap{wide}">
        <h2 class="section-title" id="sec-{n}">{esc(sec['h2'])}</h2>{lede}
{inner}
      </div>
    </section>""")

    if page.get("checklist"):
        body.append(f"""    <section class="checklist-cta" aria-labelledby="checklist-cta-title">
      <div class="wrap-wide">
        <div class="free-feature">
          <figure class="free-preview">
            <a href="/free/"><img src="/assets/products/winter-cab-checklist-preview.webp" width="850" height="1100" alt="Preview of the free one-page Winter Cab Packing Checklist" loading="lazy" /></a>
            <figcaption>The free one-page Winter Cab Packing Checklist</figcaption>
          </figure>
          <div class="free-copy">
            <h2 id="checklist-cta-title">Free printable: Winter Cab Packing Checklist</h2>
            <p>One US Letter page with sections for the truck check, water, safety and the CO detector, three days of food, warmth and sleep, clothes and boots, light and power, first aid, and traction and recovery. Print it and tape it inside your sleeper cabinet door.</p>
            <div class="free-actions">
              <a class="free-btn free-btn-primary" href="{B.go_href('winter-cab-checklist-gumroad')}" data-store="Gumroad (free)" data-item="Winter Cab Packing Checklist (1-Page Printable)">Download free on Gumroad</a>
              <a class="free-btn free-btn-secondary" href="/free/">See it on the Free Stuff page</a>
            </div>
          </div>
        </div>
      </div>
    </section>""")

    for n, pr in enumerate(page.get("prose", []), start=1):
        body.append(f"""    <section aria-labelledby="prose-{n}">
      <div class="wrap">
        <h2 class="section-title" id="prose-{n}">{esc(pr['h2'])}</h2>
        <div class="guide-prose">{pr['html']}</div>
      </div>
    </section>""")

    app_nodes = []
    if page.get("apps"):
        items = []
        for i, a in enumerate(page["apps"], start=1):
            links = " ".join(f'<a href="{esc(h)}">{esc(t)}</a>' for t, h in a.get("links", []))
            items.append(
                f'        <article class="app-card"><h3>{esc(a["name"])}</h3><p class="app-kind">{esc(a["kind"])} &middot; <span class="app-status">{esc(a["status"])}</span></p>'
                f'<p>{esc(a["text"])}</p>{("<p class=\"app-links\">" + links + "</p>") if links else ""}</article>'
            )
            k = a["kind"].lower()
            cat = "UtilitiesApplication" if any(w in k for w in ("maintenance", "vehicle", "sleep")) else "TravelApplication"
            app_nodes.append({
                "@type": "SoftwareApplication",
                "name": a["name"],
                "applicationCategory": cat,
                "operatingSystem": "Android",
                "description": a["text"],
                "author": {"@type": "Person", "name": "Mojoe D"},
                "publisher": {"@type": "Organization", "name": "Mojoe Creations"},
            })
        body.append(f"""    <section aria-labelledby="apps-title">
      <div class="wrap-wide">
        <h2 class="section-title" id="apps-title">The apps</h2>
        <div class="app-grid">
{chr(10).join(items)}
        </div>
        <p class="section-lede">{esc(page.get('apps_note', ''))}</p>
      </div>
    </section>""")

    pids = page.get("products", [])
    if pids:
        cards = "\n".join(_card(pid, products, B.go_href, B.price_str) for pid in pids)
        body.append(f"""    <section aria-labelledby="picks-title">
      <div class="wrap-wide">
        <h2 class="section-title" id="picks-title">{esc(page['products_heading'])}</h2>
        <p class="section-lede">{esc(page['products_text'])}</p>
        <div class="grid seo-grid">
{cards}
        </div>
      </div>
    </section>""")

    faq_html = ""
    if page.get("faq"):
        qs = "\n".join(f"        <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in page["faq"])
        faq_html = f"""    <section class="faq" aria-labelledby="faq-title">
      <div class="wrap">
        <h2 class="section-title" id="faq-title">Frequently asked questions</h2>
{qs}
      </div>
    </section>"""

    related_html = ""
    if page.get("related"):
        lis = "".join(f'<li><a href="{esc(h)}">{esc(t)}</a></li>' for h, t in page["related"])
        related_html = f"""    <nav class="collections related" aria-label="Related pages">
      <div class="wrap">
        <h2 class="section-title">Related pages</h2>
        <ul class="coll-list">{lis}</ul>
      </div>
    </nav>"""

    crumbs = [{"@type": "ListItem", "position": 1, "name": "Mojoe Creations", "item": f"{SITE}/"}]
    if page["slug"] != "guides":
        crumbs.append({"@type": "ListItem", "position": 2, "name": "Guides", "item": f"{SITE}/guides/"})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": page["nav"], "item": url})
    graph = [
        {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "Mojoe Creations", "url": f"{SITE}/", "logo": f"{SITE}/assets/logo.webp?v=3"},
        {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Mojoe Creations"},
        {"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb", "itemListElement": crumbs},
    ]
    if page["type"] == "article":
        graph.append({
            "@type": "Article", "@id": f"{url}#article", "headline": page["h1"], "description": desc,
            "image": og_image, "inLanguage": "en-US", "datePublished": page.get("datePublished", DATE_PUBLISHED), "dateModified": page.get("dateModified", DATE_MODIFIED),
            "author": {"@type": "Person", "name": "Mojoe D"},
            "publisher": {"@id": f"{SITE}/#organization"},
            "mainEntityOfPage": {"@id": f"{url}#webpage"},
        })
    wp_type = "CollectionPage" if page["type"] in ("collection", "hub", "apps") else "WebPage"
    webpage = {
        "@type": wp_type, "@id": f"{url}#webpage", "url": url, "name": title, "description": desc,
        "inLanguage": "en-US", "isPartOf": {"@id": f"{SITE}/#website"}, "primaryImageOfPage": og_image,
        "breadcrumb": {"@id": f"{url}#breadcrumb"},
    }
    if page["type"] == "article":
        webpage["mainEntity"] = {"@id": f"{url}#article"}
    graph.append(webpage)
    list_pids = list(pids) + [pid for s in page.get("sections", []) for pid in s.get("products", [])]
    if list_pids:
        graph.append({
            "@type": "ItemList", "@id": f"{url}#items", "name": page["h1"], "numberOfItems": len(list_pids),
            "itemListElement": [
                {"@type": "ListItem", "position": i, "item": (_freebie_schema(products[pid], B.go_href) if products[pid].get("kind") == "freebie" else B.product_schema(products[pid]))}
                for i, pid in enumerate(list_pids, start=1)
            ],
        })
        webpage["mainEntity"] = {"@id": f"{url}#items"}
    if page["type"] == "hub":
        graph.append({
            "@type": "ItemList", "@id": f"{url}#guides", "name": "Mojoe Creations guides",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": c["title"], "url": f"{SITE}{c['href']}"}
                for i, c in enumerate(page["cards"], start=1)
            ],
        })
        webpage["mainEntity"] = {"@id": f"{url}#guides"}
    if app_nodes:
        graph.append({
            "@type": "ItemList", "@id": f"{url}#apps", "name": "Android apps from Mojoe Creations",
            "numberOfItems": len(app_nodes),
            "itemListElement": [{"@type": "ListItem", "position": i, "item": a} for i, a in enumerate(app_nodes, start=1)],
        })
        webpage["mainEntity"] = {"@id": f"{url}#apps"}
    if page.get("faq"):
        graph.append({
            "@type": "FAQPage", "@id": f"{url}#faq",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in page["faq"]],
        })
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)

    social = "".join(f'<li><a href="{esc(s["url"])}" rel="noopener noreferrer me">{esc(s["name"])}</a></li>' for s in stores["social"])
    og_type = "article" if page["type"] == "article" else "website"
    crumb_mid = "" if page["slug"] == "guides" else '<a href="/guides/">Guides</a> <span aria-hidden="true">&rsaquo;</span> '
    hero_img = ""
    if page.get("hero_image") == "winter-guide":
        hero_img = '<img class="guide-hero-img" src="/assets/products/winter-trucker-guide.webp" width="700" height="1120" alt="Cover of The Winter Trucker Survival &amp; Cab Readiness Guide by Mojoe D" />'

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

  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="Mojoe Creations" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{og_image}" />
  <meta property="og:locale" content="en_US" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />
  <meta name="twitter:image" content="{og_image}" />

  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <link rel="icon" href="/assets/favicon.ico" sizes="any" />
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png" />
  <link rel="stylesheet" href="/styles.css?v=5" />
  <link rel="stylesheet" href="/collections.css?v=3" />
  <!-- Seasonal theme: New Year's / Winter override. Swap holiday.css for the next season. -->
  <link rel="stylesheet" href="/holiday.css?v=5" />
  <link rel="stylesheet" href="/free.css?v=1" />
  <link rel="stylesheet" href="/guides.css?v=1" />

  <script type="application/ld+json">
{ld}
  </script>
{B.gtag_snippet()}</head>
<body class="guide-page">
  <a class="skip" href="#guide">Skip to content</a>

{B.free_badge_html()}

  <header class="hero coll-hero">
    <div class="wrap">
      <a class="logo-link" href="/" aria-label="Mojoe Creations home"><img class="logo" src="/assets/logo.webp?v=3" width="763" height="630" alt="Mojoe Creations" /></a>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">&rsaquo;</span> {crumb_mid}<span>{esc(page['nav'])}</span></nav>
      <h1 class="tag">{esc(page['h1'])}</h1>
      <p class="intro">{esc(page['intro'])}</p>
      <p class="byline">By <strong>Mojoe D</strong>, a Tennessee truck driver</p>
      {hero_img}
      <hr class="rule" />
    </div>
  </header>

  <main id="guide">
{chr(10).join(body)}

{faq_html}

{related_html}

{B.collections_nav_html(seo, "Shop the collections") if seo else ""}

{guides_nav_html(guides, "More free guides", current=page['slug'])}
  </main>

  <footer>
    <div class="wrap">
      <ul class="social">
        {social}
      </ul>
      {B.footer_collections_html(seo) if seo else ""}
      {guides_footer_html(guides)}
      <p class="contact">Say hello at <a href="mailto:hellomojoe@mojoecreations.com">hellomojoe@mojoecreations.com</a></p>
      <p class="legal"><a href="/privacy.html">Privacy</a> &middot; <a href="/terms.html">Terms</a></p>
      <p class="copy">&copy; 2026 Mojoe Creations. All designs and writing by Mojoe D. Prices can change on each store.</p>
    </div>
  </footer>
</body>
</html>
"""
