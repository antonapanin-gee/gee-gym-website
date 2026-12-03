(() => {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* ---------- reveal on scroll ---------- */
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
    });
  }, { threshold: 0.15, rootMargin: "0px 0px -40px 0px" });
  $$(".reveal").forEach((el) => io.observe(el));

  /* ---------- count-up numbers ---------- */
  const countIO = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      const el = e.target, to = parseFloat(el.dataset.to), dec = +el.dataset.dec || 0;
      countIO.unobserve(el);
      if (reduce) { el.textContent = to.toFixed(dec); return; }
      const start = performance.now(), dur = 1800;
      const tick = (t) => {
        const p = Math.min((t - start) / dur, 1), eased = 1 - Math.pow(1 - p, 4);
        el.textContent = (to * eased).toFixed(dec);
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    });
  }, { threshold: 0.6 });
  $$(".count").forEach((el) => countIO.observe(el));

  /* ---------- nav state + scroll progress + parallax ---------- */
  const nav = $(".nav");
  const progress = $(".scroll-progress");
  const parallax = $$(".parallax");
  let ticking = false;
  const onScroll = () => {
    const y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
    nav.classList.toggle("is-scrolled", y > 30);
    progress.style.setProperty("--p", h > 0 ? y / h : 0);
    if (!reduce) {
      parallax.forEach((img) => {
        const r = img.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight) return;
        const off = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
        img.style.transform = `translate3d(0, ${off * -8}%, 0)`;
      });
    }
    ticking = false;
  };
  addEventListener("scroll", () => { if (!ticking) { requestAnimationFrame(onScroll); ticking = true; } }, { passive: true });
  onScroll();

  /* ---------- cursor glow ---------- */
  const glow = $(".cursor-glow");
  if (!reduce && matchMedia("(pointer: fine)").matches) {
    addEventListener("pointermove", (e) => {
      glow.style.setProperty("--x", e.clientX + "px");
      glow.style.setProperty("--y", e.clientY + "px");
    }, { passive: true });
  }

  /* ---------- plan spotlight follows the mouse ---------- */
  $$(".plan__inner").forEach((card) => {
    card.addEventListener("pointermove", (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", e.clientX - r.left + "px");
      card.style.setProperty("--my", e.clientY - r.top + "px");
    });
  });

  /* ---------- 3D tilt on awards ---------- */
  if (!reduce) {
    $$(".tilt").forEach((el) => {
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        el.style.transform = `rotateY(${x * 16}deg) rotateX(${-y * 16}deg) translateZ(10px)`;
      });
      el.addEventListener("pointerleave", () => { el.style.transform = ""; });
    });
  }

  /* ---------- magnetic button ---------- */
  if (!reduce) {
    $$(".magnetic").forEach((btn) => {
      btn.addEventListener("pointermove", (e) => {
        const r = btn.getBoundingClientRect();
        btn.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.25}px, ${(e.clientY - r.top - r.height / 2) * 0.35}px)`;
      });
      btn.addEventListener("pointerleave", () => { btn.style.transform = ""; });
    });
  }

  /* ---------- membership toggle ---------- */
  const tabs = $$(".toggle button");
  const pill = $(".toggle__pill");
  const placePill = (btn) => {
    pill.style.width = btn.offsetWidth + "px";
    pill.style.transform = `translateX(${btn.offsetLeft}px)`;
  };
  tabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      tabs.forEach((b) => b.setAttribute("aria-selected", b === btn));
      placePill(btn);
      $$(".plans").forEach((p) => {
        const show = p.dataset.panel === btn.dataset.plan;
        p.hidden = !show;
        p.classList.remove("is-entering");
        if (show) { void p.offsetWidth; p.classList.add("is-entering"); }
      });
    });
  });
  const syncPill = () => placePill($('.toggle button[aria-selected="true"]'));
  addEventListener("resize", syncPill);
  document.fonts?.ready.then(syncPill);
  syncPill();

  /* ---------- mobile menu ---------- */
  const burger = $(".nav__burger"), menu = $(".mobile-menu");
  const setMenu = (open) => {
    nav.classList.toggle("menu-open", open);
    menu.classList.toggle("is-open", open);
    burger.setAttribute("aria-expanded", open);
    menu.setAttribute("aria-hidden", !open);
    document.body.style.overflow = open ? "hidden" : "";
  };
  burger.addEventListener("click", () => setMenu(!menu.classList.contains("is-open")));
  $$("a", menu).forEach((a) => a.addEventListener("click", () => setMenu(false)));

  /* ---------- contact form → opens the visitor's email app ---------- */
  $("#contactForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const f = new FormData(e.target);
    const name = `${f.get("first")} ${f.get("last")}`.trim();
    const body = `${f.get("message")}\n\n— ${name}\n${f.get("email")}`;
    location.href = `mailto:support@gee-gym.com?subject=${encodeURIComponent("Website inquiry from " + name)}&body=${encodeURIComponent(body)}`;
  });

  /* ---------- newsletter → emails each signup to support@gee-gym.com via FormSubmit ----------
     First live signup sends a one-time activation email to support@gee-gym.com: click it once. */
  const NEWSLETTER_ENDPOINT = "https://formsubmit.co/ajax/support@gee-gym.com";
  const newsForm = $("#newsForm"), newsMsg = $(".news__msg");
  newsForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (newsForm.elements._honey.value) return; // bot trap
    const btn = $("button", newsForm), email = newsForm.elements.email.value.trim();
    btn.disabled = true; btn.textContent = "Sending…";
    newsMsg.classList.remove("is-error"); newsMsg.textContent = "";
    try {
      const res = await fetch(NEWSLETTER_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          email,
          _subject: "New newsletter signup — Gee Gym website",
          _template: "table",
          _captcha: "false",
          message: `${email} subscribed to the Gee Gym newsletter.`,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || String(data.success) === "false") throw new Error(data.message || res.status);
      newsMsg.textContent = "You're in! Thanks for subscribing 💗";
      newsForm.reset();
    } catch (err) {
      newsMsg.classList.add("is-error");
      newsMsg.textContent = "Something went wrong — please try again or email support@gee-gym.com.";
    } finally {
      btn.disabled = false; btn.textContent = "Sign Up";
    }
  });

  $("#year").textContent = new Date().getFullYear();
})();
