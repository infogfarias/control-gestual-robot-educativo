"""
Prueba 1 - Camara + MediaPipe (HandLandmarker, API Tasks).

Abre la camara, detecta la mano, dibuja los 21 puntos de referencia y mide
los cuadros por segundo (FPS) y el tiempo que tarda MediaPipe por cuadro.

Uso (desde la carpeta donde esta este archivo):
    py -3.12 prueba_camara.py

Para salir: tecla  q  (con la ventana de la camara seleccionada).
"""
import os
import time
import urllib.request

import cv2
import mediapipe as mp

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = os.path.join(AQUI, "hand_landmarker.task")
URL_MODELO = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

# Resolucion de captura: baja a proposito, para ir liviano en la laptop.
ANCHO, ALTO = 640, 480


def asegurar_modelo():
    """Descarga el modelo oficial de Google una sola vez."""
    if os.path.exists(MODELO):
        return
    print("Descargando el modelo hand_landmarker.task (una sola vez)...")
    urllib.request.urlretrieve(URL_MODELO, MODELO)
    print("Listo:", MODELO, f"({os.path.getsize(MODELO) / 1e6:.1f} MB)")


def crear_detector():
    # Se carga el modelo como bytes (y no por ruta) porque MediaPipe en Windows
    # falla si la ruta tiene tildes o caracteres especiales (ej. "Revision").
    with open(MODELO, "rb") as f:
        datos_modelo = f.read()
    opciones = mp.tasks.vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=datos_modelo),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_hands=1,
    )
    return mp.tasks.vision.HandLandmarker.create_from_options(opciones)


def dibujar_mano(frame, puntos):
    """Dibuja los 21 puntos y las conexiones sobre el cuadro (BGR)."""
    h, w = frame.shape[:2]
    pix = [(int(p.x * w), int(p.y * h)) for p in puntos]
    for con in mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS:
        cv2.line(frame, pix[con.start], pix[con.end], (200, 200, 200), 2)
    for (x, y) in pix:
        cv2.circle(frame, (x, y), 4, (0, 220, 0), -1)


def main():
    asegurar_modelo()
    detector = crear_detector()

    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, ANCHO)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, ALTO)
    if not cam.isOpened():
        print("No se pudo abrir la camara.")
        return

    t0 = time.time()
    cuadros = 0
    ms_deteccion = []
    fps_suave = 0.0
    t_anterior = time.time()

    while True:
        ok, frame = cam.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)  # espejo, mas natural para el usuario
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        marca_ms = int((time.time() - t0) * 1000)  # debe ser creciente
        a = time.perf_counter()
        resultado = detector.detect_for_video(imagen, marca_ms)
        ms_deteccion.append((time.perf_counter() - a) * 1000)

        if resultado.hand_landmarks:
            dibujar_mano(frame, resultado.hand_landmarks[0])
            estado = "mano detectada"
        else:
            estado = "sin mano"

        ahora = time.time()
        fps_inst = 1.0 / max(ahora - t_anterior, 1e-6)
        t_anterior = ahora
        fps_suave = fps_inst if fps_suave == 0 else 0.9 * fps_suave + 0.1 * fps_inst
        cuadros += 1

        cv2.putText(frame, f"FPS: {fps_suave:.1f}  |  {estado}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imshow("Prueba MediaPipe - q para salir", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cam.release()
    cv2.destroyAllWindows()

    total = time.time() - t0
    if cuadros:
        print("\n--- RESUMEN (copiar y pasarme esto) ---")
        print(f"Cuadros procesados: {cuadros} en {total:.1f} s")
        print(f"FPS promedio: {cuadros / total:.1f}")
        print(f"Tiempo de MediaPipe por cuadro: promedio "
              f"{sum(ms_deteccion) / len(ms_deteccion):.1f} ms, "
              f"maximo {max(ms_deteccion):.1f} ms")


if __name__ == "__main__":
    main()
