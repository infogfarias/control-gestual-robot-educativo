"""
Captura de muestras de gestos -> muestras_gestos.csv   (version 3: 5 gestos, mano derecha)

Pone este archivo en la MISMA carpeta que prueba_camara.py y gestos_comun.py.

Uso:
    py -3.12 captura_gestos.py

Teclas (con la ventana de la camara seleccionada):
    1 / 2 / 3 / 4 / 5 / 0   toma de ese gesto (ver GESTOS en gestos_comun.py):
                    1 avanzar (mano abierta)
                    2 detener (puño cerrado)
                    3 retroceder (puño, pulgar hacia abajo)
                    4 girar izquierda (puño, pulgar hacia TU izquierda)
                    5 girar derecha (puño, pulgar hacia TU derecha)
                    0 ninguna
                    Hay una cuenta atras de 2 s para que acomodes la mano; luego
                    graba SOLA hasta juntar MUESTRAS_POR_TOMA muestras (unos 6-8 s)
                    y se detiene. Si apretas una tecla de gesto durante la toma, la
                    corta antes.
    q               salir

Como tomar buenas muestras (importa mas que la cantidad):
  * Usa SIEMPRE la mano DERECHA. Si MediaPipe ve una mano izquierda, la ignora
    y no graba nada (en pantalla aparece "mano IZQUIERDA: no se usa").
  * Durante la toma mueve la mano un poco y con calma: mas cerca y mas lejos,
    algo girada, a distintas alturas. Haz el gesto claro, siempre igual de
    firme (por ej. en los tres con puño: los cuatro dedos bien cerrados y el
    pulgar bien extendido hacia donde corresponde).
  * Todas las tomas duran lo mismo, asi ninguna pesa mas que las demas.
  * Haz tomas en momentos distintos (otra luz, otra ropa, otro fondo).
  * 'ninguna' = poses claramente DISTINTAS de los cinco gestos (mano relajada,
    de costado, entrando o saliendo de la imagen). Incluye el puño con el pulgar
    a medio camino (ni abajo ni al costado) y la mano a medio cerrar, para que el
    modelo aprenda que eso NO es un comando.
  * Objetivo: al menos 8 tomas por gesto (unas 320 muestras por gesto).

IMPORTANTE: si ya tenias un muestras_gestos.csv de la version anterior (3 gestos),
renombralo (por ej. muestras_gestos_v1_3gestos.csv) ANTES de empezar: los gestos
cambiaron y no se pueden mezclar.

Cada fila guarda el numero de toma: asi, al entrenar, una toma entera va al
entrenamiento O a la prueba, nunca partida.
"""
import csv
import os
import time
from collections import Counter

import cv2
import mediapipe as mp

import gestos_comun as gc
import prueba_camara as pc

ARCHIVO = os.path.join(pc.AQUI, "muestras_gestos.csv")
CADA_N_CUADROS = 2        # guarda 1 de cada N cuadros con mano, para no repetir de mas
MUESTRAS_POR_TOMA = 40    # la toma se corta sola al llegar a este numero
CUENTA_ATRAS = 2.0        # segundos de preparacion antes de grabar
COLUMNAS = ["toma", "gesto", "lateralidad"] + [f"f{i}" for i in range(63)]


def leer_estado():
    """Si el CSV ya existe: siguiente numero de toma y conteo por gesto."""
    toma_max, conteo = 0, Counter()
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, newline="", encoding="utf-8") as f:
            for fila in csv.DictReader(f):
                toma_max = max(toma_max, int(fila["toma"]))
                conteo[fila["gesto"]] += 1
        viejos = [g for g in conteo if g not in gc.GESTOS.values()]
        if viejos:
            print(f"AVISO: {os.path.basename(ARCHIVO)} tiene gestos que ya no existen: {viejos}.")
            print("       Renombralo y empeza un archivo nuevo antes de seguir.")
    return toma_max + 1, conteo


