// Petals in a ten-unit botanical study. Each drawing is reused at both sizes.
const petal = [
  "M0 0 Q-4 -4 0 -10 Q4 -4 0 0",
  "M0 0 C-7 -7 -2 -10 0 -9 C2 -10 7 -7 0 0",
  "M0 0 Q-5 -3 -3 -9 L0 -8 3 -9 Q5 -3 0 0",
  "M0 0 C-5 -12 5 -12 0 0",
  "M0 0 L-2 -4 0 -10 2 -4Z",
  "M0 0 C-2 -6 -7 -9 -1 -10 Q5 -7 0 0",
  "M0 0 Q-7 -2 -4 -8 L-2 -7 0 -10 2 -7 4 -8 Q7 -2 0 0",
  "M0 0 C-9 -8 -3 -12 0 -7 C3 -12 9 -8 0 0",
  "M0 0 Q-3 -2 -1 -8 L-3 -10 0 -9 3 -10 1 -8 Q3 -2 0 0",
  "M0 0 C-5 -3 -3 -7 3 -10 Q0 -7 2 -5 Z",
  "M0 0 L-4 -5 Q-4 -10 0 -10 Q4 -10 4 -5 Z",
  "M0 0 Q-6 -8 0 -10 L4 -8 -1 -7 Q4 -3 0 0",
];
const species = [
  ["Daisy", 12, 3, 1],
  ["Dogwood", 4, 2, 1],
  ["Primrose", 5, 7, 1],
  ["Lotus", 8, 0, 2],
  ["Star lily", 6, 4, 1],
  ["Cosmos", 8, 2, 1],
  ["Rose", 7, 5, 3],
  ["Anemone", 6, 10, 1],
  ["Cornflower", 9, 8, 2],
  ["Clover", 4, 7, 1],
  ["Dahlia", 12, 0, 3],
  ["Poppy", 4, 10, 1],
  ["Windmill", 6, 9, 1],
  ["Magnolia", 6, 1, 2],
  ["Aster", 16, 4, 2],
  ["Orchid", 3, 6, 2],
  ["Forget-me-not", 5, 10, 1],
  ["Marigold", 9, 1, 3],
  ["Narcissus", 6, 0, 1],
  ["Camellia", 8, 11, 2],
  ["Plumeria", 5, 5, 1],
  ["Snow star", 5, 4, 2],
  ["Peony", 6, 6, 3],
  ["Buttercup", 5, 1, 1],
  ["Thistle", 11, 9, 2],
  ["Oak bloom", 7, 4, 1],
];
const inks = [
  "fff1d6 ffbc4b ff829d",
  "ffa9c5 fff0b7 ec4c86",
  "99e8ff fff8dd 6fa5ff",
  "ffc257 753342 fff3a1",
  "d1afff fff0a8 a077ef",
  "ff816e fff1ad ffbed6",
  "adf3ce ffca56 59c0ae",
  "fffafd 612c60 f590c1",
  "fff1a2 f87b42 ffe3bb",
  "ed739f 67345a ffc48e",
].map((x) => x.split(" ").map((v) => "#" + v));
const markers = [
  [2, 0, 1, 0],
  [3, 16, 4, 2],
  [4, 9, 8, 6],
  [5, 23, 5, 8],
  [6, 4, 1, 0],
  [7, 3, 7, 1],
  [1, 16, 0, 2],
  [8, 11, 2, 5],
  [9, 18, 6, 8],
  [10, 1, 3, 7],
  [11, 21, 5, 2],
  [12, 2, 1, 4],
  [13, 8, 0, 4],
  [14, 20, 4, 8],
  [15, 23, 4, 0],
  [16, 4, 2, 8],
  [17, 9, 3, 6],
  [18, 5, 8, 7],
  [19, 16, 1, 7],
  [20, 0, 0, 8],
  [21, 7, 2, 1],
  [22, 12, 1, 6],
  [23, 8, 3, 4],
  [24, 9, 4, 7],
  [0, 15, 7, 4],
  [2, 18, 8, 0],
  [3, 11, 6, 1],
  [4, 1, 7, 5],
  [5, 16, 4, 0],
  [6, 23, 5, 8],
  [7, 12, 4, 6],
  [8, 18, 4, 3],
  [9, 0, 1, 7],
  [10, 4, 7, 2],
  [11, 9, 9, 8],
  [12, 21, 6, 7],
  [13, 16, 1, 2],
  [14, 23, 2, 1],
  [15, 4, 8, 1],
  [16, 20, 7, 4],
  [17, 2, 5, 7],
  [18, 9, 7, 6],
  [19, 1, 6, 0],
  [20, 8, 5, 2],
  [21, 16, 7, 4],
  [22, 11, 0, 5],
  [23, 21, 8, 2],
  [24, 1, 6, 8],
  [0, 2, 3, 1],
  [1, 4, 1, 8],
];
const arrangements = [
  "Ring",
  "Scallops",
  "Four knots",
  "Twin sprays",
  "Crescent",
  "Crown",
  "Trailing vine",
  "Constellation",
  "Braid",
  "Bouquet",
];
const wreaths = seq(50).map((i) => [
  (i * 7 + 3 * Math.floor(i / 10)) % 25,
  (i * 13 + 9 + Math.floor(i / 10)) % 25,
  [1, 7, 6, 4, 3, 2, 5, 0, 8, 9][(i + Math.floor(i / 10)) % 10],
  (i * 3 + 2 * Math.floor(i / 10)) % 10,
  i % 10,
  Math.floor(i / 10),
]);
const use = (id, x, y, s, angle = 0) =>
  '<use href="#' +
  id +
  '" transform="translate(' +
  x +
  " " +
  y +
  ") rotate(" +
  angle +
  ") scale(" +
  s +
  ')"/>';
