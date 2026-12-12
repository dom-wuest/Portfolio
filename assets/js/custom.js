// Bundled after the theme's main.js by layouts/partials/head.html.

// Muted looping videos (post cards and vidSingle autoplay="true") play only while
// they are on screen. With "reduce motion" they stay on their poster, and a video
// the visitor paused through its controls stays paused.
document.addEventListener("DOMContentLoaded", () => {
  const videos = [...document.querySelectorAll(".pc__media video, video[data-autoplay]")];
  if (!videos.length) return;

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  const visible = new Set("IntersectionObserver" in window ? [] : videos);

  const update = (video) => {
    if (reduce.matches || !visible.has(video) || video.dataset.userPaused) {
      if (!video.paused) {
        video.dataset.autoPaused = "1";
        // no seeking: a seek would replace the poster with the video's frame
        video.pause();
      }
    } else if (video.paused) {
      video.play().catch(() => {});
    }
  };

  videos.forEach((video) => {
    video.addEventListener("pause", () => {
      if (video.dataset.autoPaused) delete video.dataset.autoPaused;
      else video.dataset.userPaused = "1";
    });
    video.addEventListener("play", () => {
      // with controls a play is the visitor's; without, it is the autoplay attribute
      if (video.controls) delete video.dataset.userPaused;
      else update(video);
    });
  });

  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(({ target, isIntersecting }) => {
        if (isIntersecting) visible.add(target);
        else visible.delete(target);
        update(target);
      });
    }, { threshold: 0.25 });
    videos.forEach((video) => observer.observe(video));
  }

  videos.forEach(update);
  reduce.addEventListener("change", () => videos.forEach(update));
});
