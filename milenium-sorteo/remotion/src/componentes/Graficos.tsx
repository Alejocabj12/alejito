import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { C, F_TITULO, F_UI, SEGURA } from '../tema';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

/** Cartel chico de contexto arriba (píldora marrón con letras crema). */
export const Cartel: React.FC<{ texto: string; desde: number; hasta: number }> = ({ texto, desde, hasta }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde || frame >= hasta) return null;
  const s = spring({ frame: frame - desde, fps, config: { damping: 14, stiffness: 180 } });
  const out = interpolate(frame, [hasta - 5, hasta], [1, 0], clamp);
  return (
    <div
      style={{
        position: 'absolute',
        top: SEGURA.arriba + 40,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        opacity: out,
        transform: `translateY(${(1 - s) * -40}px)`,
      }}
    >
      <div
        style={{
          background: C.marron,
          color: C.crema,
          border: `4px solid ${C.dorado}`,
          borderRadius: 999,
          padding: '12px 34px 14px',
          fontFamily: F_UI,
          fontWeight: 800,
          fontSize: 40,
          letterSpacing: 1.5,
          boxShadow: '0 10px 30px rgba(0,0,0,0.45)',
        }}
      >
        {texto}
      </div>
    </div>
  );
};

/** Aviso tipo notificación de celular genérico (sin interfaz de ninguna marca), con el logo como ícono. */
export const Notificacion: React.FC<{ desde: number; hasta: number; premio: string }> = ({ desde, hasta, premio }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde - 2 || frame >= hasta) return null;
  const s = spring({ frame: frame - desde, fps, config: { damping: 11, stiffness: 170, mass: 0.8 } });
  const out = interpolate(frame, [hasta - 6, hasta], [1, 0], clamp);
  const brillo = interpolate((frame - desde) % 40, [0, 20, 40], [0.9, 1, 0.9]);
  return (
    <div
      style={{
        position: 'absolute',
        top: SEGURA.arriba + 36,
        left: SEGURA.lado + 10,
        right: SEGURA.lado + 10,
        transform: `translateY(${(1 - s) * -360}px) scale(${0.92 + 0.08 * s})`,
        opacity: out,
      }}
    >
      <div
        style={{
          background: 'rgba(251,245,230,0.97)',
          borderRadius: 44,
          padding: '28px 32px',
          display: 'flex',
          gap: 26,
          alignItems: 'center',
          boxShadow: '0 24px 60px rgba(0,0,0,0.5)',
          border: `5px solid ${C.dorado}`,
        }}
      >
        <Img src={staticFile('logo-recortado.png')} style={{ width: 150, height: 150, flexShrink: 0 }} />
        <div style={{ fontFamily: F_UI, color: C.marron, minWidth: 0 }}>
          <div style={{ fontSize: 26, fontWeight: 700, opacity: 0.6, letterSpacing: 0.5 }}>Milenium · ahora</div>
          <div style={{ fontSize: 50, fontWeight: 900, lineHeight: 1.05, marginTop: 4, filter: `brightness(${brillo})` }}>
            MEGA SORTEO EN MILENIUM 🎁
          </div>
          <div
            style={{
              display: 'inline-block',
              marginTop: 14,
              fontSize: 40,
              fontWeight: 800,
              background: C.marron,
              color: C.amarillo,
              padding: '6px 20px 8px',
              borderRadius: 16,
            }}
          >
            {premio}
          </div>
        </div>
      </div>
    </div>
  );
};

/** Flash blanco (el rayo). */
export const Flash: React.FC<{ en: number }> = ({ en }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [en - 1, en, en + 2, en + 3, en + 5, en + 10], [0, 0.95, 0.35, 0.8, 0.2, 0], clamp);
  if (o <= 0) return null;
  return <AbsoluteFill style={{ background: '#F4F6FF', opacity: o }} />;
};

/** Onomatopeya de historieta que tiembla (ej. el ¡GOOOL! del vecino a través de la pared). */
export const Onomatopeya: React.FC<{ texto: string; desde: number; hasta: number; top: number; giro?: number }> = ({
  texto,
  desde,
  hasta,
  top,
  giro = -8,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde || frame >= hasta) return null;
  const s = spring({ frame: frame - desde, fps, config: { damping: 8, stiffness: 200 } });
  const tiembla = Math.sin(frame * 2.1) * 6;
  const out = interpolate(frame, [hasta - 6, hasta], [1, 0], clamp);
  return (
    <div
      style={{
        position: 'absolute',
        top,
        left: 0,
        right: 0,
        textAlign: 'center',
        fontFamily: F_TITULO,
        fontWeight: 700,
        fontSize: 130,
        color: C.amarillo,
        WebkitTextStroke: `10px ${C.marron}`,
        paintOrder: 'stroke fill',
        transform: `rotate(${giro + tiembla * 0.3}deg) translateX(${tiembla}px) scale(${s})`,
        opacity: out * 0.95,
        textShadow: '0 14px 30px rgba(0,0,0,0.5)',
      }}
    >
      {texto}
    </div>
  );
};

