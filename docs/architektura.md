# Architektura systemu

B.A.B.A. (Bezprzewodowa Aparatura Badania Atmosfery) to stacja pogodowa zbudowana w ramach projektu z Sensoryki (P01). Dwie skrzynki badawcze mierzą warunki atmosferyczne i wysyłają odczyty przez radio LoRa do centrum zbierania danych. Centrum udostępnia najnowsze odczyty jako JSON przez socket TCP po WiFi, a serwer Express pobiera je i pokazuje na stronie internetowej.

```text
Skrzynka A (biała)   ─┐
                      ├─ LoRa 433 MHz ─> Centrum zbierania danych ─ WiFi/socket TCP JSON ─> Serwer Express ─> Strona B.A.B.A.
Skrzynka B (niebieska)─┘
```

## Elementy systemu

| Element | Rola | Kod |
|---|---|---|
| Skrzynka A (biała) | Węzeł pomiarowy V2, `id = 1`: BME680 i anemometr czaszowy z czujnikiem Halla | `firmware/box-a/` |
| Skrzynka B (niebieska) | Węzeł pomiarowy V1, `id = 2`: BME280 | `firmware/box-b/` |
| Centrum zbierania danych | Bramka LoRa: odbiera pakiety, trzyma ostatni odczyt każdego węzła i wystawia go jako JSON przez socket TCP na porcie 5000 | `firmware/gateway/` |
| Strona B.A.B.A. | Serwer Express (port 8080) i interfejs w klimacie RPG z humorystycznym komentarzem pogodowym | `webpage/` |

## Przepływ danych

1. Każda skrzynka co 2 s odczytuje czujniki i wysyła pakiet LoRa z danymi w formacie JSON.
2. Centrum odbiera pakiety, rozpoznaje węzeł po polu `id` i zapisuje najnowszy odczyt w pamięci RAM.
3. Serwer Express łączy się z centrum socketem TCP (adres w zmiennej `GATEWAY_HOST`, port `GATEWAY_PORT`, domyślnie 5000), wysyła `GET` i odbiera jedną linię JSON z najnowszymi odczytami, a stronie udostępnia je pod `/api/weather`.
4. Strona odświeża odczyty co 2 s i pokazuje je jako statystyki postaci RPG: STR (temperatura), DEX (wilgotność), INT (ciśnienie), CON (gaz/powietrze) i AGI (wiatr), razem z „komentarzem starej baby” czytanym polskim syntezatorem mowy.

## Format pakietów

Skrzynka A (V2) wysyła:

```json
{"ver": "V2", "id": 1, "temp": 0.0, "hum": 0.0, "pres": 0.0, "gas": 0, "wind": 0.0, "rps": 0.0, "seq": 1}
```

Skrzynka B (V1) wysyła:

```json
{"ver": "V1", "id": 2, "temp": 0.0, "hum": 0.0, "pres": 0.0, "seq": 1}
```

Pola: `temp` — temperatura [°C], `hum` — wilgotność względna [%], `pres` — ciśnienie [hPa], `gas` — rezystancja gazowa BME680 [Ω], `wind` — prędkość wiatru [km/h], `rps` — obroty anemometru na sekundę, `seq` — numer kolejny pakietu. Wartości w przykładach są poglądowe, nie są wynikami pomiarów.

Centrum zamienia pakiety na listę odczytów z polami `ver`, `node_id`, `temperature`, `humidity`, `pressure`, `gas`, `wind`, `seq` i `timestamp` (czas Unix, po synchronizacji NTP). Pole `rps` nie jest obecnie przekazywane dalej przez centrum.

## Ograniczenia obecnej wersji

- Centrum trzyma tylko ostatni odczyt każdego węzła w pamięci RAM — nie ma historii ani bazy danych, więc strona nie pokazuje wykresów historycznych.
- Obie skrzynki nadają co 2 s na tym samym kanale LoRa bez losowego przesunięcia, więc pakiety mogą się czasem zderzać.
- Gdy skrzynka przestanie nadawać, centrum dalej wystawia jej ostatni odczyt; strona oznacza go jako nieaktualny po 10 s bez nowego pakietu.
