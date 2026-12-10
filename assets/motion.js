// Dinner Cruise Goa — Anime.js v4 motion layer.
// app.js owns .rv/.tl reveals, header, menu and lightbox; this file only adds
// motion to elements app.js doesn't touch. Content is never hidden before
// this module runs, so a failed CDN load leaves the page fully visible.
import { animate, createTimeline, stagger, onScroll, splitText, utils, createSpring } from "https://cdn.jsdelivr.net/npm/animejs@4.5.0/+esm";

const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

if (!reduce) {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const spring = createSpring({ stiffness: 140, damping: 11 });

  // 1. Hero intro. The arch never fades (it holds the LCP image), it only rises.
  const arch = $(".hero-arch");
  const seal = $(".seal");
  const meta = $$(".hero-meta > div");
  const tl = createTimeline({ defaults: { ease: "outExpo", duration: 1000 } });
  if (arch) tl.add(arch, { y: [60, 0], scale: [.94, 1] }, 0);
  // .seal spins via CSS transform, so only fade it; pop the star inside instead.
  if (seal) {
    tl.add(seal, { opacity: [0, 1], duration: 600 }, 350);
    tl.add(".seal-star", { scale: [0, 1], rotate: [-180, 0], ease: spring, transformOrigin: "60px 60px" }, 450);
  }
  if (meta.length) tl.add(meta, { opacity: [0, 1], y: [24, 0], delay: stagger(70) }, 300);
  if ($(".marquee")) tl.add(".marquee", { opacity: [0, 1], duration: 800 }, 500);

  // 2. Section headings: words rise out of a clip mask when the heading scrolls in.
  $$(".head h2, .faq-side h2, .book-side h2, .ftr-big").forEach((h) => {
    const { words } = splitText(h, { words: { wrap: "clip" } });
    utils.set(words, { y: "105%" });
    animate(words, {
      y: ["105%", "0%"],
      duration: 900,
      delay: stagger(55, { start: 150 }),
      ease: "outExpo",
      autoplay: onScroll({ target: h, enter: "bottom-=8% top" }),
    });
  });

  // 3. Staggered lists (none of these are .rv, so app.js leaves them alone).
  const groups = [
    [".why-list", "li", { x: [-24, 0] }],
    [".incl", "li", { y: [30, 0] }],
    [".reel", "figure", { x: [60, 0] }],
  ];
  groups.forEach(([wrap, item, from]) => {
    $$(wrap).forEach((w) => {
      const els = $$(item, w);
      if (!els.length) return;
      utils.set(els, { opacity: 0 });
      animate(els, {
        opacity: [0, 1],
        ...from,
        duration: 800,
        delay: stagger(80),
        ease: "outQuart",
        autoplay: onScroll({ target: w, enter: "bottom-=10% top" }),
      });
    });
  });

  // 4. Springy pops for the little badges and numerals.
  $$(".ck, .incl .n").forEach((el) => {
    animate(el, {
      scale: [0, 1],
      rotate: [-25, 0],
      ease: spring,
      autoplay: onScroll({ target: el, enter: "bottom-=6% top" }),
    });
  });

  // 5. Boat photos: a slow scroll-scrubbed drift inside their arch frames.
  //    The img is pre-scaled in CSS so the drift never shows an edge.
  $$(".boat-media").forEach((m) => {
    const img = m.querySelector("img");
    if (!img) return;
    animate(img, {
      y: ["-6%", "6%"],
      scale: 1.14,
      ease: "linear",
      autoplay: onScroll({ target: m, enter: "bottom top", leave: "top bottom", sync: true }),
    });
  });
}
