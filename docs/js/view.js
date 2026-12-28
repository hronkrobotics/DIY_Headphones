// 3D view of all parts: turn it, take it apart, point at a part to see what it is.
// The model and the texts come from cad/web.py. Model axes: x to the right ear, y to the front, z up, in mm.
import * as T from "../vendor/three.bundle.js"

const FOV = 22
// button, first look in degrees (0 = from the front, plus = from the right side; then height), the same for phones
const MODES = { all: ["Whole", [30, 13], [36, 15]], R: ["Right cup", [27, 16], [50, 20]], L: ["Left cup", [-27, 16], [-50, 20]], B: ["Headband", [27, 22], [32, 24]] }
// names that stay on the screen when it is apart: piece, text, side of the piece (u, d, l, r), distance in mm, also on phones?
const NAMES = {
  all: [["mesh", "Soft mesh", "u", 9, 1], ["steel_back", "Spring steel", "l", 8], ["shoulder_R", "Shoulder", "l", 8, 1], ["foam_L", "Cushion", "d", 12, 1], ["baffle_L", "Baffle", "d", 14], ["shell_L", "Shell", "d", 40], ["battery_L", "Battery", "u", 12, 1], ["driver_R", "Speaker", "d", 14], ["shell_R", "Shell", "u", 26], ["audio_board_R", "Amplifier and cables", "d", 80], ["bluetooth_R", "Bluetooth board", "d", 12, 1], ["face_R", "Outer plate", "u", 10]],
  R: [["foam_R", "Cushion", "d", 9, 1], ["holders_R", "Magnets", "u", 9], ["baffle_R", "Baffle", "d", 9, 1], ["driver_R", "Speaker", "d", 9, 1], ["clamp_R", "Clamp ring", "u", 9], ["socket_out_R", "Ball hinge", "u", 6, 1], ["arm_R", "Arm", "r", 8, 1], ["shell_R", "Shell", "u", 14, 1], ["button_2_R", "Buttons", "d", 7, 1], ["cable_R_band", "Cables", "u", 7, 1], ["bluetooth_R", "Bluetooth board", "d", 9, 1], ["face_R", "Outer plate", "u", 9]],
  L: [["foam_L", "Cushion", "d", 9, 1], ["holders_L", "Magnets", "u", 9], ["baffle_L", "Baffle", "d", 9, 1], ["driver_L", "Speaker", "d", 9, 1], ["clamp_L", "Clamp ring", "u", 9], ["socket_out_L", "Ball hinge", "u", 6, 1], ["arm_L", "Arm", "l", 8, 1], ["shell_L", "Shell", "u", 14, 1], ["switch_L", "Power switch", "d", 7, 1], ["cable_L_band", "Cables", "u", 7, 1], ["battery_L", "Battery", "d", 9, 1], ["cradle_L", "Battery holder", "u", 9], ["face_L", "Outer plate", "u", 9]],
  B: [["mesh", "Soft mesh", "u", 7, 1], ["steel_front", "Spring steel", "r", 7, 1], ["shoulder_R", "Shoulder", "l", 7, 1], ["shoulder_L", "Shoulder", "r", 7], ["cover_R", "Lid", "r", 7, 1], ["cable_band", "Four wires", "l", 7]],
}
const HOW = { printed: "3D printed", bought: "Bought", cut: "Cut to size", made: "Soldered by you" }
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = t => t * t * t * (t * (6 * t - 15) + 10), rad = Math.PI / 180
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e }

