import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { qs, isRM, mq } from "./lib.js";
import { initSmooth, scrollToTop } from "./smooth.js";
import { initHeader } from "./header.js";
// import { initCursor } from './cursor.js';
import { initTransitions, arrival } from "./transition.js";
import { preloader } from "./preloader.js";
import { initQuote } from "./quote.js";
import { initReveals } from "./reveal.js";
import { store } from "./store.js";

window.__nlu = true; // boot flag read by the head failsafe
gsap.registerPlugin(ScrollTrigger);
ScrollTrigger.config({ ignoreMobileResize: true });
if ("scrollRestoration" in history) history.scrollRestoration = "manual";

const page = document.body.dataset.page || "inner";
const root = document.documentElement;
if (mq("(prefers-reduced-motion: reduce)").matches) root.classList.add("rm");

initSmooth();
// initCursor();
initTransitions();
initQuote();
initHeader();

/* ---- 3D stage (lazy chunk; never blocks the page; graceful fallback) ---- */
let stageReady = Promise.resolve();
const host = qs(".stage");
if (host) {
  stageReady = import("./scene/stage.js")
    .then(({ createStage, hasWebGL }) => {
      if (!hasWebGL()) {
        root.classList.add("no-webgl");
        return;
      }
      try {
        const stage = createStage({
          canvasHost: host,
          pageKind: page === "home" ? "home" : "inner",
        });
        store.hasStage = true;
        window.__stage = stage;
        const measure = () => stage.measure();
        ScrollTrigger.addEventListener("refresh", measure);
        measure();
        host.classList.add("is-ready");
        if (isRM()) stage.renderOnce();
        else stage.start();
      } catch (err) {
        console.warn("[stage] disabled:", err);
        root.classList.add("no-webgl");
      }
    })
    .catch((err) => {
      console.warn("[stage] failed to load:", err);
      root.classList.add("no-webgl");
    });
}

/* ---- page-specific code ---- */
async function boot() {
  const intro = page === "home" ? preloader([stageReady]) : arrival();
  await intro;
  if (page === "home") {
    const { initHome, heroIn } = await import("./pages/home.js");
    initHome();
    initReveals();
    heroIn();
  } else {
    const { innerIn, initContactForm } = await import("./pages/inner.js");
    initReveals();
    innerIn();
    initContactForm();
  }
  requestAnimationFrame(() => ScrollTrigger.refresh());
  window.addEventListener("load", () => ScrollTrigger.refresh(), {
    once: true,
  });
  if (document.fonts) document.fonts.ready.then(() => ScrollTrigger.refresh());
}
scrollToTop();
boot();
