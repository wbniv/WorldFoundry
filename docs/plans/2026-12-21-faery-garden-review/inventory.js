const palettes = [
  [
    "Original",
    ...["cream", "pink", "rose", "lilac", "peach", "blush", "white"].map((k) =>
      data.pal[k].slice(1),
    ),
  ],
  [
    "Moonmilk",
    "fffbe8",
    "9ddbea",
    "6589c9",
    "c6bcff",
    "ffdfa3",
    "d4f4ff",
    "f5fffc",
  ],
  [
    "Apricot",
    "fff1be",
    "ff9678",
    "da4650",
    "cd86a4",
    "ffb549",
    "ffcc98",
    "fffbed",
  ],
  [
    "Bluebell",
    "e2f5fc",
    "88b9fe",
    "605db3",
    "9690f7",
    "bfc7ff",
    "d5dafa",
    "f4f3ff",
  ],
  [
    "Berry",
    "ffe0bd",
    "ff6195",
    "ae315d",
    "a977d6",
    "ec725f",
    "ffc0df",
    "fff5fc",
  ],
  [
    "Meadow",
    "fff5b4",
    "e5a8ef",
    "c96091",
    "76d2b0",
    "ffbf58",
    "cce995",
    "f6ffe5",
  ],
];
const keys = ["cream", "pink", "rose", "lilac", "peach", "blush", "white"];
const color = (p, k) => "#" + p[keys.indexOf(k.replace("+", "")) + 1];
const patch = () => {
  let p = palettes[+$("palette").value];
  $("patch").innerHTML =
    '<rect width="1000" height="142" fill="#192e32"/>' +
    keys
      .map((key, i) => {
        let leaf =
          use("leaf", -1, 46, 1.55, 60) + use("leaf", -1, 48, 1.25, -65);
        let flower =
          spin(7, (j, a) =>
            g(
              a,
              0,
              '<path d="M0 0L-10 -26L0 -39L10 -26Z" fill="' +
                color(p, key) +
                '"/><path d="M0 0V-39L10 -26Z" fill="#47264f40"/>',
            ),
          ) + '<circle fill="#ffbd44" r="10"/>';
        return (
          '<g transform="translate(' +
          (72 + i * 142) +
          ' 48)">' +
          leaf +
          flower +
          '<text y="80" text-anchor="middle" fill="white" font-size="16">' +
          key +
          "</text></g>"
        );
      })
      .join("");
};
palettes.forEach(([n], i) => $("palette").add(new Option(n, i)));
$("palette").value = 1;
$("palette").onchange = patch;
patch();
const chip = (c) =>
  '<span class="chip" style="background:' + c + '"></span>' + c.toUpperCase();
