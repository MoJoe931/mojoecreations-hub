/* Sends a GA4 event "outbound_store_click" for every click on a link that
 * leaves mojoecreations.com (store buttons, product cards, book cards, social).
 * Parameters: store_name, item_name, destination_url, link_type. */
(function () {
  "use strict";
  var STORES = [
    [/teepublic\.com$/i, "TeePublic"],
    [/^shop\.mojoecreations\.com$/i, "Merch Shop (Printify)"],
    [/printful\.me$/i, "Printful Shop"],
    [/gumroad\.com$/i, "Gumroad"],
    [/payhip\.com$/i, "Payhip"],
    [/amazon\.com$/i, "Amazon"],
    [/^play\.google\.com$/i, "Google Play Books"],
    [/^books\.apple\.com$/i, "Apple Books"],
    [/lulu\.com$/i, "Lulu"],
    [/pinterest\.com$/i, "Pinterest"],
    [/tumblr\.com$/i, "Tumblr"],
    [/(^|\.)x\.com$|twitter\.com$/i, "X"],
    [/bsky\.app$/i, "Bluesky"],
    [/tiktok\.com$/i, "TikTok"],
    [/facebook\.com$/i, "Facebook"]
  ];
  function storeFor(host) {
    for (var i = 0; i < STORES.length; i++) if (STORES[i][0].test(host)) return STORES[i][1];
    return host;
  }
  function clean(t) { return String(t || "").replace(/\s+/g, " ").trim().slice(0, 100); }

  document.addEventListener("click", function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
    if (!a) return;
    var url;
    try { url = new URL(a.href, window.location.href); } catch (e) { return; }
    if (url.protocol !== "https:" && url.protocol !== "http:") return;
    var sameSite = url.hostname === window.location.hostname;
    if (sameSite && url.pathname.indexOf("/go/") !== 0) return;

    var type = "link";
    if (a.classList.contains("store-btn")) type = "store_button";
    else if (a.classList.contains("book-card") || a.classList.contains("book-buy")) type = "book_card";
    else if (a.classList.contains("card")) type = "product_card";
    else if (a.closest && a.closest(".social")) type = "social";

    var item = a.getAttribute("data-item");
    if (!item) {
      var h = a.querySelector("h3, .caption, .name");
      item = h ? h.textContent : (a.textContent || a.getAttribute("aria-label") || "");
    }
    var store = a.getAttribute("data-store") || storeFor(url.hostname);
    var payload = {
      store_name: store,
      item_name: clean(item),
      destination_url: url.href,
      link_type: type,
      transport_type: "beacon"
    };
    try {
      if (typeof window.gtag === "function") {
        window.gtag("event", "outbound_store_click", payload);
      } else {
        window.dataLayer = window.dataLayer || [];
        window.dataLayer.push(["event", "outbound_store_click", payload]);
      }
    } catch (e) { /* never block navigation */ }
  }, true);
})();
