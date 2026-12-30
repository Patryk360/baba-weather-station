import network
import socket
import time
import json
import ntptime
from machine import SPI, Pin
from libs.core import ULoRa
try:
    from config import wifi_networks
except ImportError:
    from config import wifi_ssid, wifi_password
    wifi_networks = [(wifi_ssid, wifi_password)]

TCP_PORT = 5000

station = network.WLAN(network.STA_IF)
station.active(True)

connected_ssid = None
while connected_ssid is None:
    for ssid, password in wifi_networks:
        print("WIFI: connecting to", ssid)
        station.disconnect()
        station.connect(ssid, password)
        attempts = 0
        while not station.isconnected() and attempts < 20:
            time.sleep(0.5)
            attempts += 1
        if station.isconnected():
            connected_ssid = ssid
            break
        print("WIFI: failed to connect to", ssid)

ip_address = station.ifconfig()[0]
print("WIFI: connected to", connected_ssid)
print("IP:", ip_address)
print("TCP: listening on port", TCP_PORT)

try:
    ntptime.settime()
except Exception:
    pass

spi_bus = SPI(1, baudrate=1000000, polarity=0, phase=0, sck=Pin(7), mosi=Pin(11), miso=Pin(9))

lora_pins = {
    "ss": 10,
    "reset": 8,
    "dio0": 12,
}

lora_parameters = {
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

lora = ULoRa(spi_bus, lora_pins, lora_parameters)
lora.receive()

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind(('', TCP_PORT))
server_socket.listen(5)
server_socket.settimeout(0.1)

nodes_data = {}

while True:
    if lora.received_packet():
        try:
            raw_payload = lora.read_payload()
            decoded_payload = raw_payload.decode()
            
            print("LORA RX:", decoded_payload)
            
            parsed_data = json.loads(decoded_payload)
            node_id = parsed_data.get("id")
            
            if node_id is not None:
                nodes_data[node_id] = {
                    "ver": parsed_data.get("ver", "V2"),
                    "node_id": node_id,
                    "temperature": parsed_data.get("temp", 0.0),
                    "humidity": parsed_data.get("hum", 0.0),
                    "pressure": parsed_data.get("pres", 0.0),
                    "gas": parsed_data.get("gas", None),
                    "wind": parsed_data.get("wind", 0.0),
                    "seq": parsed_data.get("seq", 0),
                    "timestamp": time.time() + 946684800
                }
        except Exception as e:
            print("LORA ERROR:", e)
            
    try:
        client_conn, client_addr = server_socket.accept()
        request = client_conn.recv(1024)

        response_payload = list(nodes_data.values())

        json_data = json.dumps(response_payload)

        print("TCP TX:", json_data)

        client_conn.sendall((json_data + "\n").encode())
        client_conn.close()

    except OSError:
        pass
    except Exception as e:
        print("TCP ERROR:", e)