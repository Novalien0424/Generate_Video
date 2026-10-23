/* Runtime helpers used while a chapter builds its one paused timeline (after fonts load). */
window.Film = {
  /* Keep the newest Copilot message in view. Heights are measured in the final layout
     (streamed text shown, thinking rows hidden), then restored, so seeking stays deterministic. */
  scroll(tl, sel, steps) {
    const sc = document.querySelector(sel);
    if (!sc) return;
    const thinks = sc.querySelectorAll(".think"), txts = sc.querySelectorAll(".txt");
    thinks.forEach((e) => (e.dataset.d = e.style.display, e.style.display = "none"));
    txts.forEach((e) => (e.dataset.d = e.style.display, e.style.display = "block"));
    const viewport = sc.parentElement.clientHeight;
    const bottoms = steps.map(([t, msel]) => {
      const m = document.querySelector(msel);
      return m ? m.offsetTop + m.offsetHeight + 28 : 0;
    });
    thinks.forEach((e) => (e.style.display = e.dataset.d));
    txts.forEach((e) => (e.style.display = e.dataset.d));
    let cur = 0;
    steps.forEach(([t], i) => {
      const target = Math.min(0, viewport - bottoms[i]);
      if (target < cur - 2) {
        tl.to(sc, { y: target, duration: 0.55, ease: "power2.inOut" }, Math.max(0, t - 0.05));
        cur = target;
      }
    });
  },
};