def main():
    pc.asegurar_modelo()
    detector = pc.crear_detector()

    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, pc.ANCHO)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, pc.ALTO)
    if not cam.isOpened():
        print("No se pudo abrir la camara.")
        return

    nueva = not os.path.exists(ARCHIVO)
    toma, conteo = leer_estado()
    archivo = open(ARCHIVO, "a", newline="", encoding="utf-8")
    escritor = csv.writer(archivo)
    if nueva:
        escritor.writerow(COLUMNAS)

    grabando = None   # nombre del gesto en toma, o None
    pendiente = None  # gesto elegido, esperando que termine la cuenta atras
    t_cuenta = 0.0
    en_toma = 0       # muestras de la toma actual
    cuadros = 0
    t0 = time.time()
    print("  ".join(f"{t} {n}" for t, n in gc.GESTOS.items()) +
          "   (tecla = empezar/terminar toma) | q salir")

    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            imagen = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = detector.detect_for_video(imagen, int((time.time() - t0) * 1000))

            hay_mano = bool(res.hand_landmarks)
            lat = gc.lateralidad_de(res) if hay_mano else ""
            mano_ok = hay_mano and lat == gc.MANO_VALIDA   # solo la derecha cuenta
            if hay_mano:
                pc.dibujar_mano(frame, res.hand_landmarks[0])
            if mano_ok:
                cuadros += 1
                if grabando and cuadros % CADA_N_CUADROS == 0:
                    vec = gc.vector_gesto(res.hand_landmarks[0])
                    escritor.writerow([toma, grabando, lat] + [f"{v:.5f}" for v in vec])
                    conteo[grabando] += 1
                    en_toma += 1
                    if en_toma >= MUESTRAS_POR_TOMA:
                        print(f"Toma #{toma} completa ('{grabando}', {en_toma} muestras).")
                        grabando = None
                        toma += 1
                        en_toma = 0
                        archivo.flush()

            # Fin de la cuenta atras: empieza a grabar
            if pendiente and time.time() - t_cuenta >= CUENTA_ATRAS:
                grabando, pendiente, en_toma = pendiente, None, 0
                print(f"Toma #{toma}: grabando '{grabando}'")

            # Texto en pantalla
            if grabando:
                estado, color = f"GRABANDO {grabando}: {en_toma}/{MUESTRAS_POR_TOMA}", (0, 0, 255)
            elif pendiente:
                resto = max(0.0, CUENTA_ATRAS - (time.time() - t_cuenta))
                estado, color = f"preparate ({pendiente}): {resto:.0f}", (0, 165, 255)
            else:
                estado, color = "listo (elegi un gesto)", (0, 255, 255)
            cv2.putText(frame, f"{estado}   toma #{toma}", (10, 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            if not hay_mano:
                aviso = "sin mano"
            elif mano_ok:
                aviso = "mano derecha detectada"
            else:
                aviso = "mano IZQUIERDA: no se usa"
            cv2.putText(frame, aviso, (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y = 75
            for tecla, nombre in gc.GESTOS.items():
                cv2.putText(frame, f"[{tecla}] {nombre}: {conteo[nombre]}", (10, y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 255, 200), 1)
                y += 22
            cv2.imshow("Captura de gestos - q para salir", frame)

            k = cv2.waitKey(1) & 0xFF
            if k == ord("q"):
                break
            letra = chr(k) if 0 < k < 128 else ""
            if letra in gc.GESTOS:
                if grabando is None and pendiente is None:
                    pendiente, t_cuenta = gc.GESTOS[letra], time.time()
                elif pendiente:
                    pendiente = None           # cancela antes de grabar
                else:
                    print(f"Toma #{toma} cortada ('{grabando}', {en_toma} muestras).")
                    grabando, en_toma = None, 0
                    toma += 1
                    archivo.flush()
    finally:
        archivo.close()
        cam.release()
        cv2.destroyAllWindows()

    print("\nMuestras guardadas en:", ARCHIVO)
    for nombre in gc.GESTOS.values():
        print(f"  {nombre}: {conteo[nombre]}")


if __name__ == "__main__":
    main()
