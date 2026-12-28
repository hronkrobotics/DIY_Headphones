// Every page: films, tabs, the row of clips, and the 3D model on the front page.
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches

// A film plays while it is on the screen. Films that the reader stopped stay stopped, and nothing starts by itself for people who asked for less motion.
// The bar of the player shows only while someone points at the film.
const stopped = new WeakSet(), ours = new WeakSet()
const pause = film => { if (!film.paused) { ours.add(film); film.pause() } }
const watch = new IntersectionObserver(entries => {
  for (const { target: film, isIntersecting } of entries) isIntersecting && !stopped.has(film) ? film.play().catch(() => {}) : pause(film)
}, { threshold: 0.25 })
for (const film of document.querySelectorAll("video")) {
  if (calm) stopped.add(film)
  film.addEventListener("pause", () => { if (!ours.delete(film)) stopped.add(film) })
  film.addEventListener("play", () => stopped.delete(film))
  if (film.controls && !calm) {
    film.controls = false
    film.tabIndex = 0
    for (const e of ["pointerenter", "focus"]) film.addEventListener(e, () => { film.controls = true })
    for (const e of ["pointerleave", "blur"]) film.addEventListener(e, () => { film.controls = false })
  }
  watch.observe(film)
}

// The row of clips moves on by itself, waits while you point at it, and has a button that stops it.
const strip = document.querySelector(".strip")
if (strip) {
  const clips = [...strip.querySelectorAll("video")], button = document.querySelector(".strip-stop")
  let on = !calm
  const show = () => { button.textContent = on ? "Pause" : "Play" }
  button.addEventListener("click", () => {
    on = !on
    for (const film of clips) { on ? stopped.delete(film) : stopped.add(film); on ? film.play().catch(() => {}) : pause(film) }
    show()
  })
  setInterval(() => {
    if (!on || document.hidden || strip.matches(":hover, :focus-within")) return
    const end = strip.scrollLeft + strip.clientWidth > strip.scrollWidth - 8
    strip.scrollTo({ left: end ? 0 : strip.scrollLeft + clips[0].clientWidth, behavior: "smooth" })
  }, 4000)
  button.hidden = false
  show()
}

// Tabs: click them, or use the arrow keys.
for (const tabs of document.querySelectorAll(".tabs")) {
  const buttons = [...tabs.querySelectorAll("[role=tab]")], panels = buttons.map(b => document.getElementById(b.getAttribute("aria-controls")))
  const pick = n => buttons.forEach((b, i) => { b.setAttribute("aria-selected", String(i === n)); b.tabIndex = i === n ? 0 : -1; panels[i].hidden = i !== n })
  buttons.forEach((b, i) => {
    b.addEventListener("click", () => pick(i))
    b.addEventListener("keydown", e => {
      const to = { ArrowLeft: i - 1, ArrowRight: i + 1, Home: 0, End: buttons.length - 1 }[e.key]
      if (to === undefined) return
      e.preventDefault()
      const n = (to + buttons.length) % buttons.length
      pick(n)
      buttons[n].focus()
    })
  })
}

// The 3D model loads when it comes near the screen. If it cannot start, the picture stays.
const stage = document.querySelector("#stage")
if (stage) {
  new IntersectionObserver((entries, near) => {
    if (!entries.some(e => e.isIntersecting)) return
    near.disconnect()
    import("./view.js").then(m => m.mount(stage, document.querySelector("#view"), { calm })).then(view => view.paint(JSON.parse(stage.dataset.look))).catch(error => { console.warn("3D view off:", error); stage.querySelector(".wait")?.remove() })
  }, { rootMargin: "700px" }).observe(stage)
}
