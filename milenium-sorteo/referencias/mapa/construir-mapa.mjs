// Convierte los datos de OpenStreetMap (data/osm-villa-luzuriaga.json) en una
// ciudad estilizada: calles, plaza, edificios y árboles generados a lo largo de
// las manzanas reales, y la ruta Plaza Armada Argentina → Bermúdez → Arieta 524.
// Uso: node scripts/construir-mapa.mjs  (escribe src/map-data.json)
import fs from 'node:fs';

const osm = JSON.parse(fs.readFileSync(new URL('../data/osm-villa-luzuriaga.json', import.meta.url)));

// Proyección local en metros: x = este, z = sur (convención de three.js)
const LAT0 = -34.6623, LON0 = -58.5839;
const KX = Math.cos((LAT0 * Math.PI) / 180) * 111320, KZ = 110540;
const P = (p) => [(p.lon - LON0) * KX, -(p.lat - LAT0) * KZ];
const r1 = (v) => Math.round(v * 10) / 10;

// RNG determinístico para que el render sea siempre igual
let seed = 1999;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);

const WIDTH = { secondary: 16, tertiary: 13, residential: 10, living_street: 7, footway: 2.4 };
const LIMIT = 620;

const streets = [];
const parks = [];
for (const e of osm.elements) {
  const pts = e.geometry.map(P);
  if (e.tags.highway && WIDTH[e.tags.highway]) {
    streets.push({ name: e.tags.name || '', type: e.tags.highway, w: WIDTH[e.tags.highway], pts: pts.map(([x, z]) => [r1(x), r1(z)]) });
  } else if (e.tags.leisure === 'park') {
    parks.push({ name: e.tags.name || '', pts: pts.map(([x, z]) => [r1(x), r1(z)]) });
  }
}

// --- utilidades geométricas
const segs = [];
for (const s of streets) {
  if (s.type === 'footway') continue;
  for (let i = 0; i < s.pts.length - 1; i++) segs.push({ a: s.pts[i], b: s.pts[i + 1], hw: s.w / 2 });
}
const distSeg = ([px, pz], [ax, az], [bx, bz]) => {
  const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz || 1;
  let t = ((px - ax) * dx + (pz - az) * dz) / l2;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (ax + t * dx), pz - (az + t * dz));
};
const clearance = (p) => {
  let m = Infinity;
  for (const s of segs) m = Math.min(m, distSeg(p, s.a, s.b) - s.hw);
  return m;
};
const inPoly = ([x, z], poly) => {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, zi] = poly[i], [xj, zj] = poly[j];
    if (zi > z !== zj > z && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) c = !c;
  }
  return c;
};
const inPark = (p) => parks.some((pk) => inPoly(p, pk.pts));

// --- ruta: Plaza de Barrio Marina (Plaza Armada Argentina) → Bermúdez (NE) → giro a la izquierda en Arieta → N° 524
const ll = (lat, lon) => P({ lat, lon });
const hwEls = osm.elements.filter((e) => e.tags.highway && WIDTH[e.tags.highway]);
const wayPts = (id) => streets[hwEls.findIndex((e) => e.id === id)].pts;

