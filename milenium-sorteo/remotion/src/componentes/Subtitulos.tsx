import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { C, F_UI, Palabra, SEGURA, fs } from '../tema';

const borde = (c: string, g: number) =>
  [
    `${g}px ${g}px 0 ${c}`,
    `-${g}px ${g}px 0 ${c}`,
    `${g}px -${g}px 0 ${c}`,
    `-${g}px -${g}px 0 ${c}`,
    `0 ${g + 2}px 0 ${c}`,
    `0 -${g}px 0 ${c}`,
    `${g + 1}px 0 0 ${c}`,
    `-${g + 1}px 0 0 ${c}`,
    `0 12px 26px rgba(0,0,0,0.55)`,
  ].join(', ');

/** Subtítulos grandes abajo, palabra por palabra: blanco, la palabra clave del guion en amarillo. */
export const Subtitulos: React.FC<{ paginas: Palabra[][] }> = ({ paginas }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tramos = paginas.map((p, i) => {
    const desde = fs(p[0].i) - 2;
    const sig = paginas[i + 1];
    const hasta = sig ? Math.min(fs(sig[0].i) - 2, fs(p[p.length - 1].f) + 24) : fs(p[p.length - 1].f) + 30;
    return { p, desde, hasta };
  });
  const actual = tramos.find((x) => frame >= x.desde && frame < x.hasta);
  if (!actual) return null;
  const salida = interpolate(frame, [actual.hasta - 4, actual.hasta], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  return (
    <div
      style={{
        position: 'absolute',
        left: SEGURA.lado + 30,
        right: SEGURA.lado + 30,
        bottom: SEGURA.abajo + 40,
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        alignItems: 'flex-end',
        columnGap: 30,
        rowGap: 0,
        fontFamily: F_UI,
        fontWeight: 900,
        fontSize: 82,
        lineHeight: 1.1,
        letterSpacing: -0.5,
        opacity: salida,
      }}
    >
      {actual.p.map((w, i) => {
        const ini = fs(w.i);
        const s = spring({ frame: frame - ini + 1, fps, config: { damping: 12, stiffness: 220, mass: 0.6 } });
        const visible = frame >= ini - 1;
        const hablando = frame >= ini && frame < fs(w.f) + 2;
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              opacity: visible ? 1 : 0,
              transform: `translateY(${(1 - s) * 24 - (hablando ? 6 : 0)}px) scale(${0.7 + 0.3 * s})`,
              transformOrigin: 'center bottom',
              color: w.k ? C.amarillo : '#FFFFFF',
              textShadow: borde('#1A0A02', 5),
              whiteSpace: 'nowrap',
            }}
          >
            {w.t}
          </span>
        );
      })}
    </div>
  );
};
