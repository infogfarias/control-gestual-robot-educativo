# Control gestual de un robot educativo mediante visión artificial

Prototipo funcional que mueve un robot educativo (Yahboom Bitbot con micro:bit) a partir de gestos de la mano reconocidos con una cámara web. Forma parte del trabajo de UTEC - PRIA de Gustavo Farías Parisi.

> Estado: prototipo en desarrollo. Este repositorio contiene el código; los resultados de evaluación se incorporarán cuando estén medidos.

## Cómo funciona

```
cámara web → MediaPipe (21 puntos de la mano) → vector de 63 valores
→ clasificador (SVM o MLP) → comando → USB (serie)
→ micro:bit puente → radio → micro:bit del robot → motores
```

Hay cinco gestos de comando, más una clase "ninguna" para poses que no son un comando. Se usa la **mano derecha**.

| Gesto | Comando | Letra enviada |
|---|---|---|
| Mano abierta | avanzar | `A` |
| Puño | detener | `D` |
| Puño con el pulgar hacia abajo | retroceder | `B` |
| Puño con el pulgar hacia la izquierda de la persona | girar a la izquierda | `I` |
| Puño con el pulgar hacia la derecha de la persona | girar a la derecha | `R` |

## Contenido

- `codigo_python/`: programas de Python (captura de muestras, entrenamiento y reconocimiento en vivo).
- `microbit/`: programas de las dos micro:bit, en MakeCode (JavaScript).

Los programas de Python leen y escriben sus archivos (`muestras_gestos.csv`, `modelo_gestos.joblib`) **en la misma carpeta donde están los `.py`**; por eso se ejecutan siempre desde `codigo_python/`.

## Requisitos

- Windows con Python 3.12 (se usó `py -3.12`).
- Cámara web.
- Bibliotecas: ver `requirements.txt` (`py -3.12 -m pip install -r requirements.txt`).
- Dos micro:bit V1.5 y un robot Yahboom Bitbot.

## Uso

Desde `codigo_python/`:

1. `py -3.12 .\prueba_camara.py` — prueba la cámara y la detección de la mano. La primera vez descarga el modelo `hand_landmarker.task`.
2. `py -3.12 .\captura_gestos.py` — graba muestras de cada gesto y las guarda en `muestras_gestos.csv`.
3. `py -3.12 .\entrenar_gestos.py` — entrena y evalúa el clasificador, y guarda `modelo_gestos.joblib`.
4. `py -3.12 .\reconocer_en_vivo.py` — reconoce los gestos en vivo y envía el comando a la micro:bit puente.

No se pueden ejecutar `prueba_camara.py` y otro programa que use la cámara al mismo tiempo.

## Micro:bit

Hay dos placas, ambas con el mismo grupo de radio (7):

- `microbit/microbit_puente.ts`: va conectada por USB a la computadora; recibe la letra y la reenvía por radio.
- `microbit/microbit_robot.ts`: va montada en el robot; recibe la letra y mueve los motores. Necesita la extensión `https://github.com/lzty634158/yahboom_mbit_en`.

Para cargarlas: MakeCode (https://makecode.microbit.org) → proyecto nuevo → JavaScript → pegar el código → descargar el `.hex` y copiarlo al disco `MICROBIT` con **una sola placa conectada**. Si pasa 1 s sin recibir ningún comando, el robot se detiene solo.

## Seguridad y limitaciones conocidas

- Se confirma un cambio de comando solo tras 4 cuadros iguales consecutivos y con confianza mínima de 0,60. Sin mano o con la mano izquierda, el comando es detener.
- La clase "ninguna" no es robusta: el clasificador es de conjunto cerrado y una pose que no vio durante el entrenamiento puede asignarse al gesto conocido más parecido.
- La etiqueta de lateralidad (`Left`/`Right`) que da MediaPipe depende de la cámara. En el equipo donde se desarrolló, la mano derecha real se reporta como `Left`, por eso `MANO_VALIDA = "Left"` en `gestos_comun.py`. En otra computadora hay que verificarlo mostrando cada mano a la cámara.
- El modelo `.joblib` depende de las versiones de scikit-learn con que se entrenó.
- Probar siempre primero con las ruedas del robot en el aire.

## Pendiente

- Fijar las versiones exactas de las bibliotecas en `requirements.txt`.
- Elegir la licencia.
- Agregar los resultados de la evaluación de latencia y robustez.
