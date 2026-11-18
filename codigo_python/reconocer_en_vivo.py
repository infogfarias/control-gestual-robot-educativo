"""
Reconocimiento de gestos en vivo (version 2: 5 gestos, solo mano derecha)

Pone este archivo en la MISMA carpeta que prueba_camara.py, gestos_comun.py y
modelo_gestos.joblib (el que genera entrenar_gestos.py).

Uso:
    py -3.12 reconocer_en_vivo.py

Teclas (con la ventana de la camara seleccionada):
    q   salir

Que hace en cada cuadro:
  1. MediaPipe detecta UNA mano (num_hands=1 en prueba_camara.py).
  2. gestos_comun.vector_gesto() arma el mismo vector de 63 valores del entrenamiento.
  3. El modelo da una probabilidad por gesto.
     - Sin mano, mano IZQUIERDA (se ignora), o confianza menor a UMBRAL  ->  el cuadro
       cuenta como "ninguna".
  4. Suavizado: el comando solo cambia cuando el mismo gesto se repite
     CUADROS_CONFIRMAR cuadros seguidos (evita que un cuadro suelto mueva el robot).
  5. Comando = gesto confirmado. Si el gesto confirmado es "ninguna", el comando es
     "detener" (parada segura): el robot solo se mueve mientras ves un gesto claro.
     Esto es una decision de diseno; se puede cambiar en COMANDO_DE.

Envio al robot (opcional): si hay una micro:bit PUENTE conectada por USB, el comando se
manda por puerto serie como una letra + salto de linea:
    A avanzar | D detener | B retroceder | I girar izquierda | R girar derecha
Se REENVIA cada REENVIO_S segundos aunque no cambie: el robot se frena solo
si deja de recibir comandos. Requiere:  py -3.12 -m pip install pyserial
Sin micro:bit conectada (o sin pyserial) el programa sigue funcionando y solo muestra
el comando en pantalla.

Al salir guarda registro_vivo_AAAAMMDD_HHMMSS.csv con los tiempos de cada cuadro
(MediaPipe, clasificador, total) y el momento en que cambia cada comando: sirve
para los registros de tiempos de respuesta del trabajo.
"""
import csv
import os
import time
from collections import deque
from datetime import datetime

import cv2
import joblib
import mediapipe as mp
import numpy as np

import gestos_comun as gc
import prueba_camara as pc

MODELO = os.path.join(pc.AQUI, "modelo_gestos.joblib")
UMBRAL = 0.60             # confianza minima para aceptar un gesto
CUADROS_CONFIRMAR = 4     # cuadros seguidos iguales para cambiar de comando

# gesto confirmado -> comando. "ninguna" y "sin mano" frenan al robot.
COMANDO_DE = {
    "avanzar": "avanzar",
    "detener": "detener",
    "retroceder": "retroceder",
    "girar_izquierda": "girar_izquierda",
    "girar_derecha": "girar_derecha",
    "ninguna": "detener",
}
COMANDO_INICIAL = "detener"

# Puerto serie hacia la micro:bit puente
PUERTO = None             # None = buscar la micro:bit sola; o poner "COM3", etc.
BAUDIOS = 115200
REENVIO_S = 0.2           # reenvia el comando vigente cada tanto (latido)
LETRA = {"avanzar": "A", "detener": "D", "retroceder": "B",
         "girar_izquierda": "I", "girar_derecha": "R"}


_serie = None


def abrir_serie():
    """Abre el puerto de la micro:bit puente. Devuelve None si no se puede."""
    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        print("pyserial no esta instalado: solo se muestra el comando en pantalla.")
        return None
    puerto = PUERTO
    if puerto is None:
        # 0x0D28 es el identificador USB de las micro:bit
        for p in list_ports.comports():
            if p.vid == 0x0D28:
                puerto = p.device
                break
    if puerto is None:
        print("No encontre la micro:bit puente: solo se muestra el comando en pantalla.")
        print("Puertos vistos:", [p.device for p in list_ports.comports()] or "ninguno")
        return None
    try:
        s = serial.Serial(puerto, BAUDIOS, timeout=0, write_timeout=0.2)
        print(f"Micro:bit puente en {puerto}")
        return s
    except (OSError, serial.SerialException) as e:
        print(f"No pude abrir {puerto}: {e}")
        return None


def enviar_comando(comando):
    """Manda el comando a la micro:bit puente (una letra + salto de linea)."""
    if _serie is None:
        return
    try:
        _serie.write((LETRA[comando] + "\n").encode("ascii"))
    except Exception as e:  # cable desconectado, etc.
        print(f"[serie] error al enviar: {e}")


