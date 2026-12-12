// Bundled after the theme's main.js by layouts/partials/head.html.

// Post-card videos autoplay muted; with "reduce motion" they stay on their poster.
document.addEventListener("DOMContentLoaded", () => {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  const apply = () => {
    document.querySelectorAll(".pc__media video").forEach((video) => {
      if (reduce.matches) {
        // no seeking: a seek would replace the poster with the video's frame
        video.pause();
      } else if (video.paused) {
        video.play().catch(() => {});
      }
    });
  };
  apply();
  reduce.addEventListener("change", apply);
});
