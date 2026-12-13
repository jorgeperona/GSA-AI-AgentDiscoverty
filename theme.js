(() => {
  const key = "agent-discovery-theme";
  const preference = window.matchMedia("(prefers-color-scheme: dark)");
  let selected = null;

  try {
    const stored = localStorage.getItem(key);
    if (stored === "light" || stored === "dark") selected = stored;
  } catch (error) {
    // The theme still works for this page when browser storage is unavailable.
  }

  function applyTheme() {
    const dark = selected ? selected === "dark" : preference.matches;
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    const toggle = document.getElementById("theme-toggle");
    if (toggle) toggle.setAttribute("aria-pressed", String(dark));
  }

  applyTheme();
  preference.addEventListener("change", () => {
    if (!selected) applyTheme();
  });

  document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("theme-toggle");
    toggle.hidden = false;
    applyTheme();
    toggle.addEventListener("click", () => {
      selected = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      try {
        localStorage.setItem(key, selected);
      } catch (error) {
        // Keep the selected theme for the current page.
      }
      applyTheme();
    });
  });
})();
