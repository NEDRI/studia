# Ćw. 6 – Badanie układu czasowego 555 (generator astabilny)

## Pliki

| Plik | Zawartość |
|---|---|
| `oblicz_555.py` | obliczenia ze wzorów i symulacja 555 według schematu blokowego (`python3 oblicz_555.py`) |
| `wyniki_555.md` | tabela obliczeń i symulacji oraz pusta tabela pomiarów |
| `schematy/przebiegi_555.png` | przebiegi U_C i U_OUT dla zestawu 1 |

> **Uwaga:** zadanie wymaga pomiarów na prawdziwym układzie. Tabeli pomiarów nie da się wypełnić bez oscyloskopu, więc jest pusta. Jeśli na zajęciach były inne Ra, Rb i C, wpisz je w `ZESTAWY` w `oblicz_555.py` i uruchom skrypt ponownie. Tabele przeliczą się same.

## Cel ćwiczenia

Poznanie budowy i zasady działania układu czasowego NE555. Zbudowanie generatora astabilnego i sprawdzenie pomiarami wzorów na częstotliwość i współczynnik wypełnienia.

## Wstęp teoretyczny (skrót)

NE555 zawiera dzielnik z trzech rezystorów 5 kΩ, dwa komparatory, przerzutnik SR, stopień wyjściowy i tranzystor rozładowujący (DISCH, pin 7). Dzielnik ustala dwa progi: **2/3 Vcc** dla komparatora górnego (THRES, pin 6) i **1/3 Vcc** dla komparatora dolnego (TRIG, pin 2).

- Gdy U_TRIG < 1/3 Vcc, komparator dolny ustawia przerzutnik (S). Na wyjściu jest stan wysoki, a tranzystor DISCH jest zatkany.
- Gdy U_THRES > 2/3 Vcc, komparator górny zeruje przerzutnik (R). Na wyjściu jest stan niski, a tranzystor DISCH przewodzi i zwiera pin 7 do masy.

## Generator astabilny – zasada działania

Piny 2 i 6 są zwarte i dołączone do kondensatora C. Ra jest między Vcc a pinem 7, a Rb między pinem 7 a C.

![Schemat generatora astabilnego 555](schematy/schemat_555.png)

!RECZNIE! Sprawdzić, czy schemat zgadza się z układem zbudowanym w sali (np. czy był kondensator 10 nF na pinie 5); w razie potrzeby poprawić albo wkleić zdjęcie płytki.

1. **Ładowanie** (wyjście = 1, DISCH zatkany): C ładuje się z Vcc przez **Ra + Rb**, od 1/3 Vcc do 2/3 Vcc.
2. Przy U_C = 2/3 Vcc komparator górny zeruje przerzutnik. Wyjście przechodzi w 0, a DISCH zaczyna przewodzić.
3. **Rozładowanie** (wyjście = 0): C rozładowuje się przez **Rb** do pinu 7 (masa), od 2/3 Vcc do 1/3 Vcc.
4. Przy U_C = 1/3 Vcc komparator dolny ustawia przerzutnik i cykl się powtarza.

Napięcie na C zmienia się wykładniczo. Dla ładowania $U_C(t) = V_{cc} - (V_{cc} - U_0)e^{-t/\tau}$, więc czas przejścia od 1/3 do 2/3 Vcc wynosi:

$$t_H = (R_a + R_b)C\,\ln\frac{V_{cc}-\frac13V_{cc}}{V_{cc}-\frac23V_{cc}} = (R_a+R_b)C\ln 2 \approx 0{,}693\,(R_a+R_b)C$$

Rozładowanie od 2/3 do 1/3 Vcc:

$$t_L = R_bC\,\ln\frac{\frac23V_{cc}}{\frac13V_{cc}} = R_bC\ln 2 \approx 0{,}693\,R_bC$$

Stąd wzory z instrukcji:

$$T = t_H + t_L = 0{,}693\,(R_a + 2R_b)C \quad\Rightarrow\quad f = \frac{1}{T} = \frac{1{,}44}{(R_a+2R_b)C}$$

$$D = \frac{t_H}{T} = \frac{R_a + R_b}{R_a + 2R_b}$$

Wnioski ze wzorów:
- f **nie zależy od Vcc**, bo oba progi są ułamkami Vcc. Ten sam układ działa przy 5 V i przy 12 V.
- **D > 50 % zawsze**, bo $R_a + R_b > R_b$. Wypełnienie bliskie 50 % uzyskuje się przy $R_a \ll R_b$. Wypełnienia poniżej 50 % ten układ nie da, potrzebna byłaby np. dioda równolegle do Rb.
- Pierwszy impuls po włączeniu zasilania jest dłuższy, bo C ładuje się od 0 V, a nie od 1/3 Vcc. Widać to na wykresie.

