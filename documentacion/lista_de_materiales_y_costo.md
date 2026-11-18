# Lista de materiales y costo

Última actualización: 2026-11-18. Forma parte de la documentación de replicación del repositorio.

## Hardware

| Componente | Cantidad | Costo referencial (pesos uruguayos) | Notas |
| --- | --- | --- | --- |
| Kit robot Yahboom Bitbot, sin micro:bit | 1 | $U 3.838 | Incluye la placa de expansión, dos motores de corriente continua con una rueda universal de apoyo y la batería de litio con puerto de carga a 5 V |
| Placa micro:bit | 2 | $U 2.490 cada una ($U 4.980 en total) | Una va montada en el robot y otra, conectada por USB a la computadora, es el puente. Se emplea la versión V1.5 |
| **Total aproximado del robot y las placas** | | **$U 8.818** | |
| Computadora con webcam y puerto USB | 1 | no incluida en el total | En el desarrollo se usó una laptop Sargas T140J del Plan Ceibal (Celeron N4500, 8 GB de RAM, Windows 11) con la cámara integrada |
| Cable USB para la micro:bit puente | 1 | no incluido en el total | Por verificar si el kit o la micro:bit lo incluyen |

**Cómo leer los precios.** Son valores referenciales en pesos uruguayos, consultados en octubre de 2026 en una publicación de MercadoLibre Uruguay (kit sin micro:bit, publicación MLUU3441967482, consultada el 21 de octubre de 2026). El precio de la micro:bit que figura arriba corresponde a la versión V2; el de la V1.5 empleada puede variar. Los precios cambian con el tiempo y con el vendedor: conviene volver a consultarlos.

## Software

Todo el software se usa desde su descarga gratuita: Python 3.12, las bibliotecas de `requirements.txt` (MediaPipe, OpenCV, NumPy, scikit-learn, joblib, matplotlib y pyserial), el editor MakeCode para las micro:bit y su extensión de Yahboom. Las versiones exactas de las bibliotecas están por completar (ver el documento técnico, sección 9).

## Pendiente

- Verificar la disponibilidad local de los componentes (dónde se consiguen en Uruguay y en qué plazo).
- Confirmar si hace falta comprar el cable USB aparte.
- Actualizar los precios antes de publicar el trabajo.
