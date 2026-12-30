# Testy i wyniki pomiarów

Ta strona jest miejscem na wyniki rzeczywistych testów stacji. Nie wpisujemy tu danych przykładowych jako wyników — każda tabela ma pochodzić z pomiaru wykonanego na sprzęcie.

## Plan testów

- [ ] Odbiór pakietów z obu skrzynek przez centrum (ciągłość numerów `seq`, zgubione pakiety).
- [ ] Porównanie odczytów skrzynek A i B stojących w tym samym miejscu.
- [ ] Zasięg LoRa: odległość, przeszkody, wpływ ustawienia anten.
- [ ] Kalibracja anemometru (współczynnik `K` w `firmware/box-a/main.py`).
- [ ] Zachowanie strony przy wyłączonej skrzynce i przy wyłączonym centrum.
- [ ] Dłuższa praca ciągła: stabilność odczytów i zasilania.

## Wyniki

### Test 1 — cały łańcuch na hotspocie z telefonu (30.12.2026)

- Data: 30.12.2026
- Warunki (miejsce, odległość od centrum, zasilanie): pomieszczenie, skrzynka A i centrum w tym samym pokoju; centrum połączone z hotspotem z telefonu (adres 10.188.73.211), laptop z serwerem strony w tej samej sieci hotspotu.
- Przebieg: centrum po starcie połączyło się z hotspotem i nasłuchiwało na porcie TCP 5000 (potwierdzone w konsoli Thonny oraz testem połączenia z laptopa). Serwer strony pobrał dane socketem TCP, a panel pokazał odczyty skrzynki A. Wcześniej wykryto i naprawiono brak wczytywania pliku `.env` przez serwer strony (serwer używał domyślnego adresu centrum).
- Wyniki (odczyt z panelu, godz. 15:37):

| Czas | Skrzynka | Temperatura [°C] | Wilgotność [%] | Ciśnienie [hPa] | Gaz [kΩ] | Wiatr [km/h] |
|---|---|---|---|---|---|---|
| 15:37 | A (V2) | 23,2 | 54 | 1000,2 | 49,4 | 0 |

- Wnioski: cały łańcuch skrzynka → LoRa → centrum → socket TCP → strona działa na prawdziwym sprzęcie, także w trybie z hotspotem z telefonu. Komentarz pogodowy poprawnie zareagował na niskie ciśnienie. Wiatr 0 km/h jest zgodny z warunkami w pomieszczeniu (anemometr w bezruchu). Do wykonania zostały testy ze skrzynką B oraz kalibracja anemometru na zewnątrz.