$("flowers").innerHTML = tab(
  ["Flower", "Heads", ...palettes.map((p) => p[0])],
  data.flowers.map(([part, k, n]) => [
    ({
      Flowers: "Bank",
      Bell: "Bellflower",
      Crown: "Canopy",
      Lilies: "Lily",
      Hour: "Hour show",
    }[part] || part) +
      " · " +
      k.replace("+", ""),
    n,
    ...palettes.map((p) => chip(color(p, k))),
  ]),
);
$("controls").innerHTML = tab(
  ["Level setting", "Today", "Proposed default", "Live choices"],
  [
    [
      "Camera motion",
      "Journey",
      "Cottage walk",
      "Journey / Still / Cottage walk",
    ],
    ["Houses", "7 of 8", "12 of 16", "0–16, inclusive"],
    ["Window lights", "On", "On", "Off / On, follows dusk"],
    ["Cottage spill", "On", "On", "Off / On, independent of window emission"],
    [
      "Spill selection",
      "First eight",
      "Nearest lit",
      "First eight / Nearest lit",
    ],
    ["Hour markers", "Dashes", "Flowers · M07", "Dashes / selected flower set"],
    [
      "Clock surround",
      "Original",
      "Twin sprays · W24",
      "Bare / Original / selected surround",
    ],
    ["Hour flowers", "On", "On", "Off / On, retain counting animation"],
    ["Numerals", "None", "None", "None / Roman / Arabic"],
    [
      "Flower counts",
      "Fixed",
      "See planting table",
      "Separate counts for all seven families",
    ],
    ["Flower layout", "Fixed", "1", "Three repeatable Crabs layouts"],
    ["Flower spacing", "Fixed", "0.25 m", "0.10 / 0.25 / 0.55 m"],
    ["Garden hour glow", "Absent", "On", "Off / On, independent of the clock"],
    ["Scatter preview", "Absent", "Off", "Off / On, placement diagnostics"],
    [
      "Family palettes",
      "Original",
      "See planting table",
      "Original or 12 schemes per family",
    ],
    ["Residents", "6", "6", "0–6"],
    [
      "Flight, daily activities, fireflies, water, foliage",
      "All on",
      "All on",
      "Five independent switches",
    ],
    [
      "Bloom",
      "On",
      "On",
      "65% intensity and radius, threshold 15, softness 50, quality 3",
    ],
    ["Emission, exposure", "100%", "100%", "0–200% each"],
    [
      "Lantern light, lantern shadow, baked light, reflection",
      "All on",
      "All on",
      "Four independent switches",
    ],
    [
      "Compact composite, cull distant lights",
      "Both on",
      "Both on",
      "Independent GL optimizations",
    ],
    [
      "Scene bloom, conserve energy",
      "Both off",
      "Both off",
      "Keep glow selective. Each has its own switch.",
    ],
    [
      "Scene resolution, lighting view",
      "Auto, final",
      "Auto, final",
      "Full / Half / Third and diagnostic passes",
    ],
    ["Time of day", "Local", "Local", "Dawn / Day / Dusk / Night previews"],
    ["Show framerate", "On", "On", "Off during the share recording"],
  ],
);
$("textures").innerHTML = tab(
  ["Source", "Packed page", "Origin (px, lower left)", "Extent (px)", "Use"],
  [
    ["irradiance.tga", "PERM", "0, 0", "1024 × 512", "Indirect light · UV2"],
    ["gardenskynight.tga", "PERM", "1024, 0", "1024 × 256", "Night sky"],
    ["gardenskyday.tga", "PERM", "1024, 256", "1024 × 256", "Day sky"],
    ["gardenskywarm.tga", "PERM", "0, 512", "512 × 256", "Twilight sky"],
    ["garden.tga", "Mip 1 · base", "8, 8", "1024 × 1024", "Four surface tiles"],
  ],
);
const comma = (x) => x.toLocaleString("en-US");
let [tris, verts, slots, size] = data.totals;
const members = new Map();
for (const row of data.models) {
  const key = data.groups.shape[row[0]];
  if (!members.has(key)) members.set(key, []);
  members.get(key).push(row);
}
function union(rows, i) {
  return (
    [
      ...new Set(
        rows.flatMap((r) => String(r[i]).split(", ")).filter((v) => v !== "—"),
      ),
    ].join(", ") || "—"
  );
}
const unique = [...members].map(([key, rows]) => {
  const ref = rows[0];
  return [
    key,
    rows.length,
    ref[2],
    ref[3],
    union(rows, 5),
    union(rows, 6),
    ref[4],
    ref[7],
    ref[8],
    rows.reduce((n, r) => n + r[9], 0),
    rows.map((r) => r[0]).join(", "),
    union(rows, 11),
  ];
});
const uniqueTris = unique.reduce((n, r) => n + r[2], 0);
$("summary").innerHTML =
  "<b>" +
  unique.length +
  " unique shapes · " +
  comma(uniqueTris) +
  " triangles counted once</b><br>" +
  data.models.length +
  " exports · " +
  new Set(Object.values(data.groups.file)).size +
  " distinct IFF files by content · " +
  comma(tris) +
  " triangles · " +
  comma(verts) +
  " vertices · " +
  slots +
  " slots · " +
  comma(size) +
  " bytes across exports";
