/* ============================================================================
   PEON theme extras — Konami code easter egg.

   ↑ ↑ ↓ ↓ ← → ← → B A  summons a random peon quote, Zug zug! style.
   Quotes mirror the bot's own reference/<language>/quotes.json set.

   Document-level listener: survives instant-navigation page swaps.
   ========================================================================== */
(function () {
  "use strict";

  var QUOTES = [
    "Zug zug!",
    "Work, work.",
    "My life for the Horde!",
    "Lok'tar!",
    "Swobu!",
    "Ready to work.",
    "Off I go then...",
    "Me busy. Leave me alone!!",
    "Something need doing?",
    "Yes?"
  ];

  var SEQUENCE = [
    "ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown",
    "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight",
    "b", "a"
  ];

  var pos = 0;
  var toastTimer = null;
  var fadeTimer = null;

  function showToast(text) {
    var old = document.querySelector(".peon-toast");
    if (old) old.remove();
    if (toastTimer) clearTimeout(toastTimer);
    if (fadeTimer) clearTimeout(fadeTimer);

    var toast = document.createElement("div");
    toast.className = "peon-toast";
    toast.setAttribute("role", "status");
    toast.textContent = "\u201C" + text + "\u201D \u2014 Zug zug!";
    document.body.appendChild(toast);

    toastTimer = setTimeout(function () {
      toast.style.transition = "opacity 0.4s ease";
      toast.style.opacity = "0";
      fadeTimer = setTimeout(function () { toast.remove(); }, 420);
    }, 2600);
  }

  document.addEventListener("keydown", function (event) {
    if (event.metaKey || event.ctrlKey || event.altKey) { pos = 0; return; }
    var key = event.key.length === 1 ? event.key.toLowerCase() : event.key;
    if (key === SEQUENCE[pos]) {
      pos += 1;
      if (pos === SEQUENCE.length) {
        pos = 0;
        showToast(QUOTES[Math.floor(Math.random() * QUOTES.length)]);
      }
    } else {
      pos = key === SEQUENCE[0] ? 1 : 0;
    }
  });
})();
