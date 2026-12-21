# Documento técnico: sistema de control gestual

Última actualización: diciembre de 2026. Este documento forma parte de la documentación de replicación del repositorio.

## 1. Qué es el sistema

El sistema corre completo en una laptop (en el desarrollo, una Sargas T140J del Plan Ceibal): una cámara web lee la mano, un programa en Python 3.12 reconoce uno de cinco gestos y lo envía por USB a una micro:bit puente, que lo reenvía por radio a la micro:bit del robot Bitbot de Yahboom. Este documento deja registrado cómo está instalado, por qué los programas y los datos viven en una sola carpeta, qué programas existen y cómo se conectan, para poder repetirlo en otra computadora.

Los datos que dependen de la máquina real y todavía no están verificados figuran en la última sección.

## 2. Equipo y entorno

El desarrollo se hizo en una laptop Sargas T140J del Plan Ceibal, un equipo de gama baja: el sistema se diseñó liviano (imagen de 640 × 480, una sola mano, clasificador pequeño) para que ande bien en ella.

| Elemento | Valor | Estado |
| --- | --- | --- |
| Laptop | Sargas T140J (Plan Ceibal) | medido |
| Procesador | Intel Celeron N4500 | medido |
| Memoria / almacenamiento | 8 GB RAM, 128 GB eMMC | medido |
| Sistema operativo | Windows 11 | medido |
| Intérprete | Python 3.12 (se invoca como `py -3.12`) | número de parche por completar |
| Cámara | Webcam de la laptop, 640 × 480, abierta con OpenCV (DirectShow) | por código |
| Desempeño en el reconocimiento en vivo | Unos 15 cuadros por segundo; 61,3 ms por cuadro (mediana), de los cuales 59,2 ms son de MediaPipe | medido en cinco corridas (9.805 cuadros); ver `README.md` |
| Micro:bit | Dos placas V1.5 (no V2): una puente por USB y una en el robot | confirmado |
| Robot | Yahboom Bitbot con la extensión `yahboom_mbit_en` de MakeCode | confirmado |

Bibliotecas de Python instaladas con `pip` (una sola vez): `mediapipe`, `opencv-python`, `numpy`, `scikit-learn`, `joblib`, `matplotlib` y `pyserial` (ver `requirements.txt`). Las versiones exactas quedan por completar (sección 9).

## 3. Instalación y configuración

Todos los comandos se escriben en la terminal de Windows (PowerShell o Símbolo del sistema), dentro de la carpeta `codigo_python` del repositorio.

1. **Instalar Python 3.12** desde python.org. En el instalador, dejar activado el *Python Launcher*: es lo que permite escribir `py -3.12` y elegir esta versión aunque haya otras instaladas.
2. **Comprobar la versión:** `py -3.12 --version` debe responder `Python 3.12.x`.
3. **Instalar las bibliotecas:** `py -3.12 -m pip install -r requirements.txt` (desde la raíz del repositorio) o, directamente, `py -3.12 -m pip install mediapipe opencv-python numpy scikit-learn joblib matplotlib pyserial`.
4. **Obtener los programas:** descargar el repositorio (botón *Code* → *Download ZIP* en GitHub, o `git clone`) y trabajar dentro de la carpeta `codigo_python` (sección 4).
5. **Probar la cámara:** `py -3.12 prueba_camara.py`. En la primera ejecución descarga `hand_landmarker.task` (modelo oficial de Google, unos pocos MB) a la misma carpeta; hace falta internet solo esa vez.
6. **Comprobar la lateralidad de la mano** (sección 8): el sistema solo acepta la mano derecha, pero la etiqueta que da MediaPipe depende de la cámara, así que en cada computadora hay que verificar con qué valor de `MANO_VALIDA` el programa dice "mano derecha detectada" cuando se muestra la mano derecha.
7. **Cargar las dos micro:bit** desde MakeCode con `microbit_puente.ts` y `microbit_robot.ts`, o copiando los `.hex` ya compilados de la carpeta `microbit` (sección 6), una a la vez conectada.
8. **Ver el puerto de la puente:** al conectarla por USB, el sistema debe mostrarla como un puerto COM nuevo (el programa la busca solo; ver sección 8 si no la encuentra).

Por qué `py -3.12` y no `python`: en una computadora con varias versiones instaladas, `python` puede abrir otra, y MediaPipe puede no tener paquete para ella. Fijar 3.12 en cada comando evita el error *No suitable Python runtime found* cuando falta esa versión y hace que todos los programas usen exactamente las mismas bibliotecas.