// Bermúdez desde la plaza, rodeando la rotonda (sentido antihorario) y siguiendo hasta Arieta
const berm = [
  ...wayPts(330779518).slice(-4), // (61,211) … (124,144)
  ...wayPts(1384576086).slice(1, -1), // media vuelta a la rotonda
  ...wayPts(28901770), // (150,122) … (215,53)
];
// Rotonda junto a la plaza (verificada con la captura del mapa)
const ROUNDABOUT = { c: [136.5, 131.5], r: 11 };
const arieta = [...wayPts(48800974)]; // (215,53) → noroeste, termina en Triunvirato
// El local está en la esquina de Arieta y Triunvirato (foto de la fachada), a mano derecha.
// OSM ubica el N° 524 a ~30 m; lo acercamos a la esquina: 15 m antes del cruce.
const SHOP_RAW = (() => {
  const c = arieta[arieta.length - 1], p = arieta[arieta.length - 2];
  const l = Math.hypot(c[0] - p[0], c[1] - p[1]);
  const d = [(c[0] - p[0]) / l, (c[1] - p[1]) / l];
  const right = [-d[1], d[0]];
  return [c[0] - d[0] * 15 + right[0] * 8, c[1] - d[1] * 15 + right[1] * 8];
})();
void ll;
// proyectar el local sobre Arieta para cortar la ruta en la puerta
let best = { d: Infinity };
for (let i = 0; i < arieta.length - 1; i++) {
  const [ax, az] = arieta[i], [bx, bz] = arieta[i + 1];
  const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz;
  const t = Math.max(0, Math.min(1, ((SHOP_RAW[0] - ax) * dx + (SHOP_RAW[1] - az) * dz) / l2));
  const q = [ax + t * dx, az + t * dz];
  const d = Math.hypot(q[0] - SHOP_RAW[0], q[1] - SHOP_RAW[1]);
  if (d < best.d) best = { d, i, q };
}
const route = [...berm, ...arieta.slice(1, best.i + 1), best.q].map(([x, z]) => [r1(x), r1(z)]);
const turnIndex = berm.length - 1; // vértice de Bermúdez y Arieta

// Lado del local respecto a la calle y punto de la fachada
const shopSide = Math.sign(
  (arieta[best.i + 1][0] - arieta[best.i][0]) * (SHOP_RAW[1] - arieta[best.i][1]) -
    (arieta[best.i + 1][1] - arieta[best.i][1]) * (SHOP_RAW[0] - arieta[best.i][0]),
);
const dir = (() => {
  const [ax, az] = arieta[best.i], [bx, bz] = arieta[best.i + 1];
  const l = Math.hypot(bx - ax, bz - az);
  return [(bx - ax) / l, (bz - az) / l];
})();
const normal = [-dir[1] * shopSide, dir[0] * shopSide]; // apunta desde la calle hacia el local
const SHOP_FRONT = [best.q[0] + normal[0] * (6.5 + 1.5), best.q[1] + normal[1] * (6.5 + 1.5)];

// Cuadras: cruces de calles a lo largo de la ruta
const len = (pts) => pts.reduce((a, p, i) => (i ? a + Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) : 0), 0);

// --- edificios a lo largo de las manzanas
const buildings = [];
const trees = [];
const occ = new Map();
const key = (x, z) => `${Math.floor(x / 6)},${Math.floor(z / 6)}`;
const free = (x, z, r) => {
  for (let i = -2; i <= 2; i++)
    for (let j = -2; j <= 2; j++) {
      for (const b of occ.get(`${Math.floor(x / 6) + i},${Math.floor(z / 6) + j}`) || [])
        if (Math.hypot(b[0] - x, b[1] - z) < (b[2] + r) * 0.82) return false;
    }
  return true;
};
const mark = (x, z, r) => {
  const k = key(x, z);
  if (!occ.has(k)) occ.set(k, []);
  occ.get(k).push([x, z, r]);
};
// reservar el lote del local
mark(SHOP_FRONT[0] + normal[0] * 7, SHOP_FRONT[1] + normal[1] * 7, 8);