export async function mount(stage, bar, { calm = false } = {}) {
  const wait = el("div", { className: "wait", textContent: "Loading the 3D model" }); stage.append(wait)
  const base = new URL("../models/", import.meta.url), [data, gltf, knitC, knitN] = await Promise.all([fetch(new URL("parts.json", base)).then(r => r.json()), new T.GLTFLoader().loadAsync(new URL("headphones.glb", base).href), picture("knit_c.webp"), picture("knit_n.webp")])
  async function picture(f) { const i = new Image(); i.src = new URL(f, base).href; await i.decode(); return i }

  // ---- the scene
  const gl = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" }), cv = gl.domElement, scene = new T.Scene(), cam = new T.PerspectiveCamera(FOV, 1, 50, 9000)
  gl.setPixelRatio(Math.min(devicePixelRatio, 2)); gl.toneMapping = T.ACESFilmicToneMapping; gl.toneMappingExposure = 1.12
  scene.environment = new T.PMREMGenerator(gl).fromScene(new T.RoomEnvironment(), 0.035).texture; scene.environmentIntensity = 0.62
  const key = new T.DirectionalLight("#ffffff", 2.6), rim = new T.DirectionalLight("#e8f0ff", 2.2), fill = new T.DirectionalLight("#fff6ee", 0.7); scene.add(key, key.target, rim, rim.target, fill, fill.target)
  const mats = {}, hot = new Map(), weave = el("canvas", { width: 256, height: 256 }), yarn = new T.CanvasTexture(weave), bumps = new T.CanvasTexture(knitN)
  yarn.colorSpace = "srgb"; for (const t of [yarn, bumps]) { t.wrapS = t.wrapT = 1000; t.anisotropy = 8 }
  for (const [m, q] of Object.entries(data.look)) {
    const knit = m === "knit"
    mats[m] = new T.MeshStandardMaterial({ color: knit ? "#ffffff" : q.color, metalness: q.metal, roughness: q.rough, ...(knit ? { map: yarn, normalMap: bumps, normalScale: new T.Vector2(0.8, 0.8) } : {}), ...(q.glow ? { emissive: q.color, emissiveIntensity: q.glow * 0.35 } : {}) })
  }
  const glow = m => { if (!hot.has(m)) { const c = m.clone(); c.emissive = new T.Color("#ff6a21"); c.emissiveIntensity = 0.5; hot.set(m, c) } const c = hot.get(m); c.color.copy(m.color); return c }
  function paint(c) {
    for (const m of ["shell", "face", "ring", "dark"]) mats[m]?.color.set(c[m])
    for (const m of ["arm", "soft"]) mats[m]?.color.set(c.dark)
    const g = weave.getContext("2d", { willReadFrequently: true }), [a, b] = c.knit.map(h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16))); g.drawImage(knitC, 0, 0, 256, 256)
    const d = g.getImageData(0, 0, 256, 256); for (let i = 0; i < d.data.length; i += 4) { const f = d.data[i] / 255; for (let k = 0; k < 3; k++) d.data[i + k] = a[k] + (b[k] - a[k]) * f } g.putImageData(d, 0, 0); yarn.needsUpdate = true; wake()
  }

  // ---- the pieces: where they are, where they go, the corners of their boxes
  const turn = v => new T.Vector3(v[0], v[2], -v[1]), root = gltf.scene, box = new T.Box3(); root.updateMatrixWorld(true)
  const named = new Set(Object.values(NAMES).flat().map(n => n[0]))
  const pieces = data.pieces.map(q => {
    const o = root.getObjectByName(q.n), p = { ...q, o, home: o.position.clone(), meshes: [], way: { all: new T.Vector3(...q.w), one: new T.Vector3(...q.v) } }
    o.traverse(m => { if (m.isMesh) { m.material = mats[m.material.name] || mats.black; m.userData = { piece: p, mat: m.material }; p.meshes.push(m) } })
    box.setFromObject(o); const { min: a, max: b } = box; p.mid = turn(box.getCenter(new T.Vector3()).toArray()); p.corners = [0, 1, 2, 3, 4, 5, 6, 7].map(i => turn([i & 1 ? b.x : a.x, i & 2 ? b.y : a.y, i & 4 ? b.z : a.z]))
    if (named.has(p.n)) p.dots = p.meshes.flatMap(m => { const g = m.geometry.attributes.position, n = Math.ceil(g.count / 600), r = []; for (let i = 0; i < g.count; i += n) r.push(turn(new T.Vector3().fromBufferAttribute(g, i).applyMatrix4(m.matrixWorld).toArray())); return r })
    return p
  })
  root.rotation.x = -Math.PI / 2; scene.add(root)
  const by = Object.fromEntries(pieces.map(p => [p.n, p]))

  // ---- page: buttons, slider, names, card
  const S = { mode: "all", k: 0, az: 0, el: 0, zoom: 1, sway: !calm, pin: null }, room = () => (stage.clientWidth >= 640) + (stage.clientWidth >= 900), small = () => !room() // 0 phone, 1 tablet, 2 desk
  const button = (text, on, props = {}) => el("button", { type: "button", textContent: text, onclick: on, ...props })
  const picks = Object.entries(MODES).map(([m, [t]]) => { const b = button(t, () => show(m)); b.dataset.mode = m; return b }), group = el("div", { className: "tab-list" }, ...picks); group.setAttribute("role", "group"); group.setAttribute("aria-label", "What to show")
  bar.replaceChildren(group)
  const slider = el("input", { type: "range", min: 0, max: 100, value: 0 }); slider.setAttribute("aria-label", "From together to apart")
  const keys = el("div", {}, button("\u2212", () => zoom(1 / 1.25), { ariaLabel: "Smaller" }), button("+", () => zoom(1.25), { ariaLabel: "Bigger" }), button("Reset view", () => { S.pin = null; look(null); home() }))
  stage.after(el("div", { className: "view-tools" }, el("label", {}, "Together", slider, "Apart"), keys))
  const names = el("div", { className: "names" }), tip = el("div", { className: "part-tip", hidden: true }); names.setAttribute("aria-hidden", "true"); names.style.visibility = "hidden"; stage.append(names, tip)
  cv.tabIndex = 0; cv.setAttribute("role", "img"); cv.setAttribute("aria-label", "3D model of the headphones. The arrow keys turn it. The parts page names every part."); stage.prepend(cv)
  slider.addEventListener("input", () => { S.sway = false; glide = null; S.k = slider.value / 100; wake() })

  let W = 1, H = 1, asked = false, near = false, last = 0, glide = null, spin = [0, 0], down = null, tags = [], seen = [], t0 = 0, started = false
  const side = new T.Vector3(), up = new T.Vector3(), dir = new T.Vector3(), tmp = new T.Vector3(), F = { x: 0, y: 0, d: 1000 }
  const way = p => (S.mode === "all" ? p.way.all : p.way.one)
  function show(mode, keep) {
    S.mode = mode; picks.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.mode === mode))); seen = pieces.filter(p => mode === "all" || p.c === mode); for (const p of pieces) p.o.visible = seen.includes(p)
    S.pin = null; look(null); names.replaceChildren(); tags = NAMES[mode].filter(n => n[4] || room() > ("RL".includes(mode) ? 1 : 0)).map(([n, text, edge, gap]) => { const s = el("span", { textContent: text }), i = el("i"); names.append(i, s); return { p: by[n], s, i, edge, gap } })
    ;[S.az, S.el] = MODES[mode][small() ? 2 : 1]; S.zoom = 1; if (!keep) { S.k = calm ? 1 : 0.25; go({ k: 1 }, 1300) } wake()
  }
  function go(to, ms = 800) { if (calm) { Object.assign(S, to); slider.value = S.k * 100 } else glide = { t: performance.now(), ms, to, from: Object.fromEntries(Object.keys(to).map(k => [k, S[k]])) }; wake() }
  function home() { const [az, e] = MODES[S.mode][small() ? 2 : 1]; S.az -= Math.round((S.az - az) / 360) * 360; spin = [0, 0]; go({ az, el: e, zoom: 1 }) }
  function zoom(f) { S.sway = false; go({ zoom: clamp(S.zoom * f, 0.6, 5) }, 300) }

  // ---- camera: always fits what is on the screen
  const at = p => tmp.copy(way(p)).multiplyScalar(ease(S.k)).set(tmp.x, tmp.z, -tmp.y)
  function frame(sway) {
    const a = (S.az + sway) * rad, e = S.el * rad; dir.set(Math.cos(e) * Math.sin(a), Math.sin(e), -Math.cos(e) * Math.cos(a)); side.set(0, 1, 0).cross(dir).normalize(); up.copy(dir).cross(side)
    const pad = small() ? [14, 34] : [46, 62], ty = Math.tan(FOV / 2 * rad), tx = ty * W / H, fx = tx * (1 - 2 * pad[0] / W), fy = ty * (1 - 2 * pad[1] / H), pts = []
    for (const p of seen) { const s = at(p), sx = s.dot(side), sy = s.dot(up), sz = s.dot(dir); for (const c of p.corners) pts.push([c.dot(side) + sx, c.dot(up) + sy, c.dot(dir) + sz]) }
    let x = 0, y = 0, d = 0
    for (let n = 0; n < 4; n++) { d = 0; for (const [u, v, w] of pts) d = Math.max(d, Math.abs(u - x) / fx + w, Math.abs(v - y) / fy + w); let a = 1e9, b = -1e9, c = 1e9, e = -1e9; for (const [u, v, w] of pts) { const q = 1 / (d - w); a = Math.min(a, (u - x) * q); b = Math.max(b, (u - x) * q); c = Math.min(c, (v - y) * q); e = Math.max(e, (v - y) * q) } x += (a + b) / 2 * d; y += (c + e) / 2 * d }
    F.x = x; F.y = y; F.d = d / S.zoom; cam.position.copy(side).multiplyScalar(x).addScaledVector(up, y).addScaledVector(dir, F.d); cam.up.copy(up); tmp.copy(cam.position).sub(dir); cam.lookAt(tmp); cam.updateMatrixWorld()
    key.position.copy(side).multiplyScalar(-0.75).addScaledVector(up, 1.1).addScaledVector(dir, 0.7); rim.position.copy(side).multiplyScalar(0.95).addScaledVector(up, 0.55).addScaledVector(dir, -0.65); fill.position.copy(side).multiplyScalar(0.8).addScaledVector(up, -0.35).addScaledVector(dir, 1)
  }
  const screen = v => { const q = H / 2 / Math.tan(FOV / 2 * rad) / (F.d - v.dot(dir)); return [W / 2 + (v.dot(side) - F.x) * q, H / 2 - (v.dot(up) - F.y) * q] }
  function draw() {
    const a = S.pin ? 0 : clamp((S.k - 0.86) / 0.12); names.style.opacity = a; names.style.visibility = a ? "" : "hidden"; if (!a) return
    const v = new T.Vector3(), used = [], h = 22
    for (const t of tags) {
      const o = at(t.p).clone(), B = [1e9, -1e9, 1e9, -1e9]; for (const c of t.p.corners) { const [a, b] = screen(v.copy(c).add(o)); B[0] = Math.min(B[0], a); B[1] = Math.max(B[1], a); B[2] = Math.min(B[2], b); B[3] = Math.max(B[3], b) }
      const w = t.w ||= t.s.offsetWidth, g = t.gap * H / 2 / Math.tan(FOV / 2 * rad) / F.d, cx = (B[0] + B[1]) / 2, cy = (B[2] + B[3]) / 2, [sx, sy] = { u: [0, -1], d: [0, 1], l: [-1, 0], r: [1, 0] }[t.edge]
      let X = cx + sx * ((B[1] - B[0]) / 2 + g + w / 2), Y = cy + sy * ((B[3] - B[2]) / 2 + g + h / 2)
      X = clamp(X, w / 2 + 6, W - w / 2 - 6); Y = clamp(Y, h / 2 + 6, H - h / 2 - 6); for (let n = 0, q; n < 4 && (q = used.find(([a, b, c]) => Math.abs(a - X) < (w + c) / 2 + 6 && Math.abs(b - Y) < h + 2)); n++) Y = q[1] + (Y < q[1] ? -h - 3 : h + 3); used.push([X, Y, w])
      if (!t.a || Math.abs(S.az - t.az) + Math.abs(S.el - t.el) > 25) { let best = 1e9; t.az = S.az; t.el = S.el; for (const c of t.p.dots) { const [a, b] = screen(v.copy(c).add(o)), m = (a - X) ** 2 + (b - Y) ** 2; if (m < best) { best = m; t.a = c } } } // the line ends on the part itself
      const [x, y] = screen(v.copy(t.a).add(o)); Object.assign(t, { X, Y, x, y })
    }
    for (const t of tags) for (const q of tags) { // where the line of one name would run through another name, that name steps aside
      const f = clamp((q.Y - t.Y) / (t.y - t.Y || 1)), X = t.X + (t.x - t.X) * f, far = q.w / 2 + 5
      if (q !== t && Math.abs(t.Y + (t.y - t.Y) * f - q.Y) < h / 2 && Math.abs(X - q.X) < far) q.X = clamp(X + (q.X < X ? -far : far), q.w / 2 + 6, W - q.w / 2 - 6)
    }
    for (const { X, Y, x, y, w, s, i } of tags) {
      s.style.transform = `translate(${(X - w / 2).toFixed(1)}px,${(Y - h / 2).toFixed(1)}px)`; const dx = x - X, dy = y - Y, L = Math.hypot(dx, dy), cut = Math.min(L, Math.abs(dy) > Math.abs(dx) * h / w ? h / 2 * L / Math.abs(dy) : w / 2 * L / Math.abs(dx)); i.style.height = `${Math.max(0, L - cut).toFixed(1)}px`
      i.style.transform = `translate(${(X + dx * cut / L).toFixed(1)}px,${(Y + dy * cut / L).toFixed(1)}px) rotate(${(Math.atan2(-dx, dy)).toFixed(4)}rad)`
    }
  }

  // ---- drawing: only when something changes, only on the screen
  function wake() { if (!asked && near && !document.hidden) { asked = true; requestAnimationFrame(tick) } }
  function tick(now) {
    asked = false; const dt = last ? Math.min(now - last, 60) : 16; last = now; let busy = false
    if (glide) { const f = clamp((now - glide.t) / glide.ms), e = f * f * (3 - 2 * f); for (const k in glide.to) S[k] = glide.from[k] + (glide.to[k] - glide.from[k]) * e; slider.value = S.k * 100; if (f >= 1) glide = null; busy = true }
    if (!down && Math.hypot(...spin) > 0.02) { S.az += spin[0]; S.el = clamp(S.el + spin[1], -35, 80); spin = spin.map(v => v * 0.92); busy = true }
    let sway = 0; if (S.sway) { t0 += dt; sway = 9 * Math.sin(t0 / 2600); busy = true }
    for (const p of seen) p.o.position.copy(way(p)).multiplyScalar(ease(S.k)).add(p.home)
    S.now = sway; frame(sway); gl.render(scene, cam); draw(); if (busy) wake(); else last = 0
  }
  new IntersectionObserver(e => { near = e.at(-1).isIntersecting; last = 0; wake(); if (near && !started && e.at(-1).intersectionRatio > 0.35) { started = true; setTimeout(() => S.sway && S.k < 0.02 && go({ k: 1 }, 2600), 700) } }, { threshold: [0, 0.4] }).observe(stage)
  document.addEventListener("visibilitychange", () => { last = 0; wake() })
  new ResizeObserver(() => { const was = room.was; W = stage.clientWidth; H = stage.clientHeight; if (!W || !H) return; room.was = room(); gl.setSize(W, H, false); cam.aspect = W / H; cam.updateProjectionMatrix(); if (was !== undefined && was !== room()) show(S.mode, true); for (const t of tags) t.w = 0; if (near) { frame(S.now || 0); gl.render(scene, cam); draw() } }).observe(stage)

  // ---- mouse, finger, keys
  const ray = new T.Raycaster(), P = new T.Vector2(); let moved = 0, lit = []
  function look(p, x, y) {
    for (const m of lit) m.material = m.userData.mat; lit = p ? seen.filter(q => q.p === p.p && q.c === p.c).flatMap(q => q.meshes) : []; for (const m of lit) m.material = glow(m.userData.mat); tip.hidden = !p; cv.style.cursor = p ? "pointer" : ""
    if (p) { const i = data.info[p.p]; if (tip.dataset.p !== p.p) { tip.dataset.p = p.p; tip.replaceChildren(el("span", { className: "how", textContent: HOW[i.how] }), el("strong", { textContent: i.name }), i.text) } const w = tip.offsetWidth, h = tip.offsetHeight; tip.style.transform = `translate(${clamp(x + 18 + w > W ? x - w - 18 : x + 18, 8, Math.max(8, W - w - 8))}px,${clamp(y - h - 14 < 8 ? y + 22 : y - h - 14, 8, Math.max(8, H - h - 8))}px)` }
    wake()
  }
  function under(e) { const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; ray.setFromCamera(P.set(x / W * 2 - 1, 1 - y / H * 2), cam); const hit = ray.intersectObjects(seen.flatMap(p => p.meshes), false)[0]; return [hit?.object.userData.piece || null, x, y] }
  cv.addEventListener("pointermove", e => {
    if (down) { const dx = e.clientX - down.x, dy = e.clientY - down.y; if (!down.drag && Math.hypot(e.clientX - down.x0, e.clientY - down.y0) < 5) return; if (!down.drag) { down.drag = true; S.az += S.now || 0; S.now = 0; S.sway = false; S.pin = null; look(null); cv.classList.add("is-held") } spin = [dx * 0.35, dy * 0.25]; S.az += spin[0]; S.el = clamp(S.el + spin[1], -35, 80); down.x = e.clientX; down.y = e.clientY; return wake() }
    if (e.pointerType === "mouse" && !moved) moved = requestAnimationFrame(() => { moved = 0; if (!down && !S.pin) look(...under(e)) })
  })
  cv.addEventListener("pointerdown", e => { if (!e.isPrimary) return; down = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }; spin = [0, 0]; try { cv.setPointerCapture(e.pointerId) } catch {} })
  const lift = (e, tap) => { const d = down; down = null; cv.classList.remove("is-held"); if (tap && d && !d.drag) { const [p, x, y] = under(e); S.sway = false; S.pin = p && S.pin !== p.n && e.pointerType !== "mouse" ? p.n : null; look(p && (S.pin || e.pointerType === "mouse") ? p : null, x, y) } wake() }
  cv.addEventListener("pointerup", e => lift(e, true)); cv.addEventListener("pointercancel", e => lift(e, false)); cv.addEventListener("pointerleave", () => { if (!down && !S.pin) look(null) })
  cv.addEventListener("keydown", e => { const k = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, 6], ArrowDown: [0, -6] }[e.key]; if (!k || e.ctrlKey || e.metaKey || e.altKey) return; e.preventDefault(); S.sway = false; S.az += k[0]; S.el = clamp(S.el + k[1], -35, 80); wake() })

  show("all", true); if (calm) { S.k = 1; slider.value = 100 }
  wait.remove(); stage.classList.add("is-live")
  const api = { paint, show, state: S, set(o) { S.sway = false; glide = null; Object.assign(S, o); slider.value = S.k * 100; near = true; wake() } }; stage.view = api; return api
}
