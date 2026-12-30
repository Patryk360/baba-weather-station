# Sprzęt i połączenia

Obudowy skrzynek i centrum zbierania danych są wydrukowane w 3D. Firmware wszystkich urządzeń jest napisany w MicroPythonie, a komunikacja radiowa odbywa się przez moduły LoRa SX127x.

## Skrzynka A (biała) — węzeł V2

- Czujnik BME680 (I2C): temperatura, wilgotność, ciśnienie i rezystancja gazowa.
- Anemometr czaszowy z wydruku 3D i czujnik Halla: prędkość wiatru liczona z impulsów.
- Moduł LoRa SX127x (SPI).

Połączenia wynikające z kodu (`firmware/box-a/main.py`):

| Funkcja | Pin |
|---|---|
| LoRa SCK / MOSI / MISO | GPIO 4 / 6 / 5 |
| LoRa SS / RESET / DIO0 | GPIO 3 / 1 / 10 |
| BME680 I2C SCL / SDA | GPIO 9 / 8 |
| Czujnik Halla | GPIO 0 (wejście z podciąganiem, przerwanie na zbocze opadające) |

Parametry anemometru przyjęte w kodzie: promień do środka czaszy `R = 0,075 m`, jeden magnes na obrót, współczynnik `K = 2,5`. Współczynnik K wymaga kalibracji, więc wskazania wiatru są na razie orientacyjne.

## Skrzynka B (niebieska) — węzeł V1

- Czujnik BME280 (I2C, adres `0x77`): temperatura, wilgotność i ciśnienie.
- Moduł LoRa SX127x (SPI).

Połączenia wynikające z kodu (`firmware/box-b/main.py`):

| Funkcja | Pin |
|---|---|
| LoRa SCK / MOSI / MISO | GPIO 4 / 6 / 5 |
| LoRa SS / RESET / DIO0 | GPIO 3 / 1 / 10 |
| BME280 I2C SCL / SDA | GPIO 9 / 8 |

## Centrum zbierania danych

Kwadratowa biała obudowa z anteną LoRa i portem USB. Odbiera pakiety z obu skrzynek, łączy się z WiFi (lista sieci w `config.py`, np. domowa i hotspot z telefonu), synchronizuje czas przez NTP i wystawia najnowsze odczyty jako JSON przez socket TCP na porcie 5000.

Połączenia wynikające z kodu (`firmware/gateway/main.py`):

| Funkcja | Pin |
|---|---|
| LoRa SCK / MOSI / MISO | GPIO 7 / 11 / 9 |
| LoRa SS / RESET / DIO0 | GPIO 10 / 8 / 12 |

Dane sieci WiFi centrum bierze z lokalnego pliku `config.py` na urządzeniu. Plik ten nie znajduje się w repozytorium — w repo jest tylko `config.example.py` z placeholderami.

## Parametry LoRa

Wszystkie urządzenia używają tych samych ustawień:

| Parametr | Wartość |
|---|---|
| Częstotliwość | 433 MHz |
| Spreading factor | 9 |
| Bandwidth | 125 kHz |
| Coding rate | 5 |
| Moc nadawania | 14 dBm |
| Preamble length | 8 |
| Sync word | `0x2A` |
| CRC | włączone |
| Okres nadawania skrzynek | 2 s |

## Do uzupełnienia

- [ ] Dokładne modele płytek sterujących w skrzynkach i centrum.
- [ ] Zdjęcia skrzynek, centrum i wnętrza obudów.
- [ ] Schemat połączeń.
- [ ] Sposób zasilania urządzeń.
