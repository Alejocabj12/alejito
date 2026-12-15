# Milenium · Sorteo de Fin de Año (4 videos cortos de humor)

Proyecto independiente de la app ReparaYa que vive en la raíz del repo. **No tocar nada fuera de
`milenium-sorteo/`.** Cuando se agregue Remotion acá (con su propio `package.json`), excluir
`milenium-sorteo` en el `tsconfig.json` y el `eslint.config.mjs` de la raíz para no romper el
build de Next.

## Datos de Milenium (los únicos que se usan)

- **Milenium Confitería**, panadería y confitería · Arieta 524, esquina Triunvirato, Villa Luzuriaga.
- Instagram **@mileniumconfiteria** · más de 28 años en el barrio.
  - Ojo: el logo dice "Desde 1999" (eso da 27 años en 2026). Hasta que Alejo lo confirme,
    **no mencionar la cantidad de años** en los videos.
- Logo: **siempre** `referencias/logo-milenium.png` (el redondo de MILENIUM, PNG con fondo
  transparente). **Nunca** el logo ni los colores de Luzu.com: es otro negocio.
- Paleta (sacada del logo):
  - Marrón oscuro `#2A1408` (fondo del logo) · marrón medio `#5A3216`
  - Dorado/naranja `#F2A229` (espigas) · naranja claro `#F7A25A` (palote y batidor)
  - Crema `#FBF5E6` (letras y bordes)

## El sorteo (no inventar nada más)

- **Sábado 26 de diciembre, 18:30, en el local.** Presencial y con DNI.
- Cómo participar: venís a Milenium, hacés tu compra y te dan un cupón.
- Premios: **Smart TV de 65"**, **aire acondicionado portátil**, **parlante** y **un lunch para
  recibir el Año Nuevo**.
- Estamos cerca de los **5.000 seguidores** en Instagram: cada video termina pidiendo que nos sigan.

## Los 4 videos

| # | Video    | Problema                                                     | Premio                     |
|---|----------|--------------------------------------------------------------|----------------------------|
| 1 | TELE     | Tormenta (El Niño), un rayo quema la tele en el penal        | Smart TV 65"               |
| 2 | AIRE     | Ola de calor, muere el ventilador, el tipo se derrite        | Aire acondicionado portátil|
| 3 | PARLANTE | Juntada, el parlantito se queda sin batería en plena cumbia  | Parlante                   |
| 4 | LUNCH    | 31/12, toda la familia y en la mesa un paquete de galletitas | Lunch para Año Nuevo       |

Guiones en `guiones.md`. Cada uno con su gag y su remate; ganchos y personajes distintos.

## Estructura fija de cada video (20 a 30 s)

1. **Gancho** (1–2 s): la situación absurda ya en marcha desde el frame 0.
2. **Problema** exagerado y gracioso (8–12 s).
3. **Notificación** al celular: `MEGA SORTEO EN MILENIUM 🎁` + el premio que le soluciona el problema.
4. **Mapa 3D del barrio**: el personaje va hasta Milenium (Arieta y Triunvirato), ruta animada y pin
   con el logo (mismo estilo que el video del mapa de `referencias/`).
5. **En el local**: compra algo (medialunas, facturas, una torta), le dan el cupón, lo completa y
   dice algo tipo "Listo: ya estoy participando".
6. **Cierre** (3 s): el premio (foto real si está en `referencias/`; si no, el modelo 3D genérico),
   `Sábado 26 · 18:30 · Presencial con DNI`, `Comprá en Milenium y participá` y
   `Seguinos en @mileniumconfiteria: ¡estamos llegando a los 5.000!`.

## Estilo visual (referencia: el video de los trapitos en `referencias/`)

- Animación 3D tipo dibujito: cabezas redondas, rasgos simples, expresiones exageradas, escenarios de
  barrio argentino (veredas, rejas, medianeras, árboles en la vereda), luz cálida.
- **Blender (EEVEE)** para la animación (Blender 5.3 como módulo `bpy` en `.venv/`; en la nube no
  hay GPU: se renderiza con Mesa por software a 720×1280 y se escala a 1080×1920). Motion blur activado y cámara siempre en movimiento suave
  (push-in, paneos lentos, nunca cámara clavada).
- **Remotion** para voz, subtítulos y gráficos encima.
- Subtítulos grandes abajo, palabra por palabra, en blanco con la **palabra clave en amarillo**
  (en `guiones.md` la palabra clave va en **negrita**).
- Carteles chicos de contexto arriba ("VIERNES · 21:30", "EL NIÑO ATACA DE NUEVO").
- Personajes, marcas y productos **genéricos**: nada de logos reales (Noblex, Samsung, equipos de
  fútbol reales, marcas de galletitas, etc.).
- Salida: vertical **1080×1920, 30 fps, 15 Mbps**, 20 a 30 s.
- Personajes y objetos se modelan primero y se revisan de cerca antes de animar.

## Voz

- ElevenLabs, modelo **Eleven v4** (estabilidad 0,2), voz **"Agustín - Fast and Energetic"** (elegida por Alejo). Credenciales en `milenium-sorteo/.env` (copiadas del `.env` de
  la carpeta `luzu-remotion`): `ELEVENLABS_API_KEY` y `ELEVENLABS_VOICE_ID`. El `.env` **nunca** se
  sube a git (ya lo ignora el `.gitignore` de la raíz).
- Narrador porteño, canchero, contando la anécdota como a un amigo. Voseo. Con el énfasis y el ritmo
  del video de los trapitos, pero **sin malas palabras** (Alejo lo pidió así). Mayúsculas en la
  palabra a remarcar.
- Marcas de emoción en inglés, que v4 sigue mejor: `[whispers]`, `[shouting]`, `[frustrated]`,
  `[laughs]`, `[sighs]`, `[sarcastic]`, `[excited]`, `[mischievously]`.
- Una sola voz: el narrador también hace las líneas de los personajes, actuándolas.
- Números escritos en letras en el texto para ElevenLabs ("dieciocho y treinta"); en subtítulos y
  carteles van en cifras ("18:30").
- Los tiempos de cada toma se ajustan al audio real generado (timestamps por palabra).

## Cuidados

- Música: siempre **compuesta para estos videos** (generada por código) o CC0 / licencia libre
  comercial. Nunca un tema real. Registrar el origen de cada sonido en `audio/LICENCIAS.md`.
- Fútbol: equipos inventados, camisetas lisas, sin escudos, nombres ni sponsors reales.
- Humor de barrio, sin burlarse de nadie en particular ni de grupos de personas.
- No inventar datos del sorteo: solo los de arriba.

## Proceso

- **Etapa 1:** guiones en `guiones.md` → **frenar y esperar aprobación de Alejo.**
- **Etapa 2** (con guiones aprobados): producir los 4 seguidos, sin muestras, empezando por la TELE:
  personajes y objetos → voz → animación → autorrevisión de fotogramas → render → descripción para
  Instagram de cada uno.
- Al terminar: `resumen.md` con el estado de cada video y el orden sugerido para publicar.

## Estructura de carpetas

```
milenium-sorteo/
  CLAUDE.md
  guiones.md
  resumen.md            (al final de la etapa 2)
  .env                  (no se sube)
  referencias/          logo, fotos de premios, videos de referencia
  blender/              .blend de personajes, objetos, escenas y mapa
  audio/                voces generadas
  remotion/             proyecto Remotion (subtítulos, carteles, gráficos)
  salida/               MP4 finales + descripciones de Instagram
```
