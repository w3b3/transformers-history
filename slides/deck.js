(() => {
  const SLIDE_W = 1280;
  const SLIDE_H = 720;

  const slides = Array.from(document.querySelectorAll(".slide"));
  const counterEl = document.getElementById("slide-counter");
  const prevBtn = document.getElementById("btn-prev");
  const nextBtn = document.getElementById("btn-next");
  const overviewBtn = document.getElementById("btn-overview");
  const printBtn = document.getElementById("btn-print");

  if (!slides.length) return;

  let currentIndex = 0;

  function updateScale() {
    if (document.body.classList.contains("is-overview")) return;
    const scale = Math.min(window.innerWidth / SLIDE_W, window.innerHeight / SLIDE_H);
    document.documentElement.style.setProperty("--slide-scale", String(scale));
  }

  function formatNumber(n) {
    return String(n).padStart(2, "0");
  }

  function parseHash() {
    const match = window.location.hash.match(/^#slide-(\d+)$/);
    if (!match) return 0;
    const idx = parseInt(match[1], 10) - 1;
    return Math.max(0, Math.min(slides.length - 1, idx));
  }

  function goTo(index, { updateHash = true } = {}) {
    currentIndex = Math.max(0, Math.min(slides.length - 1, index));

    slides.forEach((slide, i) => {
      const active = i === currentIndex;
      slide.classList.toggle("is-active", active);
      slide.setAttribute("aria-hidden", String(!active));
    });

    if (counterEl) {
      counterEl.textContent = `${formatNumber(currentIndex + 1)} / ${formatNumber(slides.length)}`;
    }
    if (prevBtn) prevBtn.disabled = currentIndex === 0;
    if (nextBtn) nextBtn.disabled = currentIndex === slides.length - 1;

    if (updateHash) {
      const targetHash = `#slide-${formatNumber(currentIndex + 1)}`;
      if (window.location.hash !== targetHash) {
        history.replaceState(null, "", targetHash);
      }
    }
  }

  function toggleOverview(force) {
    const nextState = typeof force === "boolean"
      ? force
      : !document.body.classList.contains("is-overview");
    document.body.classList.toggle("is-overview", nextState);
    if (overviewBtn) {
      overviewBtn.setAttribute("aria-pressed", String(nextState));
    }
    if (!nextState) {
      updateScale();
    }
  }

  prevBtn?.addEventListener("click", () => goTo(currentIndex - 1));
  nextBtn?.addEventListener("click", () => goTo(currentIndex + 1));
  overviewBtn?.addEventListener("click", () => toggleOverview());
  printBtn?.addEventListener("click", () => {
    toggleOverview(false);
    window.print();
  });

  slides.forEach((slide, i) => {
    slide.addEventListener("click", () => {
      if (document.body.classList.contains("is-overview")) {
        goTo(i);
        toggleOverview(false);
      }
    });
  });

  document.addEventListener("keydown", (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey) return;

    switch (event.key) {
      case "ArrowRight":
      case "PageDown":
      case " ":
        event.preventDefault();
        goTo(currentIndex + 1);
        break;
      case "ArrowLeft":
      case "PageUp":
        event.preventDefault();
        goTo(currentIndex - 1);
        break;
      case "Home":
        event.preventDefault();
        goTo(0);
        break;
      case "End":
        event.preventDefault();
        goTo(slides.length - 1);
        break;
      case "o":
      case "O":
        event.preventDefault();
        toggleOverview();
        break;
      case "Escape":
        if (document.body.classList.contains("is-overview")) {
          event.preventDefault();
          toggleOverview(false);
        }
        break;
      default:
        break;
    }
  });

  window.addEventListener("hashchange", () => {
    goTo(parseHash(), { updateHash: false });
  });

  window.addEventListener("resize", updateScale);

  updateScale();
  goTo(parseHash(), { updateHash: !window.location.hash });
  requestAnimationFrame(() => {
    document.querySelector(".deck")?.classList.add("is-ready");
  });
})();
