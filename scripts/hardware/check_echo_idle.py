from time import sleep_ms

from machine import Pin

trigger = Pin(25, Pin.OUT, value=0)
echo = Pin(26, Pin.IN)

sleep_ms(1000)

for index in range(30):
    print(f"Leitura {index + 1}: ECHO = {echo.value()}")
    sleep_ms(200)
