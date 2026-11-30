(function () {
  "use strict";

  function initializeChatPlaceholder() {
    const placeholder = document.querySelector("#chat-placeholder");
    if (placeholder) {
      placeholder.setAttribute("aria-live", "polite");
    }
  }

  document.addEventListener("DOMContentLoaded", initializeChatPlaceholder);
}());
