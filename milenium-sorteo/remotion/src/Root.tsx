import React from 'react';
import { Composition } from 'remotion';
import aire from './datos/aire.json';
import lunch from './datos/lunch.json';
import parlante from './datos/parlante.json';
import tele from './datos/tele.json';
import { Extra, Sorteo } from './Sorteo';
import { Datos } from './tema';

const VIDEOS: { id: string; datos: Datos; extras: Extra[] }[] = [
  {
    id: 'Tele',
    datos: tele as Datos,
    extras: [
      { tipo: 'flash', en: 'PUM' },
      { tipo: 'onomatopeya', texto: '¡GOOOOL!', desde: 'S6', mas: 2, dura: 26, top: 520, giro: -9 },
    ],
  },
  {
    id: 'Aire',
    datos: aire as Datos,
    extras: [
      { tipo: 'onomatopeya', texto: '¡CLAC!', desde: 'CLAC', dura: 18, top: 560, giro: 7 },
      { tipo: 'onomatopeya', texto: '¡PLOP!', desde: 'PLOP', dura: 20, top: 560, giro: -6 },
    ],
  },
  {
    id: 'Parlante',
    datos: parlante as Datos,
    extras: [],
  },
  {
    id: 'Lunch',
    datos: lunch as Datos,
    extras: [],
  },
];

export const Root: React.FC = () => (
  <>
    {VIDEOS.map((v) => (
      <Composition
        key={v.id}
        id={v.id}
        component={Sorteo}
        durationInFrames={v.datos.duracion}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ datos: v.datos, extras: v.extras, cuadrosPremio: 150 }}
      />
    ))}
  </>
);
