(function () {
  "use strict";

  const LOGIN_STORAGE_KEY = "loggedInUser";
  const DEMO_EMAIL = "demo@example.com";
  const DEMO_PASSWORD = "Demo1234!";
  const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  function isLoggedIn() {
    return Boolean(localStorage.getItem(LOGIN_STORAGE_KEY));
  }

  function protectPage() {
    if (document.body.dataset.protected === "true" && !isLoggedIn()) {
      window.location.replace("login.html");
      return;
    }

    const email = localStorage.getItem(LOGIN_STORAGE_KEY) || "";
    document.querySelectorAll("[data-user-email]").forEach(function (element) {
      element.textContent = email;
    });
    document.querySelectorAll("[data-welcome-email]").forEach(function (element) {
      element.textContent = email;
    });
  }

  function setupLoginForm() {
    const form = document.querySelector("#login-form");
    if (!form) {
      return;
    }

    const errorMessage = document.querySelector("#login-error");

    form.addEventListener("submit", function (event) {
      event.preventDefault();

      const email = form.elements.email.value.trim();
      const password = form.elements.password.value;

      if (EMAIL_PATTERN.test(email) && password.length >= 8 && email === DEMO_EMAIL && password === DEMO_PASSWORD) {
        // Demo-only login. Do not use in production.
        localStorage.setItem(LOGIN_STORAGE_KEY, email);
        window.location.href = "index.html";
        return;
      }

      errorMessage.hidden = false;
    });
  }

  function setupLogoutButtons() {
    document.querySelectorAll("[data-logout]").forEach(function (button) {
      button.addEventListener("click", function () {
        localStorage.removeItem(LOGIN_STORAGE_KEY);
        window.location.href = "login.html";
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    protectPage();
    setupLoginForm();
    setupLogoutButtons();
  });
}());