function textures(names) {
  if (names === "—") return "—";
  return names
    .split(", ")
    .map((n) => {
      const path = n.replace(".tga", ".png");
      return (
        '<a href="' +
        path +
        '" target="_blank" rel="noopener"><img alt="" src="' +
        path +
        '">' +
        n +
        "</a>"
      );
    })
    .join("");
}
let order = 1,
  dir = -1,
  filtered,
  selected;
function catalog() {
  const query = $("find").value.trim().toLowerCase();
  filtered = unique
    .filter((r) =>
      members
        .get(r[0])
        .some((row) => row.join(" ").toLowerCase().includes(query)),
    )
    .sort(
      (a, b) =>
        dir *
        (typeof a[order] === "string"
          ? a[order].localeCompare(b[order], undefined, { numeric: true })
          : a[order] - b[order]),
    );
  $("count").textContent =
    filtered.length +
    " shapes · " +
    filtered.reduce((a, r) => a + r[1], 0) +
    " exports · " +
    comma(filtered.reduce((a, r) => a + r[2], 0)) +
    " triangles";
  const headers = [
    "Geometry",
    "Uses",
    "Triangles",
    "Vertices",
    "All maps",
    "Shaders",
    "Slots",
    "UV2",
    "Poses",
    "Bytes (all)",
    "Exports",
    "Source colours / tiles",
  ];
  $("catalog").innerHTML = tab(
    headers.map((h, i) => h + (i === order ? (dir === 1 ? " ↑" : " ↓") : "")),
    filtered.map(([k, uses, tri, v, tex, ...rest], i) => [
      '<button class="mini" data-id="' +
        i +
        '" aria-label="Inspect ' +
        k +
        '"><canvas width="232" height="168" data-name="' +
        k +
        '"></canvas>' +
        k +
        "</button>",
      uses,
      comma(tri),
      comma(v),
      '<div class="maps">' + textures(tex) + "</div>",
      ...rest.map(comma),
    ]),
  );
  $("catalog")
    .querySelectorAll("tbody tr")
    .forEach((tr) =>
      [...tr.cells].forEach((td, i) => (td.dataset.label = headers[i])),
    );
  thumbnails();
  $("catalog")
    .querySelectorAll("th")
    .forEach(
      (th, i) =>
        (th.onclick = () => {
          dir = i === order ? -dir : 1;
          order = i;
          $("sortModels").value =
            (dir === -1 && i !== 0) || (dir === 1 && i === 0) ? String(i) : "";
          catalog();
        }),
    );
  $("catalog")
    .querySelectorAll("button")
    .forEach(
      (button) =>
        (button.onclick = () => {
          selected = +button.dataset.id;
          initialAngle();
          $("viewer").showModal();
          setSpin(!matchMedia("(prefers-reduced-motion: reduce)").matches);
        }),
    );
}

