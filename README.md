# ARTEMISA · Simulación en Webots (v0.2)

Proyecto de innovación de FP con CaixaBank Dualiza: Campus Digital FP (Zaragoza), IES Javier García Téllez (Cáceres) y Eiffage.

**Verlo sin instalar nada:** animación de la ruta de inspección en https://webots.cloud/AcBSVL0

MiR200 con un UR3e y una cámara encima, dentro de un centro de transformación genérico.
Hecho para Webots R2027a.

## Abrirlo

1. Abre `worlds/artemisa_centro_transformacion.wbt` (doble clic, o *File → Open World* en Webots).
2. La primera vez Webots descarga de internet los modelos oficiales (UR3e, láser SICK…). Tarda un poco.
3. Pulsa *Play* (▶). En el PC donde se creó, los dos controladores ya están compilados.
   En otro ordenador hay que compilarlos una vez: abre cada `.c` de `controllers/` en el editor de
   Webots, pulsa F7 (*Build*) y acepta recargar el mundo.

## Manejo

Hay dos formas, y se pueden mezclar:

- **Teclado**: haz clic en la vista 3D (mejor sobre el suelo) para que las teclas lleguen a la simulación.
- **Panel de botones**: doble clic sobre el MiR200 (o clic derecho → *Show Robot Window*). Se abre en el
  navegador un panel con la cruceta del MiR200, el botón PARAR, las seis poses del brazo y la velocidad
  actual. Necesita internet la primera vez. Es la forma de manejarlo en webots.cloud.

| Tecla | Qué hace |
|---|---|
| ↑ / ↓ | MiR200: más / menos velocidad de avance (máx. 1,1 m/s; 0,3 m/s marcha atrás) |
| ← / → | MiR200: girar |
| Espacio | MiR200: parar |
| 1 | UR3e: transporte (brazo recogido) |
| 2 | UR3e: inspección al frente (cámara a 1,02 m) |
| 3 / 4 | UR3e: inspección a la izquierda / derecha |
| 5 / 6 | UR3e: inspección al frente alta (1,26 m) / baja (0,87 m) |
| R | Ruta de inspección automática: cuadro de BT, celdas de MT y transformador (unos 45 s) |

La velocidad se queda puesta: no hace falta mantener la tecla, y se para con Espacio o PARAR.

La ruta automática sale de la posición inicial (reinicia antes la simulación con ⏮) y cualquier orden
manual la cancela. No es navegación autónoma: son tramos fijos medidos con los encoders de las ruedas,
sin mapa ni detección de obstáculos. Hay una grabación en https://webots.cloud/AcBSVL0

Para ver lo que ven los láseres: *View → Optional Rendering → Show Lidar Point Cloud*.
Modo demo sin teclado: pon `"demo"` en el campo `controllerArgs` de cada robot.

## Qué hay en el recinto (7 × 5 m, sin techo)

- **Transformador T1** (630 kVA, 20 kV / 420 V) tras una barrera amarilla. La borna de BT de una fase
  brilla en naranja: es el **punto caliente** a detectar. Lleva termómetro de aceite (62 °C) y placa.
- **Celdas de media tensión** (4, muro oeste) con sinóptico, manómetro de SF6 e indicadores de tensión.
- **Cuadro de baja tensión** (muro norte) con voltímetro, amperímetro y display para probar **OCR**,
  y el embarrado a la vista con otra **borna recalentada**.
- Señalización de riesgo eléctrico, franjas de peligro, alfombra y banqueta aislantes, pértiga.

## Carpetas

- `worlds/` — el mundo y sus texturas (señales, diales, displays).
- `protos/` — `Mir200.proto`: copia del MiR100 oficial de Webots con el color RAL 7011 y la velocidad
  máxima del MiR200 (1,1 m/s). El chasis es el mismo (890 × 580 × 352 mm).
- `controllers/` — mando del MiR200 y poses del UR3e, en C y comentados en castellano. El panel habla con
  el MiR200, y este reenvía las poses al brazo por radio (dispositivos Emitter/Receiver, canal 1).
- `plugins/robot_windows/panel_artemisa/` — el panel de botones (una página HTML).
- `Dockerfile`, `webots.yml`, `.gitignore` — solo hacen falta para publicarlo (ver más abajo).
- `herramientas/` — scripts de Python que generan el mundo y las texturas. Para cambiar medidas del
  recinto, edita `genera_mundo.py` y ejecútalo: `python genera_mundo.py ../worlds/artemisa_centro_transformacion.wbt`

## Publicarlo para que lo manejen los alumnos desde el navegador (webots.cloud)

1. Este repositorio ya tiene lo necesario (`Dockerfile`, `webots.yml`) y está registrado en webots.cloud.
2. Enlace para lanzarlo: https://webots.cloud/run?version=R2027a&url=https://github.com/cobotqueen/artemisa-webots/blob/main/worlds/artemisa_centro_transformacion.wbt&type=demo
3. webots.cloud devuelve un enlace. Al abrirlo, un servidor arranca Webots y lo emite al navegador;
   los alumnos lo manejan con el panel de botones (el teclado de la vista 3D no viaja por internet).

Aviso: los servidores públicos de webots.cloud son compartidos y no garantizan plaza ni rapidez.
El 13-12-2026 no había ninguno en línea («No simulation server available») y no se pudo probar.
Probadlo con tiempo antes de una clase; cada alumno conectado es una simulación distinta.

## Lo que es una simplificación (y está pendiente)

- El centro de transformación es **genérico**: no sale de planos de Eiffage. Las medidas hay que ajustarlas.
- La cámara es solo RGB. La **térmica no existe en Webots**: el punto caliente es un objeto que brilla;
  la imagen térmica habrá que simularla por software.
- No hay garra, ni PLC de seguridad, ni barreras optoelectrónicas, ni MQTT, ni navegación autónoma.
- Sobre el MiR hay un módulo de 60 × 44 × 40 cm (18 kg) que hace de armario de control; es inventado.

## Licencia de los modelos

`Mir200.proto` y sus mallas derivan de los modelos de Cyberbotics, cuya licencia solo permite usarlos
con Webots (https://cyberbotics.com/webots_assets_license). Revisadlo antes de publicar el repositorio
de GitHub con licencia abierta.
