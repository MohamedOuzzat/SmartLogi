"use client";

export function ThemeToggle() {
  function toggle() {
    const d = document.documentElement;
    const dark = d.dataset.theme ? d.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    d.dataset.theme = dark ? "light" : "dark";
    localStorage.setItem("theme", d.dataset.theme);
  }
  return (
    <button type="button" className="btn ghost sm theme-toggle" onClick={toggle} aria-label="Changer de thème (clair ou sombre)">
      <span className="to-dark">☾ Sombre</span><span className="to-light">☀ Clair</span>
    </button>
  );
}