def main():
    if not os.path.exists(MODELO):
        print("No encuentro modelo_gestos.joblib: corre antes entrenar_gestos.py")
        return
    datos = joblib.load(MODELO)
    modelo, clases = datos["modelo"], list(datos["clases"])
    print(f"Modelo: {datos.get('nombre', '?')}  clases: {clases}")
    desconocidas = [c for c in clases if c not in COMANDO_DE]
    if desconocidas:
        print(f"El modelo tiene gestos que este programa no conoce: {desconocidas}.")
        print("Es un modelo de la version anterior: volve a capturar y entrenar.")
        return

    pc.asegurar_modelo()
    detector = pc.crear_detector()
    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, pc.ANCHO)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, pc.ALTO)
    if not cam.isOpened():
        print("No se pudo abrir la camara.")
        return

    global _serie
    _serie = abrir_serie()
    ultimos = deque(maxlen=CUADROS_CONFIRMAR)
    comando = COMANDO_INICIAL
    print(f"[comando] {comando}")
    enviar_comando(comando)
    t_envio = time.time()
    registro = []          # una fila por cuadro
    t0 = time.time()
    t_prev = t0
    fps = 0.0
    print("q para salir")

    try:
        while True:
            t_ini = time.perf_counter()
            ok, frame = cam.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

            t_a = time.perf_counter()
            res = detector.detect_for_video(imagen, int((time.time() - t0) * 1000))
            t_b = time.perf_counter()

            # --- gesto de este cuadro
            conf, crudo, ms_clf = 0.0, "sin mano", 0.0
            if res.hand_landmarks and gc.lateralidad_de(res) != gc.MANO_VALIDA:
                pc.dibujar_mano(frame, res.hand_landmarks[0])
                crudo = "mano izquierda (ignorada)"
            elif res.hand_landmarks:
                pc.dibujar_mano(frame, res.hand_landmarks[0])
                vec = gc.vector_gesto(res.hand_landmarks[0])
                t_c = time.perf_counter()
                proba = modelo.predict_proba(vec[None, :])[0]
                ms_clf = (time.perf_counter() - t_c) * 1000
                i = int(np.argmax(proba))
                conf = float(proba[i])
                crudo = clases[i] if conf >= UMBRAL else "ninguna"
            cuadro = "ninguna" if crudo in ("sin mano", "mano izquierda (ignorada)") else crudo

            # --- suavizado: cambia solo si todos los ultimos cuadros coinciden
            ultimos.append(cuadro)
            cambio = False
            if len(ultimos) == CUADROS_CONFIRMAR and len(set(ultimos)) == 1:
                nuevo = COMANDO_DE[cuadro]
                if nuevo != comando:
                    comando, cambio = nuevo, True
                    print(f"[comando] {comando}")
                    enviar_comando(comando)
                    t_envio = time.time()
            if time.time() - t_envio >= REENVIO_S:      # latido
                enviar_comando(comando)
                t_envio = time.time()

            t_fin = time.perf_counter()
            ahora = time.time()
            fps = 0.9 * fps + 0.1 / max(ahora - t_prev, 1e-6)
            t_prev = ahora
            registro.append([f"{ahora - t0:.3f}", crudo, f"{conf:.3f}", comando, int(cambio),
                             f"{(t_b - t_a) * 1000:.1f}", f"{ms_clf:.2f}",
                             f"{(t_fin - t_ini) * 1000:.1f}"])

            # --- pantalla
            color = (0, 255, 0) if comando != "detener" else (0, 0, 255)
            cv2.putText(frame, f"COMANDO: {comando}", (10, 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.putText(frame, f"cuadro: {crudo} ({conf*100:.0f}%)   {fps:.1f} FPS", (10, 55),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.imshow("Reconocimiento en vivo - q para salir", frame)
            if (cv2.waitKey(1) & 0xFF) == ord("q"):
                break
    finally:
        enviar_comando("detener")          # al salir, el robot se frena
        if _serie is not None:
            _serie.close()
        cam.release()
        cv2.destroyAllWindows()

    if registro:
        nombre = datetime.now().strftime("registro_vivo_%Y%m%d_%H%M%S.csv")
        ruta = os.path.join(pc.AQUI, nombre)
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["t_s", "gesto_cuadro", "confianza", "comando", "cambio",
                        "ms_mediapipe", "ms_clasificador", "ms_cuadro_total"])
            w.writerows(registro)
        tot = np.array([float(r[7]) for r in registro])
        mpm = np.array([float(r[5]) for r in registro])
        print(f"\n{len(registro)} cuadros. Por cuadro: mediana {np.median(tot):.1f} ms "
              f"(MediaPipe {np.median(mpm):.1f} ms). Cambios de comando: "
              f"{sum(int(r[4]) for r in registro)}")
        print("Registro guardado en:", ruta)


if __name__ == "__main__":
    main()
