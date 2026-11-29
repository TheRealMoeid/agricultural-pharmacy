/*
 * The stock page's buttons without a page load (D47).
 *
 * Without this file the page still works: each button is a normal form and the
 * server sends the visitor back to the same row. Here the same form is sent in
 * the background and the row the server answers with replaces the old one.
 * Plain ES5 on purpose, for old phones.
 */
(function () {
  "use strict";

  var list = document.getElementById("stock-list");
  var message = document.getElementById("stock-message");
  if (!list || !window.fetch || !window.FormData) {
    return;
  }

  var FAILED = "ذخیره نشد. اتصال را بررسی کنید و دوباره بزنید.";

  function say(text) {
    if (message) {
      message.textContent = text;
    }
  }

  list.addEventListener("submit", function (event) {
    var form = event.target;
    if (!form.hasAttribute("data-toggle")) {
      return;
    }
    event.preventDefault();

    var button = form.querySelector("button");
    var row = form.parentNode;
    if (button.disabled) {
      return;
    }
    button.disabled = true;
    say("");

    fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      credentials: "same-origin",
      headers: { "X-Requested-With": "fetch" }
    })
      .then(function (response) {
        if (response.redirected) {
          // The login has expired: the page is the login page now.
          window.location.reload();
          return null;
        }
        if (!response.ok) {
          throw new Error(String(response.status));
        }
        return response.text();
      })
      .then(function (html) {
        if (html === null) {
          return;
        }
        var holder = document.createElement("ul");
        holder.innerHTML = html;
        var fresh = holder.firstElementChild;
        if (!fresh) {
          throw new Error("empty");
        }
        row.parentNode.replaceChild(fresh, row);
        var next = fresh.querySelector("button");
        if (next) {
          next.focus();
        }
      })
      .catch(function () {
        button.disabled = false;
        say(FAILED);
      });
  });
})();
