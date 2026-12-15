import React from 'react';
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile } from 'remotion';
import { Cartel, Cierre, Flash, Notificacion, Onomatopeya } from './componentes/Graficos';
import { Subtitulos } from './componentes/Subtitulos';
import { Datos, fb } from './tema';

export type Extra =
  | { tipo: 'flash'; en: string }
  | { tipo: 'onomatopeya'; texto: string; desde: string; mas?: number; dura: number; top: number; giro?: number };

/** Un video del sorteo: fondo 3D de Blender + voz/música/efectos + subtítulos + gráficos. */
export const Sorteo: React.FC<{ datos: Datos; extras: Extra[]; cuadrosPremio: number }> = ({
  datos,
  extras,
  cuadrosPremio,
}) => {
  const F = datos.F;
  const v = datos.video;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <Sequence durationInFrames={fb(F.FIN) + 6}>
        <OffthreadVideo src={staticFile(`${v}/fondo.mp4`)} muted />
      </Sequence>
      {datos.carteles.map((c, i) => (
        <Cartel key={i} texto={c.texto} desde={fb(c.desde)} hasta={fb(c.hasta)} />
      ))}
      {extras.map((e, i) =>
        e.tipo === 'flash' ? (
          <Flash key={i} en={fb(F[e.en])} />
        ) : (
          <Onomatopeya
            key={i}
            texto={e.texto}
            desde={fb(F[e.desde]) + (e.mas ?? 0)}
            hasta={fb(F[e.desde]) + (e.mas ?? 0) + e.dura}
            top={e.top}
            giro={e.giro}
          />
        ),
      )}
      <Notificacion desde={fb(F.MEGA)} hasta={fb(F.NOTIF_FIN ?? F.S9)} premio={datos.premio} />
      <Cierre desde={fb(F.FIN)} video={v} premio={datos.premio} cuadrosPremio={cuadrosPremio} />
      <Subtitulos paginas={datos.paginas} />
      <Audio src={staticFile(`${v}/mezcla.wav`)} />
    </AbsoluteFill>
  );
};
