/* A small, dismissible Jobora promotion. No analytics, pixels, or external dependencies. */
(function () {
  "use strict";

  if (window.__joboraAdInitialized) return;
  window.__joboraAdInitialized = true;

  var SEEN_KEY = "augakJoboraAdSeenV1";
  var joboraUrl = "https://tryjobora.com/";
  var styleLink = document.createElement("link");
  styleLink.rel = "stylesheet";
  styleLink.href = new URL("jobora-ad.css?v=20261218a", document.currentScript.src).href;

  function hasSeenAd() {
    try { return window.localStorage.getItem(SEEN_KEY) === "1"; }
    catch (_) {
      try { return window.sessionStorage.getItem(SEEN_KEY) === "1"; }
      catch (__) { return window.__joboraAdSeenInMemory === true; }
    }
  }

  function rememberAd() {
    try { window.localStorage.setItem(SEEN_KEY, "1"); }
    catch (_) {
      try { window.sessionStorage.setItem(SEEN_KEY, "1"); }
      catch (__) { window.__joboraAdSeenInMemory = true; }
    }
  }

  function makeCloseButton() {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "jobora-ad-close";
    button.setAttribute("aria-label", "Close Jobora promotion");
    button.textContent = "×";
    return button;
  }

  function makeCallToAction() {
    var link = document.createElement("a");
    link.className = "jobora-ad-cta";
    link.href = joboraUrl;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "Explore jobs on Jobora";
    return link;
  }

  function makeSlide() {
    var panel = document.createElement("section");
    panel.id = "jobora-ad-slide";
    panel.setAttribute("role", "region");
    panel.setAttribute("aria-label", "Jobora job search");
    panel.setAttribute("aria-labelledby", "jobora-ad-slide-title");
    panel.appendChild(makeCloseButton());
    var eyebrow = document.createElement("p");
    eyebrow.className = "jobora-ad-eyebrow";
    eyebrow.textContent = "Built for the job hunt";
    panel.appendChild(eyebrow);
    var title = document.createElement("h2");
    title.id = "jobora-ad-slide-title";
    title.textContent = "Find your next opportunity";
    panel.appendChild(title);
    var copy = document.createElement("p");
    copy.textContent = "Jobora brings job openings together on a global map. Explore what’s out there.";
    panel.appendChild(copy);
    panel.appendChild(makeCallToAction());
    return panel;
  }

  function showSlide() {
    if (hasSeenAd() || document.getElementById("jobora-ad-slide") || document.getElementById("jobora-ad-overlay")) return;
    rememberAd();
    var panel = makeSlide();
    document.body.appendChild(panel);
    panel.querySelector(".jobora-ad-close").addEventListener("click", function () {
      panel.remove();
    });
    window.requestAnimationFrame(function () {
      window.requestAnimationFrame(function () { panel.classList.add("is-visible"); });
    });
  }

  function lockPageScroll() {
    var body = document.body;
    var y = window.scrollY || window.pageYOffset || 0;
    var properties = ["position", "top", "left", "right", "width", "overflow"];
    var previous = {};
    properties.forEach(function (name) {
      previous[name] = {
        value: body.style.getPropertyValue(name),
        priority: body.style.getPropertyPriority(name)
      };
    });
    body.style.setProperty("position", "fixed");
    body.style.setProperty("top", -y + "px");
    body.style.setProperty("left", "0");
    body.style.setProperty("right", "0");
    body.style.setProperty("width", "100%");
    body.style.setProperty("overflow", "hidden");
    return function () {
      properties.forEach(function (name) {
        if (previous[name].value) body.style.setProperty(name, previous[name].value, previous[name].priority);
        else body.style.removeProperty(name);
      });
      window.scrollTo(0, y);
    };
  }

  function showArticleOverlay() {
    if (hasSeenAd() || document.getElementById("jobora-ad-overlay")) return;
    rememberAd();
    var previousFocus = document.activeElement;
    var unlockScroll = lockPageScroll();
    var overlay = document.createElement("div");
    overlay.id = "jobora-ad-overlay";
    overlay.setAttribute("role", "dialog");
    overlay.setAttribute("aria-modal", "true");
    overlay.setAttribute("aria-labelledby", "jobora-ad-overlay-title");
    overlay.setAttribute("aria-describedby", "jobora-ad-overlay-description");

    var card = document.createElement("div");
    card.className = "jobora-ad-card";
    var close = makeCloseButton();
    card.appendChild(close);
    var mark = document.createElement("span");
    mark.className = "jobora-ad-mark";
    mark.textContent = "JOBORA";
    card.appendChild(mark);
    var eyebrow = document.createElement("p");
    eyebrow.className = "jobora-ad-eyebrow";
    eyebrow.textContent = "Your next opportunity could be out there";
    card.appendChild(eyebrow);
    var title = document.createElement("h2");
    title.id = "jobora-ad-overlay-title";
    title.textContent = "Explore jobs on a global map";
    card.appendChild(title);
    var copy = document.createElement("p");
    copy.id = "jobora-ad-overlay-description";
    copy.textContent = "Jobora helps you discover job openings around the world. Take a look and see where your next move might be.";
    card.appendChild(copy);
    card.appendChild(makeCallToAction());
    overlay.appendChild(card);
    document.body.appendChild(overlay);

    var closed = false;
    function closeOverlay() {
      if (closed) return;
      closed = true;
      document.removeEventListener("keydown", onKeyDown);
      overlay.remove();
      unlockScroll();
      if (previousFocus && typeof previousFocus.focus === "function" && document.contains(previousFocus)) {
        previousFocus.focus({ preventScroll: true });
      }
    }
    function onKeyDown(event) {
      if (event.key === "Escape") {
        event.preventDefault();
        closeOverlay();
      }
    }
    close.addEventListener("click", closeOverlay);
    document.addEventListener("keydown", onKeyDown);
    window.requestAnimationFrame(function () {
      overlay.classList.add("is-visible");
      close.focus({ preventScroll: true });
    });
  }

  var delayTimer = null;
  function startDelay() {
    if (delayTimer !== null || hasSeenAd()) return;
    delayTimer = window.setTimeout(function () {
      delayTimer = null;
      if (document.hidden) {
        document.addEventListener("visibilitychange", function onVisible() {
          if (!document.hidden) {
            document.removeEventListener("visibilitychange", onVisible);
            showSlide();
          }
        });
      } else showSlide();
    }, 40000);
  }

  function initializeAd() {
    var isArticle = window.location.pathname.indexOf("/posts/") !== -1 && /\.html$/.test(window.location.pathname) && !!document.querySelector("article");
    if (isArticle) {
      showArticleOverlay();
      return;
    }
    if (document.readyState === "complete") startDelay();
    else window.addEventListener("load", startDelay, { once: true });
  }

  if (hasSeenAd()) return;
  styleLink.onload = initializeAd;
  styleLink.onerror = function () {};
  document.head.appendChild(styleLink);
})();
