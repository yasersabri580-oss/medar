/* Shared theme controller: run before CSS to avoid a flash of the wrong theme. */
(() => {
  'use strict';
  const root = document.documentElement;
  const key = 'medar-theme';
  const system = window.matchMedia('(prefers-color-scheme: dark)');
  const valid = value => value === 'light' || value === 'dark';
  let preference = null;
  try { const saved = localStorage.getItem(key); if (valid(saved)) preference = saved; } catch {}
  let button = null;
  const apply = () => {
    const theme = preference || (system.matches ? 'dark' : 'light');
    root.dataset.theme = theme;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = theme === 'dark' ? '#101923' : '#f3f5f7';
    if (button) button.setAttribute('aria-pressed', String(theme === 'dark'));
  };
  apply();
  document.addEventListener('DOMContentLoaded', () => {
    button = document.querySelector('.theme-toggle');
    apply();
    if (!button) return;
    button.hidden = false;
    button.addEventListener('click', () => {
      preference = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, preference); } catch {}
      apply();
    });
  });
  const onSystemChange = () => { if (!preference) apply(); };
  if (system.addEventListener) system.addEventListener('change', onSystemChange);
  else if (system.addListener) system.addListener(onSystemChange);
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) {
      preference = valid(event.newValue) ? event.newValue : null;
      apply();
    }
  });
})();
