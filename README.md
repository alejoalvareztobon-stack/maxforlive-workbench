# Max for Live Workbench

Skill de agente para crear, reparar y verificar dispositivos originales de Max for Live para Ableton Live, con archivos fuente editables, arquitectura musical, generación determinista de patches y un proceso documentado de integración en el host.

## Instalación en Codex

Descarga el ZIP de la [release](https://github.com/alejoalvareztobon-stack/maxforlive-workbench/releases/latest), descomprímelo y coloca la carpeta `maxforlive-workbench` en el directorio de skills de Codex (`~/.codex/skills/`), o inclúyela en el proyecto en el directorio de skills admitido por tu agente. La carpeta debe contener directamente `SKILL.md`.

También puedes clonar el repositorio y usarlo como carpeta de skill:

```sh
git clone https://github.com/alejoalvareztobon-stack/maxforlive-workbench.git
```

Invoca `$maxforlive-workbench` o pide una tarea concreta de Max for Live, por ejemplo:

- Crea un sintetizador sustractivo polifónico de cuatro voces con ADSR y filtro LP.
- Diseña un granularizador estéreo sincronizado a tempo, con mezcla y freeze.
- Construye un arpegiador con swing y protección frente a notas colgadas.
- Repara el mapeo de parámetros y la persistencia de este dispositivo existente.
- Crea un MIDI Generator para Live 12 que genere ritmos euclidianos.

## Herramientas incluidas

Requieren Python 3.10 o superior. No necesitan paquetes externos.

```sh
python scripts/patcher.py new audio-effect StereoTrim.maxpat
python scripts/patcher.py new midi-effect MidiThrough.maxpat
python scripts/patcher.py new instrument SinePluck.maxpat
python scripts/patcher.py validate StereoTrim.maxpat --kind audio-effect --strict
python scripts/patcher.py validate MidiThrough.maxpat SinePluck.maxpat --strict
python -m unittest discover -s tests -v
```

| Scaffold | Comportamiento esperado |
| --- | --- |
| `audio-effect` | Ganancia estéreo 0–1 con control automatizable y suavizado de 20 ms. |
| `midi-effect` | Paso directo de bytes MIDI recibidos del host. |
| `instrument` | Sintetizador percusivo monofónico de onda sinusoidal, sensible a velocidad. |

`Patch` es una pequeña biblioteca importable para generar grafos con objetos, conexiones, comentarios y controles `live.dial`. El comando de validación detecta errores estructurales de JSON y grafos anidados, puertos fuera de rango, identificadores repetidos y referencias rotas. Por defecto `new` protege los archivos existentes; `--force` permite reemplazarlos explícitamente.

Los tres patches de ejemplo también están disponibles en [`assets/starters/`](assets/starters/) para abrirlos directamente en Max sin ejecutar Python.

## Del fuente al dispositivo Ableton

Un `.maxpat` es un patch editable de Max. El dispositivo `.amxd` se guarda mediante Max for Live. Abre una plantilla del tipo correspondiente en Ableton, edítala en Max, transfiere las conexiones del fuente, revisa los parámetros y guarda el dispositivo nativo. Para distribuir un dispositivo que depende de otros archivos, congélalo y guárdalo desde Max. El [procedimiento completo](references/device-lifecycle.md) contiene los pasos y las diferencias para los MIDI Tools de Live 12.

La validación de Python comprueba la estructura. La comprobación de funcionamiento musical, licencias, dependencias, disponibilidad real de objetos, automatización y estado requiere el host correspondiente. La [matriz de verificación](references/verification.md) define cómo efectuar esa prueba y reportar los resultados.

### Validación de la versión 1.0.0

- 17 pruebas automatizadas de Python y validación del formato SKILL.md.
- Los tres starters se abrieron en Max 9.1.5 (distribuido con Live 12.4.17 Suite, Windows), sin mensajes de error visibles en Max Console. El control Gain de Stereo Trim mostró el valor inicial 0,50.
- La instancia independiente de Max indicaba que el guardado estaba deshabilitado. Queda pendiente verificar el procesamiento de audio/MIDI dentro de una pista de Live, la persistencia en el Set y el guardado/congelación de un AMXD nativo.

## Referencias técnicas

- [Diseño de audio, sampling y DSP](references/audio-dsp.md)
- [MIDI, secuenciación y MIDI Tools](references/midi-timing.md)
- [Parámetros, interfaz y Live Object Model](references/live-integration.md)
- [Compatibilidad, AMXD y distribución](references/device-lifecycle.md)
- [Verificación y diagnóstico](references/verification.md)

Fuentes principales: [Cycling '74 Max for Live](https://docs.cycling74.com/userguide/m4l/_m4l_overview/), [Max Object Reference](https://docs.cycling74.com/reference/), [Live Object Model](https://docs.cycling74.com/apiref/lom/), [Ableton Live Manual](https://www.ableton.com/en/manual/max-for-live/). Cada referencia especializada enlaza a sus fuentes oficiales.

## Origen del proyecto

El propósito general está inspirado en [Simoke98/maxforlive-device-builder](https://github.com/Simoke98/maxforlive-device-builder) (revisión `0462d89`, 13 de mayo de 2026). Workbench es una implementación independiente con sus propios textos, herramientas y scaffolds. La revisión del proyecto original identificó instrucciones incorrectas sobre renombrar `.maxpat` a `.amxd`, inconsistencias de plantilla para instrumentos y ausencia de verificación ejecutable. Workbench incorpora el flujo oficial de guardado, una API de generación, validación automatizada, una política de compatibilidad, pruebas de regresión y guías especializadas para ciclos de vida MIDI, DSP, estado y MIDI Tools.

## English summary

An agent skill for authoring, auditing and packaging original Max for Live devices. It includes dependency-free Python scaffolds and a structural validator, official-documentation references, and a host verification workflow. Open `SKILL.md` for the agent entrypoint. Use native Live/Max templates to save real AMXD devices. Source validation alone does not establish host or musical correctness.

Licensed under [MIT](LICENSE).
