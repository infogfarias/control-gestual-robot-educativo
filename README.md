# Control gestual de un robot educativo mediante visión artificial

Prototipo funcional que mueve un robot educativo (Yahboom Bitbot con micro:bit) a partir de gestos de la mano reconocidos con una cámara web. Forma parte del trabajo de UTEC - PRIA de Gustavo Farías Parisi.

> Estado: prototipo en desarrollo. Los resultados de este repositorio son **preliminares** (ver la sección "Resultados preliminares"): se obtuvieron con pocas tomas por gesto y todavía no constituyen una evaluación definitiva.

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

```
codigo_python/
  prueba_camara.py                  prueba de la cámara y de la detección de la mano
  gestos_comun.py                   gestos, lateralidad y cálculo del vector de 63 valores
  captura_gestos.py                 graba muestras de cada gesto
  entrenar_gestos.py                entrena, evalúa y guarda el modelo
  reconocer_en_vivo.py              reconoce en vivo y envía el comando a la micro:bit
  muestras_gestos.csv               datos de entrenamiento (920 muestras)
  modelo_gestos.joblib              modelo entrenado con esos datos
  resultados_entrenamiento.txt      resultados de la evaluación (texto)
  matriz_confusion.png              matriz de confusión de la evaluación
  registro_vivo_*.csv               registros de tres sesiones de reconocimiento en vivo
microbit/
  microbit_puente.ts / .hex         placa conectada por USB a la computadora
  microbit_robot.ts / .hex          placa montada en el robot
documentacion/
  documento_tecnico.md              instalación, estructura de carpetas, programas y conexiones
  tutorial.md                       paso a paso para mover el robot con gestos
  lista_de_materiales_y_costo.md    materiales y costo referencial
  fig_sistema.png                   figura del documento técnico
```

Los programas de Python leen y escriben sus archivos (`muestras_gestos.csv`, `modelo_gestos.joblib`) **en la misma carpeta donde están los `.py`**; por eso se ejecutan siempre desde `codigo_python/`. Con el modelo ya incluido, `reconocer_en_vivo.py` se puede ejecutar sin reentrenar.

### Formato de los datos

- `muestras_gestos.csv`: una fila por muestra. Columnas `toma`, `gesto`, `lateralidad` y `f0` a `f62` (los 63 valores del vector: 21 puntos con x, y, z, con la muñeca en el origen y la escala normalizada por la distancia muñeca–base del dedo medio). No contiene imágenes. Una "toma" es una grabación continua de un gesto (40 muestras).
- `registro_vivo_AAAAMMDD_HHMMSS.csv`: una fila por cuadro de video. Columnas `t_s`, `gesto_cuadro`, `confianza`, `comando`, `cambio`, `ms_mediapipe`, `ms_clasificador` y `ms_cuadro_total`. **No** incluye el gesto que la persona estaba haciendo realmente, así que sirve para tiempos, pero no para medir exactitud.

## Documentación para replicar el sistema

La carpeta `documentacion/` explica cómo reproducir el prototipo:

- [`tutorial.md`](documentacion/tutorial.md): paso a paso para mover el robot con la mano, desde instalar Python hasta la prueba completa.
- [`documento_tecnico.md`](documentacion/documento_tecnico.md): cómo está instalado, por qué los programas y datos van en una sola carpeta, qué programas existen y cómo se conectan.
- [`lista_de_materiales_y_costo.md`](documentacion/lista_de_materiales_y_costo.md): materiales y costo referencial.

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

Para cargarlas se puede pegar el `.ts` en MakeCode (https://makecode.microbit.org → proyecto nuevo → JavaScript) y descargar el `.hex`, o directamente copiar el `.hex` ya compilado de esta carpeta al disco `MICROBIT`, siempre con **una sola placa conectada**. Si pasa 1 s sin recibir ningún comando, el robot se detiene solo.

## Resultados preliminares

Se obtienen ejecutando `entrenar_gestos.py` sobre `muestras_gestos.csv`, y están completos en `resultados_entrenamiento.txt` y `matriz_confusion.png`.

**Datos:** 920 muestras en 23 tomas. Hay 3 tomas (120 muestras) por cada gesto de comando y 8 tomas (320 muestras) de "ninguna". Los datos los grabó una sola persona, con un solo equipo. El propio programa advierte que son pocas tomas y que los resultados pueden ser poco confiables.

**Evaluación:** validación cruzada de 3 pliegues, agrupada por toma, es decir, el modelo se prueba con tomas que no vio al entrenar.

| Modelo | Exactitud | F1 macro |
|---|---|---|
| SVM (RBF) — elegido | 79,3 % | 76,9 % |
| MLP (64-32) | 74,8 % | 73,4 % |

**Por gesto (SVM):**

| Gesto | Precisión | Recall |
|---|---|---|
| avanzar | 0,98 | 0,84 |
| detener | 0,58 | 0,89 |
| retroceder | 0,91 | 1,00 |
| girar a la derecha | 0,76 | 0,67 |
| girar a la izquierda | 1,00 | 0,34 |
| ninguna | 0,80 | 0,88 |

**Confusiones principales:** `girar_izquierda` se confunde con `detener` (79 de 120 muestras) y `girar_derecha` con `ninguna` (40 de 120). 8 de las 23 tomas tienen una exactitud menor al 90 %.

**Tiempos de procesamiento** (equipo de desarrollo: laptop Sargas T140J del Plan Ceibal, Windows 11):

- Predicción del clasificador: mediana 0,93 ms (percentil 95: 2,18 ms).
- En las tres sesiones en vivo registradas, el procesamiento de un cuadro con una mano visible tuvo una mediana de entre 62 y 69 ms, de los cuales entre 60 y 67 ms corresponden a MediaPipe, con unos 14 a 15 cuadros por segundo.

Estos tiempos son de procesamiento por cuadro; **no son la latencia de extremo a extremo** (desde el gesto hasta que el robot reacciona), que todavía no se midió.

## Limitaciones conocidas

- Pocas tomas por gesto y una sola persona: los números de arriba no permiten concluir cómo se comportaría el sistema con otras personas, otra luz o otra distancia.
- La clase "ninguna" no es robusta: el clasificador es de conjunto cerrado y una pose que no vio durante el entrenamiento puede asignarse al gesto conocido más parecido.
- Seguridad: se confirma un cambio de comando solo tras 4 cuadros iguales consecutivos y con confianza mínima de 0,60. Sin mano o con la mano izquierda, el comando es detener. El robot se frena solo si pasa 1 s sin recibir comandos.
- La etiqueta de lateralidad (`Left`/`Right`) que da MediaPipe depende de la cámara. En el equipo donde se desarrolló, la mano derecha real se reporta como `Left`, por eso `MANO_VALIDA = "Left"` en `gestos_comun.py`. En otra computadora hay que verificarlo mostrando cada mano a la cámara.
- El modelo `.joblib` depende de las versiones de scikit-learn con que se entrenó.
- Probar siempre primero con las ruedas del robot en el aire.

## Pendiente

- Ampliar las tomas por gesto, con más variedad de condiciones, y volver a evaluar.
- Definir y medir la latencia de extremo a extremo y la robustez.
- Fijar las versiones exactas de las bibliotecas en `requirements.txt` y completar los datos pendientes del documento técnico (sección 9).
- Verificar la disponibilidad local de los componentes y actualizar los precios.
- Elegir la licencia.
