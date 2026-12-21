# Control gestual de un robot educativo mediante visión artificial

Prototipo funcional que mueve un robot educativo (Yahboom Bitbot con micro:bit) a partir de gestos de la mano reconocidos con una cámara web. Forma parte del trabajo de UTEC - PRIA de Gustavo Farías Parisi.

> Estado: prototipo funcional con una evaluación **preliminar** (ver la sección "Resultados preliminares"). Los datos y los resultados de este repositorio son los del trabajo final: 3.080 muestras en 77 tomas, de 5 personas. Como el autor grabó el 70 % de las tomas, los resultados no constituyen una evaluación definitiva.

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
  muestras_gestos.csv               datos de entrenamiento (3.080 muestras, 77 tomas)
  modelo_gestos.joblib              modelo entrenado con esos datos (MLP)
  resultados_entrenamiento.txt      resultados de la evaluación (texto)
  matriz_confusion.png              matriz de confusión de la evaluación
  registro_vivo_20261127_*.csv      registros de las cinco corridas en vivo de los tiempos de procesamiento
  latencias_robot_30nov2026.csv     mediciones de latencia de punta a punta (arranque y parada)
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
- `registro_vivo_AAAAMMDD_HHMMSS.csv`: una fila por cuadro de video. Columnas `t_s`, `gesto_cuadro`, `confianza`, `comando`, `cambio`, `ms_mediapipe`, `ms_clasificador` y `ms_cuadro_total`. **No** incluye el gesto que la persona estaba haciendo realmente, así que sirve para tiempos, pero no para medir exactitud. Los cinco registros incluidos son las cinco corridas del 27 de noviembre de 2026 (9.810 cuadros en total) con las que se calculan los tiempos de procesamiento.
- `latencias_robot_30nov2026.csv`: una fila por medición de latencia de punta a punta. Columnas `evento` (`arranque` o `parada`), `gesto`, `toma`, `cuadros_entre_pose_completa_y_rueda`, `latencia_ms` y `nota`. Se midió filmando con un celular a 60 cuadros por segundo y contando los cuadros entre el instante en que la mano completa el gesto y el instante en que la rueda empieza o deja de moverse.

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

**Datos:** 3.080 muestras en 77 tomas (80 tomas numeradas, de las que se descartaron 3 por haber salido mal). Hay 13 tomas (520 muestras) por cada gesto de comando y 12 tomas (480 muestras) de "ninguna". Las grabaron 5 personas con un solo equipo: 54 tomas del autor (el 70 %, 9 por cada clase) y 23 de otras cuatro personas (una toma de cada gesto de comando por persona, 20 en total, y 3 de "ninguna").

**Evaluación:** validación cruzada de 5 pliegues, agrupada por toma, es decir, el modelo se prueba con tomas que no vio al entrenar. Como el autor grabó la mayoría de las tomas, esta evaluación no mide con certeza cómo responde el sistema ante una persona nueva.

| Modelo | Exactitud | F1 macro |
|---|---|---|
| SVM (RBF) | 93,0 % | 92,8 % |
| MLP (64-32) — elegido | 93,9 % | 93,7 % |

El MLP se eligió por tener el mayor F1 macro, pero la diferencia con la SVM es pequeña (0,9 puntos de exactitud), así que los dos modelos son comparables.

**Por gesto (MLP):**

| Gesto | Precisión | Recall |
|---|---|---|
| avanzar | 0,99 | 0,97 |
| detener | 0,88 | 1,00 |
| retroceder | 0,98 | 1,00 |
| girar a la derecha | 0,96 | 0,96 |
| girar a la izquierda | 1,00 | 0,85 |
| ninguna | 0,84 | 0,85 |

**Confusiones principales:** de los 189 errores, 146 (77 %) terminan en `detener` o `ninguna`, que el programa traduce en detener, de modo que el robot se frena y no se mueve en una dirección equivocada. `girar_izquierda` se confunde con `detener` (38 de 520 muestras) y con `ninguna` (40 de 520). 10 de las 77 tomas tienen una exactitud menor al 90 %.

**Tiempos de procesamiento** (equipo de desarrollo: laptop de gama baja con procesador Intel Celeron N4500, 8 GB de RAM y Windows 11), calculados a partir de los 9.805 cuadros de las cinco corridas en vivo (sin contar el primer cuadro de cada corrida):

- Cuadro completo: mediana 61,3 ms (percentil 95: 74,5 ms), unos 15 cuadros por segundo.
- MediaPipe: mediana 59,2 ms (percentil 95: 72,6 ms); es el 97 % del tiempo.
- Clasificador: mediana 0,83 ms (percentil 95: 1,02 ms), con una mano visible.
- La primera corrida fue la más lenta (12,8 cuadros por segundo) y tuvo picos aislados de hasta 908 ms, cuya causa no se investigó; en las otras cuatro fueron entre 14,9 y 15,6 cuadros por segundo.

**Latencia de punta a punta** (desde que la mano completa el gesto hasta que la rueda del robot arranca o se detiene), medida con un celular a 60 cuadros por segundo, con el robot dado vuelta y sin carga:

- Arranque: mediana 0,33 s (19 mediciones; entre 0,25 y 0,80 s).
- Parada: mediana 0,62 s (20 mediciones; entre 0,45 y 1,33 s).

Estas pruebas se hicieron con el robot sin apoyarse en el suelo, así que no evalúan el desplazamiento real.

## Limitaciones conocidas

- El autor grabó el 70 % de las tomas y otras cuatro personas grabaron el resto (una toma de cada gesto de comando por persona): los números de arriba no permiten concluir con certeza cómo se comportaría el sistema con otras personas, otra luz o otra distancia.
- La clase "ninguna" no es robusta: el clasificador es de conjunto cerrado y una pose que no vio durante el entrenamiento puede asignarse al gesto conocido más parecido.
- Seguridad: se confirma un cambio de comando solo tras 4 cuadros iguales consecutivos y con confianza mínima de 0,60. Sin mano o con la mano izquierda, el comando es detener. El robot se frena solo si pasa 1 s sin recibir comandos.
- La etiqueta de lateralidad (`Left`/`Right`) que da MediaPipe depende de la cámara. En el equipo donde se desarrolló, la mano derecha real se reporta como `Left`, por eso `MANO_VALIDA = "Left"` en `gestos_comun.py`. En otra computadora hay que verificarlo mostrando cada mano a la cámara.
- El modelo `.joblib` depende de las versiones de scikit-learn con que se entrenó.
- Probar siempre primero con las ruedas del robot en el aire.

## Pendiente

- Evaluar el sistema dejando una persona afuera, con más participantes y más variedad de condiciones.
- Medir la latencia y la robustez con el robot apoyado en el suelo y con carga.
- Fijar las versiones exactas de las bibliotecas en `requirements.txt` y completar los datos pendientes del documento técnico (sección 9).
- Verificar la disponibilidad local de los componentes y actualizar los precios.

## Licencia

Código, datos y documentación se publican bajo la licencia MIT (ver el archivo `LICENSE`).
