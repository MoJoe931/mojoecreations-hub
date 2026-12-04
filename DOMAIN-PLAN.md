# Domain plan for mojoecreations.com

**Do not change DNS or Namecheap until Mojoe approves these steps.** This file is a plan only. Nothing here buys a product, changes nameservers, or edits A, CNAME, or URL records.

Today, [mojoecreations.com](https://mojoecreations.com/) is the Printify Pop-Up store (title “MoJoe Creations”). The default Printify URL still works and shows the same shop:

- https://mojoe-creations.printify.me/

The new hub in this folder is meant to become the site people hit at `https://mojoecreations.com/`. Printify then moves to a shop subdomain so it stays one button on the hub, not the front door.

## What Printify supports

Printify’s official Pop-Up Store help says you can use either:

- A default URL in the form `store-name.printify.me` (this shop’s is `mojoe-creations.printify.me`; if the store name is ever changed, that URL changes and the old one does not redirect).
- A custom domain, such as `yourstorename.com`, connected from the Printify dashboard.

Printify’s own school-store guide and current Pop-Up feature writeups also describe connecting a **subdomain** such as `shop.yourbrand.com`. That is the path we want: keep the merch shop, just not on the apex. Mojoe (or someone signed into Printify) should confirm the subdomain option in **Pop-Up Store settings → custom domain** before DNS is changed.

Official starting point: [What is Printify Pop-Up Store?](https://help.printify.com/hc/en-us/articles/12051129478417-What-is-Printify-Pop-Up-Store)

## Proposed setup (after approval)

1. **Host the hub** on a free static host. GitHub Pages is the first choice once a public repo named `mojoecreations-hub` exists under MoJoe931. The preview URL would be `https://mojoe931.github.io/mojoecreations-hub/`. Cloudflare Pages or Netlify’s free tier also work and do not require a paid plan.
2. **In Printify**, change the connected custom domain from the apex `mojoecreations.com` to the subdomain `shop.mojoecreations.com`. Printify will show the exact DNS records it wants (usually a CNAME for `shop`).
3. **In Namecheap** (only after Mojoe says go, and without buying anything):
   - Remove the Printify records from the **apex** (`@` / `mojoecreations.com`) so they no longer point at the Pop-Up store.
   - Add the records Printify gives you for **`shop`** (typically a CNAME to a Printify host).
   - Point the **apex** and **www** at the hub host.
     - GitHub Pages apex usually uses these A records: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`, plus AAAA records `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`. `www` is a CNAME to `mojoe931.github.io`.
     - If the hub is on Cloudflare Pages or Netlify instead, use the A/CNAME/ALIAS records that host provides.
   - Do not change nameservers unless a chosen free host specifically requires it and Mojoe approves that too.
4. **On the hub**, after `shop.mojoecreations.com` loads the same merch shop, edit `data/stores.json` and set the Printify store `url` to `https://shop.mojoecreations.com/`, then run `python3 build.py`. Until that subdomain is live, the button should keep using `https://mojoe-creations.printify.me/` so visitors are not sent in a loop back to the hub.
5. **Check Google Search Console and Google Analytics** after the switch (both are already connected). Add or move the property for `https://mojoecreations.com/`, submit `https://mojoecreations.com/sitemap.xml`, and confirm `shop.mojoecreations.com` is tracked as the merch shop if wanted.

## What not to do

- Do not point the apex at this hub until Printify has been moved, or the merch shop will go offline at mojoecreations.com with no replacement URL ready for customers.
- Do not buy Private Email, a new domain, or any Namecheap upsell.
- Do not change nameservers, A, CNAME, or URL records without Mojoe’s approval.
- Leave existing marketing links that still point at product pages on mojoecreations.com (`/product/...`) for a later cleanup. After the switch those product URLs will need to be updated to `shop.mojoecreations.com` or to `mojoe-creations.printify.me`.