for (const s of streets) {
  if (s.type === 'footway') continue;
  for (let i = 0; i < s.pts.length - 1; i++) {
    const [ax, az] = s.pts[i], [bx, bz] = s.pts[i + 1];
    const L = Math.hypot(bx - ax, bz - az);
    if (L < 8) continue;
    const ux = (bx - ax) / L, uz = (bz - az) / L, nx = -uz, nz = ux;
    const rot = Math.atan2(ux, uz);
    for (const side of [1, -1]) {
      let t = 4;
      while (t < L - 4) {
        const w = 7 + rnd() * 8;
        const d = 10 + rnd() * 12;
        const off = s.w / 2 + 3.2 + d / 2;
        const cx = ax + ux * (t + w / 2) + nx * side * off;
        const cz = az + uz * (t + w / 2) + nz * side * off;
        t += w + 0.6 + (rnd() < 0.12 ? 6 : 0);
        if (Math.abs(cx) > LIMIT || Math.abs(cz) > LIMIT) continue;
        const hw = w / 2, hd = d / 2;
        const corners = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([a, b]) => [cx + ux * a + nx * b, cz + uz * a + nz * b]);
        if (corners.some((c) => clearance(c) < 2.4) || inPark([cx, cz]) || corners.some(inPark)) continue;
        const r = Math.min(w, d) / 2;
        if (!free(cx, cz, r)) continue;
        mark(cx, cz, r);
        const tall = rnd();
        const h = tall > 0.97 ? 18 + rnd() * 14 : tall > 0.8 ? 9 + rnd() * 5 : 3.5 + rnd() * 4.5;
        const shade = Math.floor(rnd() * 4);
        buildings.push([r1(cx), r1(cz), r1(w), r1(d), r1(h), Math.round(rot * 1000) / 1000, shade]);
      }
      // árboles de vereda
      let tt = 5 + rnd() * 6;
      while (tt < L - 5) {
        const off = s.w / 2 + 1.6;
        const x = ax + ux * tt + nx * side * off, z = az + uz * tt + nz * side * off;
        tt += 11 + rnd() * 12;
        if (Math.abs(x) > LIMIT || Math.abs(z) > LIMIT) continue;
        if (clearance([x, z]) < 1.0 || rnd() < 0.25) continue;
        // despejar la vista frente al local para el plano a nivel de calle
        if (Math.hypot(x - SHOP_FRONT[0], z - SHOP_FRONT[1]) < 30) continue;
        trees.push([r1(x), r1(z), r1(1.8 + rnd() * 1.4)]);
      }
    }
  }
}
// árboles en la plaza
for (const pk of parks) {
  const xs = pk.pts.map((p) => p[0]), zs = pk.pts.map((p) => p[1]);
  for (let k = 0; k < 400; k++) {
    const x = Math.min(...xs) + rnd() * (Math.max(...xs) - Math.min(...xs));
    const z = Math.min(...zs) + rnd() * (Math.max(...zs) - Math.min(...zs));
    if (!inPoly([x, z], pk.pts) || clearance([x, z]) < 4) continue;
    if (trees.some((t) => Math.hypot(t[0] - x, t[1] - z) < 7)) continue;
    trees.push([r1(x), r1(z), r1(2.6 + rnd() * 1.6)]);
  }
}
// árboles en la isla de la rotonda
trees.push([ROUNDABOUT.c[0], ROUNDABOUT.c[1], 3.4]);
for (let k = 0; k < 4; k++) {
  const a = (k / 4) * Math.PI * 2 + 0.4;
  trees.push([r1(ROUNDABOUT.c[0] + Math.cos(a) * 6), r1(ROUNDABOUT.c[1] + Math.sin(a) * 6), 2.2]);
}

const plaza = parks.find((p) => /Armada/.test(p.name)) || parks[0];
const plazaC = plaza.pts.reduce((a, p) => [a[0] + p[0] / plaza.pts.length, a[1] + p[1] / plaza.pts.length], [0, 0]);

const out = {
  attribution: '© colaboradores de OpenStreetMap (ODbL)',
  streets,
  parks,
  buildings,
  trees,
  route,
  turnIndex,
  shop: { street: best.q.map(r1), front: SHOP_FRONT.map(r1), normal: normal.map((v) => Math.round(v * 1000) / 1000) },
  plaza: { name: 'Plaza de Barrio Marina', center: plazaC.map(r1) },
  roundabout: ROUNDABOUT,
  lengths: { bermudez: Math.round(len(berm)), arieta: Math.round(len(route.slice(turnIndex))), total: Math.round(len(route)) },
};
fs.writeFileSync(new URL('../src/map-data.json', import.meta.url), JSON.stringify(out));

// Cruces a lo largo de la ruta (para contar cuadras)
const routeSegs = route.slice(1).map((p, i) => [route[i], p]);
const crossings = new Set();
for (const s of streets) {
  if (s.type === 'footway' || /Bermúdez|Arieta/.test(s.name)) continue;
  for (const p of s.pts) {
    if (routeSegs.some(([a, b]) => distSeg(p, a, b) < 6)) crossings.add(s.name);
  }
}
console.log({ buildings: buildings.length, trees: trees.length, route: route.length, ...out.lengths, crossings: [...crossings], shop: out.shop, plaza: out.plaza });