## 4. Una sola carpeta para los programas y los datos

Los programas de Python, el modelo y los datos conviven en una única carpeta, `codigo_python`, porque el código está escrito para eso y así no hay nada que configurar. Las razones, tal como surgen del código:

1. **Los programas se importan entre sí.** `captura_gestos.py` y `reconocer_en_vivo.py` hacen `import gestos_comun` y `import prueba_camara`. Python busca esos módulos primero en la carpeta del script; si faltan, aparece `ModuleNotFoundError`.
2. **Cada programa encuentra sus archivos solo.** Todos calculan su ubicación con `os.path.dirname(os.path.abspath(__file__))` y de ahí leen y escriben el modelo de MediaPipe, el CSV de muestras, el modelo entrenado y los registros. Se puede mover la carpeta a otro lugar o a otra computadora sin cambiar una línea.
3. **Captura, entrenamiento y uso en vivo calculan el mismo vector.** La captura y el reconocimiento en vivo llaman a la misma función `gestos_comun.vector_gesto()`, y el entrenamiento aprende de lo que la captura guardó; tenerla en un solo archivo evita que se desacomoden.
4. **Copiar la carpeta es copiar el sistema.** Con el código van el modelo ya entrenado y las muestras, de modo que otra laptop puede usarse sin repetir la captura. El modelo solo depende de los 63 valores del vector, no de la etiqueta de mano; esa etiqueta solo decide qué mano se acepta.

Conviene que la ruta de la carpeta no tenga tildes ni caracteres especiales. El modelo de MediaPipe se carga como bytes justamente porque en Windows fallaba con rutas con tildes, pero evitarlas elimina el problema de raíz.

| Archivo | Ubicación | Tipo | Quién lo crea |
| --- | --- | --- | --- |
| `prueba_camara.py`, `gestos_comun.py`, `captura_gestos.py`, `entrenar_gestos.py`, `reconocer_en_vivo.py` | `codigo_python` | Código Python | están en el repositorio |
| `microbit_puente.ts`, `microbit_robot.ts` | `microbit` | Código para MakeCode (no lo ejecuta Python) | están en el repositorio; se pegan en MakeCode |
| `microbit_puente.hex`, `microbit_robot.hex` | `microbit` | Programas ya compilados para las placas | descargados de MakeCode |
| `hand_landmarker.task` | `codigo_python` | Modelo de MediaPipe | se descarga solo la primera vez (no está en el repositorio) |
| `muestras_gestos.csv` | `codigo_python` | Muestras de los gestos | `captura_gestos.py` |
| `modelo_gestos.joblib` | `codigo_python` | Clasificador entrenado | `entrenar_gestos.py` |
| `resultados_entrenamiento.txt`, `matriz_confusion.png` | `codigo_python` | Métricas de la evaluación | `entrenar_gestos.py` |
| `registro_vivo_AAAAMMDD_HHMMSS.csv` | `codigo_python` | Tiempos por cuadro y cambios de comando | `reconocer_en_vivo.py` al salir |

## 5. Programas y cómo se conectan

![Programas y conexiones](fig_sistema.png)

Arriba, `captura_gestos.py` guarda las muestras y `entrenar_gestos.py` produce el modelo. Abajo, `reconocer_en_vivo.py` junta la cámara, MediaPipe, el vector y el modelo, y envía cada comando por USB a la micro:bit puente; desde ahí todo es radio hasta los motores.

| Programa | Qué hace | Usa | Produce |
| --- | --- | --- | --- |
| `prueba_camara.py` | Abre la cámara, detecta la mano con MediaPipe y dibuja los 21 puntos; mide FPS. Los otros programas lo importan | `hand_landmarker.task` | descarga el modelo la primera vez |
| `gestos_comun.py` | Define los gestos y arma el vector de 63 valores | numpy | nada (es una biblioteca) |
| `captura_gestos.py` | Graba tomas de cada gesto con cuenta atrás | `prueba_camara`, `gestos_comun` | `muestras_gestos.csv` |
| `entrenar_gestos.py` | Evalúa SVM y MLP con validación agrupada por toma y guarda el mejor | `muestras_gestos.csv` | `modelo_gestos.joblib`, `resultados_entrenamiento.txt`, `matriz_confusion.png` |
| `reconocer_en_vivo.py` | Clasifica cada cuadro, suaviza, decide el comando y lo envía por serie | `prueba_camara`, `gestos_comun`, `modelo_gestos.joblib`, pyserial | `registro_vivo_*.csv` al salir |

