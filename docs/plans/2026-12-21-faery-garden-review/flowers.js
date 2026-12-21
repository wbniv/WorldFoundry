// Counts describe what the artist sees. Placement is in groups.
const types = [
  [
    "Hour",
    "Hour blooms",
    "12 on dial",
    "12 + 48",
    "0–96 extras",
    "One separate decorative head",
    1,
    12,
  ],
  ["Bell", "Bellflowers", "8 stems", "24", "0–48", "Nine bells per stem", 3, 8],
  [
    "Flowers",
    "Bank flowers",
    "216 heads",
    "432",
    "0–864",
    "Three heads per clump",
    5,
    9,
  ],
  [
    "Lilies",
    "Water lilies",
    "9 pairs",
    "18",
    "0–27",
    "One two-layer flower per pad",
    1,
    9,
  ],
  [
    "Crown",
    "Oak canopy",
    "325",
    "455",
    "0–650",
    "Five blossoms per group",
    2,
    10,
  ],
  ["Bridge", "Bridge roses", "16", "24", "0–32", "Paired rails", 4, 8],
  [
    "Wreath",
    "Clock surround",
    "28",
    "Design count",
    "0–56",
    "Use selected arrangement",
    6,
    12,
  ],
];
const sets = [
  ["Moonmilk", "fffbe8 9ddbea 6589c9 c6bcff ffdfa3 d4f4ff"],
  ["Apricot", "fff1be ff9678 da4650 cd86a4 ffb549 ffcc98"],
  ["Bluebell", "e2f5fc 88b9fe 605db3 9690f7 e1b7ff bfc7ff"],
  ["Berry", "ffe0bd ff6195 ae315d a977d6 ec725f ffc0df"],
  ["Meadow", "fff5b4 e5a8ef c96091 76d2b0 ffbf58 cce995"],
  ["Orchard", "fff7de f89489 df5255 ffd275 ffeed2 e6b17c"],
  ["Wisteria", "f5f1ff bca1ef 74529f 8a8dd4 dec4fb ecb1dc"],
  ["Tide pool", "ecfffd 6cdec5 1fa2aa 569ac8 9acfeb dff4ad"],
  ["Hearth", "ffe3ab f59f37 e95d26 ac303c ff8076 ffcc72"],
  ["Wild plum", "f0c4eb b05aa1 853657 ec5387 ee9694 f7d2ad"],
  ["Frost", "ffffff e7e8fa aed6e0 83b3d4 e9faff dbebdc"],
  ["Carnival", "ffe65a ff703a f33782 a073ff 35ccde b8ed68"],
].map(([n, s]) => [n, s.split(" ").map((h) => parseInt(h, 16))]);
const themeNames = sets.map((s) => s[0]);
$("populations").innerHTML = tab(
  [
    "Family",
    "Today",
    "New default",
    "Live range",
    "Grouping",
    "Default colours",
  ],
  types.map(([key, label, now, d, r, g, p]) => [
    '<a href="#palettes" data-family="' + key + '">' + label + "</a>",
    now,
    d,
    r,
    g,
    themeNames[p - 1],
  ]),
);
const limits = [
  ["Flowers", "Bank trios", 72, 216, "#ff918e"],
  ["Bell", "Bell stems", 16, 40, "#c5a2ff"],
  ["Hour", "Hour blooms", 48, 96, "#ffdc72"],
  ["Lilies", "Lily pads", 9, 18, "#8ceac9"],
];
$("amounts").innerHTML = limits
  .map(
    ([k, n, d, m, c]) =>
      '<label style="color:' +
      c +
      '">Extra ' +
      n.toLowerCase() +
      ' <output id="no' +
      k +
      '"></output><input type="range" min="0" max="' +
      m +
      '" value="' +
      d +
      '" id="qty' +
      k +
      '"></label>',
  )
  .join("");
