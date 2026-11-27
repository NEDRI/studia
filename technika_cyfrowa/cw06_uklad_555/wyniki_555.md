# Wyniki – NE555 jako generator astabilny

Vcc = 5 V. Wartości teoretyczne ze wzorów z instrukcji, symulacja według schematu blokowego 555 (progi 1/3 i 2/3 Vcc).

## Obliczenia i symulacja

| Lp. | Ra | Rb | C | f wzór | D wzór | tH = 0,693(Ra+Rb)C | tL = 0,693·Rb·C | f symulacja | D symulacja | różnica f |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 kΩ | 10 kΩ | 10 µF | 6.857 Hz | 52.4 % | 76.25 ms | 69.31 ms | 6.87 Hz | 52.4 % | -0.19 % |
| 2 | 10 kΩ | 10 kΩ | 10 µF | 4.8 Hz | 66.7 % | 138.6 ms | 69.31 ms | 4.809 Hz | 66.7 % | -0.19 % |
| 3 | 1 kΩ | 4.7 kΩ | 100 nF | 1.385 kHz | 54.8 % | 395.1 µs | 325.8 µs | 1.387 kHz | 54.8 % | -0.19 % |
| 4 | 2.2 kΩ | 22 kΩ | 1 µF | 31.17 Hz | 52.4 % | 16.77 ms | 15.25 ms | 31.23 Hz | 52.4 % | -0.19 % |

Wzór daje częstotliwość niższą o ok. 0,2 % od symulacji. Różnica wynika tylko z zaokrąglenia 1/ln 2 = 1,4427 do 1,44 we wzorze z instrukcji.

## Pomiary (do uzupełnienia na zajęciach)

Odczyt z oscyloskopu na pinie 3: okres T, czas stanu wysokiego tH. f = 1/T, D = tH/T, błąd względny δ = (pomiar − wzór)/wzór · 100 %.

| Lp. | Ra | Rb | C | T zmierzone | tH zmierzone | f = 1/T | D = tH/T | f wzór | δf | D wzór | δD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 kΩ | 10 kΩ | 10 µF |  |  |  |  | 6.857 Hz |  | 52.4 % |  |
| 2 | 10 kΩ | 10 kΩ | 10 µF |  |  |  |  | 4.8 Hz |  | 66.7 % |  |
| 3 | 1 kΩ | 4.7 kΩ | 100 nF |  |  |  |  | 1.385 kHz |  | 54.8 % |  |
| 4 | 2.2 kΩ | 22 kΩ | 1 µF |  |  |  |  | 31.17 Hz |  | 52.4 % |  |
