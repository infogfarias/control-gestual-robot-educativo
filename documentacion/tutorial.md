# Tutorial: mover el robot con gestos, paso a paso

Última actualización: 2026-11-18. Este tutorial forma parte de la documentación de replicación del repositorio.

## Antes de empezar

Este tutorial lleva de cero a mover el robot con la mano derecha, usando uno por uno todos los archivos del proyecto. Se hace en este orden: primero todo lo que corre en la computadora, después las dos micro:bit, y al final la prueba completa.

**Hace falta:** una laptop con Windows y webcam, Python 3.12 con las bibliotecas instaladas (si falta, ver el documento técnico, sección 3), las dos micro:bit V1.5 con su cable USB, el robot Bitbot con batería cargada y este repositorio descargado.

**Atajo:** el repositorio ya incluye un modelo entrenado (`modelo_gestos.joblib`) y las muestras con las que se entrenó. Si solo querés probar el sistema, podés saltear los pasos 3 y 4 y empezar por el paso 2; los pasos 3 y 4 sirven para reentrenar con tus propios datos. Las dos micro:bit también se pueden cargar copiando los `.hex` de la carpeta `microbit`, sin pasar por MakeCode.

| Archivo | Ubicación | Para qué sirve | Cuándo se usa |
| --- | --- | --- | --- |
| `prueba_camara.py` | `codigo_python` | Comprueba que la cámara y MediaPipe detectan la mano | Paso 2 |
| `gestos_comun.py` | `codigo_python` | Define los gestos; no se ejecuta solo, lo usan los demás | Siempre, en la misma carpeta |
| `captura_gestos.py` | `codigo_python` | Graba muestras de cada gesto | Paso 3 |
| `entrenar_gestos.py` | `codigo_python` | Aprende de las muestras y guarda el modelo | Paso 4 |
| `reconocer_en_vivo.py` | `codigo_python` | Reconoce gestos en vivo y manda el comando al robot | Pasos 5 y 8 |
| `microbit_robot.ts` / `.hex` | `microbit` | Programa de la micro:bit que va en el robot | Pasos 6 y 7 |
| `microbit_puente.ts` / `.hex` | `microbit` | Programa de la micro:bit conectada a la laptop | Paso 6 |

## Paso 1: carpeta y Python

1. Descargar el repositorio: en GitHub, botón *Code* → *Download ZIP*, y extraerlo. O, si usás git: `git clone` con la dirección del repositorio.
2. Dejar la carpeta con una ruta sin tildes (por ejemplo `C:\gestos`). Los cinco `.py` tienen que quedar **juntos en la misma carpeta**, `codigo_python`.
3. Abrir una terminal dentro de `codigo_python`: en el Explorador de archivos, entrar a la carpeta, escribir `cmd` en la barra de direcciones y apretar Enter.
4. Comprobar Python: `py -3.12 --version`. Debe decir `Python 3.12.x`.
5. Si es la primera vez en esta computadora, instalar las bibliotecas: `py -3.12 -m pip install mediapipe opencv-python numpy scikit-learn joblib matplotlib pyserial`.

Los comandos siguientes se escriben siempre en esa misma terminal.

## Paso 2: probar la cámara

Ejecutar `py -3.12 prueba_camara.py`.

- La primera vez descarga el modelo `hand_landmarker.task` a la carpeta; hace falta internet solo ese momento.
- Se abre una ventana con la imagen espejada de la cámara. Al poner la mano delante deben aparecer los 21 puntos y el texto "mano detectada", junto con los cuadros por segundo.
- Para cerrar: con la ventana seleccionada, tecla `q`. La terminal muestra un resumen con los FPS y el tiempo de MediaPipe por cuadro.

Si la ventana no abre o no detecta la mano, no seguir: revisar que ninguna otra aplicación use la cámara y que haya buena luz.

