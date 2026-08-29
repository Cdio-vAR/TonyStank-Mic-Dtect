# Detector de aplausos

Aplaude dos veces y tu computadora abre una app y pone una canción.

Escucha el micrófono, distingue aplausos de voz y de ruido usando volumen y análisis de
frecuencia, y ejecuta acciones cuando detecta un doble aplauso. Se apaga solo después de
un tiempo configurable para no dejar el micrófono activo toda la sesión.

Todo el procesamiento de audio es local. No se graba ni se envía nada.

## Requisitos

- Windows
- Python 3.10 o superior
- Un micrófono

## Instalación

```bash
git clone https://github.com/Cdio-vAR/detector-aplausos.git
cd detector-aplausos
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Luego copia la plantilla de configuración:

```bash
copy config.ejemplo.json config.json
```

## Calibración

El umbral depende de tu micrófono y de qué tan ruidoso sea tu espacio, así que hay que
medirlo. Corre:

```bash
python calibrar.py
```

Quédate en silencio unos segundos, después aplaude varias veces, y sal con `Ctrl + C`.
Anota el nivel de ruido de fondo y el máximo alcanzado. El valor de `umbral` en
`config.json` va entre esos dos números, más cerca del máximo.

Si te quedan dudas sobre qué sonidos está confundiendo, `analizar.py` describe cada
sonido con su duración, ataque y contenido de frecuencia.

## Configuración

Todo se ajusta en `config.json`, sin tocar el código.

### Detección

| Campo | Qué hace |
|---|---|
| `microfono` | Texto que debe contener el nombre del micrófono. Vacío usa el predeterminado de Windows. |
| `umbral` | Volumen mínimo para considerar un pico. Súbelo si hay falsos positivos. |
| `ratio_min` | Proporción mínima de energía en agudos (0 a 1). Filtra voz y tos, que son graves. |
| `corte_hz` | Frontera entre graves y agudos para ese cálculo. |
| `separacion_max` | Segundos máximos entre los dos aplausos. Súbelo si te sientes apurado. |
| `cooldown` | Segundos de pausa después de disparar, para que la música no lo reactive. |
| `duracion_min` | Minutos que el programa escucha antes de apagarse solo. |

### Acciones

Cada acción tiene fallbacks. Si la primera opción no está disponible, pasa a la siguiente.

**Música:** intenta abrir la app de Spotify con `uri`. Si Spotify no está instalado, abre
`url_web` en el navegador. Si prefieres otro servicio, cambia `url_alterna`.

**App:** intenta abrir el programa en `ruta`. Si está vacía o no existe, abre `url_web`.

Cualquiera de las dos se desactiva poniendo su `activo` en `false`.

### Rutas en Windows

En `config.json` las barras invertidas deben ir dobles:

```json
"ruta": "C:\\Users\\tu-usuario\\AppData\\Local\\Programs\\app\\app.exe"
```

Para apps instaladas desde la Microsoft Store no funciona apuntar al `.exe`, porque
Windows protege esa carpeta. La solución es crear un acceso directo: `Win + R` →
`shell:AppsFolder` → clic derecho en la app → Crear acceso directo, y usar la ruta
del `.lnk` resultante.

## Uso

```bash
python detector_shp.py
```

Modo diagnóstico, que imprime los números de cada sonido sin ejecutar acciones:

```bash
python detector_shp.py --debug
```

Las detecciones y los arranques quedan registrados en `logs.txt`.

## Arranque automático

Crea un archivo `iniciar.bat` con la ruta completa a tu entorno:

```bat
@echo off
"C:\ruta\al\proyecto\.venv\Scripts\pythonw.exe" "C:\ruta\al\proyecto\detector_shp.py"
```

`pythonw.exe` corre sin ventana de terminal. Para que arranque con Windows, crea un
acceso directo a ese `.bat` y ponlo en la carpeta que abre `Win + R` → `shell:startup`.

## Problemas comunes

**No detecta los aplausos, o los detecta muy débiles.** Windows aplica cancelación de
ruido y realce de voz al micrófono, y eso recorta justo las frecuencias altas donde vive
el aplauso. Ve a Configuración → Sistema → Sonido → tu micrófono → Mejoras de audio, y
desactívalas.

**Confunde la voz con aplausos.** Sube `ratio_min`. Corre `analizar.py` para ver dónde
cae cada sonido y elegir el valor con datos.

**Usa el micrófono equivocado.** Pon en `microfono` un fragmento del nombre correcto. La
lista de dispositivos disponibles se imprime al arrancar `calibrar.py`.

## Cómo funciona

El audio entra en bloques de unos 23 milisegundos. De cada bloque se calcula el volumen
(RMS) y, si supera el umbral, se analiza con una FFT para ver qué proporción de su
energía está en frecuencias altas.

Un aplauso es un choque seco, con mucha energía en agudos. La voz y la tos vienen del
pecho y la garganta, con la energía concentrada en graves. Esa diferencia es la que
permite separarlos aunque suenen igual de fuerte.

Se exige un doble aplauso, con los dos picos separados entre 0.15 y 1.2 segundos, porque
un solo pico fuerte ocurre por accidente con demasiada facilidad.

## Licencia

MIT