/** Cierre: fondo marrón del logo, logo arriba, premio al centro y los tres carteles. */
export const Cierre: React.FC<{ desde: number; video: string; premio: string; cuadrosPremio: number }> = ({
  desde,
  video,
  premio,
  cuadrosPremio,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (frame < desde) return null;
  const l = frame - desde;
  const entra = interpolate(l, [0, 8], [0, 1], clamp);
  const sLogo = spring({ frame: l - 2, fps, config: { damping: 12, stiffness: 150 } });
  const sPremio = spring({ frame: l - 6, fps, config: { damping: 11, stiffness: 130 } });
  const linea = (k: number) => spring({ frame: l - 14 - k * 7, fps, config: { damping: 14, stiffness: 160 } });
  const idx = Math.min(cuadrosPremio, Math.max(1, l + 1));
  const giro = (l * 0.4) % 360;
  return (
    <AbsoluteFill style={{ opacity: entra }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 42%, ${C.marronMedio} 0%, ${C.marron} 62%, #160903 100%)`,
        }}
      />
      {/* rayos de luz dorada girando detrás del premio */}
      <AbsoluteFill
        style={{
          background: `repeating-conic-gradient(from ${giro}deg at 50% 46%, rgba(242,162,41,0.13) 0deg 10deg, transparent 10deg 24deg)`,
          maskImage: 'radial-gradient(circle at 50% 46%, black 0%, transparent 55%)',
          WebkitMaskImage: 'radial-gradient(circle at 50% 46%, black 0%, transparent 55%)',
        }}
      />
      <div style={{ position: 'absolute', top: 150, left: 0, right: 0, display: 'flex', justifyContent: 'center' }}>
        <Img
          src={staticFile('logo-recortado.png')}
          style={{ width: 250, height: 250, transform: `scale(${sLogo}) rotate(${(1 - sLogo) * -30}deg)` }}
        />
      </div>
      <div
        style={{
          position: 'absolute',
          top: 400,
          left: 0,
          right: 0,
          display: 'flex',
          justifyContent: 'center',
          transform: `scale(${0.6 + 0.4 * sPremio})`,
          opacity: sPremio,
        }}
      >
        <Img
          src={staticFile(`${video}/premio/${String(idx).padStart(4, '0')}.png`)}
          style={{ width: 640, height: 640 }}
        />
      </div>
      <div
        style={{
          position: 'absolute',
          top: 990,
          left: 0,
          right: 0,
          textAlign: 'center',
          fontFamily: F_TITULO,
          fontWeight: 700,
          fontSize: 50,
          color: C.dorado,
          opacity: sPremio,
        }}
      >
        {premio}
      </div>
      <div
        style={{
          position: 'absolute',
          top: 1075,
          left: SEGURA.lado + 20,
          right: SEGURA.lado + 20,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 18,
          fontFamily: F_UI,
          textAlign: 'center',
        }}
      >
        <div
          style={{
            transform: `scale(${linea(0)})`,
            background: C.dorado,
            color: C.marron,
            fontWeight: 900,
            fontSize: 38,
            padding: '12px 26px 14px',
            borderRadius: 22,
            whiteSpace: 'nowrap',
          }}
        >
          Sábado 26 · 18:30 · Presencial con DNI
        </div>
        <div style={{ transform: `scale(${linea(1)})`, color: C.crema, fontWeight: 800, fontSize: 46 }}>
          Comprá en Milenium y participá
        </div>
        <div
          style={{
            transform: `scale(${linea(2)})`,
            color: C.crema,
            fontWeight: 700,
            fontSize: 34,
            lineHeight: 1.25,
            opacity: 0.95,
          }}
        >
          Seguinos en <span style={{ color: C.amarillo, fontWeight: 900 }}>@mileniumconfiteria</span>:
          <br />
          ¡estamos llegando a los 5.000!
        </div>
      </div>
    </AbsoluteFill>
  );
};
