(() => {
  "use strict";

  const languageButtons = [...document.querySelectorAll("[data-language]")];
  const filterButtons = [...document.querySelectorAll("[data-filter]")];
  const lineupItems = [...document.querySelectorAll(".lineup-grid > li")];
  const productChapters = [...document.querySelectorAll(".product-chapter")];
  const navLinks = [...document.querySelectorAll(".primary-nav a")];
  const pdfMenu = document.querySelector("[data-pdf-menu]");
  const pdfFiles = {
    short: { en: "STEERSMAN_Northern_Short_A6_EN", vi: "STEERSMAN_Northern_Short_A6_VI" },
    full: { en: "STEERSMAN_northern_A6", vi: "STEERSMAN_northern_A6_VI" }
  };
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
  let content;
  let language = readPreference();
  let ticking = false;

  function readPreference() {
    try {
      return localStorage.getItem("steersman-language") === "vi" ? "vi" : "en";
    } catch {
      return "en";
    }
  }

  function atPath(root, path) {
    return path.split(".").reduce((value, key) => value?.[key], root);
  }

  function localized(path) {
    const value = atPath(content, path);
    if (value && typeof value === "object" && !Array.isArray(value)) {
      return value[language] ?? value.en;
    }
    return value;
  }

  function applyLanguage(nextLanguage) {
    language = nextLanguage === "vi" ? "vi" : "en";
    document.documentElement.lang = language;
    document.documentElement.dataset.lang = language;
    // ponytail: plain links to static PDFs, not window.print()/download attr, which in-app browsers (Zalo/Messenger) ignore
    document.querySelectorAll("[data-pdf]").forEach((link) => {
      link.href = `pdf/${pdfFiles[link.dataset.pdf][language]}.pdf`;
    });
    languageButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.language === language));
    });

    if (content) {
      document.querySelectorAll("[data-i18n]").forEach((element) => {
        const value = localized(element.dataset.i18n);
        if (value != null) element.textContent = value;
      });
      document.querySelectorAll("[data-i18n-aria-label]").forEach((element) => {
        const value = localized(element.dataset.i18nAriaLabel);
        if (value != null) element.setAttribute("aria-label", value);
      });
      document.querySelectorAll("[data-i18n-alt]").forEach((element) => {
        const value = localized(element.dataset.i18nAlt);
        if (value != null) element.setAttribute("alt", value);
      });
      document.querySelectorAll(".claims").forEach((list) => {
        list.setAttribute("aria-label", language === "vi" ? "Thông tin sản phẩm" : "Product claims");
      });
    }

    try {
      localStorage.setItem("steersman-language", language);
    } catch {
      // Storage can be unavailable in strict privacy modes; the brochure still works.
    }
  }

  function setFilter(category) {
    const selected = category === "craft-beer" || category === "hard-soda" ? category : "all";
    let visible = 0;
    filterButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.filter === selected));
    });
    lineupItems.forEach((item) => {
      const show = selected === "all" || item.dataset.category === selected;
      item.hidden = !show;
      if (show) visible += 1;
    });
    document.querySelector("#filter-status").textContent = language === "vi"
      ? `Đang hiển thị ${visible} sản phẩm.`
      : `Showing ${visible} products.`;
  }

  function setActiveProduct(id) {
    document.querySelectorAll(".lineup-item[aria-current]").forEach((link) => link.removeAttribute("aria-current"));
    const link = document.querySelector(`.lineup-item[href="#${id}"]`);
    if (link) link.setAttribute("aria-current", "location");
  }

  function setActiveNav(target) {
    navLinks.forEach((link) => {
      if (link.getAttribute("href") === `#${target}`) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }

  function updateScrollEffects() {
    ticking = false;
    const root = document.documentElement;
    const scrollable = root.scrollHeight - innerHeight;
    root.style.setProperty("--scroll-progress", `${scrollable > 0 ? (scrollY / scrollable) * 100 : 0}%`);
    if (reduceMotion.matches) return;

    const hero = document.querySelector(".hero");
    if (hero && hero.getBoundingClientRect().bottom > 0) {
      hero.style.setProperty("--hero-shift", `${Math.min(scrollY * .06, 32)}px`);
    }
    const visible = document.querySelector(".product-chapter.is-in-view");
    if (visible && innerWidth > 800) {
      const rect = visible.getBoundingClientRect();
      const progress = (innerHeight * .5 - (rect.top + rect.height * .5)) / rect.height;
      visible.style.setProperty("--product-shift", `${Math.max(-18, Math.min(18, progress * 70))}px`);
    }
  }

  function requestScrollUpdate() {
    if (!ticking) {
      requestAnimationFrame(updateScrollEffects);
      ticking = true;
    }
  }

  languageButtons.forEach((button) => {
    button.addEventListener("click", () => {
      applyLanguage(button.dataset.language);
      const selectedFilter = filterButtons.find((candidate) => candidate.getAttribute("aria-pressed") === "true");
      setFilter(selectedFilter?.dataset.filter);
    });
  });

  filterButtons.forEach((button) => {
    button.addEventListener("click", () => setFilter(button.dataset.filter));
  });

  document.addEventListener("click", (event) => {
    if (pdfMenu && !pdfMenu.contains(event.target)) pdfMenu.open = false;
  });


  if ("IntersectionObserver" in window) {
    const productObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => entry.target.classList.toggle("is-in-view", entry.isIntersecting));
      const active = entries.find((entry) => entry.isIntersecting);
      if (!active) return;
      const id = active.target.id;
      setActiveProduct(id);
      setActiveNav(productChapters.indexOf(active.target) < 4 ? "craft-beer" : "hard-soda");
      requestScrollUpdate();
    }, { rootMargin: "-28% 0px -48%", threshold: 0 });
    productChapters.forEach((chapter) => productObserver.observe(chapter));

    const sectionObserver = new IntersectionObserver((entries) => {
      const active = entries.find((entry) => entry.isIntersecting);
      if (active) setActiveNav(active.target.id);
    }, { rootMargin: "-20% 0px -68%", threshold: 0 });
    document.querySelectorAll("[data-nav-section]").forEach((section) => sectionObserver.observe(section));
  }

  addEventListener("scroll", requestScrollUpdate, { passive: true });
  addEventListener("resize", requestScrollUpdate, { passive: true });
  reduceMotion.addEventListener?.("change", requestScrollUpdate);
  applyLanguage(language);
  setFilter("all");
  requestScrollUpdate();

  fetch("content.json")
    .then((response) => response.ok ? response.json() : Promise.reject())
    .then((data) => {
      content = data;
      applyLanguage(language);
      const selected = filterButtons.find((button) => button.getAttribute("aria-pressed") === "true");
      setFilter(selected?.dataset.filter);
    })
    .catch(() => {
      language = "en";
      applyLanguage("en");
      setFilter("all");
    });
})();
