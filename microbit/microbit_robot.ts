// MICRO:BIT DEL ROBOT (la que va montada en el Bitbot de Yahboom)   -- version 2
// Recibe por radio una letra de la placa puente y mueve los motores:
//   A = avanzar   D = detener   B = retroceder
//   I = girar a la izquierda (sobre su eje)   R = girar a la derecha (sobre su eje)
//
// Como cargarlo:
//   1) MakeCode (https://makecode.microbit.org) -> Nuevo proyecto -> nombre "robot"
//   2) Extensiones -> pega https://github.com/lzty634158/yahboom_mbit_en -> Enter -> clic en el resultado
//   3) Cambia a JavaScript, borra todo y pega este codigo
//   4) Descargar (.hex) y arrastralo al disco MICROBIT (con SOLO esta placa conectada)
//
// Seguridad: si pasan LIMITE_MS ms sin recibir ningun comando, el robot se frena solo.
// Pruebas sin radio (para revisar motores):
//   boton A = avanza 2 s | boton B = retrocede 2 s | botones A+B = gira izq. 1 s y der. 1 s
//
// Los nombres Car_Run, Car_Back, Car_SpinLeft, Car_SpinRight y Car_Stop salen del codigo
// fuente de la extension de Yahboom (main.ts). Todavia NO se probaron en el robot real;
// si MakeCode marca un error o un giro sale al reves, pasame el texto / avisame y se
// intercambian las dos lineas de giro.

const GRUPO = 7           // tiene que ser el MISMO que en la placa puente
const VELOCIDAD = 100     // 0 a 255 (subila si no se mueve; bajala si va muy rapido)
const LIMITE_MS = 1000    // sin comandos durante este tiempo -> detener

let ultimoMensaje = input.runningTime()
let estado = "D"

function aplicar(letra: string) {
    if (letra == "A") {
        mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Run, VELOCIDAD)
    } else if (letra == "B") {
        mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Back, VELOCIDAD)
    } else if (letra == "I") {
        mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_SpinLeft, VELOCIDAD)
    } else if (letra == "R") {
        mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_SpinRight, VELOCIDAD)
    } else {
        mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Stop, 0)
    }
}

radio.setGroup(GRUPO)
aplicar("D")   // arranca detenido

radio.onReceivedString(function (receivedString) {
    if (receivedString == "A" || receivedString == "D" || receivedString == "B" ||
        receivedString == "I" || receivedString == "R") {
        ultimoMensaje = input.runningTime()
        estado = receivedString
        aplicar(receivedString)
        led.toggle(0, 0)   // LED de la esquina parpadea con cada comando
    }
})

// Freno automatico si deja de llegar el latido
basic.forever(function () {
    if (estado != "D" && input.runningTime() - ultimoMensaje > LIMITE_MS) {
        estado = "D"
        aplicar("D")
    }
    basic.pause(50)
})

// Pruebas de motores sin radio
input.onButtonPressed(Button.A, function () {
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Run, VELOCIDAD)
    basic.pause(2000)
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Stop, 0)
})
input.onButtonPressed(Button.B, function () {
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Back, VELOCIDAD)
    basic.pause(2000)
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Stop, 0)
})
input.onButtonPressed(Button.AB, function () {
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_SpinLeft, VELOCIDAD)
    basic.pause(1000)
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_SpinRight, VELOCIDAD)
    basic.pause(1000)
    mbit_Robot.CarCtrlSpeed(mbit_Robot.CarState.Car_Stop, 0)
})

basic.showIcon(IconNames.Yes)
