/*
 * Lightweight product image gallery and zoom viewer (D53).
 *
 * The main image remains a normal link to the processed WebP image when this
 * script is unavailable. With JavaScript, the same link opens a native dialog.
 * Plain ES5: no framework, dependency, network request or build step.
 */
(function () {
  "use strict";

  var gallery = document.querySelector("[data-product-gallery]");
  var mainLink = document.querySelector("[data-gallery-open]");
  var mainImage = document.querySelector("[data-gallery-main-image]");
  var dialog = document.querySelector("[data-gallery-dialog]");

  if (
    !gallery ||
    !mainLink ||
    !mainImage ||
    !dialog ||
    typeof dialog.showModal !== "function"
  ) {
    return;
  }

  var viewerImage = dialog.querySelector("[data-gallery-viewer-image]");
  var counter = dialog.querySelector("[data-gallery-counter]");
  var closeButton = dialog.querySelector("[data-gallery-close]");
  var previousButton = dialog.querySelector("[data-gallery-prev]");
  var nextButton = dialog.querySelector("[data-gallery-next]");
  var zoomInButton = dialog.querySelector("[data-gallery-zoom-in]");
  var zoomOutButton = dialog.querySelector("[data-gallery-zoom-out]");
  var zoomResetButton = dialog.querySelector("[data-gallery-zoom-reset]");
  var thumbnailButtons = gallery.querySelectorAll("[data-gallery-thumbnail]");
  var images = [];
  var currentIndex = 0;
  var zoom = 1;
  var MIN_ZOOM = 1;
  var MAX_ZOOM = 4;
  var ZOOM_STEP = 0.5;

  // Thumbnails carry the full-size image URL. The main link is the no-JS fallback.
  for (var i = 0; i < thumbnailButtons.length; i += 1) {
    var thumbnail = thumbnailButtons[i];
    images.push({
      src: thumbnail.getAttribute("data-full-src"),
      alt: thumbnail.getAttribute("data-alt") || mainImage.alt
    });
  }

  if (!images.length) {
    images.push({ src: mainLink.href, alt: mainImage.alt });
  }

  function updateCounter() {
    if (counter) {
      counter.textContent = String(currentIndex + 1) + " / " + String(images.length);
    }
  }

  function updateZoom() {
    viewerImage.style.transform = "scale(" + zoom + ")";
    zoomOutButton.disabled = zoom <= MIN_ZOOM;
    zoomInButton.disabled = zoom >= MAX_ZOOM;
    zoomResetButton.disabled = zoom === MIN_ZOOM;
  }

  function resetZoom() {
    zoom = 1;
    if (viewerImage) {
      viewerImage.style.transform = "scale(1)";
    }
    if (zoomOutButton) {
      zoomOutButton.disabled = true;
    }
    if (zoomInButton) {
      zoomInButton.disabled = false;
    }
    if (zoomResetButton) {
      zoomResetButton.disabled = true;
    }
  }

  function selectImage(index) {
    if (index < 0 || index >= images.length) {
      return;
    }
    currentIndex = index;
    mainImage.src = images[index].src;
    mainImage.alt = images[index].alt;
    mainLink.href = images[index].src;
    mainLink.setAttribute("data-gallery-index", String(index));

    for (var i = 0; i < thumbnailButtons.length; i += 1) {
      var selected = Number(thumbnailButtons[i].getAttribute("data-gallery-index")) === index;
      thumbnailButtons[i].setAttribute("aria-pressed", selected ? "true" : "false");
    }

    viewerImage.src = images[index].src;
    viewerImage.alt = images[index].alt;
    updateCounter();
    resetZoom();
  }

  function openViewer(index) {
    selectImage(index);
    previousButton.disabled = images.length < 2;
    nextButton.disabled = images.length < 2;
    dialog.showModal();
  }

  function closeViewer() {
    if (dialog.open) {
      dialog.close();
    }
  }

  function move(delta) {
    var nextIndex = (currentIndex + delta + images.length) % images.length;
    selectImage(nextIndex);
  }

  mainLink.addEventListener("click", function (event) {
    event.preventDefault();
    openViewer(Number(mainLink.getAttribute("data-gallery-index") || 0));
  });

  for (var j = 0; j < thumbnailButtons.length; j += 1) {
    thumbnailButtons[j].addEventListener("click", function () {
      selectImage(Number(this.getAttribute("data-gallery-index")));
    });
  }

  closeButton.addEventListener("click", closeViewer);
  previousButton.addEventListener("click", function () {
    move(-1);
  });
  nextButton.addEventListener("click", function () {
    move(1);
  });
  zoomInButton.addEventListener("click", function () {
    zoom = Math.min(MAX_ZOOM, zoom + ZOOM_STEP);
    updateZoom();
  });
  zoomOutButton.addEventListener("click", function () {
    zoom = Math.max(MIN_ZOOM, zoom - ZOOM_STEP);
    updateZoom();
  });
  zoomResetButton.addEventListener("click", resetZoom);

  dialog.addEventListener("keydown", function (event) {
    if (event.key === "ArrowRight" && images.length > 1) {
      event.preventDefault();
      move(1);
    } else if (event.key === "ArrowLeft" && images.length > 1) {
      event.preventDefault();
      move(-1);
    }
  });

  // Clicking the dark area around the panel closes the viewer.
  dialog.addEventListener("click", function (event) {
    if (event.target === dialog) {
      closeViewer();
    }
  });

  // Escape closes a native dialog automatically. Restore a predictable focus target.
  dialog.addEventListener("close", function () {
    resetZoom();
    mainLink.focus();
  });

  // Keep the first image selected and the thumbnail state correct at load time.
  selectImage(0);
})();
