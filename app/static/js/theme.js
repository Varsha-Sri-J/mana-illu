/* ==========================================================================
   Theme Toggle, Mobile Sidebar Drawer & Phase 2+ Toast Handler
   ========================================================================== */

(function () {
  const THEME_STORAGE_KEY = "mana-illu-theme";
  const root = document.documentElement;

  const themeToggle = document.getElementById("themeToggle");
  const mobileThemeBtn = document.getElementById("mobileThemeBtn");
  const themeLabel = document.getElementById("themeLabel");

  const sidebar = document.getElementById("sidebar");
  const backdrop = document.getElementById("sidebarBackdrop");
  const mobileMenuBtn = document.getElementById("mobileMenuBtn");

  const toastEl = document.getElementById("appToast");
  let toastTimer = null;

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(THEME_STORAGE_KEY, theme);
    } catch (err) {
      // Ignore storage errors in private browsing
    }
    if (themeLabel) {
      themeLabel.textContent = theme === "dark" ? "Evening Dark" : "Warm Light";
    }
    const metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute("content", theme === "dark" ? "#191411" : "#f7f1e8");
    }
  }

  function toggleTheme() {
    const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
    applyTheme(current === "dark" ? "light" : "dark");
  }

  // Sync label on initial load
  const initialTheme = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  applyTheme(initialTheme);

  if (themeToggle) {
    themeToggle.addEventListener("click", toggleTheme);
  }
  if (mobileThemeBtn) {
    mobileThemeBtn.addEventListener("click", toggleTheme);
  }

  // Mobile sidebar drawer
  function setMenuOpen(isOpen) {
    if (!sidebar || !backdrop || !mobileMenuBtn) return;
    sidebar.classList.toggle("is-open", isOpen);
    backdrop.classList.toggle("is-open", isOpen);
    mobileMenuBtn.setAttribute("aria-expanded", String(isOpen));
  }

  if (mobileMenuBtn) {
    mobileMenuBtn.addEventListener("click", function () {
      const isOpen = sidebar.classList.contains("is-open");
      setMenuOpen(!isOpen);
    });
  }

  if (backdrop) {
    backdrop.addEventListener("click", function () {
      setMenuOpen(false);
    });
  }

  // Gentle notice for Phase 2+ sidebar placeholders
  function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      toastEl.classList.remove("is-visible");
    }, 2800);
  }

  document.querySelectorAll(".js-coming-soon").forEach(function (btn) {
    btn.addEventListener("click", function () {
      const feature = btn.getAttribute("data-feature") || "This module";
      showToast(feature + " is planned for Phase 2+.");
      setMenuOpen(false);
    });
  });
})();
