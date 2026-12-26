/* Sends GA4 events for clicks that leave mojoecreations.com and for free PDF downloads.
 * Updated Dec 26, 2026 (SEO sprint day 1).
 *
 * outbound_store_click: every click on a link to TeePublic, the Printify shop
 *   (shop.mojoecreations.com), Fourthwall, Gumroad, Payhip, Amazon, Printful,
 *   Google Play Books, Apple Books, Lulu, or an internal /go/ tracked link.
 *   Parameters: store, item (clean names) plus store_name, item_name (kept for
 *   older reports), destination_url, link_type, link_url, page_path.
 * pdf_download: every click on a .pdf link or a link marked data-download.
 *   Parameters: item, file_name, link_url, page_path.
 * Both use transport_type "beacon" so the hit survives the page navigation.
 * Listens for click, auxclick (middle button) and contextmenu-free keyboard
 * activation (Enter fires click), in the capture phase. */
(function () {
  "use strict";
  var STORES = [
    [/(^|\.)teepublic\.com$/i, "TeePublic"],
    [/^shop\.mojoecreations\.com$/i, "Printify"],
    [/(^|\.)fourthwall\.com$/i, "Fourthwall"],
    [/(^|\.)gumroad\.com$/i, "Gumroad"],
    [/(^|\.)payhip\.com$/i, "Payhip"],
    [/(^|\.)amazon\.com$/i, "Amazon"],
    [/(^|\.)printful\.me$/i, "Printful"],
    [/^play\.google\.com$/i, "Google Play Books"],
    [/^books\.apple\.com$/i, "Apple Books"],
    [/(^|\.)lulu\.com$/i, "Lulu"],
    [/(^|\.)pinterest\.com$/i, "Pinterest"],
    [/(^|\.)tumblr\.com$/i, "Tumblr"],
    [/(^|\.)x\.com$|(^|\.)twitter\.com$/i, "X"],
    [/(^|\.)bsky\.app$/i, "Bluesky"],
    [/(^|\.)tiktok\.com$/i, "TikTok"],
    [/(^|\.)facebook\.com$/i, "Facebook"],
    [/(^|\.)youtube\.com$|(^|\.)youtu\.be$/i, "YouTube"]
  ];
  var STORE_ALIASES = {
    "merch shop (printify)": "Printify",
    "merch shop": "Printify",
    "printify shop": "Printify",
    "printify": "Printify",
    "gumroad (free)": "Gumroad",
    "payhip (free)": "Payhip",
    "fourthwall shop": "Fourthwall",
    "printful shop": "Printful",
    "amazon kdp": "Amazon",
    "amazon ebook": "Amazon"
  };
  var goLinks = null;
  var goLinksRequested = false;

  function cleanStore(name) {
    var n = clean(name);
    var key = n.toLowerCase();
    return STORE_ALIASES[key] || n;
  }
  function storeFor(host) {
    for (var i = 0; i < STORES.length; i++) if (STORES[i][0].test(host)) return STORES[i][1];
    return host;
  }
  function clean(t) {
    var s = String(t || "");
    if (s.indexOf("&") !== -1) {
      var d = document.createElement("textarea");
      d.innerHTML = s;
      s = d.value;
    }
    return s.replace(/\s+/g, " ").trim().slice(0, 100);
  }
  function slugOf(pathname) {
    var m = pathname.replace(/\/+$/, "").match(/^\/go\/([a-z0-9][a-z0-9-]{0,80})$/i);
    return m ? m[1].toLowerCase() : null;
  }
  function loadGoLinks() {
    if (goLinksRequested || !window.fetch) return;
    goLinksRequested = true;
    try {
      fetch("/go/links.json", { cache: "force-cache" })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) { if (d && d.links) goLinks = d.links; })
        .catch(function () {});
    } catch (e) {}
  }
  function argumentsFor(name, payload) {
    /* gtag.js only processes Arguments objects, not plain arrays. */
    var f = function () { return arguments; };
    return f("event", name, payload);
  }
  function send(name, payload) {
    payload.transport_type = "beacon";
    try {
      if (typeof window.gtag === "function") {
        window.gtag("event", name, payload);
      } else {
        window.dataLayer = window.dataLayer || [];
        window.dataLayer.push(argumentsFor(name, payload));
      }
    } catch (e) { /* never block navigation */ }
  }
  function itemFor(a) {
    var item = a.getAttribute("data-item");
    if (!item) {
      var h = a.querySelector("h3, .caption, .name");
      item = h ? h.textContent : "";
    }
    if (!clean(item)) {
      var card = a.closest ? a.closest(".card, .book-card, .free-feature, article, li") : null;
      var ch = card ? card.querySelector("h2, h3, .caption, .name") : null;
      if (ch) item = ch.textContent;
    }
    if (!clean(item)) item = a.getAttribute("aria-label") || a.getAttribute("title") || a.textContent || "";
    if (!clean(item)) {
      var img = a.querySelector("img[alt]");
      if (img) item = img.getAttribute("alt");
    }
    return clean(item);
  }
  function linkFrom(ev) {
    var t = ev.target;
    if (t && t.nodeType === 3) t = t.parentNode; /* text node */
    if (!t || !t.closest) return null;
    return t.closest("a[href]");
  }

  function handle(ev) {
    if (ev.type === "auxclick" && ev.button !== 1) return;
    var a = linkFrom(ev);
    if (!a) return;
    var url;
    try { url = new URL(a.getAttribute("href"), window.location.href); } catch (e) { return; }
    if (url.protocol !== "https:" && url.protocol !== "http:") return;

    var isPdf = /\.pdf$/i.test(url.pathname) || a.hasAttribute("data-download");
    if (isPdf) {
      var file = url.pathname.split("/").pop();
      var pitem = itemFor(a).replace(/\s+preview$/i, "");
      if (!pitem || /^(download( the)?( free)? pdf|download|pdf|free pdf)$/i.test(pitem)) {
        pitem = file.replace(/\.pdf$/i, "").replace(/-/g, " ").replace(/\b\w/g, function (c) { return c.toUpperCase(); });
      }
      send("pdf_download", {
        item: pitem || file,
        file_name: file,
        link_url: url.href,
        page_path: window.location.pathname
      });
      return;
    }

    var sameSite = url.hostname === window.location.hostname;
    var goSlug = sameSite ? slugOf(url.pathname) : null;
    if (sameSite && !goSlug) {
      if (url.pathname.replace(/\/+$/, "") === "/go") goSlug = "(direct)";
      else return;
    }

    var type = "link";
    if (a.classList.contains("store-btn")) type = "store_button";
    else if (a.classList.contains("book-card") || a.classList.contains("book-buy")) type = "book_card";
    else if (a.classList.contains("card")) type = "product_card";
    else if (a.closest && a.closest(".social")) type = "social";
    if (goSlug) type = "go_link";

    var store = a.getAttribute("data-store") ? cleanStore(a.getAttribute("data-store")) : "";
    var item = itemFor(a);
    if (goSlug && goSlug !== "(direct)" && goLinks && Object.prototype.hasOwnProperty.call(goLinks, goSlug)) {
      var entry = goLinks[goSlug] || {};
      if (!store && entry.store) store = cleanStore(entry.store);
      if (entry.item) item = clean(entry.item);
    }
    if (!store) {
      if (goSlug) {
        var to = url.searchParams.get("store");
        store = to ? cleanStore(to) : "Mojoe Creations /go/ link";
      } else {
        store = storeFor(url.hostname);
      }
    }
    var payload = {
      store: store,
      item: item,
      store_name: store,
      item_name: item,
      destination_url: url.href,
      link_url: url.href,
      link_type: type,
      page_path: window.location.pathname
    };
    if (goSlug) payload.slug = goSlug;
    send("outbound_store_click", payload);
  }

  loadGoLinks();
  document.addEventListener("click", handle, true);
  document.addEventListener("auxclick", handle, true);
})();
