// Text pages: marks the part you are reading in the list on the right.
const links = [...document.querySelectorAll(".docs-toc a")], heads = links.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1))))
function mark() {
  let now = 0
  heads.forEach((h, i) => { if (h && h.getBoundingClientRect().top < 140) now = i })
  links.forEach((a, i) => a.toggleAttribute("data-now", i === now))
}
if (links.length) { addEventListener("scroll", mark, { passive: true }); mark() }
