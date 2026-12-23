/* Newsletter signup (added Dec 18, 2026; category interest added Dec 23, 2026).
   Gumroad currently refuses subscriptions from embedded forms on outside sites
   for this account ("Please subscribe from Mojoe Creations's subscribe page so
   we can confirm you're not a bot."), so the box sends the visitor to the real
   Gumroad subscribe page, https://mojoecreations.gumroad.com/subscribe, where
   Gumroad's own security check runs.

   Category pages put data-interest="<category>" on the form. The interest is
   sent to Google Analytics as the newsletter_interest parameter of the
   newsletter_signup_click event, and is remembered in this browser
   (localStorage mc_newsletter_interest). Gumroad's subscribe page does not
   accept or store a category tag, so the Gumroad subscriber list itself is not
   segmented; the interest is only recorded in Google Analytics and the browser. */
(function () {
  "use strict";
  var SUBSCRIBE = "https://mojoecreations.gumroad.com/subscribe";
  var forms = document.querySelectorAll("form.newsletter-form");
  Array.prototype.forEach.call(forms, function (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var input = form.querySelector('input[type="email"]');
      if (input && !input.checkValidity()) { input.reportValidity(); return; }
      var interest = form.getAttribute("data-interest") || "general";
      try { window.localStorage.setItem("mc_newsletter_interest", interest); } catch (e) {}
      var status = form.parentNode.querySelector(".newsletter-status");
      if (status) status.textContent = "Opening the free Mojoe Creations subscribe page on Gumroad\u2026";
      try {
        if (typeof window.gtag === "function") {
          window.gtag("event", "newsletter_signup_click", {
            store_name: "Gumroad",
            destination_url: SUBSCRIBE,
            page_path: window.location.pathname,
            newsletter_interest: interest,
            transport_type: "beacon"
          });
        }
      } catch (e) {}
      window.location.href = SUBSCRIBE;
    });
  });
})();
