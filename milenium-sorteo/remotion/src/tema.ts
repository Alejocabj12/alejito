import { loadFont as loadArvo } from '@remotion/google-fonts/Arvo';
import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';

// Colores sacados del logo de Milenium (CLAUDE.md)
export const C = {
  marron: '#2A1408',
  marronMedio: '#5A3216',
  dorado: '#F2A229',
  naranja: '#F7A25A',
  crema: '#FBF5E6',
  amarillo: '#FFD23F', // palabra clave de los subtítulos
};

export const W = 1080;
export const H = 1920;
// Zona segura de Instagram: arriba 120 px, abajo 300 px, costados 60 px (botones a la derecha: más margen)
export const SEGURA = { arriba: 120, abajo: 300, lado: 60 };

const arvo = loadArvo('normal', { weights: ['700'], subsets: ['latin'] });
const mont = loadMontserrat('normal', { weights: ['600', '700', '800', '900'], subsets: ['latin', 'latin-ext'] });
export const F_TITULO = arvo.fontFamily;
export const F_UI = mont.fontFamily;

export type Palabra = { t: string; i: number; f: number; k: boolean };
export type Datos = {
  video: string;
  duracion: number;
  F: Record<string, number>;
  premio: string;
  paginas: Palabra[][];
  carteles: { texto: string; desde: number; hasta: number }[];
};

// frame del video (0 = primer frame). Los tiempos de Blender (F) empiezan en 1.
export const fb = (f: number) => f - 1;
export const fs = (seg: number) => Math.round(seg * 30);
