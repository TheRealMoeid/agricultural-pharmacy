/*
 * The header leaves when the visitor scrolls down and comes back as soon as
 * they scroll up a little (D48). Near the top of the page it is always shown.
 *
 * Without this file nothing breaks: the header is simply sticky and stays in
 * view. The script only adds and removes one class, named in the header's
 * `data-hide` attribute (the template carries it, so Tailwind builds it), which
 * moves the header out of the way. Plain ES5 on purpose, for old phones.
 */
(function () {
  "use strict";

  var header = document.getElementById("site-header");
  var HIDE_CLASS = header ? header.getAttribute("data-hide") : "";
  if (!header || !HIDE_CLASS || !window.requestAnimationFrame) {
    return;
  }

  // Moves smaller than this are ignored, so a shaky thumb does not flicker the header.
  var MOVE = 8;

  function currentY() {
    var y = window.pageYOffset || document.documentElement.scrollTop || 0;
    // iOS lets the page bounce past both ends; do not count the bounce as scrolling.
    var max = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
    return Math.min(Math.max(0, y), max);
  }

  var lastY = currentY();
  var waiting = false;

  function show() {
    header.classList.remove(HIDE_CLASS);
  }

  function hide() {
    header.classList.add(HIDE_CLASS);
  }

  function update() {
    waiting = false;
    var y = currentY();
    if (y <= header.offsetHeight) {
      show();
      lastY = y;
      return;
    }
    var moved = y - lastY;
    if (moved > MOVE) {
      hide();
      lastY = y;
    } else if (moved < -MOVE) {
      show();
      lastY = y;
    }
  }

  window.addEventListener(
    "scroll",
    function () {
      if (!waiting) {
        waiting = true;
        window.requestAnimationFrame(update);
      }
    },
    { passive: true }
  );

  // Someone tabbing to a link in the header must be able to see it.
  header.addEventListener("focusin", show);
})();
