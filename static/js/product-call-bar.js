/*
 * On product pages, the fixed mobile call bar complements the main price-call
 * button instead of repeating it while that button is on screen.
 *
 * This is progressive enhancement: without IntersectionObserver, the normal
 * fixed call bar remains visible and fully usable.
 */
(function () {
  "use strict";

  var callBar = document.getElementById("call-bar");
  var productCall = document.querySelector("[data-product-call]");

  if (!callBar || !productCall || !("IntersectionObserver" in window)) {
    return;
  }

  var productCallIsVisible = false;
  var callBarHasFocus = callBar.contains(document.activeElement);

  function updateCallBar() {
    if (productCallIsVisible && !callBarHasFocus) {
      callBar.classList.add("hidden");
    } else {
      callBar.classList.remove("hidden");
    }
  }

  // Set the first state synchronously so the fixed bar does not briefly flash
  // over the main call button, including when the browser restores scroll.
  function isProductCallVisible() {
    var rect = productCall.getBoundingClientRect();
    var viewportHeight = window.innerHeight || document.documentElement.clientHeight;
    var visibleHeight = Math.max(
      0,
      Math.min(rect.bottom, viewportHeight) - Math.max(rect.top, 0)
    );
    return rect.height > 0 && visibleHeight / rect.height >= 0.5;
  }

  productCallIsVisible = isProductCallVisible();
  updateCallBar();

  // Do not hide a focused link from keyboard or assistive-technology users.
  callBar.addEventListener("focusin", function () {
    callBarHasFocus = true;
    updateCallBar();
  });

  callBar.addEventListener("focusout", function () {
    callBarHasFocus = callBar.contains(document.activeElement);
    updateCallBar();
  });

  var observer = new IntersectionObserver(
    function (entries) {
      var entry = entries[0];
      productCallIsVisible = Boolean(
        entry && entry.isIntersecting && entry.intersectionRatio >= 0.5
      );
      updateCallBar();
    },
    { threshold: [0, 0.5] }
  );

  observer.observe(productCall);
})();