**Verificar la mano derecha.** El sistema solo usa la mano derecha, pero la etiqueta que MediaPipe le pone a cada mano depende de la cámara y puede venir invertida. Para comprobarlo, ejecutá `captura_gestos.py` (paso 3), mostrá la mano derecha y fijate que el programa diga "mano derecha detectada" y no "mano IZQUIERDA: no se usa". Si pasa lo segundo, abrí `gestos_comun.py` y cambiá la línea `MANO_VALIDA = "Right"` por `MANO_VALIDA = "Left"` (o al revés si estaba en `"Left"`). Después repetí la prueba con las dos manos.

## Paso 3: capturar los gestos

Este paso solo hace falta si vas a reentrenar con tus propios datos. Si ya existe un `muestras_gestos.csv` con otro conjunto de gestos, renombralo antes de empezar, por ejemplo a `muestras_gestos_anterior.csv`: los gestos no se pueden mezclar.

Ejecutar `py -3.12 captura_gestos.py`. Con la ventana de la cámara seleccionada, cada tecla inicia una **toma**: cuenta atrás de 2 segundos para acomodar la mano y después graba sola hasta juntar 40 muestras (unos segundos). Un contador en pantalla muestra cuántas muestras lleva cada gesto.

| Tecla | Gesto, con la mano derecha | Movimiento del robot |
| --- | --- | --- |
| 1 | Mano abierta, dedos extendidos | Avanzar |
| 2 | Puño cerrado | Detener |
| 3 | Puño con el pulgar hacia abajo | Retroceder |
| 4 | Puño con el pulgar hacia tu izquierda | Girar a la izquierda |
| 5 | Puño con el pulgar hacia tu derecha | Girar a la derecha |
| 0 | Poses que no son comando: mano relajada, de costado, a medio cerrar, puño con el pulgar a medio camino | Ninguno (el robot se detiene) |

Para que el modelo funcione bien:

1. Hacer **al menos 8 tomas de cada gesto**. Cada toma de un gesto se hace en un momento distinto.
2. Durante cada toma, mover la mano un poco y con calma: más cerca y más lejos, algo girada, a distintas alturas. El gesto debe verse claro y firme: en los tres con puño, los cuatro dedos bien cerrados y el pulgar bien extendido hacia donde corresponde.
3. Cambiar la luz, la ropa y el fondo entre tomas.
4. Usar **siempre la mano derecha**. Si el programa ve una izquierda, escribe "mano IZQUIERDA: no se usa" y no graba nada.
5. Si se aprieta otra tecla de gesto durante una toma, la corta antes; si se aprieta durante la cuenta atrás, la cancela.
6. Al terminar, `q`. El programa lista cuántas muestras tiene cada gesto y deja todo en `muestras_gestos.csv`. Se puede volver a ejecutar para agregar más tomas: las anteriores se conservan.

## Paso 4: entrenar el modelo

Ejecutar `py -3.12 entrenar_gestos.py`. Hace tres cosas: prueba dos clasificadores (SVM y red neuronal MLP) con validación cruzada en la que cada toma queda entera de un lado, elige el mejor y lo guarda como `modelo_gestos.joblib`. Si el archivo de muestras está vacío, el programa falla: primero hay que capturar.

Qué mirar en lo que imprime:

- La exactitud y el F1 macro de cada modelo, y cuál quedó como mejor.
- La **matriz de confusión**: las filas son el gesto real y las columnas lo que el modelo contestó. Lo importante es qué gestos se confunden entre sí (por ejemplo, girar izquierda con detener).
- La lista de **tomas con peor resultado**: si alguna toma queda bajo 90 %, el programa dice con qué gesto la confunde. Conviene repetir esas tomas o capturar más de ese gesto.
- El aviso `AVISO: pocas muestras o tomas`, si apareció: significa que faltan datos y los números no son confiables.

También guarda `resultados_entrenamiento.txt` y `matriz_confusion.png`. Si se cambia algo en la captura, hay que volver a entrenar.

## Paso 5: probar el reconocimiento en pantalla, sin robot

Todavía con la micro:bit puente **desconectada**. Ejecutar `py -3.12 reconocer_en_vivo.py`.

