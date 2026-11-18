// MICRO:BIT PUENTE (la que va conectada por USB a la computadora)   -- version 2
// Recibe una letra por USB (serie) y la reenvia por radio a la micro:bit del robot.
//   A = avanzar   D = detener   B = retroceder   I = girar izquierda   R = girar derecha
//
// Como cargarlo:
//   1) Abri https://makecode.microbit.org  ->  Nuevo proyecto
//   2) Arriba, cambia de "Bloques" a "JavaScript" y pega todo este codigo
//   3) Descargar (.hex) y arrastralo al disco MICROBIT de la placa puente
//
// El grupo de radio (GRUPO) tiene que ser EL MISMO en la placa del robot.
// OJO: este codigo no lo pude probar en el editor; si MakeCode marca algun error,
// pasame el texto del error.

const GRUPO = 7

radio.setGroup(GRUPO)
radio.setTransmitPower(7)
serial.setBaudRate(BaudRate.BaudRate115200)

serial.onDataReceived(serial.delimiters(Delimiters.NewLine), function () {
    let texto = serial.readUntil(serial.delimiters(Delimiters.NewLine))
    if (texto.length > 0) {
        let letra = texto.charAt(0)
        if (letra == "A" || letra == "D" || letra == "B" || letra == "I" || letra == "R") {
            radio.sendString(letra)
            led.toggle(2, 2)   // el LED del centro parpadea con cada comando
        }
    }
})

basic.showIcon(IconNames.Yes)
