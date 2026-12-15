# Origen de cada sonido

Todo lo que suena en los 4 videos es propio: no hay temas reales, samples ni bancos de sonido.

## Voz

| Archivo | Origen |
|---|---|
| `audio/<video>/voz.mp3` | Generada con ElevenLabs (modelo Eleven v4, voz "Agustín - Fast and Energetic") con la cuenta de Alejo, texto de `guiones.md`. Uso comercial permitido por el plan pago de ElevenLabs. |
| `audio/<video>/voz-final.wav` | La misma voz, recortada (silencios y línea "Recortable") y acelerada sin cambiar el tono con `herramientas/recortar_voz.py` (ffmpeg `atempo`). |
| `audio/tele/vecino-gol.mp3` | Grito de gol del vecino, generado con ElevenLabs v4 (`herramientas/frase.py`). |

## Música (compuesta para estos videos, generada por código)

Todo sale de `herramientas/sintes.py` (osciladores, ruido filtrado y envolventes en numpy/scipy):

| Tema | Dónde | Qué es |
|---|---|---|
| `tema_milenium` | Los 4, de la notificación al cierre | Tema propio en Fa (F–C–Dm–Bb): marimba, bajo, batería y una melodía silbada. Es la "firma" del sorteo. |
| `suspenso` | TELE (el penal) | Dron grave, trémolo y latidos que se aceleran. |
| `siesta` | AIRE (el calor) | Tema lento en Re menor: pad, bajo arrastrado y marimba con trémolo. |
| `cumbia` | PARLANTE | Cumbia original (La menor: Am–G–F–E): güiro, congas, bajo de tumbao, acordeón sintetizado. No usa ninguna melodía existente. |
| `tension` | LUNCH (la mesa) | Grave sostenido y un reloj. |

## Efectos (sintetizados en `herramientas/sintes.py`)

Lluvia, trueno, zap eléctrico, tele que se apaga, hinchada de la tele, golpecitos, vibración del
celu, ding, campanita, whoosh, pop, pasos con ojotas, papel, birome, golpe suave, latido, grillo,
platillo, chicharras, ventilador frenando, clac, derretido, gotas, plop, suspiro del perro, aviso de
batería baja, hojita, sorbo y pajaritos.

## Mezcla

`herramientas/mezcla.py` arma la banda de cada video (`audio/<video>/mezcla.wav`): voz arriba, la
música baja sola cuando habla la voz, y todo normalizado a −14 LUFS con pico de −1,5 dB.

## Imágenes que no son sonido

- Mapa del barrio: datos de © colaboradores de OpenStreetMap (licencia ODbL), los mismos del video
  del mapa de `referencias/mapa/`.
- Logo: `referencias/logo-milenium.png` (de Milenium).