- La terminal dice qué modelo cargó y, como no hay placa, avisa "No encontré la micro:bit puente: solo se muestra el comando en pantalla". Es lo esperado.
- Si dice que el modelo tiene gestos que el programa no conoce, el modelo se entrenó con otro conjunto de gestos: volver a los pasos 3 y 4.
- En la ventana se ve, arriba, el **COMANDO** vigente (en verde si el robot se mueve, en rojo si está detenido) y, debajo, el gesto que ve en ese cuadro con su porcentaje de confianza y los FPS.
- Probar los cinco gestos con la mano derecha, uno por uno, y comprobar que el comando cambia al correcto. Probar también sacar la mano y usar la izquierda: en los dos casos el comando debe volver a `detener`.

Para que un comando cambie, el mismo gesto tiene que verse en 4 cuadros seguidos con confianza de al menos 60 %. Por eso el cambio no es instantáneo y un gesto de paso no mueve al robot. Es una protección a propósito.

Si un gesto no se reconoce bien, no tocar el código: capturar más tomas de ese gesto (paso 3), volver a entrenar (paso 4) y repetir esta prueba. Salir con `q`; el programa guarda un `registro_vivo_*.csv` con los tiempos.

## Paso 6: cargar los programas en las dos micro:bit

Cada micro:bit se carga **de a una**: con una sola placa conectada a la laptop, para no pisar el programa de la otra. Conviene marcar las placas (por ejemplo con cinta) para no confundirlas.

**Opción rápida:** copiar el `.hex` correspondiente de la carpeta `microbit` (`microbit_robot.hex` o `microbit_puente.hex`) al disco `MICROBIT` que aparece al conectar la placa. Cuando termina de copiar, la placa muestra una tilde. Si preferís compilar vos, seguí estos pasos con MakeCode (makecode.microbit.org).

**Placa del robot** (`microbit_robot.ts`):

1. Conectar solo esa placa por USB y abrir MakeCode. Elegir *Nuevo proyecto*.
2. En *Extensiones*, pegar `https://github.com/lzty634158/yahboom_mbit_en` en el buscador, apretar Enter y hacer clic en el resultado. Esto va **antes** de pegar el código: sin la extensión, MakeCode no reconoce los comandos del robot.
3. Arriba, cambiar de *Bloques* a *JavaScript*. Borrar todo lo que haya y pegar el contenido completo de `microbit_robot.ts`.
4. Apretar *Descargar*. Se baja un archivo `.hex`; arrastrarlo al disco `MICROBIT` que apareció en el Explorador. Cuando la placa termina de copiar, muestra una tilde.

**Placa puente** (`microbit_puente.ts`):

1. Desconectar la anterior y conectar solo la puente. Nuevo proyecto en MakeCode, sin extensiones.
2. Cambiar a *JavaScript*, borrar todo y pegar `microbit_puente.ts`.
3. *Descargar* y arrastrar el `.hex` al disco `MICROBIT`. También debe mostrar una tilde.

Las dos usan el mismo grupo de radio (7), ya definido en los archivos. Si MakeCode marca un error en alguna línea, copiar el texto del error.

## Paso 7: probar los motores con los botones

Primera prueba, todavía sin radio ni gestos.

1. Colocar la micro:bit del robot en el Bitbot y encenderlo. **Levantar el robot** para que las ruedas queden en el aire.
2. Botón **A**: el robot avanza 2 segundos y se detiene.
3. Botón **B**: retrocede 2 segundos y se detiene.
4. Botones **A y B juntos**: gira 1 segundo hacia la izquierda y 1 segundo hacia la derecha, y se detiene.

Verificar que el sentido de cada movimiento es el correcto, sobre todo los dos giros. Si el robot **no se mueve**, revisar la batería y el encendido; la constante `VELOCIDAD` (100) se puede subir en `microbit_robot.ts`. Si un giro sale **al revés**, intercambiar `Car_SpinLeft` y `Car_SpinRight` en la función `aplicar` del mismo archivo, volver a descargar y cargar el `.hex`.

