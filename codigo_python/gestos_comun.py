"""
Piezas comunes del reconocimiento de gestos (las usan la captura, el
entrenamiento y el reconocimiento en vivo, para que los tres calculen EXACTAMENTE
el mismo vector de entrada).

VERSION 2 (5 gestos, solo mano derecha). Cambios respecto de la version 1:
  * Hay 5 gestos de comando + "ninguna" (antes eran 2 + girar + "ninguna").
  * Se usa SOLO la mano derecha. Ya no se espeja la mano izquierda: el vector
    conserva hacia donde apunta el pulgar, que es lo que distingue a
    retroceder / girar izquierda / girar derecha.
"""
import numpy as np

# Tecla -> nombre del gesto. "ninguna" = poses que NO son un comando
# (mano relajada, moviendose, etc.): con "ninguna" el robot no se mueve por un
# gesto accidental.
#
# Izquierda / derecha se definen desde el punto de vista de la PERSONA que hace
# el gesto (en la imagen espejada de la pantalla, el pulgar apunta al mismo lado).
GESTOS = {
    "1": "avanzar",          # mano abierta
    "2": "detener",          # puño cerrado
    "3": "retroceder",       # puño con el pulgar hacia abajo
    "4": "girar_izquierda",  # puño con el pulgar hacia la izquierda
    "5": "girar_derecha",    # puño con el pulgar hacia la derecha
    "0": "ninguna",
}

# Lateralidad aceptada. OJO: la etiqueta que da MediaPipe depende de la camara y
# del espejado. En la laptop de desarrollo la MANO DERECHA REAL se reporta como "Left",
# por eso el valor es "Left". En otra computadora puede ser "Right": se verifica
# mostrando cada mano a la camara (captura_gestos.py dice "mano derecha
# detectada" cuando la mano aceptada es la que se esta mostrando).
MANO_VALIDA = "Left"


def vector_gesto(puntos):
    """Convierte los 21 puntos de MediaPipe en un vector de 63 numeros.

    1) traslada la muñeca (punto 0) al origen,
    2) divide por la distancia muñeca -> base del dedo medio (punto 9), asi no
       importa si la mano esta cerca o lejos de la camara.

    NO se rota la mano: la direccion del pulgar (arriba, abajo, izquierda,
    derecha) es justamente la informacion que distingue los gestos.
    """
    p = np.array([[q.x, q.y, q.z] for q in puntos], dtype=np.float64)
    p = p - p[0]
    escala = np.linalg.norm(p[9]) or 1.0
    p = p / escala
    return p.reshape(-1)  # 63 valores: x0,y0,z0,x1,y1,z1,...


def lateralidad_de(resultado):
    """'Left' o 'Right' segun MediaPipe (la imagen ya va espejada, como selfie)."""
    try:
        return resultado.handedness[0][0].category_name
    except (IndexError, AttributeError):
        return MANO_VALIDA
