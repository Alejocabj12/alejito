import map from './map-data.json';
import { T } from './timeline';

export type V2 = [number, number];
export const ROUTE = map.route as V2[];

const cum: number[] = [0];
for (let i = 1; i < ROUTE.length; i++) {
  cum.push(cum[i - 1] + Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]));
}
export const ROUTE_LEN = cum[cum.length - 1];
export const TURN_S = cum[map.turnIndex];

export const pointAt = (s: number): V2 => {
  const t = Math.max(0, Math.min(ROUTE_LEN, s));
  let i = 1;
  while (i < cum.length - 1 && cum[i] < t) i++;
  const a = ROUTE[i - 1], b = ROUTE[i];
  const k = (t - cum[i - 1]) / (cum[i] - cum[i - 1] || 1);
  return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
};

/** Puntos de la ruta desde 0 hasta s (incluye el punto final interpolado). */
export const routeUntil = (s: number): V2[] => {
  const t = Math.max(0, Math.min(ROUTE_LEN, s));
  const out: V2[] = [ROUTE[0]];
  for (let i = 1; i < ROUTE.length && cum[i] < t; i++) out.push(ROUTE[i]);
  out.push(pointAt(t));
  return out;
};

/** Rumbo suavizado (radianes, 0 = norte, positivo hacia el este). Redondea los giros. */
export const headingAt = (s: number, win = 45): number => {
  let x = 0, z = 0;
  const N = 12;
  for (let i = 0; i <= N; i++) {
    const a = s - win + (2 * win * i) / N;
    const p = pointAt(a - 4), q = pointAt(a + 4);
    const dx = q[0] - p[0], dz = q[1] - p[1];
    const l = Math.hypot(dx, dz) || 1;
    const wgt = 1 - Math.abs(i - N / 2) / (N / 2 + 1);
    x += (dx / l) * wgt;
    z += (dz / l) * wgt;
  }
  return Math.atan2(x, -z);
};

// Interpolación cúbica monótona (sin rebotes) entre puntos clave (frame, metros).
const pchip = (xs: number[], ys: number[]) => {
  const n = xs.length;
  const d = xs.slice(1).map((x, i) => (ys[i + 1] - ys[i]) / (x - xs[i]));
  const m = xs.map((_, i) => {
    if (i === 0 || i === n - 1) return 0; // arranca y frena suave
    if (d[i - 1] * d[i] <= 0) return 0;
    const w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1]);
    const w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1]);
    return (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
  });
  return (x: number) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h;
    const h00 = 2 * t ** 3 - 3 * t ** 2 + 1, h10 = t ** 3 - 2 * t ** 2 + t, h01 = -2 * t ** 3 + 3 * t ** 2, h11 = t ** 3 - t ** 2;
    return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1];
  };
};

// El punto azul llega a la esquina de Arieta cuando la voz dice "Arieta",
// y a la puerta del local cuando termina "Triunvirato".
const progress = pchip([T.driveStart, T.turnAt, T.arrive], [0, TURN_S, ROUTE_LEN]);

/** Avance (metros) sobre la ruta para cada frame. */
export const progressAt = (frame: number): number => progress(frame);

/** Primer frame en que el punto azul llega a `s` metros. */
export const frameAtS = (s: number) => {
  for (let fr = T.driveStart; fr <= T.arrive; fr++) if (progressAt(fr) >= s) return fr;
  return T.arrive;
};
