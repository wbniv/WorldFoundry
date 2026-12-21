const $ = (id) => document.getElementById(id),
  seq = (n) => Array.from({ length: n }, (_, i) => i),
  tab = (head, rows) =>
    '<div class="scroll"><table><thead><tr>' +
    head.map((x) => "<th>" + x + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (a) => "<tr>" + a.map((x) => "<td>" + x + "</td>").join("") + "</tr>",
      )
      .join("") +
    "</tbody></table></div>";
const xy = ([x, y]) => [10 * x, -10 * y].join(","),
  dot = (x, y, r, c, e = "") =>
    '<circle cx="' +
    x * 10 +
    '" cy="' +
    -y * 10 +
    '" r="' +
    r * 10 +
    '" fill="' +
    c +
    '" ' +
    e +
    "/>",
  txt = (x, y, t) =>
    '<text x="' +
    x * 10 +
    '" y="' +
    -y * 10 +
    '" text-anchor="middle">' +
    t +
    "</text>";
$("now").textContent =
  data.lengths[0] +
  " m per lap. All nine knots sit south of the houses. The camera moves only 12 m across the garden between knots. The oak can mask the back row.";
$("next").textContent =
  data.lengths[1] +
  " m per lap. Look up from the western doors, rise above the bellflowers and cross the stream to the eastern lane. Test clearances before baking.";
function map() {
  let h = +$("density").value,
    r = +$("route").value,
    p = data.paths[r % 2][r === 2 ? 0 : +$("along").value],
    [x, y, z, a, b, c] = p,
    q = Math.atan2(b - y, a - x);
  $("n").value = h;
  let s = seq(11)
    .map(
      (i) =>
        '<path stroke="#234443" d="M' +
        (100 * i - 500) +
        " -350v690 M-530 " +
        (100 * i - 300) +
        'h1060"/>',
    )
    .join("");
  s +=
    '<path fill="#26556a" d="M40 -350V-140L30 -90L20 -10L-10 50L-40 110L-70 180L-79 340H169L160 180L140 110L130 50L120 -10L110 -90L100 -140V-350Z"/><rect x="0" y="-100" width="140" height="20" fill="#a98468"/>' +
    dot(-10, 10.9, 5.68, "#6b4932") +
    txt(-10, 11, "Oak") +
    dot(-10, 5, 1, "#ffcb62") +
    txt(-10, 2, "Dial") +
    txt(7, 9, "Bridge") +
    txt(6, -19, "Pond") +
    txt(7, 20, "Falls") +
    txt(-3, -5, "Bench") +
    txt(-46, -29, "10 m") +
    '<path stroke="#fff" d="M-510 300h100"/>' +
    txt(-47, 30, "+Y ↑");
  for (let [u, v] of data.beds || []) s += dot(u, v, 0.21, "#eba4b2");
  s +=
    '<polygon fill="#fff2ab22" stroke="#ffe6aa55" points="' +
    [
      p,
      ...seq(26).map((i) => [
        x + 29 * Math.cos(q + (i / 25 - 0.5) * 1.597),
        y + 29 * Math.sin(q + (i / 25 - 0.5) * 1.597),
      ]),
    ]
      .map(xy)
      .join(" ") +
    '"/>';
  data.sites.forEach(([u, v, w, k], i) => {
    s +=
      dot(
        u,
        v,
        w * 0.43 * 1.39,
        i < h ? ["#ad4339", "#835ead", "#bb496e", "#e28662"][k] : "#193536",
        'stroke="' +
          (i >= 8 ? "#ffda99" : "#ffedcf") +
          '" stroke-width="2" ' +
          (i >= 8 ? 'stroke-dasharray="4 4"' : ""),
      ) + txt(u, v - 0.4, i + 1);
    if (i < h) s += dot(u, v - w * 0.43, 0.45, "#ffd16c");
  });
  data.paths.forEach((l, j) => {
    let color = j ? "#ffca76" : "#94e3ff";
    s +=
      '<polyline points="' +
      l.map(xy).join(" ") +
      '" fill="none" stroke="' +
      color +
      '" stroke-width="3"/>';
    for (let [u, v] of data.knots[j]) s += dot(u, v, 0.48, color);
  });
  $("map").innerHTML =
    s +
    txt(0, -30, "Still") +
    '<polyline points="' +
    [p, [a, b]].map(xy).join(" ") +
    '" stroke="white" stroke-width="2" stroke-dasharray="4 3"/>' +
    dot(x, y, 0.84, "white") +
    dot(a, b, 0.55, "white");
  $("read").textContent =
    "Eye  (" +
    p
      .slice(0, 3)
      .map((v) => v.toFixed(1))
      .join(", ") +
    ")   →   aim  (" +
    p
      .slice(3)
      .map((v) => v.toFixed(1))
      .join(", ") +
    ") m";
}
for (let k of ["route", "along", "density"]) $(k).oninput = map;
let timer;
$("play").onclick = () => {
  if (timer) {
    clearInterval(timer);
    timer = null;
    queueScene();
    $("play").textContent = "Play";
  } else {
    if ($("route").value == 2) $("route").value = 1;
    timer = setInterval(() => {
      $("along").value = (+$("along").value + 2) % 801;
      map();
    }, 60);
    $("play").textContent = "Pause";
  }
};
map();
$("coords").innerHTML = data.knots
  .map(
    (l, j) =>
      "<h3>" +
      ["Journey", "Cottage walk"][j] +
      "</h3>" +
      tab(
        ["Knot", "Eye X, Y, Z", "Aim X, Y, Z"],
        l.map((p, i) => [
          i + 1,
          p.slice(0, 3).join(", "),
          p.slice(3).join(", "),
        ]),
      ),
  )
  .join("");
