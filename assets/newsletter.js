/* Newsletter signup (added Dec 18, 2026).
   Gumroad currently refuses subscriptions from embedded forms on outside sites
   for this account ("Please subscribe from Mojoe Creations's subscribe page so
   we can confirm you're not a bot."), so the box sends the visitor to the real
   Gumroad subscribe page, https://mojoecreations.gumroad.com/subscribe, where
   Gumroad's own security check runs. */
(function () {
  "use strict";
  var SUBSCRIBE = "https://mojoecreations.gumroad.com/subscribe";
  var forms = document.querySelectorAll("form.newsletter-form");
  Array.prototype.forEach.call(forms, function (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var input = form.querySelector('input[type="email"]');
      var email = input ? input.value.trim() : "";
      if (input && !input.checkValidity()) { input.reportValidity(); return; }
      var status = form.parentNode.querySelector(".newsletter-status");
      if (status) status.textContent = "Opening the free Mojoe Creations subscribe page on Gumroad\u2026";
      try {
        if (typeof window.gtag === "function") {
          window.gtag("event", "newsletter_signup_click", {
            store_name: "Gumroad",
            destination_url: SUBSCRIBE,
            page_path: window.location.pathname,
            transport_type: "beacon"
          });
        }
      } catch (e) {}
      window.location.href = SUBSCRIBE;
    });
  });
})();