## 6. Gestos, protocolo y micro:bit

Cada gesto se traduce en una letra. La computadora la manda por USB como la letra más un salto de línea a 115200 baudios; la micro:bit puente la reenvía por radio y la del robot la convierte en un movimiento.

| Tecla de captura | Gesto (mano derecha) | Letra | Movimiento | Instrucción de la extensión Yahboom |
| --- | --- | --- | --- | --- |
| 1 | Mano abierta | `A` | Avanzar | `Car_Run` |
| 2 | Puño cerrado | `D` | Detener | `Car_Stop` |
| 3 | Puño con el pulgar hacia abajo | `B` | Retroceder | `Car_Back` |
| 4 | Puño con el pulgar hacia la izquierda | `I` | Girar a la izquierda | `Car_SpinLeft` |
| 5 | Puño con el pulgar hacia la derecha | `R` | Girar a la derecha | `Car_SpinRight` |
| 0 | Cualquier otra pose, mano izquierda o sin mano | `D` | Detener (parada segura) | `Car_Stop` |

Izquierda y derecha se definen desde el punto de vista de quien hace el gesto, que coincide con la imagen espejada de la pantalla.

Qué hace cada pieza, en orden:

1. **`reconocer_en_vivo.py`** cambia de comando solo si el mismo gesto se repite en 4 cuadros seguidos y la confianza del modelo es de al menos 0,60. Reenvía el comando vigente cada 0,2 s (un "latido") y, al salir con la tecla `q`, manda un último `D`. Busca la placa puente sola por su identificador USB (0x0D28); si hiciera falta, se fija el puerto en la constante `PUERTO`.
2. **`microbit_puente.ts`** lee una línea del puerto serie, toma el primer carácter y, solo si es una de las cinco letras (`A`, `D`, `B`, `I`, `R`), lo envía por radio en el grupo 7 con potencia 7. El LED central parpadea con cada comando.
3. **`microbit_robot.ts`** recibe la letra, mueve los motores a velocidad 100 y hace parpadear el LED de la esquina. Si pasan más de 1000 ms sin recibir ningún comando, se detiene sola: si se corta el cable, la cámara o el programa, el robot frena.

Para probar los motores sin radio, en la placa del robot: botón A avanza 2 s, botón B retrocede 2 s y los dos botones juntos giran 1 s a cada lado.

Las dos placas son micro:bit V1.5 y se programan en MakeCode (JavaScript). La del robot necesita la extensión `https://github.com/lzty634158/yahboom_mbit_en`. Cada `.hex` se carga con **una sola placa conectada**, para no pisar el programa de la otra. Los grupos de radio de ambas deben ser el mismo (7).

Los nombres de las instrucciones salen del código fuente de la extensión. La prueba con el robot funcionó tanto con los botones como con los gestos (la primera prueba conviene hacerla con las ruedas en el aire). Si en otro robot un giro sale al revés, basta con intercambiar las dos líneas de giro en `microbit_robot.ts`.

## 7. Uso: capturar, entrenar, probar y demostrar

El repositorio ya incluye un modelo entrenado y sus muestras, así que se puede ir directo al paso 4. Los pasos 2 y 3 se repiten solo si se quiere reentrenar con datos propios.

1. **Si hay muestras de otro conjunto de gestos**, renombrar el `muestras_gestos.csv` antes de empezar (por ejemplo `muestras_gestos_anterior.csv`): los gestos cambiaron y no se pueden mezclar. `captura_gestos.py` avisa si encuentra gestos que ya no existen.
2. **Capturar:** `py -3.12 captura_gestos.py`. Con la ventana de la cámara seleccionada, las teclas 1 a 5 y 0 inician una toma (cuenta atrás de 2 s, 40 muestras). Usar siempre la mano derecha; la izquierda se ignora. Objetivo: al menos 8 tomas por gesto, variando distancia, ángulo, luz y fondo. Incluir en `ninguna` el puño con el pulgar a medio camino, para que el modelo aprenda que eso no es un comando.
3. **Entrenar:** `py -3.12 entrenar_gestos.py`. Revisar la exactitud, la matriz de confusión y las tomas con peor resultado; guarda `modelo_gestos.joblib`.
4. **Probar sin robot:** `py -3.12 reconocer_en_vivo.py` con la micro:bit puente desconectada. Muestra en pantalla el comando vigente, el gesto del cuadro, la confianza y los FPS.
5. **Demostración completa:** robot encendido y, la primera vez, con las ruedas en el aire; puente conectada por USB; ejecutar `reconocer_en_vivo.py`. La terminal debe decir "Micro:bit puente en COM…". Salir con `q`: el programa manda un último "detener".