const spin = (n, f) =>
  seq(n)
    .map((i) => f(i, (i * 360) / n))
    .join("");
const g = (a, r, b) =>
  '<g transform="rotate(' + a + ") translate(0 " + -r + ')">' + b + "</g>";
function flower(j, k) {
  const [, n, p, l] = species[j],
    [lit, seed, dark] = inks[k];
  let s = "";
  for (let h = 0; h < l; h++)
    s +=
      '<g transform="scale(' +
      Math.pow(0.68, h) +
      ") rotate(" +
      (h * 180) / n +
      ')">' +
      spin(
        n,
        (i, a) =>
          '<path transform="rotate(' +
          a +
          ')" fill="' +
          ((i + h) % 2 && l > 1 ? dark : lit) +
          '" stroke="#2b133648" stroke-width=".35" d="' +
          petal[p] +
          '"/>',
      ) +
      "</g>";
  return (
    s +
    '<circle r="2.7" fill="' +
    seed +
    '"/>' +
    spin(5, (i, a) => g(a, 1.85, '<circle r=".37" fill="#612b42"/>'))
  );
}
let defs =
  '<g id="leaf"><path d="M0 0Q-9 -11 0 -20Q9 -11 0 0" fill="#66ad80" stroke="#214a3d"/><path stroke="#c2d379" d="M0 0V-16"/></g>';
for (let j = 0; j < species.length; j++)
  for (let k = 0; k < inks.length; k++)
    defs += '<g id="f' + j + "c" + k + '">' + flower(j, k) + "</g>";
