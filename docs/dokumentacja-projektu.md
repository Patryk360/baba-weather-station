# Dokumentacja projektu B.A.B.A.

**Projekt:** P01 — stacja pogodowa LoRa
**Przedmiot:** Sensoryka
**Autor:** Patryk (Patryk360)
**System:** B.A.B.A. — Bezprzewodowa Aparatura Badania Atmosfery

Dokument opisuje projekt jako całość: założenia, budowę, zasadę działania
czujników, oprogramowanie, sposób uruchomienia oraz wyniki testów
przeprowadzonych na rzeczywistym sprzęcie. Opisy zasad pomiaru oparto na
sprawozdaniach z laboratoriów Sensoryki (L02, L06, L07), a parametry
systemu na kodzie źródłowym zamieszczonym w tym repozytorium.

## 1. Cel projektu

Celem projektu było zbudowanie bezprzewodowej stacji pogodowej, która:

- mierzy temperaturę, wilgotność i ciśnienie powietrza w dwóch miejscach
  (dwie niezależne skrzynki pomiarowe),
- w jednej ze skrzynek mierzy dodatkowo jakość powietrza (rezystancję
  gazu) oraz prędkość wiatru,
- przesyła wyniki drogą radiową LoRa do centrum zbierania danych,
- prezentuje odczyty na stronie internetowej, wraz z humorystycznym
  komentarzem pogodowym „Komentarz starej baby” czytanym na głos.

## 2. Architektura systemu

```text
Skrzynka A (biała)  ─┐
                     ├─ LoRa 433 MHz ─→ Centrum zbierania danych
Skrzynka B (niebieska)┘                     │
                                     WiFi (sieć domowa lub
                                     hotspot z telefonu)
                                            │
                              socket TCP, port 5000
                                            │
                              Serwer strony (Express, port 8080)
                                            │
                                     Panel B.A.B.A.
```

- **Skrzynki pomiarowe** pracują samodzielnie i co 2 s wysyłają pakiet
  JSON przez LoRa. Nie mają połączenia z internetem.
- **Centrum zbierania danych** odbiera pakiety LoRa, przechowuje ostatni
  odczyt każdej skrzynki w pamięci RAM i udostępnia je przez socket TCP.
  Łączy się z siecią WiFi z listy `wifi_networks` w lokalnym pliku
  `config.py` — obsługuje m.in. tryb pracy z hotspotem z telefonu, dzięki
  czemu cały system działa bez domowego routera.
- **Serwer strony** (Node.js/Express) na żądanie przeglądarki łączy się
  socketem TCP z centrum, pobiera aktualne odczyty i zwraca je jako
  `/api/weather`. Panel odświeża dane co 2 s.

Parametry radia (wspólne dla wszystkich urządzeń): LoRa 433 MHz,
SF9, pasmo 125 kHz, słowo synchronizacji `0x2A`.

### Format pakietów

Skrzynka A (wersja V2, `id` = 1):

```json
{"ver": "V2", "id": 1, "temp": 23.2, "hum": 54.0, "pres": 1000.2,
 "gas": 49373, "wind": 0.0, "rps": 0.0, "seq": 12}
```

Skrzynka B (wersja V1, `id` = 2) wysyła pola `temp`, `hum`, `pres`
i `seq` — bez gazu i wiatru, bo nie ma tych czujników.

## 3. Sprzęt

Szczegółowa lista pinów i połączeń: [sprzet.md](sprzet.md).

| Element | Skrzynka A | Skrzynka B | Centrum |
|---|---|---|---|
| Czujnik środowiskowy | BME680 | BME280 | — |
| Temperatura, wilgotność, ciśnienie | tak | tak | — |
| Rezystancja gazu | tak | nie | — |
| Anemometr (czujnik Halla) | tak | nie | — |
| Radio LoRa SX127x 433 MHz | tak | tak | tak |
| Obudowa | biała, wentylowana, wydruk 3D | niebieska | biała, kwadratowa |

## 4. Zasady pomiarów

### 4.1. Temperatura, wilgotność i ciśnienie — BME280 / BME680

Oba czujniki są układami MEMS komunikującymi się przez I²C (w skrzynce A:
SCL = GPIO9, SDA = GPIO8). Ciśnienie mierzy element piezorezystancyjny —
podobnie jak czujnik BMP280 badany na laboratorium L07 — a wilgotność
element pojemnościowy, którego pojemność zmienia się wraz z ilością pary
wodnej w materiale higroskopijnym. Pomiar temperatury odbywa się na tej
samej strukturze i służy też do kompensacji pozostałych wielkości.

Na laboratorium L02 porównywano różne metody pomiaru temperatury
(m.in. LM35, termoparę K, czujnik podczerwieni MLX90615 oraz termorezystor
Pt100) i pokazano, że każdy czujnik ma inną zasadę działania, dokładność
i czas reakcji. W projekcie wybrano czujniki zintegrowane BME, bo jedną
magistralą I²C dają trzy wielkości pogodowe naraz i mają fabryczną
kalibrację.

### 4.2. Jakość powietrza — rezystancja gazu BME680

BME680 zawiera półprzewodnikowy czujnik gazów typu MOX: podgrzewaną
warstwę tlenku metalu, której rezystancja `Rs` zmienia się w obecności
gazów redukujących (lotnych związków organicznych). Zasada jest ta sama,
co w czujnikach MQ badanych na laboratorium L07:

- warstwę czynną podgrzewa grzałka, czujnik wymaga wygrzania po starcie,
- gazy redukujące obniżają rezystancję warstwy,
- czujnik ma czułość skrośną — reaguje na sumę gazów, a nie na jeden
  wybrany związek, więc pomiar jest orientacyjny.

W projekcie wynik podawany jest jako rezystancja, na panelu w kΩ:

- wyższa rezystancja (typowo 50–300 kΩ) oznacza czystsze powietrze,
- niższa (poniżej ok. 15 kΩ) oznacza dużo zanieczyszczeń.

Pełny wskaźnik jakości powietrza IAQ (0–500) oraz szacunki eCO₂/VOC
liczy dopiero zamknięta biblioteka BSEC producenta, niedostępna dla
używanego tu sterownika MicroPython — dlatego projekt świadomie pokazuje
surową rezystancję zamiast pozornego indeksu.

### 4.3. Prędkość wiatru — anemometr z czujnikiem Halla

Anemometr czaszowy z wydruku 3D obraca się pod wpływem wiatru. Na osi
znajduje się magnes, a obok nieruchomy czujnik Halla — dokładnie tak,
jak w przepływomierzu YF-S201 z laboratorium L06: obracający się magnes
okresowo zmienia pole przy czujniku, zjawisko Halla i komparator
zamieniają to na impulsy prostokątne. Wyjście czujnika ma otwarty
kolektor, dlatego wejście ESP pracuje z podciąganiem (`Pin.PULL_UP`),
a impulsy zliczane są w przerwaniu na zboczu opadającym (GPIO0,
z programowym odrzucaniem drgań 5 ms).

Z liczby impulsów program liczy obroty na sekundę, a prędkość wiatru
ze wzoru:

```text
v = K · 2πR · f
```

gdzie `R` = 0,075 m to promień do środka czaszy, `f` to obroty na
sekundę, a `K` = 2,5 to współczynnik anemometru. Wynik przeliczany jest
na km/h (× 3,6). Jak pokazało laboratorium L06, dokładność takiego
pomiaru zależy przede wszystkim od współczynnika kalibracji — `K`
przyjęto wstępnie i wymaga on kalibracji porównawczej, co zaznaczono
też w kodzie.

## 5. Oprogramowanie

- **Skrzynki** — MicroPython: `firmware/box-a/` (V2) i `firmware/box-b/`
  (V1). Odczyt czujników, zliczanie impulsów anemometru i wysyłka JSON
  przez LoRa co 2 s, z rosnącym numerem pakietu `seq`.
- **Centrum** — MicroPython: `firmware/gateway/`. Odbiór LoRa, lista
  sieci WiFi (`wifi_networks` w `config.py`, plik lokalny poza repo),
  serwer TCP na porcie 5000 zwracający jedną linię JSON z ostatnimi
  odczytami.
- **Strona** — Node.js: `webpage/`. Serwer Express (port 8080) pobiera
  dane socketem TCP z centrum (`GATEWAY_HOST`, `GATEWAY_PORT` w `.env`).
  Panel pokazuje odczyty obu skrzynek, ostrzega o nieaktualnych danych
  (brak nowych pakietów od ponad 10 s) i generuje „Komentarz starej
  baby” dobierany do warunków (m.in. zimno, upał, wiatr, niskie
  ciśnienie, słabe powietrze), z odczytywaniem na głos po polsku.

Hasła WiFi nie ma w repozytorium — centrum czyta je z lokalnego pliku
`config.py`, a repo zawiera jedynie `config.example.py` z przykładem.

## 6. Uruchomienie

1. W centrum utwórz `firmware/gateway/config.py` na podstawie
   `config.example.py` i wpisz swoje sieci WiFi (np. domową i hotspot
   z telefonu).
2. Wgraj firmware na skrzynki i centrum (MicroPython, np. przez Thonny).
3. W katalogu `webpage/` utwórz `.env` na podstawie `.env.example`
   i wpisz adres IP centrum (`GATEWAY_HOST`) oraz port 5000.
4. Uruchom serwer: `npm install`, potem `node server.js`.
5. Otwórz panel: `http://localhost:8080`.

## 7. Testy i wnioski

Pełny plan testów i wyniki: [testy.md](testy.md). Najważniejszy test —
cały łańcuch na prawdziwym sprzęcie, z centrum połączonym z hotspotem
telefonu — przeszedł 30.12.2026: panel pokazał rzeczywiste odczyty
skrzynki A (23,2 °C, 54%, 1000,2 hPa, gaz 49,4 kΩ, wiatr 0 km/h),
a komentarz pogodowy poprawnie zareagował na niskie ciśnienie.

Wnioski z budowy i testów:

- Podział na skrzynki, centrum i serwer strony upraszcza system:
  skrzynki nie potrzebują WiFi ani internetu, a centrum działa zarówno
  w sieci domowej, jak i na hotspocie z telefonu.
- Surowy socket TCP między centrum a serwerem okazał się prostszy
  i lżejszy od wcześniejszego rozwiązania z HTTP na centrum.
- Największą niepewność pomiarową ma anemometr (współczynnik `K`
  przed kalibracją) oraz czujnik gazu (pomiar orientacyjny z natury
  czujników MOX).

## 8. Ograniczenia i możliwe rozszerzenia

- Centrum trzyma tylko ostatni odczyt każdej skrzynki w RAM — brak
  historii i wykresów z przeszłości. Rozszerzenie: zapis do bazy danych
  na serwerze strony.
- Obie skrzynki nadają co 2 s na tym samym kanale bez losowego
  przesunięcia — możli
...[truncated 1865 chars]