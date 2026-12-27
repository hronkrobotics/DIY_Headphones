// Build guide: remembers which steps you have done, in this browser only.
import "./guide.js"
const KEY = "rook-build", steps = [...document.querySelectorAll("[data-step]")], bar = document.querySelector(".progress")
let done = new Set()
try { done = new Set(JSON.parse(localStorage.getItem(KEY) || "[]")) } catch { /* private window: ticks last until you close the page */ }
const box = s => s.querySelector("input"), title = s => s.querySelector("h3").firstChild.textContent
function show() {
  const n = steps.filter(s => done.has(s.dataset.step)).length, next = steps.find(s => !done.has(s.dataset.step)), link = bar.querySelector("a")
  steps.forEach(s => { const d = done.has(s.dataset.step); box(s).checked = d; s.toggleAttribute("data-done", d) })
  bar.querySelector("progress").value = n
  bar.querySelector("strong").textContent = n ? `${n} of ${steps.length} steps done.` : `${steps.length} steps.`
  link.hidden = !next || !n
  if (next) { link.href = "#" + next.id; link.textContent = `Go on with step ${steps.indexOf(next) + 1}: ${title(next)}` }
  bar.querySelector("button").hidden = !n
}
function keep() { try { localStorage.setItem(KEY, JSON.stringify([...done])) } catch { /* see above */ } show() }
for (const s of steps) {
  s.querySelector(".tick").hidden = false
  box(s).addEventListener("change", e => { e.target.checked ? done.add(s.dataset.step) : done.delete(s.dataset.step); keep() })
}
bar.querySelector("button").addEventListener("click", () => { if (confirm("Take away all ticks?")) { done.clear(); keep() } })
bar.hidden = false
show()