document.body.insertAdjacentHTML(
  "beforeend",
  '<svg style="height:0;width:0;position:absolute"><defs>' +
    defs +
    "</defs></svg>",
);
function bud(j, k, s, a = 0) {
  return use("f" + j + "c" + k, 0, 0, s, a);
}
function wreath(i) {
  if (i < 0) return "";
  let [j, b, k, t, m, v] = i ? wreaths[i - 1] : [25, 25, 0, 1, 0, 1],
    s = "",
    leaves = "",
    n = [
      20 + 4 * v,
      14 + 2 * v,
      4,
      7 + v,
      15 + v,
      7 + 2 * v,
      9 + 2 * v,
      10 + v,
      18 + 2 * v,
      3 + v,
    ][m];
  if (!i) n = 28;
  if (i && j === b) b = (b + 1) % 25;
  function place(a, r, z, main, leaf = true) {
    if (leaf)
      leaves += g(
        a,
        r,
        use("leaf", 0, 0, z * 0.82, 55) + use("leaf", 0, 0, z * 0.62, -67),
      );
    s += g(a, r, bud(main ? j : b, main ? k : t, z, a * 0.36));
  }
  if ([0, 1, 2, 7, 8].includes(m))
    leaves =
      '<circle r="120" fill="none" stroke="#517c50" stroke-width="2.4"/>';
  for (let h = 0; h < n; h++) {
    let a = (h * 360) / n,
      d = h - (n - 1) / 2;
    if (m === 0) place(a, 120, i ? 1.48 - v * 0.1 : 0.92, h % 2 === 0);
    if (m === 1) {
      place(a, 120, 1.64, h % 2 === 0);
      place(a + 180 / n, 131, 0.72, false);
    }
    if (m === 2 || m === 9) {
      let q = a + (m === 2 ? 45 + v * 9 : 180);
      for (let side of [-1, 1])
        for (let u = 1; u <= 2 + (v % 2); u++)
          place(q + side * u * 11, 120 + u * 2, 1.44 - u * 0.25, u === 2);
      place(q, 125, 2.05, true);
    }
    if (m === 3)
      for (let side of [-1, 1])
        place(
          side * (90 + (v - 2) * 8 + d * 12),
          121 + 4 * Math.cos(d),
          1.8 - 0.22 * Math.abs(d),
          h % 3 !== 0,
        );
    if (m === 4)
      place(
        215 + v * 22 + 14 * d,
        121 + 4 * Math.sin(d),
        1.9 - 0.14 * Math.abs(d),
        h % 3 !== 1,
      );
    if (m === 5) {
      place(
        11 * d,
        122 + 5 * Math.cos(d),
        1.88 - 0.13 * Math.abs(d),
        h % 2 === 0,
      );
      if (Math.abs(d) < 3) place(11 * d + 5.5, 142, 0.7, false, false);
    }
    if (m === 6)
      for (let side of [-1, 1])
        place(
          side * (11 * h + 9),
          119 + 7 * Math.sin(0.8 * h),
          1.7 - 0.067 * h,
          h % 3 !== 2,
        );
    if (m === 7) {
      place(a, 120, 1.46, true);
      place(a + 180 / n, 130, 0.72, false, false);
      place(a + 104 / n, 141, 0.45, true, false);
    }
    if (m === 8)
      for (let side of [-1, 1])
        place(
          a + side * 4,
          123 + side * 10 * Math.sin((a * Math.PI) / 60),
          1.01,
          side > 0,
          side > 0,
        );
  }
  return leaves + s;
}
function face(m, w, detail = false) {
  let [j, b, k, t] = m ? markers[m - 1] : [0, 0, 0, 0];
  let s =
    wreath(w) +
    '<circle r="104" fill="#cd8427"/><circle r="99" fill="#152141"/>';
  s += spin(12, (i, a) =>
    g(
      a,
      85.8,
      m
        ? i % 3
          ? bud(b, t, 0.62)
          : bud(j, k, 1.02)
        : '<rect x="-2.2" y="-7.2" width="4.4" height="14.4" fill="#ffe7ab"/>',
    ),
  );
  if (detail && $("numbers").selectedIndex)
    s += spin(12, (i, a) =>
      g(
        a,
        54.6,
        '<text transform="rotate(' +
          -a +
          ')" text-anchor="middle" y="5" fill="#ffe7ab" font-size="14">' +
          ($("numbers").selectedIndex === 1
            ? "XII I II III IV V VI VII VIII IX X XI".split(" ")[i]
            : (i + (+$("time").value.slice(0, 2) >= 12 ? 12 : 0))
                .toString()
                .padStart(2, "0")) +
          "</text>",
      ),
    );
  const [h, min] = ((detail && $("time").value) || "10:08")
    .split(":")
    .map(Number);
  if (detail && $("hours").checked)
    s += spin(12, (i, a) =>
      g(a, 114, '<circle r="19" fill="#ffadbe66"/>' + bud(25, 1, 1.86)),
    );
  for (let [a, l, d] of [
    [h * 30 + min * 0.5, 49, 7],
    [min * 6, 76, 4],
  ])
    s +=
      '<path transform="rotate(' +
      a +
      ')" stroke="#ffe7ab" stroke-width="' +
      d +
      '" d="M0 6V-' +
      l +
      '"/>';
  return (
    '<svg viewBox="' +
    (w < 0 ? "-111 -111 222 222" : "-158 -158 316 316") +
    '">' +
    s +
    '<circle r="6" fill="#ffe7ab"/></svg>'
  );
}
const code = (m, i) => m + String(i).padStart(2, "0");
for (let [key, arr, sel, div] of [
  ["M", markers, "mark", "ms"],
  ["W", wreaths, "ring", "ws"],
]) {
  const isM = key === "M";
  $(sel).innerHTML =
    '<option value="0">Current ' + (isM ? "dashes" : "wreath") + "</option>";
  arr.forEach(([j, b, k, t, m], i) => {
    if (!isM && j === b) b = (b + 1) % 25;
    const label =
      code(key, i + 1) + " · " + (isM ? species[j][0] : arrangements[m]);
    $(sel).add(new Option(label, i + 1));
    let button = document.createElement("button");
    button.id = code(key, i + 1);
    button.innerHTML =
      face(isM ? i + 1 : 0, isM ? -1 : i + 1) +
      "<b>" +
      label +
      "</b><span>" +
      (isM ? "With " : species[j][0] + " &amp; ") +
      species[b][0].toLowerCase() +
      "</span>";
    button.onclick = () => {
      $(sel).value = i + 1;
      preview();
      $("studio").showModal();
    };
    $(div).append(button);
  });
}
function preview() {
  let m = +$("mark").value,
    w = +$("ring").value;
  $("face").innerHTML = face(m, w, true);
  $("pair").textContent = $("selection").textContent =
    (m ? code("M", m) : "Dashes") +
    "  +  " +
    (w ? code("W", w) : "Current wreath");
  document
    .querySelectorAll(".grid button.active")
    .forEach((e) => e.classList.remove("active"));
  if (m) $(code("M", m)).classList.add("active");
  if (w) $(code("W", w)).classList.add("active");
}
$("mark").value = 7;
$("ring").value = 24;
preview();
for (let k of ["mark", "ring", "numbers", "hours", "time"])
  $(k).oninput = preview;
$("reset").onclick = () => {
  $("mark").value = $("ring").value = 0;
  preview();
};
$("open").onclick = () => $("studio").showModal();
$("done").onclick = () => $("studio").close();
