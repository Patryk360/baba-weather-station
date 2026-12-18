import time
import json
import math
from machine import SPI, Pin, I2C, disable_irq, enable_irq
from libs.core import ULoRa
import libs.bme680 as bme680

# --- LoRa ---
spi = SPI(1, baudrate=1000000, polarity=0, phase=0, sck=Pin(4), mosi=Pin(6), miso=Pin(5))

pins = {
    "ss": 3,
    "reset": 1,
    "dio0": 10,
}

parameters = {
    "frequency": 433000000,
    "frequency_offset": 0,
    "tx_power_level": 14,
    "signal_bandwidth": 125e3,
    "spreading_factor": 9,
    "coding_rate": 5,
    "preamble_length": 8,
    "implicitHeader": False,
    "sync_word": 0x2A,
    "enable_CRC": True,
    "invert_IQ": False,
}

lora = ULoRa(spi, pins, parameters)

# --- BME680 ---
i2c = I2C(0, scl=Pin(9), sda=Pin(8))
bme = bme680.BME680_I2C(i2c=i2c)

# --- Anemometr (czujnik Halla) ---
R = 0.075         # promień do środka czaszy [m]
MAGNESY = 1       # liczba magnesów na obrót
K = 2.5           # współczynnik anemometru (do kalibracji)

hall = Pin(0, Pin.IN, Pin.PULL_UP)
count = 0
last = 0

def isr(pin):
    global count, last
    now = time.ticks_ms()
    if time.ticks_diff(now, last) > 5:   # debounce
        count += 1
        last = now

hall.irq(trigger=Pin.IRQ_FALLING, handler=isr)

def read_wind(dt):
    """Zwraca (obr/s, km/h) dla impulsów zebranych w ciągu dt sekund."""
    global count
    state = disable_irq()
    n = count
    count = 0
    enable_irq(state)
    obr_s = n / MAGNESY / dt
    v = K * 2 * math.pi * R * obr_s * 3.6   # m/s -> km/h
    return obr_s, v

node_id = 1
seq = 0

print("Transmitter started")

t_wind = time.ticks_ms()

while True:
    seq += 1

    temperature = bme.temperature
    humidity = bme.humidity
    pressure = bme.pressure
    gas = bme.gas

    now = time.ticks_ms()
    dt = time.ticks_diff(now, t_wind) / 1000
    t_wind = now
    obr_s, wind = read_wind(dt)

    payload = {
        "ver": "V2",
        "id": node_id,
        "temp": round(temperature, 1),
        "hum": round(humidity, 1),
        "pres": round(pressure, 1),
        "gas": round(gas, 0),
        "wind": round(wind, 1),      # km/h
        "rps": round(obr_s, 2),      # obroty/s
        "seq": seq
    }

    json_data = json.dumps(payload)

    try:
        lora.println(json_data)
        print("Sent:", json_data)
    except Exception as e:
        print("Error:", e)

    time.sleep(2)