const meshData = (async () => {
  const bytes = Uint8Array.from(atob(compressed), (c) => c.charCodeAt(0));
  return new Response(
    new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip")),
  ).json();
})();
async function inspect() {
  const meshes = await meshData;
  const [name, id, t, v, m, tx, fx, uv, poses, bytes, gate, keys] = members.get(
    filtered[selected][0],
  )[+$("variant").value];
  $("modelTitle").textContent = name;
  if ($("variantMaps").dataset.current !== name) {
    $("variantMaps").innerHTML = textures(tx);
    $("variantMaps").dataset.current = name;
  }
  $("desc").textContent =
    comma(t) +
    " triangles · " +
    comma(v) +
    " vertices · " +
    m +
    " slots · " +
    comma(bytes) +
    " bytes · gate " +
    gate +
    " · " +
    fx +
    " · " +
    keys;
  drawModel(
    $("mesh"),
    meshes[name],
    +$("yaw").value,
    +$("pitch").value,
    $("edges").checked,
  );
}
function angle(name) {
  if (/^(Labels|Dial|Hand|Hour|Wreath|Window)/.test(name)) return [9, 7];
  if (/^(Ripple|Lilies|Garden$|Flowers|Hills)/.test(name)) return [22, 49];
  return [24, 15];
}
$("variant").onchange = inspect;
function initialAngle() {
  const choices = members.get(filtered[selected][0]);
  $("variant").replaceChildren(
    ...choices.map(([name, id], i) => new Option(name + "  ·  " + id, i)),
  );
  const match = choices.findIndex((row) =>
    row.join(" ").toLowerCase().includes($("find").value.trim().toLowerCase()),
  );
  $("variant").selectedIndex = Math.max(0, match);
  const [yaw, pitch] = angle(filtered[selected][0]);
  $("yaw").value = yaw;
  $("pitch").value = pitch;
  inspect();
}
const cache = new Map();
async function thumbnails() {
  const meshes = await meshData;
  for (const canvas of $("catalog").querySelectorAll(".mini canvas")) {
    if (!canvas.isConnected) break;
    const name = canvas.dataset.name;
    if (!cache.has(name)) {
      const source = document.createElement("canvas");
      source.width = canvas.width;
      source.height = canvas.height;
      drawModel(source, meshes[name], ...angle(name), false);
      cache.set(name, source);
      if (cache.size % 10 === 0) await new Promise(requestAnimationFrame);
    }
    canvas.getContext("2d").drawImage(cache.get(name), 0, 0);
  }
}
function drawModel(canvas, [points, faces], yaw, pitch, wire) {
  const ctx = canvas.getContext("2d");
  const turn = (yaw * Math.PI) / 180,
    tilt = (pitch * Math.PI) / 180;
  const rot = points.map(([x, y, z]) => {
    let u = x * Math.cos(turn) - y * Math.sin(turn),
      v = x * Math.sin(turn) + y * Math.cos(turn);
    return [
      u,
      -z * Math.cos(tilt) - v * Math.sin(tilt),
      v * Math.cos(tilt) - z * Math.sin(tilt),
    ];
  });
  // Use the same centre and scale through a revolution.
  const centre = seq(3).map((i) => {
    const values = points.map((p) => p[i]);
    return (Math.min(...values) + Math.max(...values)) / 2;
  });
  let radius = 0,
    height = 0;
  for (let [x, y, z] of points) {
    const r = Math.hypot(x - centre[0], y - centre[1]);
    radius = Math.max(radius, r);
    height = Math.max(
      height,
      Math.abs(z - centre[2]) * Math.cos(tilt) + r * Math.abs(Math.sin(tilt)),
    );
  }
  const scale = 0.455 * Math.min(canvas.width / radius, canvas.height / height);
  const u = centre[0] * Math.cos(turn) - centre[1] * Math.sin(turn);
  const v = centre[0] * Math.sin(turn) + centre[1] * Math.cos(turn);
  for (let a of rot) {
    a[0] = (a[0] - u) * scale + canvas.width / 2;
    a[1] =
      (a[1] + centre[2] * Math.cos(tilt) + v * Math.sin(tilt)) * scale +
      canvas.height / 2;
  }
  const buffer = imageBuffer(canvas);
  for (let [a, b, c, col] of faces)
    triangle(buffer, rot[a], rot[b], rot[c], col, wire, scale);
  ctx.putImageData(buffer.image, 0, 0);
}
let spinId, lastTick, drag;
function setSpin(on) {
  cancelAnimationFrame(spinId);
  spinId = null;
  $("spin").textContent = on ? "Pause" : "Rotate";
  if (!on) return;
  lastTick = performance.now();
  function tick(t) {
    if (!$("viewer").open) return;
    if (t - lastTick >= 33) {
      $("yaw").value =
        ((+$("yaw").value + 180 + Math.min(100, t - lastTick) * 0.026) % 360) -
        180;
      lastTick = t;
      inspect();
    }
    spinId = requestAnimationFrame(tick);
  }
  spinId = requestAnimationFrame(tick);
}
$("spin").onclick = () => setSpin(!spinId);
$("viewer").onclose = () => setSpin(false);
$("mesh").onpointerdown = (e) => {
  setSpin(false);
  drag = [e.clientX, e.clientY, +$("yaw").value, +$("pitch").value];
  $("mesh").setPointerCapture(e.pointerId);
};
$("mesh").onlostpointercapture = () => {
  drag = null;
};
$("mesh").onpointermove = (e) => {
  if (!drag) return;
  $("yaw").value = ((drag[2] + (e.clientX - drag[0]) * 0.6 + 3780) % 360) - 180;
  $("pitch").value = drag[3] + (e.clientY - drag[1]) * 0.5;
  inspect();
};
for (let k of ["yaw", "pitch"])
  $(k).oninput = () => {
    setSpin(false);
    inspect();
  };
