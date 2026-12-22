# Mojoe Creations hub

A free, static, SEO-friendly shop hub for [mojoecreations.com](https://mojoecreations.com/). It works like a branded Linktree: a short intro, big buttons to every live store, a featured Christmas sweater grid, and a footer. The Printify Pop-Up shop is one of the buttons, not the landing page.

Built December 4, 2026. No framework, no build step required to view the site — open `index.html` or run a simple static server.

## Preview locally

```bash
cd /workspace/sites/mojoecreations-hub
python3 -m http.server 8080
```

Then open http://127.0.0.1:8080/

## Update the Christmas grid

1. Edit `data/christmas-sweaters.json`.
2. When a remaining design is live on TeePublic, set `"live": true` and fill in `"slug"` (the part after `/t-shirt/` in the product URL).
3. Run `python3 build.py`.

Thumbnails already exist in `assets/sweaters/` for all 18 designs. Do not link a design until its own TeePublic product page is live. Never use this hub URL in place of a product link.

Store and book links live in `data/stores.json`. After you edit either data file, run `python3 build.py`.

## Hosting

This folder is ready for GitHub Pages or any free static host (Cloudflare Pages, Netlify). The Cursor GitHub connector can see the MoJoe931 account but cannot create a repository or turn on Pages, and `gh` is not logged in on this box. Do not point DNS at this hub until Mojoe approves the steps in `DOMAIN-PLAN.md`.

## Brand notes

- Brand name is **Mojoe Creations** (Mojoe with an E). Pen name is **Mojoe D**.
- Contact email: hellomojoe@mojoecreations.com
- Do not publish a legal name, home address, or phone number.
- Follow the standing listing-copy rules in public text (no trademarked game or reader-device brand names).

## Tracking links and redirects (added Dec 17, 2026)

- assets/outbound-clicks.js sends a GA4 outbound_store_click event for every store, book, product, and social link click on the home page.
- go/ is the tracked marketing redirector. go/links.json holds the slugs. After editing it run: python3 go/sync_pages.py. Link format: https://mojoecreations.com/go/<slug>?src=<platform> (see /workspace/marketing/TRACKING-LINKS.md).
- 404.html forwards old mojoecreations.com/product/<id> links to shop.mojoecreations.com/product/<id> and serves /go/<slug> links that have no folder yet.
- build.py regenerates index.html and 404.html; edit build.py, not those files.

## SEO collection pages (added Dec 18, 2026)

- data/seo-collections.json lists the products and copy for /tennessee-folklore/, /cryptid-shirts/, /gamer-shirts/, /trucker-shirts/ and /printable-wall-art/.
- python3 build.py rebuilds the home page, the collection pages, robots.txt, sitemap.xml, and adds GA + canonical tags to the privacy/terms pages.
- Every product card links through its tracked https://mojoecreations.com/go/<slug>/ link. Product images are local copies in assets/products/.
- Update prices in data/seo-collections.json when store prices change, then rebuild, commit, and push.

## Free Stuff page and newsletter box (added Dec 18, 2026)

- /free/ is the Free Stuff page (free Winter Cab Packing Checklist, preview image, links to the full $4.99 guide). The gold "Free Stuff" badge in the top-left of the home page, collection pages, and /free/ links there.
- The newsletter box on the home page and /free/ posts to Gumroad's subscribe page (https://mojoecreations.gumroad.com/subscribe). Gumroad currently refuses its embeddable subscribe form for this account until the account is reviewed, so the box sends visitors to that page instead (assets/newsletter.js).
- Styles: free.css. build.py generates /free/ and adds it to sitemap.xml.

## SEO guide and showcase pages (added Dec 22, 2026)

- data/seo-guides.json holds the copy for /guides/, /tennessee-haunted-cryptid-road-trip/, /winter-trucker-cab-prep/, /bigfoot-trucker-shirts/ and /android-road-apps/. guides_build.py renders them; build.py calls it, adds the pages to sitemap.xml, and links them from the home page, collection pages, /free/, and every footer.
- Product entries for the guides can live in data/seo-guides.json ("products") or data/seo-collections.json. Every store link goes through a tracked /go/<slug>/ link.
- The privacy and terms pages now also get Open Graph and Twitter tags.
- Credit only Mojoe D and Mojoe Creations. Never call anything a bestseller or imply sales.
