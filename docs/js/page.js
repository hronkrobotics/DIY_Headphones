// Front page: films, colours of the plastic, and the 3D view.
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches

// The films play while they are on the screen, but not by themselves for people who asked for less motion.
const watch = new IntersectionObserver(entries => {
  for (const { target: film, isIntersecting } of entries) {
    if (!isIntersecting) film.pause()
    else if (!film.stopped) film.play().catch(() => {})
  }
}, { threshold: 0.25 })
for (const film of document.querySelectorAll(".demo-frame video")) {
  const toggle = film.parentElement.querySelector(".film-toggle"), show = () => { toggle.textContent = film.paused ? "Play" : "Pause" }
  film.stopped = calm
  toggle.hidden = false
  toggle.addEventListener("click", () => { film.stopped = !film.paused; film.paused ? film.play() : film.pause() })
  film.addEventListener("play", show)
  film.addEventListener("pause", show)
  watch.observe(film)
  show()
}

// Colours: the picture at the top and the 3D model change together.
const hero = document.querySelector("#hero"), name = document.querySelector("#colour"), swatches = [...document.querySelectorAll(".swatches button")]
let colours = JSON.parse(swatches[0].dataset.look), view = null
for (const b of swatches) {
  const src = `img/hero_${b.dataset.colour}.webp`
  b.addEventListener("pointerenter", () => { new Image().src = src }, { once: true })
  b.addEventListener("click", async () => {
    swatches.forEach(s => s.setAttribute("aria-pressed", String(s === b)))
    name.textContent = `Print it in ${b.dataset.colour}`
    colours = JSON.parse(b.dataset.look)
    view?.paint(colours)
    const next = new Image()
    next.src = src
    await next.decode().catch(() => {})
    if (b.getAttribute("aria-pressed") === "true") hero.src = src
  })
}

// The 3D view loads when it comes near the screen, so the top of the page is fast. If it cannot start, the picture stays.
const stage = document.querySelector("#stage")
new IntersectionObserver((entries, near) => {
  if (!entries.some(e => e.isIntersecting)) return
  near.disconnect()
  import("./view.js").then(m => m.mount(stage, document.querySelector("#view"), { calm })).then(v => { view = v; view.paint(colours) }).catch(error => { console.warn("3D view off:", error); stage.querySelector(".wait")?.remove() })
}, { rootMargin: "700px" }).observe(stage)