function placeGarden() {
  const sites =
    distribution.layouts[$("seed").selectedIndex][$("spacing").selectedIndex];
  let s =
    '<path fill="#26556a" d="M40 -310V-140L30 -90L20 -10L-10 50L-40 110L-70 180L-79 310H169L160 180L140 110L130 50L120 -10L110 -90L100 -140V-310Z"/>';
  for (let [name, pts] of Object.entries(distribution.areas)) {
    s +=
      '<polygon points="' +
      pts.map(xy).join(" ") +
      '" fill="#7dde9920" stroke="#84c7a0" stroke-width="1.8"/>';
  }
  for (let [x, y, w, k] of data.sites)
    s += dot(
      x,
      y,
      w * 0.6 + 0.45,
      "#19252c",
      'stroke="#ffefce" stroke-width="1.3"',
    );
  for (let p of data.paths)
    s +=
      '<polyline points="' +
      p.map(xy).join(" ") +
      '" fill="none" stroke="#b3d5df77" stroke-width="2"/>';
  for (let [x, y] of data.beds) s += dot(x, y, 0.21, "#af919a");
  s +=
    dot(-10, 10.9, 5.68, "#754c35") + txt(-10, 11, "Oak") + txt(7, 20, "Falls");
  let short = [];
  for (let [k, label, d, m, c] of limits) {
    let requested = +$("qty" + k).value,
      chosen = sites[k].slice(0, requested);
    $("no" + k).textContent = chosen.length + " / " + requested;
    if (requested > chosen.length)
      short.push(requested - chosen.length + " " + label.toLowerCase());
    for (let [x, y, heading] of chosen) {
      if (k === "Flowers") {
        for (let i = 0; i < 3; i++)
          s += dot(
            x + 0.36 * Math.cos(heading + i * 2.094),
            y + 0.36 * Math.sin(heading + i * 2.094),
            0.31,
            c,
          );
      } else s += dot(x, y, k === "Bell" ? 0.65 : 0.47, c);
    }
  }
  if ($("rejected").checked)
    for (let [x, y] of sites.rejected)
      s +=
        '<path d="M-4 -4L4 4M4 -4L-4 4" stroke="#ff4d69" stroke-width="2" transform="translate(' +
        xy([x, y]) +
        ')"/>';
  $("plots").innerHTML = s;
  $("fit").textContent = short.length
    ? "No room for " + short.join(", ") + "."
    : "All requested groups fit.";
}
for (let [k] of limits) $("qty" + k).oninput = placeGarden;
for (let k of ["seed", "spacing", "rejected"]) $(k).onchange = placeGarden;
$("maxPlant").onclick = () => {
  for (let [k, n, d, m] of limits) $("qty" + k).value = m;
  placeGarden();
};
$("basePlant").onclick = () => {
  for (let [k, n, d] of limits) $("qty" + k).value = d;
  $("seed").selectedIndex = 0;
  $("spacing").selectedIndex = 1;
  $("rejected").checked = false;
  placeGarden();
};
placeGarden();
const hex = (c) => "#" + c.toString(16).padStart(6, "0").toUpperCase();
function tintAt(p, t, i) {
  // A six-stop colour ramp with a distinct phase and stride for each family.
  let a = sets[p][1],
    u = (i * [5, 7, 1, 11, 5, 7, 1][t] + [0, 1, 2, 3, 5, 7, 9][t] + p) % 12;
  let b = a[Math.floor(u / 2)],
    c = a[(Math.floor(u / 2) + 1) % 6];
  if (u % 2 === 0) return b;
  return [16, 8, 0].reduce(
    (rgb, n) =>
      rgb + (Math.round((((b >> n) & 255) + ((c >> n) & 255)) / 2) << n),
    0,
  );
}
let activeTheme = types.map((r) => r[6] - 1);
types.forEach((r, i) => $("family").add(new Option(r[1], i)));
sets.forEach(([n], i) => $("scheme").add(new Option(n, i)));
const petals = new Map();
function petalCanvas(meshes, t, p, i) {
  let id = [t, p, i].join("-");
  if (petals.has(id)) return petals.get(id);
  let bell = t === 1,
    col = tintAt(p, t, i),
    model = bell ? "Bell" + i : "Hour0";
  let [v, f] = meshes[model];
  let faces = f.map(([a, b, c, k]) => {
    if (bell && (k === 0xc39afd || k === 0xf271a5)) {
      let z = (v[a][2] + v[b][2] + v[c][2]) / 3;
      const h = [7, 4, 5, 3.4, 6, 4, 7, 4][i];
      let band = Math.max(0, Math.min(8, Math.round((h - 0.25 - z) / 0.29)));
      k = tintAt(p, t, i + Math.floor(band / 3));
    }
    if (!bell && k === 0xffbcd6) k = col;
    return [a, b, c, k];
  });
  let el = document.createElement("canvas");
  el.width = bell ? 194 : 140;
  el.height = bell ? 364 : 140;
  drawModel(el, [v, faces], bell ? 15 : i * 6, bell ? 7 : 3, false);
  petals.set(id, el);
  return el;
}
function strip(meshes, t, p, big) {
  const element = document.createElement("div");
  element.className = "petals";
  element.style.setProperty("--cols", types[t][7]);
  for (let i = 0; i < types[t][7]; i++) {
    const box = document.createElement("div"),
      c = petalCanvas(meshes, t, p, i),
      copy = document.createElement("canvas");
    copy.width = c.width;
    copy.height = c.height;
    copy.getContext("2d").drawImage(c, 0, 0);
    const label =
      (t === 0
        ? "Hour " + (i + 1)
        : t === 1
          ? "Bell " + i
          : "Colour " + (i + 1)) +
      " · " +
      hex(tintAt(p, t, i));
    copy.title = copy.ariaLabel = label;
    box.append(copy);
    if (big) {
      let text = document.createElement("span");
      text.textContent = hex(tintAt(p, t, i));
      box.append(text);
    }
    element.append(box);
  }
  return element;
}
async function paletteSheet() {
  const meshes = await meshData,
    t = +$("family").value,
    p = activeTheme[t];
  $("scheme").value = p;
  $("bigRow").replaceChildren(strip(meshes, t, p, true));
  $("rowText").textContent =
    [
      "Hours 1–12, clockwise. Midnight is the last blossom. Reuse these colours on the extra garden flowers.",
      "Bell0–7, in model order. Each stem changes shade after every three bells. The code under a stem gives its upper shade.",
      "Three bank clumps. Each trio has its own three-colour sequence.",
      "Nine pad colours. Pair each lower layer with the next colour for the smaller blossom above it.",
      "Two groups of five canopy flowers. Repeat the sequence across the crowns.",
      "Eight colours along one railing. Mirror them across the opposite rail.",
      "Twelve colour positions around the surround. Map the sequence onto the selected design.",
    ][t] +
    " These previews use the exported bell and seven-petal flower meshes with flat shading. Colours are shown before lighting.";
  const cards = sets.map(([n], j) => {
    let card = document.createElement("button");
    card.textContent = String(j + 1).padStart(2, "0") + " · " + n;
    card.classList.toggle("active", j === p);
    card.append(strip(meshes, t, j, false));
    card.onclick = () => {
      activeTheme[t] = j;
      paletteSheet();
      $("palettes").scrollIntoView();
    };
    return card;
  });
  $("swatches").replaceChildren(...cards);
}
$("family").onchange = paletteSheet;
$("scheme").onchange = () => {
  activeTheme[+$("family").value] = +$("scheme").value;
  paletteSheet();
};
document.querySelectorAll("[data-family]").forEach(
  (a) =>
    (a.onclick = () => {
      $("family").value = types.findIndex((r) => r[0] === a.dataset.family);
      paletteSheet();
    }),
);
$("saveSwatches").onclick = () => {
  const rows = ["Family,Scheme,Position,Petal,Middle bells,Lower bells"];
  types.forEach(([key, , , , , , , length], t) =>
    sets.forEach(([name], p) =>
      seq(length).forEach((i) =>
        rows.push(
          [
            key,
            name,
            i + (t !== 1 ? 1 : 0),
            hex(tintAt(p, t, i)),
            t === 1 ? hex(tintAt(p, t, i + 1)) : "",
            t === 1 ? hex(tintAt(p, t, i + 2)) : "",
          ].join(","),
        ),
      ),
    ),
  );
  let a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([rows.join("\n")], { type: "text/csv" }),
  );
  a.download = "faery-flower-palettes.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
paletteSheet();
