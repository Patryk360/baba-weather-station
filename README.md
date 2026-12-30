# B.A.B.A. — Bezprzewodowa Aparatura Badania Atmosfery

Stacja pogodowa LoRa zbudowana w ramach projektu z Sensoryki (P01) na Politechnice Morskiej w Szczecinie.

Dwie skrzynki badawcze mierzą pogodę i wysyłają odczyty przez LoRa do centrum zbierania danych. Centrum wystawia dane jako JSON przez socket TCP po WiFi, a strona internetowa pokazuje je w klimacie RPG, razem z humorystycznym „komentarzem starej baby” czytanym głosem po polsku.

## Architektura

```text
Skrzynka A (biała)  ─┐
                     ├─ LoRa 433 MHz ─> Centrum zbierania danych ─ WiFi/socket TCP JSON ─> Serwer Express ─> Strona B.A.B.A.
Skrzynka B (niebieska) ─┘
```

## Skrzynki

| Element | Kod | Czujniki | Dane |
|---|---|---|---|
| Skrzynka A (biała), node 1, V2 | `firmware/box-a/` | BME680, anemometr z czujnikiem Halla | temperatura, wilgotność, ciśnienie, gaz, wiatr km/h |
| Skrzynka B (niebieska), node 2, V1 | `firmware/box-b/` | BME280 | temperatura, wilgotność, ciśnienie |
| Centrum zbierania danych | `firmware/gateway/` | LoRa SX127x, WiFi | ostatni odczyt każdego węzła jako JSON przez socket TCP na porcie 5000 |

Firmware jest w MicroPythonie. LoRa: SX127x, 433 MHz, spreading factor 9, bandwidth 125 kHz, sync word `0x2A`, nadawanie co 2 s.

## Uruchomienie centrum

1. Skopiuj `firmware/gateway/config.example.py` jako `config.py` na urządzeniu i wpisz dane swoich sieci WiFi (np. domowej i hotspota z telefonu — centrum łączy się z pierwszą dostępną z listy). Plik `config.py` jest w `.gitignore` i nie trafia do repozytorium.
2. Wgraj na urządzenie `main.py`, `config.py` oraz katalog `libs/`.
3. Po połączeniu z WiFi centrum wypisze swój adres IP i zacznie odbierać pakiety LoRa.

## Uruchomienie strony

```bash
cd webpage
yarn install
GATEWAY_HOST=ADRES_CENTRUM node server.js
```

Strona będzie dostępna pod `http://localhost:8080`, a dane pod `/api/weather`.

## Stan projektu

Projekt jest w trakcie budowy. Obecnie centrum trzyma tylko ostatni odczyt każdego węzła w pamięci RAM, bez historii i bazy danych.

Dokumentacja projektu na uczelnię znajduje się w katalogu [`docs/`](docs/README.md).