Al salir, `reconocer_en_vivo.py` guarda un `registro_vivo_*.csv` con los tiempos de cada cuadro (MediaPipe, clasificador, total) y los momentos en que cambia el comando; es la base para medir latencia.

## 8. Problemas frecuentes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| Con la mano derecha aparece "mano IZQUIERDA: no se usa" y no graba o no reconoce | La etiqueta de lateralidad de MediaPipe depende de la cámara: en algunos equipos la mano derecha real se reporta como `Left` | En `gestos_comun.py` cambiar `MANO_VALIDA` de `"Right"` a `"Left"` (o al revés) y mostrar cada mano a la cámara para comprobarlo. En la Sargas de desarrollo el valor correcto es `"Left"` |
| `ModuleNotFoundError` | Faltan archivos en la carpeta o las bibliotecas no se instalaron con `py -3.12` | Revisar que estén los cinco `.py` juntos y repetir el `pip install` con `py -3.12 -m pip` |
| *No suitable Python runtime found* | Esa computadora no tiene Python 3.12 | Instalar Python 3.12 y las bibliotecas (sección 3) |
| "No encontré la micro:bit puente" | Cable, o el puerto lo usa otra aplicación (por ejemplo MakeCode conectado con el botón de emparejar) | Revisar el cable, cerrar MakeCode; como último recurso, fijar `PUERTO = "COMx"` en `reconocer_en_vivo.py` |
| "El modelo tiene gestos que este programa no conoce" | El modelo se entrenó con otro conjunto de gestos | Volver a capturar y a entrenar |
| El robot no se mueve pero el LED de la esquina parpadea | Motores o batería del robot | Revisar la batería y el encendido del Bitbot |
| El LED de la esquina no parpadea | No llega la radio | Verificar que ambas placas tengan los programas de esta versión y el mismo grupo (7) |
| Un giro sale al revés | Montaje o cableado distinto del robot | Intercambiar `Car_SpinLeft` y `Car_SpinRight` en `microbit_robot.ts` |
| La mano izquierda no hace nada | Es a propósito: el sistema usa solo la derecha | Usar la mano derecha |
| Muchos cuadros se leen como `ninguna`, o una pose cualquiera se lee como un comando | Confianza menor a 0,60, gestos poco marcados, o una pose que el modelo no vio (conjunto cerrado) | Hacer el gesto más claro; si persiste, capturar más tomas variadas de `ninguna` y reentrenar |
| La cámara no abre | Otra aplicación la está usando | Cerrar esa aplicación y volver a ejecutar |

## 9. Datos pendientes de completar

Estos datos solo se pueden tomar en la laptop de desarrollo; hasta entonces no se afirman en el documento.

| Dato | Cómo obtenerlo | Valor |
| --- | --- | --- |
| Versión exacta de Python | `py -3.12 --version` | por completar |
| Versiones de las bibliotecas | `py -3.12 -m pip list` (anotar mediapipe, opencv-python, numpy, scikit-learn, joblib, matplotlib, pyserial) | por completar |
| Puerto COM de la micro:bit puente | Mensaje "Micro:bit puente en COM…" al ejecutar `reconocer_en_vivo.py` | por completar |
| Prueba del sistema en el robot con los cinco gestos | Botones A, B y A+B de la placa del robot, y luego con gestos | realizada |
| Captura y entrenamiento de los cinco gestos | Sección 7 | realizada: 3.080 muestras en 77 tomas de 5 personas; MLP con 93,9 % de exactitud (resultados preliminares, ver `README.md`) |
| Prueba con el robot apoyado en el piso | Despejar el lugar y probar un gesto a la vez | realizada: funciona |
| Latencia de extremo a extremo | Filmando con un celular y contando cuadros (`latencias_robot_30nov2026.csv`) | realizada: arranque 0,33 s y parada 0,62 s (medianas); ver `README.md` |
| Robustez ante otras personas y condiciones | Evaluación dejando una persona afuera | por hacer |