$("sites").innerHTML =
  "<details><summary>Site register · 8 built and 8 proposed</summary>" +
  tab(
    ["Site", "Status", "X", "Y", "Width parameter", "Cap"],
    data.sites.map(([x, y, w, k], i) => [
      i + 1,
      i < 7 ? "Default" : i === 7 ? "Optional" : "Proposed",
      x,
      y,
      w,
      ["Red", "Plum", "Rose", "Peach"][k],
    ]),
  ) +
  "</details>";
$("sites").insertAdjacentHTML(
  "beforeend",
  "<h3>Can we see the front door?</h3><p>Only four of eight doors pass a central framing and sightline test on Journey. The waterfall hides site 4 even on the wider route. Raise this cottage by 7.5 m on a stone ledge over the cascade and lift its windows, spill source and landing point with it. This change and the wider route give all sixteen doors at least one clear sample.</p><p>Each column counts clear samples out of 200 equally spaced spline parameters. Select a count to jump to the nearest clear sample for that door. Pink dots mark the existing banks, bridge flowers and lilies. A gold dot marks each enabled door.</p>" +
    tab(
      [
        "Cottage",
        "Journey · 8 sites",
        "Walk · 16 sites",
        "Walk · closest clear eye (m)",
      ],
      data.sites.map((site, i) => {
        let row = [i + 1];
        for (let j of [0, 1]) {
          let [hits, step] = data.views[j][i] || [null, null];
          row.push(
            hits
              ? '<button onclick="viewDoor(' +
                  j +
                  "," +
                  step +
                  "," +
                  i +
                  ')">' +
                  hits +
                  " / 200 ↗</button>"
              : hits === 0
                ? "0 / 200"
                : "—",
          );
          if (j)
            row.push(
              step === null
                ? "—"
                : data.paths[1][step]
                    .slice(0, 3)
                    .map((n) => n.toFixed(1))
                    .join(", "),
            );
        }
        return row;
      }),
    ) +
    "<details><summary>How the sightline test works</summary><p>Cast a segment from each eye to a point just in front of the doorway, with the camera facing its front side. Keep targets within about 70% of half-width and 80% of half-height at 16:9 and 60° vertical field of view. Test the oak, cottages, rocks, bridge, bank flowers, bells and other static foreground meshes as double-sided triangles. Exclude distant hills, terrain, canopy, flying actors and animated effects. Results predict centre-point visibility. The proposed foundations and extra beds, the entire façade and the duration of an unobstructed view still need in-game verification.</p></details>",
);
function viewDoor(j, step, i) {
  if (timer) $("play").click();
  $("density").value = j ? 16 : 8;
  $("route").value = j;
  $("along").value = step;
  map();
  let [x, y, w] = data.sites[i];
  $("map").insertAdjacentHTML(
    "beforeend",
    dot(x, y, w * 0.65, "none", 'stroke="white" stroke-width="3"'),
  );
  $("read").textContent = "Door " + (i + 1) + "  ·  " + $("read").textContent;
  $("surveyView").open = true;
  queueScene();
  $("walk").scrollIntoView();
}
