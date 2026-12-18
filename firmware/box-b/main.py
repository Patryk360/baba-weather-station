import time
import json
from machine import SPI, Pin, I2C
from libs.core import ULoRa
import libs.bme280 as bme280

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

i2c = I2C(0, scl=Pin(9), sda=Pin(8))
bme = bme280.BME280(i2c=i2c, address=0x77)

node_id = 2
seq = 0

while True:
    seq += 1
    
    raw_temp, raw_press, raw_hum = bme.read_compensated_data()
    temperature = raw_temp
    pressure = raw_press / 100.0
    humidity = raw_hum

    payload = {
        "ver": "V1",
        "id": node_id,
        "temp": round(temperature, 1),
        "hum": round(humidity, 1),
        "pres": round(pressure, 1),
        "seq": seq
    }

    json_data = json.dumps(payload)
    
    try:
        lora.println(json_data)
    except Exception:
        pass
        
    time.sleep(2)