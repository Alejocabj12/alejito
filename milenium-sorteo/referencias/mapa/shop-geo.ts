import map from './map-data.json';

// Geometría del local (esquina Arieta y Triunvirato)
export const SHOP_FRONT = map.shop.front as [number, number]; // borde de la vereda, frente al local
export const SHOP_NORMAL = map.shop.normal as [number, number]; // de la calle hacia el local
// rotación (eje Y) para que el +z local mire a la calle
export const SHOP_ROT = Math.atan2(-SHOP_NORMAL[0], -SHOP_NORMAL[1]);
export const SHOP_SIZE = { width: 12, depth: 14, height: 6.5 };
export const SHOP_CENTER: [number, number] = [
  SHOP_FRONT[0] + SHOP_NORMAL[0] * (SHOP_SIZE.depth / 2),
  SHOP_FRONT[1] + SHOP_NORMAL[1] * (SHOP_SIZE.depth / 2),
];
// Foto de la fachada: un plano vertical parado en la vereda, delante del local
export const PHOTO = {
  height: 10,
  width: 10 * (9 / 16),
  // centro en planta, 1 m hacia la calle desde el frente
  pos: [SHOP_FRONT[0] - SHOP_NORMAL[0] * 1, SHOP_FRONT[1] - SHOP_NORMAL[1] * 1] as [number, number],
  lift: 0.4,
};
/** Rumbo de la cámara cuando mira desde la calle hacia el local. */
export const YAW_TO_SHOP = Math.atan2(SHOP_NORMAL[0], -SHOP_NORMAL[1]);
