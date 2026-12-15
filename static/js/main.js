/**
 * Global Vanilla JS helpers: CSRF token resolution, mobile navigation toggle, and flash alerts.
 */
(function () {
  window.HotelConcierge = window.HotelConcierge || {};

  window.HotelConcierge.getCsrfToken = function () {
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta && meta.getAttribute("content")) {
      return meta.getAttribute("content");
    }
    const cookieMatch = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return cookieMatch ? decodeURIComponent(cookieMatch[1]) : "";
  };

  window.HotelConcierge.apiRequest = async function (url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = Object.assign(
      { "Content-Type": "application/json" },
      options.headers || {}
    );
    if (method !== "GET" && method !== "HEAD") {
      headers["X-CSRFToken"] = window.HotelConcierge.getCsrfToken();
    }
    const response = await fetch(url, Object.assign({}, options, { headers }));
    const data = await response.json().catch(() => ({}));
    if (!response.ok || data.success === false) {
      throw new Error(data.error || `Request failed (${response.status})`);
    }
    return data;
  };

  document.addEventListener("DOMContentLoaded", function () {
    const toggle = document.getElementById("mobileNavToggle");
    const nav = document.getElementById("mainNav");
    if (toggle && nav) {
      toggle.addEventListener("click", function () {
        const isOpen = nav.classList.toggle("is-open");
        toggle.setAttribute("aria-expanded", String(isOpen));
      });
    }

    document.querySelectorAll(".flash-close").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const banner = btn.closest(".flash-message");
        if (banner) banner.remove();
      });
    });
  });
})();
