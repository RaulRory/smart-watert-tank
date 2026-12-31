from machine import Pin, time_pulse_us
from time import sleep, sleep_us

TRIG_PIN = 25
ECHO_PIN = 26

MIN_DISTANCE_CM = 20
MAX_DISTANCE_CM = 800
TIMEOUT_US = 60000

trigger = Pin(TRIG_PIN, Pin.OUT, value=0)
echo = Pin(ECHO_PIN, Pin.IN)

while True:
    if echo.value() != 0:
        print("ECHO alto antes do disparo")
        sleep(1)
        continue

    trigger.off()
    sleep_us(2)

    trigger.on()
    sleep_us(15)
    trigger.off()

    duration = time_pulse_us(echo, 1, TIMEOUT_US)

    if duration == -2:
        print("TIMEOUT: ECHO não iniciou")

    elif duration == -1:
        print("TIMEOUT: ECHO não terminou")

    elif duration <= 0:
        print("Pulso inválido:", duration)

    else:
        distance = duration * 0.0343 / 2

        status = (
            "NA FAIXA"
            if MIN_DISTANCE_CM <= distance <= MAX_DISTANCE_CM
            else "INVALIDA"
        )

        print(
            f"Pulso: {duration} us | "
            f"Distancia: {distance:.2f} cm | "
            f"Status: {status}"
        )

    sleep(1)