## Paso 8: mover el robot con la mano

Prueba completa. La primera vez, con el robot **levantado** (ruedas en el aire); cuando todo responda bien, apoyarlo en un lugar despejado.

1. Poner la micro:bit del robot en el Bitbot y encenderlo.
2. Conectar la micro:bit **puente** a la laptop por USB. Debe mostrar la tilde.
3. En la terminal, dentro de `codigo_python`: `py -3.12 reconocer_en_vivo.py`.
4. Comprobar que la terminal diga "Micro:bit puente en COM…" (con el número de puerto). Si dice que no la encontró, ver la sección final.
5. Ponerse frente a la cámara con la mano derecha y hacer los gestos:

| Gesto | El robot |
| --- | --- |
| Mano abierta | Avanza |
| Puño cerrado | Se detiene |
| Puño con el pulgar hacia abajo | Retrocede |
| Puño con el pulgar hacia tu izquierda | Gira a la izquierda sobre su eje |
| Puño con el pulgar hacia tu derecha | Gira a la derecha sobre su eje |
| Sin mano, mano izquierda o gesto dudoso | Se detiene |

Mientras funciona, dos luces confirman que la cadena está viva: el LED central de la placa puente parpadea con cada comando que sale de la laptop, y el LED de la esquina de la placa del robot parpadea con cada comando que le llega por radio.

El robot está pensado para frenar solo: el programa reenvía el comando vigente cada 0,2 segundos, y si la placa del robot pasa 1 segundo sin recibir nada, se detiene. Por eso, si se cierra el programa, se saca la mano o se desconecta el cable, el robot para.

Para terminar, con la ventana de la cámara seleccionada, tecla `q`: el programa manda un último "detener" antes de cerrarse. Para usarlo de nuevo, basta con volver a ejecutar `py -3.12 reconocer_en_vivo.py`; no hace falta capturar ni entrenar otra vez, salvo que se cambien los gestos.

**Limitación conocida:** el clasificador es de conjunto cerrado, así que una pose que no vio durante el entrenamiento puede interpretarse como un comando. Probá siempre con espacio libre alrededor del robot y empezá con las ruedas en el aire.

## Si algo falla

| Qué pasa | Qué hacer |
| --- | --- |
| Con la mano derecha aparece "mano IZQUIERDA: no se usa" | La etiqueta de mano depende de la cámara: cambiar `MANO_VALIDA` en `gestos_comun.py` (paso 2) |
| `ModuleNotFoundError` | Los cinco `.py` no están todos en la misma carpeta, o falta instalar las bibliotecas con `py -3.12 -m pip` (paso 1) |
| "No encontré la micro:bit puente" | Revisar el cable y cerrar MakeCode u otra aplicación que use la placa. Como último recurso, abrir `reconocer_en_vivo.py` y escribir el puerto en la línea `PUERTO = None`, por ejemplo `PUERTO = "COM8"` |
| El robot no se mueve, pero el LED de la esquina parpadea | Llegan los comandos, falla el robot: revisar batería, encendido y la constante `VELOCIDAD` |
| El LED de la esquina del robot no parpadea | No llega la radio: ambas placas deben tener cargados los programas de este repositorio (paso 6) y usar el mismo grupo, 7 |
| Un giro sale al revés | Intercambiar `Car_SpinLeft` y `Car_SpinRight` en `microbit_robot.ts` (paso 7) |
| Un gesto se confunde con otro, o una pose cualquiera mueve el robot | Capturar más tomas variadas de esos gestos y de `ninguna`, y volver a entrenar (pasos 3 y 4) |
| El robot reacciona lento | Es normal que el cambio tarde unos cuadros: el programa exige 4 cuadros iguales seguidos antes de cambiar de comando |

El detalle de la instalación, de por qué todo va en una sola carpeta y de cómo se conectan los programas está en el documento técnico (`documento_tecnico.md`).
