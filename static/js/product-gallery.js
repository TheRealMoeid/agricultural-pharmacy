/*
 * Product image gallery and zoom viewer.
 * Enhancements: background scroll lock, swipe navigation, side arrows,
 * right-side zoom controls, and double-tap/click zoom toggle.
 *
 * Plain ES5: no framework, dependency, network request or build step.
 */
(function () {
  "use strict";

  var gallery = document.querySelector("[data-product-gallery]");
  var mainLink = document.querySelector("[data-gallery-open]");
  var mainImage = document.querySelector("[data-gallery-main-image]");
  var dialog = document.querySelector("[data-gallery-dialog]");

  if (!gallery || !mainLink || !mainImage || !dialog ||
      typeof dialog.showModal !== "function") {
    return;
  }

  var viewerImage = dialog.querySelector("[data-gallery-viewer-image]");
  // Images are draggable by default in HTML. Disable the browser's native
  // image drag-and-drop so pointer events remain available for gallery panning
  // consistently in Firefox, Chromium-based browsers, and Safari.
  var viewerImage = dialog.querySelector("[data-gallery-viewer-image]");
  if (viewerImage) {
    viewerImage.draggable = false;
    viewerImage.addEventListener("dragstart", function (event) {
      event.preventDefault();
    });
  }
  var stage = dialog.querySelector("[data-gallery-stage]");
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
  var savedScrollY = 0;
  var previousBodyStyles = null;
  var panX = 0;
  var panY = 0;
  var activePointerId = null;
  var pointerStartX = 0;
  var pointerStartY = 0;
  var pointerStartPanX = 0;
  var pointerStartPanY = 0;
  var pointerStartTime = 0;
  var pointerType = "";
  var pointerMoved = false;
  var lastTapTime = 0;
  var lastTapX = 0;
  var lastTapY = 0;
  var controlsTimer = null;
  var CONTROLS_IDLE_DELAY = 2500;

  for (var i = 0; i < thumbnailButtons.length; i += 1) {
    var thumbnail = thumbnailButtons[i];
    // Full-size URLs are server-rendered in a sibling link. Read its URL
    // property instead of copying raw data-* text into URL-valued properties.
    var sourceLink = thumbnail.parentNode.querySelector("[data-gallery-source]");
    if (!sourceLink) continue;

    images.push({
      src: sourceLink.href,
      alt: thumbnail.getAttribute("data-alt") || mainImage.alt
    });
  }

  if (!images.length) {
    images.push({ src: mainLink.href, alt: mainImage.alt });
  }

  /*
   * Keep the existing HTML intact: move the existing navigation and zoom
   * controls into the image stage and position them as overlays.
   */
  function installViewerStyles() {
    var style = document.createElement("style");
    style.type = "text/css";
    style.textContent =
      ".product-image-dialog{position:fixed;inset:0;margin:auto;width:min(96vw,72rem);" +
      "height:min(94dvh,60rem);max-width:none;max-height:94dvh;overflow:hidden;" +
      "display:none;flex-direction:column;}" +
      ".product-image-dialog[open]{display:flex;}" +
      ".product-image-stage{position:relative;min-height:0;flex:1;overflow:hidden;" +
      "overscroll-behavior:contain;touch-action:pan-y;}" +
      ".product-image-viewer-image{max-width:100%;max-height:100%;width:auto;height:auto;" +
      "object-fit:contain;transform-origin:center center;will-change:transform;" +
      "transition:transform 150ms ease;user-select:none;-webkit-user-drag:none;" +
      "touch-action:none;cursor:zoom-in;}" +
      ".product-image-viewer-image.is-zoomed{cursor:grab;}" +
      ".product-image-viewer-image.is-dragging{cursor:grabbing;transition:none;}" +
      ".product-gallery-nav-overlay,.product-gallery-zoom-overlay{position:absolute;" +
      "z-index:3;display:flex;align-items:center;justify-content:center;gap:.5rem;}" +
      ".product-gallery-nav-overlay{inset-block:0;inset-inline:0;pointer-events:none;" +
      "justify-content:space-between;padding-inline:.5rem;}" +
      ".product-gallery-nav-overlay button{pointer-events:auto;min-width:2.75rem;" +
      "min-height:2.75rem;border-radius:.75rem;background:rgb(0 0 0 / 55%);" +
      "border:1px solid rgb(255 255 255 / 35%);color:white;font-size:1.5rem;}" +
      ".product-gallery-zoom-overlay{inset-inline-end:.75rem;inset-block-end:.75rem;" +
      "flex-direction:column;padding:.35rem;border-radius:.8rem;" +
      "background:rgb(0 0 0 / 55%);}" +
      ".product-gallery-nav-overlay,.product-gallery-zoom-overlay{" +
      "opacity:1;visibility:visible;transition:opacity 250ms ease,visibility 0s linear;}" +
      ".product-image-dialog.is-controls-hidden .product-gallery-nav-overlay," +
      ".product-image-dialog.is-controls-hidden .product-gallery-zoom-overlay{" +
      "opacity:0;visibility:hidden;pointer-events:none;" +
      "transition:opacity 250ms ease,visibility 0s linear 250ms;}" +
      ".product-image-dialog.is-controls-hidden .product-gallery-nav-overlay:focus-within," +
      ".product-image-dialog.is-controls-hidden .product-gallery-zoom-overlay:focus-within{" +
      "opacity:1;visibility:visible;pointer-events:auto;transition-delay:0s;}" +
      ".product-image-dialog.is-controls-hidden .product-image-stage," +
      ".product-image-dialog.is-controls-hidden .product-image-viewer-image{" +
      "cursor:none!important;}" +
      ".product-gallery-zoom-overlay button{min-width:2.75rem;min-height:2.75rem;" +
      "border-radius:.65rem;border:1px solid rgb(255 255 255 / 35%);color:white;" +
      "background:transparent;font-size:1.2rem;}" +
      ".product-gallery-nav-overlay button:disabled,.product-gallery-zoom-overlay button:disabled{" +
      "opacity:.4;}" +
      ".product-image-dialog [data-gallery-close]{flex:none;}" +
      "@media(max-width:767px){.product-image-dialog{width:100vw;height:100dvh;" +
      "max-height:100dvh;border-radius:0!important;}.product-image-stage{touch-action:pan-y;}" +
      ".product-gallery-nav-overlay{padding-inline:.25rem;}" +
      ".product-gallery-nav-overlay button{min-width:2.5rem;min-height:2.5rem;}" +
      ".product-gallery-zoom-overlay{inset-inline-end:.5rem;inset-block-end:.5rem;}}" +
      "@media(prefers-reduced-motion:reduce){.product-image-viewer-image," +
      ".product-gallery-nav-overlay,.product-gallery-zoom-overlay{transition:none;}}";
    document.head.appendChild(style);

    if (stage && previousButton && nextButton && zoomInButton &&
        zoomOutButton && zoomResetButton) {
      var nav = document.createElement("div");
      nav.className = "product-gallery-nav-overlay";
      nav.setAttribute("aria-label", "Image navigation");
      nav.appendChild(previousButton);
      nav.appendChild(nextButton);

      var zoomControls = document.createElement("div");
      zoomControls.className = "product-gallery-zoom-overlay";
      zoomControls.setAttribute("aria-label", "Image zoom controls");
      zoomControls.appendChild(zoomInButton);
      zoomControls.appendChild(zoomResetButton);
      zoomControls.appendChild(zoomOutButton);

      stage.appendChild(nav);
      stage.appendChild(zoomControls);

      previousButton.textContent = "‹";
      nextButton.textContent = "›";
      previousButton.setAttribute("aria-label", "Previous image");
      nextButton.setAttribute("aria-label", "Next image");

      // Keep controls visible while the pointer is over them or keyboard focus is inside.
      nav.addEventListener("pointerenter", function (event) {
        if (event.pointerType === "mouse" || event.pointerType === "pen") {
          clearControlsTimer();
          dialog.classList.remove("is-controls-hidden");
        }
      });
      nav.addEventListener("pointerleave", scheduleControlsHide);
      zoomControls.addEventListener("pointerenter", function (event) {
        if (event.pointerType === "mouse" || event.pointerType === "pen") {
          clearControlsTimer();
          dialog.classList.remove("is-controls-hidden");
        }
      });
      zoomControls.addEventListener("pointerleave", scheduleControlsHide);
      nav.addEventListener("focusin", function () {
        clearControlsTimer();
        dialog.classList.remove("is-controls-hidden");
      });
      nav.addEventListener("focusout", scheduleControlsHide);
      zoomControls.addEventListener("focusin", function () {
        clearControlsTimer();
        dialog.classList.remove("is-controls-hidden");
      });
      zoomControls.addEventListener("focusout", scheduleControlsHide);
    }
  }

  function clearControlsTimer() {
    if (controlsTimer !== null) {
      window.clearTimeout(controlsTimer);
      controlsTimer = null;
    }
  }

  function controlsHaveFocus() {
    var active = document.activeElement;
    var nav = dialog.querySelector(".product-gallery-nav-overlay");
    var zoomControls = dialog.querySelector(".product-gallery-zoom-overlay");
    return !!((nav && nav.contains(active)) || (zoomControls && zoomControls.contains(active)));
  }

  function controlsAreHovered() {
    var nav = dialog.querySelector(".product-gallery-nav-overlay");
    var zoomControls = dialog.querySelector(".product-gallery-zoom-overlay");
    // The navigation wrapper spans the whole image stage; test its buttons,
    // not the wrapper itself, or hovering the photograph would keep it visible.
    return !!((nav && nav.querySelector && nav.querySelector("button:hover")) ||
      (zoomControls && zoomControls.matches && zoomControls.matches(":hover")));
  }

  function scheduleControlsHide() {
    clearControlsTimer();
    if (!dialog.open || controlsHaveFocus() || controlsAreHovered()) return;

    controlsTimer = window.setTimeout(function () {
      controlsTimer = null;
      if (!dialog.open || controlsHaveFocus() || controlsAreHovered()) return;
      dialog.classList.add("is-controls-hidden");
    }, CONTROLS_IDLE_DELAY);
  }

  function showControls() {
    dialog.classList.remove("is-controls-hidden");
    scheduleControlsHide();
  }

  function lockBackgroundScroll() {
    if (previousBodyStyles) return;
    savedScrollY = window.pageYOffset || document.documentElement.scrollTop || 0;
    previousBodyStyles = {
      position: document.body.style.position,
      top: document.body.style.top,
      left: document.body.style.left,
      right: document.body.style.right,
      width: document.body.style.width,
      overflow: document.body.style.overflow
    };
    document.body.style.position = "fixed";
    document.body.style.top = "-" + savedScrollY + "px";
    document.body.style.left = "0";
    document.body.style.right = "0";
    document.body.style.width = "100%";
    document.body.style.overflow = "hidden";
  }

  function unlockBackgroundScroll() {
    if (!previousBodyStyles) return;
    document.body.style.position = previousBodyStyles.position;
    document.body.style.top = previousBodyStyles.top;
    document.body.style.left = previousBodyStyles.left;
    document.body.style.right = previousBodyStyles.right;
    document.body.style.width = previousBodyStyles.width;
    document.body.style.overflow = previousBodyStyles.overflow;
    previousBodyStyles = null;
    window.scrollTo(0, savedScrollY);
  }

  function updateCounter() {
    if (counter) counter.textContent = String(currentIndex + 1) + " / " + String(images.length);
  }

  function clampPan() {
    if (!viewerImage || !stage) {
      panX = 0;
      panY = 0;
      return;
    }

    /*
     * Keep the scaled image covering the stage. The image is centered at 1x,
     * so its maximum travel in either direction is half its excess size.
     */
    var maxX = Math.max(0, (viewerImage.offsetWidth * zoom - stage.clientWidth) / 2);
    var maxY = Math.max(0, (viewerImage.offsetHeight * zoom - stage.clientHeight) / 2);
    panX = Math.max(-maxX, Math.min(maxX, panX));
    panY = Math.max(-maxY, Math.min(maxY, panY));
  }

  function renderTransform() {
    clampPan();
    viewerImage.style.transform = "translate3d(" + panX + "px, " + panY + "px, 0) scale(" + zoom + ")";
    if (zoom > MIN_ZOOM) viewerImage.classList.add("is-zoomed");
    else viewerImage.classList.remove("is-zoomed");
    zoomOutButton.disabled = zoom <= MIN_ZOOM;
    zoomInButton.disabled = zoom >= MAX_ZOOM;
    zoomResetButton.disabled = zoom === MIN_ZOOM;
  }

  function setZoom(nextZoom, anchorX, anchorY) {
    var stageRect = stage.getBoundingClientRect();
    var relativeX = typeof anchorX === "number" ? anchorX - (stageRect.left + stageRect.width / 2) : 0;
    var relativeY = typeof anchorY === "number" ? anchorY - (stageRect.top + stageRect.height / 2) : 0;

    if (zoom > 0 && nextZoom !== zoom && typeof anchorX === "number" && typeof anchorY === "number") {
      panX = relativeX - ((relativeX - panX) / zoom) * nextZoom;
      panY = relativeY - ((relativeY - panY) / zoom) * nextZoom;
    }

    zoom = Math.max(MIN_ZOOM, Math.min(MAX_ZOOM, nextZoom));
    if (zoom === MIN_ZOOM) {
      panX = 0;
      panY = 0;
    }
    renderTransform();
  }

  function resetZoom() {
    zoom = 1;
    panX = 0;
    panY = 0;
    if (viewerImage) {
      viewerImage.classList.remove("is-dragging");
      viewerImage.classList.remove("is-zoomed");
      viewerImage.style.transform = "translate3d(0, 0, 0) scale(1)";
    }
    if (zoomOutButton) zoomOutButton.disabled = true;
    if (zoomInButton) zoomInButton.disabled = false;
    if (zoomResetButton) zoomResetButton.disabled = true;
    if (stage) {
      stage.scrollLeft = 0;
      stage.scrollTop = 0;
    }
  }

  function selectImage(index) {
    if (index < 0 || index >= images.length) return;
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
    previousButton.disabled = images.length < 2;
    nextButton.disabled = images.length < 2;
  }

  function openViewer(index) {
    selectImage(index);
    dialog.showModal();
    lockBackgroundScroll();
    showControls();
  }

  function closeViewer() {
    if (dialog.open) dialog.close();
  }

  function move(delta) {
    if (images.length < 2) return;
    var nextIndex = (currentIndex + delta + images.length) % images.length;
    selectImage(nextIndex);
  }

  function toggleZoom(anchorX, anchorY) {
    if (zoom === MIN_ZOOM) {
      setZoom(2, anchorX, anchorY);
    } else {
      setZoom(MIN_ZOOM);
    }
  }

  installViewerStyles();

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
  previousButton.addEventListener("click", function () { move(-1); });
  nextButton.addEventListener("click", function () { move(1); });

  zoomInButton.addEventListener("click", function () {
    zoom = Math.min(MAX_ZOOM, zoom + ZOOM_STEP);
    renderTransform();
  });
  zoomOutButton.addEventListener("click", function () {
    zoom = Math.max(MIN_ZOOM, zoom - ZOOM_STEP);
    renderTransform();
  });
  zoomResetButton.addEventListener("click", resetZoom);

  dialog.addEventListener("pointermove", function (event) {
    if (event.pointerType === "mouse" || event.pointerType === "pen" || activePointerId !== null) {
      showControls();
    }
  });

  dialog.addEventListener("pointerdown", function () {
    showControls();
  });

  dialog.addEventListener("keydown", function (event) {
    showControls();
    if (event.key === "ArrowRight" && images.length > 1) {
      event.preventDefault();
      move(1);
    } else if (event.key === "ArrowLeft" && images.length > 1) {
      event.preventDefault();
      move(-1);
    }
  });

  /*
   * A single pointer handles both mobile swipe navigation and image panning.
   * At 1x, a horizontal touch gesture changes images. Above 1x, dragging
   * moves the enlarged image instead. Mouse dragging works the same way.
   */
  function finishPointer(event, cancelled) {
    if (activePointerId === null || event.pointerId !== activePointerId) return;

    var dx = event.clientX - pointerStartX;
    var dy = event.clientY - pointerStartY;
    var elapsed = new Date().getTime() - pointerStartTime;
    var wasMoved = pointerMoved;
    var wasTouch = pointerType === "touch";

    activePointerId = null;
    viewerImage.classList.remove("is-dragging");

    if (cancelled) return;

    if (zoom <= MIN_ZOOM && wasTouch && wasMoved && elapsed < 700 &&
        Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.25) {
      if (dx < 0) move(1);
      else move(-1);
      return;
    }

    if (wasMoved) return;

    var now = new Date().getTime();
    if (now - lastTapTime < 320 &&
        Math.abs(event.clientX - lastTapX) < 28 &&
        Math.abs(event.clientY - lastTapY) < 28) {
      toggleZoom(event.clientX, event.clientY);
      lastTapTime = 0;
    } else {
      lastTapTime = now;
      lastTapX = event.clientX;
      lastTapY = event.clientY;
    }
  }

  viewerImage.addEventListener("pointerdown", function (event) {
    if (event.pointerType === "mouse" && event.button !== 0) return;
    if (activePointerId !== null) return;

    activePointerId = event.pointerId;
    pointerStartX = event.clientX;
    pointerStartY = event.clientY;
    pointerStartPanX = panX;
    pointerStartPanY = panY;
    pointerStartTime = new Date().getTime();
    pointerType = event.pointerType || "";
    pointerMoved = false;

    if (typeof viewerImage.setPointerCapture === "function") {
      viewerImage.setPointerCapture(event.pointerId);
    }
  });

  viewerImage.addEventListener("pointermove", function (event) {
    if (activePointerId === null || event.pointerId !== activePointerId) return;

    var dx = event.clientX - pointerStartX;
    var dy = event.clientY - pointerStartY;
    if (Math.abs(dx) > 3 || Math.abs(dy) > 3) {
      pointerMoved = true;
      if (zoom > MIN_ZOOM) {
        viewerImage.classList.add("is-dragging");
        panX = pointerStartPanX + dx;
        panY = pointerStartPanY + dy;
        renderTransform();
        if (event.cancelable) event.preventDefault();
      }
    }
  });

  viewerImage.addEventListener("pointerup", function (event) {
    finishPointer(event, false);
  });
  viewerImage.addEventListener("pointercancel", function (event) {
    finishPointer(event, true);
  });
  viewerImage.addEventListener("lostpointercapture", function (event) {
    finishPointer(event, true);
  });

  window.addEventListener("resize", function () {
    if (dialog.open && zoom > MIN_ZOOM) renderTransform();
  });

  dialog.addEventListener("click", function (event) {
    if (event.target === dialog) closeViewer();
  });

  dialog.addEventListener("close", function () {
    clearControlsTimer();
    dialog.classList.remove("is-controls-hidden");
    unlockBackgroundScroll();
    resetZoom();
    mainLink.focus();
  });

  selectImage(0);
})();
