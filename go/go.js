/* Mojoe Creations tracked redirector.
 * URL forms:
 *   https://mojoecreations.com/go/<slug>?src=<platform>
 *   https://mojoecreations.com/go/?id=<slug>&src=<platform>
 *   https://mojoecreations.com/go/?to=<https url on an allowed store domain>
 * Only slugs in /go/links.json or https URLs on allowed_hosts are ever used,
 * so this page cannot be abused as an open redirect.
 */
(function () {
  "use strict";
  var GA_ID = "G-E5HN730LGJ";
  var FALLBACK_MS = 400;
  var HOME = "https://mojoecreations.com/";

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  gtag("js", new Date());
  gtag("config", GA_ID);
  var tag = document.createElement("script");
  tag.async = true;
  tag.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
  document.head.appendChild(tag);

  var STORE_ALIASES = {
    "merch shop (printify)": "Printify",
    "printify shop": "Printify",
    "gumroad (free)": "Gumroad",
    "payhip (free)": "Payhip",
    "fourthwall shop": "Fourthwall",
    "printful shop": "Printful"
  };
  function cleanStore(name) {
    var n = String(name || "").replace(/\s+/g, " ").trim();
    return STORE_ALIASES[n.toLowerCase()] || n;
  }

  var params = new URLSearchParams(window.location.search);

  function hostAllowed(host, allowed) {
    host = String(host || "").toLowerCase().replace(/\.$/, "");
    for (var i = 0; i < allowed.length; i++) {
      var a = String(allowed[i]).toLowerCase();
      if (host === a || host.slice(-(a.length + 1)) === "." + a) return true;
    }
    return false;
  }

  function safeUrl(raw, allowed) {
    if (!raw) return null;
    try {
      var u = new URL(raw);
      if (u.protocol !== "https:") return null;
      if (u.username || u.password) return null;
      if (!hostAllowed(u.hostname, allowed)) return null;
      return u.href;
    } catch (e) {
      return null;
    }
  }

  function slugFromPath() {
    var p = window.location.pathname.replace(/\/+$/, "");
    var m = p.match(/^\/go\/([a-z0-9][a-z0-9-]{0,80})$/i);
    return m ? m[1].toLowerCase() : null;
  }

  function show(msg, href, label) {
    var s = document.getElementById("go-status");
    var a = document.getElementById("go-link");
    if (s) s.textContent = msg;
    if (a && href) { a.href = href; a.textContent = label || "Continue"; a.hidden = false; }
  }

  function go(dest, info) {
    var done = false;
    function leave() {
      if (done) return;
      done = true;
      window.location.replace(dest);
    }
    show("Taking you to " + (info.store || "the shop") + "\u2026", dest, "Continue to " + (info.store || "the shop"));
    try {
      /* Also count /go/ landings (social posts, QR codes) as store clicks so
         outbound_store_click covers every route to a store. Added Dec 26, 2026. */
      gtag("event", "outbound_store_click", {
        store: cleanStore(info.store || ""),
        item: info.item || "",
        store_name: cleanStore(info.store || ""),
        item_name: info.item || "",
        slug: info.slug || "",
        link_type: "go_redirect",
        utm_source: info.utm_source || "",
        destination_url: dest,
        page_path: window.location.pathname,
        transport_type: "beacon"
      });
    } catch (e) { /* still redirect */ }
    try {
      gtag("event", "marketing_redirect", {
        item: info.item || "",
        store: info.store || "",
        slug: info.slug || "",
        utm_source: info.utm_source || "",
        utm_medium: info.utm_medium || "",
        utm_campaign: info.utm_campaign || "",
        destination_url: dest,
        transport_type: "beacon",
        event_callback: leave
      });
    } catch (e) { /* still redirect */ }
    window.setTimeout(leave, FALLBACK_MS);
  }

  fetch("/go/links.json", { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error("links"); return r.json(); })
    .then(function (data) {
      var allowed = data.allowed_hosts || [];
      var links = data.links || {};
      var utm = {
        utm_source: params.get("utm_source") || params.get("src") || "",
        utm_medium: params.get("utm_medium") || "",
        utm_campaign: params.get("utm_campaign") || ""
      };
      var slug = (params.get("id") || params.get("slug") || slugFromPath() || "").toLowerCase();
      if (slug && Object.prototype.hasOwnProperty.call(links, slug)) {
        var entry = links[slug];
        var dest = safeUrl(entry.url || entry.to, allowed);
        if (dest) {
          go(dest, { item: entry.item, store: entry.store, slug: slug,
            utm_source: utm.utm_source, utm_medium: utm.utm_medium, utm_campaign: utm.utm_campaign });
          return;
        }
      }
      var direct = safeUrl(params.get("to") || params.get("url"), allowed);
      if (direct) {
        var host = new URL(direct).hostname;
        go(direct, { item: params.get("item") || "", store: params.get("store") || host, slug: slug || "(direct)",
          utm_source: utm.utm_source, utm_medium: utm.utm_medium, utm_campaign: utm.utm_campaign });
        return;
      }
      try {
        gtag("event", "marketing_redirect_invalid", {
          slug: slug || "",
          utm_source: utm.utm_source,
          transport_type: "beacon"
        });
      } catch (e) {}
      show("That link is old or incomplete. See all Mojoe Creations shops here:", HOME, "Go to Mojoe Creations");
      window.setTimeout(function () { window.location.replace(HOME); }, 2500);
    })
    .catch(function () {
      show("Could not load the link list. See all Mojoe Creations shops here:", HOME, "Go to Mojoe Creations");
    });
})();
