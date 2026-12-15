# Resumen · Sorteo de Fin de Año (etapa 2)

## Estado de cada video

| # | Video | Archivo | Duración | Estado |
|---|---|---|---|---|
| 1 | TELE — "El penal" | `salida/milenium-sorteo-1-tele.mp4` | 29,8 s | Terminado y revisado |
| 2 | AIRE — "El charquito" | `salida/milenium-sorteo-2-aire.mp4` | 29,8 s | Terminado y revisado |
| 3 | PARLANTE — "El silencio" | `salida/milenium-sorteo-3-parlante.mp4` | 29,8 s | Terminado y revisado |
| 4 | LUNCH — "La mirada" | `salida/milenium-sorteo-4-lunch.mp4` | 29,8 s | Terminado y revisado |

Todos: vertical 1080×1920, 30 fps, H.264 a 15 Mbps, audio AAC 256 kbps a −14 LUFS.
Descripción de Instagram de cada uno al lado del MP4 (`salida/*.txt`).

## Orden sugerido para publicar

1. **TELE** — el gancho más fuerte (el rayo en el penal) y presenta el premio más grande.
2. **LUNCH** — el más familiar y compartible; la mirada de la suegra engancha a todos.
3. **AIRE** — con el calor de diciembre, cae justo; el charquito es el gag más visual.
4. **PARLANTE** — el más "de juntada", ideal para el último empujón antes del sábado 26.

## Lo que hay que saber

- **Voz:** ElevenLabs **Eleven v4**, voz **"Agustín - Fast and Energetic"** (elegida por Alejo),
  estabilidad 0,2, marcas de emoción en inglés (`[whispers]`, `[shouting]`, `[laughs]`, `[sarcastic]`...)
  y mayúsculas en la palabra a remarcar, para tener el énfasis del video de los trapitos.
  Sin malas palabras (se probaron y Alejo pidió sacarlas). En los 4 se sacó la línea "Recortable" y se
  aceleró la voz sin cambiar el tono (TELE 1,05×, el resto ~1,19×) para entrar en 30 s. Whisper
  confirmó que no se leen las marcas en voz alta. `herramientas/analizar_voz.py` mide ritmo, tono y
  dinámica para comparar con la referencia.
- **Premios del cierre:** no había fotos reales en `referencias/`, así que van modelos 3D
  genéricos (sin marcas). Si conseguís fotos de los premios, se cambian en el cierre de Remotion.
- **Video de los trapitos:** no lo encontré (busqué en Documentos, Escritorio, Descargas, Videos,
  Imágenes, OneDrive y `luzu-remotion/referencias`). El estilo sale de lo descripto en `CLAUDE.md`.
- **Mapa:** mismo mapa del video anterior de Milenium (`Documents\milenium-video`), datos de
  OpenStreetMap (ODbL), con lluvia, sol, noche y mañana según el video.
- **"28 años":** no se menciona en ningún video ni descripción.
- **Sonido:** música y efectos compuestos por código; detalle en `audio/LICENCIAS.md`.
- **Render:** Blender 5.3 EEVEE con la RTX 3060 (Vulkan), nativo 1080×1920 con motion blur.

## Cómo rehacer un video

```
blender -b --factory-startup -P blender/<video>.py -- --salida build/<video>/fondo
python herramientas/mezcla.py <video>
python herramientas/datos_remotion.py <video>
bash herramientas/armar.sh <video> <premio>
```