$("edges").oninput = inspect;
$("close").onclick = () => $("viewer").close();
for (let [id, d] of [
  ["prev", -1],
  ["following", 1],
])
  $(id).onclick = () => {
    selected = (selected + d + filtered.length) % filtered.length;
    initialAngle();
  };
// Orthographic inspection and perspective survey share a per-pixel depth test.
function imageBuffer(canvas) {
  const w = canvas.width,
    h = canvas.height,
    image = new ImageData(w, h);
  return { w, h, image, z: new Float32Array(w * h).fill(Infinity) };
}
function triangle(buffer, a, b, c, col, wire, scale) {
  const { w, h, z, image } = buffer;
  const x0 = Math.max(0, Math.floor(Math.min(a[0], b[0], c[0]))),
    x1 = Math.min(w - 1, Math.ceil(Math.max(a[0], b[0], c[0])));
  const y0 = Math.max(0, Math.floor(Math.min(a[1], b[1], c[1]))),
    y1 = Math.min(h - 1, Math.ceil(Math.max(a[1], b[1], c[1])));
  if (x0 > x1 || y0 > y1) return;
  let dx = b[0] - a[0],
    dy = b[1] - a[1],
    dz = (b[2] - a[2]) * scale,
    ex = c[0] - a[0],
    ey = c[1] - a[1],
    ez = (c[2] - a[2]) * scale;
  let nx = dy * ez - dz * ey,
    ny = dz * ex - dx * ez,
    nz = dx * ey - dy * ex;
  if (Math.abs(nz) < 1e-8) return;
  const light = scale
    ? 0.52 +
      0.48 *
        Math.abs((-0.32 * nx - 0.62 * ny + 0.71 * nz) / Math.hypot(nx, ny, nz))
    : 0.93;
  const r = ((col >> 16) & 255) * light,
    g = ((col >> 8) & 255) * light,
    blue = (col & 255) * light;
  const threshold = wire
    ? (Math.max(
        Math.hypot(dx, dy),
        Math.hypot(ex, ey),
        Math.hypot(dx - ex, dy - ey),
      ) *
        0.48) /
      Math.abs(nz)
    : 0;
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++) {
      let u = ((x - a[0]) * ey - (y - a[1]) * ex) / nz,
        v = (dx * (y - a[1]) - dy * (x - a[0])) / nz,
        t = 1 - u - v;
      if (u < 0 || v < 0 || t < 0) continue;
      const at = y * w + x,
        depth = t * a[2] + u * b[2] + v * c[2];
      if (z[at] <= depth) continue;
      z[at] = depth;
      let edge = wire && Math.min(t, u, v) < threshold;
      image.data[4 * at] = edge ? 21 : r;
      image.data[4 * at + 1] = edge ? 36 : g;
      image.data[4 * at + 2] = edge ? 53 : blue;
      image.data[4 * at + 3] = 255;
    }
}
let pending;
function queueScene() {
  if (!$("surveyView").open) return;
  clearTimeout(pending);
  pending = setTimeout(perspective, 90);
}
async function perspective() {
  const meshes = await meshData;
  const canvas = $("perspective"),
    buf = imageBuffer(canvas);
  const j = +$("route").value;
  const [x, y, z, u, v, w] = data.paths[j % 2][j === 2 ? 0 : +$("along").value];
  const az = Math.atan2(v - y, u - x),
    elev = Math.atan2(w - z, Math.hypot(v - y, u - x)),
    sin = Math.sin,
    cos = Math.cos;
  const f = (buf.h * 0.5) / Math.tan(Math.PI / 6);
  function project(a, b, c) {
    let front = (a - x) * cos(az) + (b - y) * sin(az);
    let d = front * cos(elev) + (c - z) * sin(elev);
    if (d < 0.32) return null;
    return [
      buf.w / 2 + (f * ((a - x) * sin(az) - (b - y) * cos(az))) / d,
      buf.h / 2 - (f * ((c - z) * cos(elev) - front * sin(elev))) / d,
      -1 / d,
    ];
  }
  function drawMesh(name, origin, points, faces) {
    const rot = points.map(([a, b, c]) =>
      project(a + origin[0], b + origin[1], c + origin[2]),
    );
    for (let [ai, bi, ci, color] of faces) {
      let a = rot[ai],
        b = rot[bi],
        c = rot[ci];
      if (!a || !b || !c) continue;
      if (color === 0xffffff)
        color =
          name === "OldOak"
            ? 0x673e2a
            : name === "Bridge"
              ? 0x9d9986
              : 0xc7bca5;
      if (name.startsWith("Window")) color = 0xffef78;
      triangle(buf, a, b, c, color, false, 0);
    }
  }
  for (let [name, origin] of Object.entries(data.origins)) {
    if (
      /^(Garden|Labels|Tool|Hand|Faery|Spark|Hour|Ripple|Fall|Boat|Porch)/.test(
        name,
      )
    )
      continue;
    if (/^(Cap|Window)/.test(name)) {
      let n = +name.match(/\d+/)[0];
      if (n >= +$("density").value) continue;
      if (j === 1 && n === 3) origin = [...origin.slice(0, 2), origin[2] + 7.5];
    }
    drawMesh(name, origin, ...meshes[name]);
  }
  if (j === 1 && +$("density").value >= 4) {
    const foot = seq(24).map((i) => [
      3.6 * cos((i * Math.PI) / 6),
      3.6 * sin((i * Math.PI) / 6),
      i < 12 ? 0 : 7.7,
    ]);
    drawMesh(
      "Ledge",
      [6, 26, 0],
      foot,
      seq(12).flatMap((i) => [
        [i, (i + 1) % 12, i + 12, 0x827d68],
        [i + 12, (i + 1) % 12, ((i + 1) % 12) + 12, 0x898772],
      ]),
    );
  }
  canvas.getContext("2d").putImageData(buf.image, 0, 0);
}
$("surveyView").ontoggle = queueScene;
for (let k of ["route", "along", "density"])
  $(k).addEventListener("input", () => {
    if (timer) $("play").click();
    queueScene();
  });

catalog();
$("find").oninput = catalog;

$("sortModels").onchange = (e) => {
  order = +e.target.value;
  dir = order === 0 ? 1 : -1;
  catalog();
};
const nav = document.querySelector("nav");
new ResizeObserver(() =>
  document.documentElement.style.setProperty(
    "--nav-height",
    (getComputedStyle(nav).position === "sticky" ? nav.offsetHeight : 0) + "px",
  ),
).observe(nav);