## Obliczenia (Vcc = 5 V)

| Lp. | Ra | Rb | C | f = 1,44/((Ra+2Rb)C) | D = (Ra+Rb)/(Ra+2Rb) | tH | tL |
|---|---|---|---|---|---|---|---|
| 1 | 1 kΩ | 10 kΩ | 10 µF | 6,86 Hz | 52,4 % | 76,2 ms | 69,3 ms |
| 2 | 10 kΩ | 10 kΩ | 10 µF | 4,80 Hz | 66,7 % | 138,6 ms | 69,3 ms |
| 3 | 1 kΩ | 4,7 kΩ | 100 nF | 1,385 kHz | 54,8 % | 395 µs | 326 µs |
| 4 | 2,2 kΩ | 22 kΩ | 1 µF | 31,2 Hz | 52,4 % | 16,8 ms | 15,2 ms |

Przykład dla zestawu 1:
$f = \dfrac{1{,}44}{(1\,000 + 2\cdot 10\,000)\cdot 10\cdot10^{-6}} = \dfrac{1{,}44}{0{,}21} = 6{,}86\ \text{Hz}$,
$D = \dfrac{11\,000}{21\,000} = 0{,}524 = 52{,}4\,\%$.

Zestawy 1 i 2 różnią się tylko Ra. Większe Ra wydłuża tylko ładowanie (tH), więc rośnie D, a f maleje. tL się nie zmienia.

## Symulacja

Skrypt `oblicz_555.py` odtwarza schemat blokowy 555 (progi 1/3 i 2/3 Vcc, przerzutnik SR, tranzystor DISCH). Dla każdego zestawu częstotliwość i wypełnienie z symulacji zgadzają się ze wzorem. Wzór daje f niższą o 0,19 %, bo stała 1,44 jest zaokrągleniem $1/\ln 2 = 1{,}4427$.

![Przebiegi 555](schematy/przebiegi_555.png)

Górny wykres: napięcie na C, które w stanie ustalonym oscyluje między 1/3 a 2/3 Vcc (1,67 V – 3,33 V). Dolny wykres: wyjście (pin 3). Stan wysoki trwa, gdy C się ładuje, a stan niski, gdy się rozładowuje.

## Pomiary (do uzupełnienia)

!RECZNIE! Pomiary na oscyloskopie w sali: zmierzyć T i tH dla każdego zestawu, wpisać jednostki i uzupełnić puste kolumny tabeli.

Na oscyloskopie (kanał 1: pin 3, kanał 2: pin 2/6) odczytać okres T i czas stanu wysokiego tH. Następnie policzyć $f = 1/T$, $D = t_H/T$ i błąd względny $\delta = \frac{x_{pom} - x_{wzór}}{x_{wzór}}\cdot 100\,\%$.

| Lp. | Ra | Rb | C | T [ ] | tH [ ] | f = 1/T | D = tH/T | f wzór | δf | D wzór | δD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 kΩ | 10 kΩ | 10 µF | | | | | 6,86 Hz | | 52,4 % | |
| 2 | 10 kΩ | 10 kΩ | 10 µF | | | | | 4,80 Hz | | 66,7 % | |
| 3 | 1 kΩ | 4,7 kΩ | 100 nF | | | | | 1,385 kHz | | 54,8 % | |
| 4 | 2,2 kΩ | 22 kΩ | 1 µF | | | | | 31,2 Hz | | 52,4 % | |

## Wnioski (do skorygowania po pomiarach)

!RECZNIE! Po pomiarach poprawić wnioski i wpisać, jaki błąd wyszedł.

- Układ 555 z elementami Ra, Rb i C generuje przebieg prostokątny. Częstotliwość i wypełnienie zależą tylko od Ra, Rb i C, nie od napięcia zasilania.
- Wzory $f = 1{,}44/((R_a+2R_b)C)$ i $D = (R_a+R_b)/(R_a+2R_b)$ wynikają bezpośrednio z ładowania i rozładowania C między progami 1/3 i 2/3 Vcc. Symulacja potwierdza je z dokładnością do zaokrąglenia stałej (0,2 %).
- Różnice między pomiarem a wzorem wynikają głównie z tolerancji elementów: kondensatory elektrolityczne mają zwykle ±20 %, rezystory ±5 % (lub ±1 %). Mniejszy wpływ mają rezystancja nasycenia tranzystora DISCH, prąd upływu kondensatora i, przy wyższych częstotliwościach, czasy przełączania samego 555. !RECZNIE! *(Tu wpisać, jaki błąd wyszedł w pomiarach.)*
- W tym układzie wypełnienie jest zawsze większe niż 50 %. Aby otrzymać D ≤ 50 %, trzeba zmienić układ, np. dodać diodę równolegle do Rb.
