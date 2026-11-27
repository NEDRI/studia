# Ćw. 4 – Budowanie przerzutników asynchronicznych: licznik asynchroniczny modulo 8

Zadanie: zaprojektować, zbudować i przetestować w Matlab/Simulink licznik asynchroniczny modulo 8.

## Pliki

| Plik | Zawartość |
|---|---|
| `Licznik_async_mod8.slx` | model Simulink (format **R2025a**) |
| `buduj_licznik_mod8.m` | skrypt, który buduje model, symuluje go, sprawdza ciąg stanów i rysuje schematy |
| `wyniki_symulacji.md` | stany Q2 Q1 Q0 po każdym impulsie, odczytane z symulacji |
| `schematy/model.png` | schemat układu |
| `schematy/przebiegi.png` | wykres czasowy C, Q0, Q1, Q2 i stanu licznika |

Uruchomienie: Run w Simulinku (Stop Time 20 s). Display **Stan licznika** pokazuje wartość dziesiętną, a Scope **Przebiegi** pokazuje C, Q0, Q1, Q2 i stan. Sprawdzenie automatyczne: w MATLAB-ie w tym folderze wpisać `buduj_licznik_mod8`.

## Cel ćwiczenia

Zaprojektowanie, zbudowanie i zasymulowanie n-bitowego licznika asynchronicznego, tutaj licznika zliczającego modulo 8.

## Wstęp teoretyczny (skrót)

Licznik zlicza impulsy wejściowe i pamięta ich liczbę modulo P, gdzie P to pojemność licznika. Do zbudowania licznika o pojemności P potrzeba n przerzutników, gdzie $P \le 2^n$.

W liczniku **asynchronicznym** tylko pierwszy przerzutnik dostaje zegar C. Każdy następny jest taktowany wyjściem poprzedniego. Przerzutniki przełączają się więc po kolei, z opóźnieniem równym czasom propagacji poprzednich stopni. To ogranicza maksymalną częstotliwość zliczania i powoduje krótkie stany przejściowe na wyjściach.

Przerzutnik D z wejściem D połączonym z własnym wyjściem $\overline{Q}$ to **dwójka licząca**: na każdym aktywnym zboczu zegara zmienia stan na przeciwny, czyli dzieli częstotliwość przez 2.

## Tok projektowania

1. **Liczba przerzutników:** $P = 8 = 2^3$, więc **n = 3** (Q0, Q1, Q2).
2. **Bramka zerująca nie jest potrzebna.** Licznik z instrukcji (mod 6) używał NAND do wymuszenia zerowania w stanie 6. Pojemność 8 jest pełną potęgą dwójki, więc po stanie 7 (111) kolejny impuls sam przełącza wszystkie przerzutniki do 000. Dzięki temu nie pojawia się też krótkotrwały stan fałszywy, który był w liczniku mod 6.
3. **Każdy przerzutnik jako dwójka licząca:** $D_i = \overline{Q_i}$.
4. **Kierunek liczenia.** Przerzutniki D w Simulinku reagują na zbocze **narastające**. Bit $Q_{i+1}$ ma się zmienić wtedy, gdy $Q_i$ przechodzi z 1 na 0 (przeniesienie). W tym momencie $\overline{Q_i}$ przechodzi z 0 na 1, więc:

$$CLK_0 = C,\qquad CLK_i = \overline{Q_{i-1}}\quad (i = 1, 2)$$

   Gdyby taktować kolejny stopień z $Q$ zamiast z $\overline{Q}$, licznik liczyłby w dół (7, 6, 5, …).
5. **Wejścia !CLR** (zerowanie aktywne stanem niskim) są połączone ze stałą 1, czyli zerowanie jest wyłączone.

Tabela stanów (stan = $4Q_2 + 2Q_1 + Q_0$):

| Impuls | Q2 | Q1 | Q0 | Stan |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 0 | 0 | 1 | 1 |
| 2 | 0 | 1 | 0 | 2 |
| 3 | 0 | 1 | 1 | 3 |
| 4 | 1 | 0 | 0 | 4 |
| 5 | 1 | 0 | 1 | 5 |
| 6 | 1 | 1 | 0 | 6 |
| 7 | 1 | 1 | 1 | 7 |
| 8 | 0 | 0 | 0 | 0 |

Częstotliwości: $f_{Q0} = f_C/2$, $f_{Q1} = f_C/4$, $f_{Q2} = f_C/8$. Okres przebiegu na Q2 obejmuje 8 impulsów zegara.

## Realizacja w Simulinku

![Schemat](schematy/model.png)

- Przerzutniki: `Simulink Extras / Flip Flops / D Flip-Flop` (wejścia D, CLK, !CLR; wyjścia Q, !Q; zbocze narastające).
- Zegar C: Pulse Generator, okres 1 s, wypełnienie 50 %, pierwsze zbocze narastające w t = 0,5 s, przekształcony na `boolean`.
- Każdy FF ma pętlę !Q → D. Wyjście !Q z FF0 idzie na CLK FF1, a !Q z FF1 na CLK FF2.
- Wyjścia Q0, Q1, Q2 są mnożone przez wagi [1 2 4] i trafiają na Display (stan dziesiętny). Do Scope trafiają C, Q0, Q1, Q2 i stan.

## Wyniki symulacji

![Przebiegi](schematy/przebiegi.png)

Stany po kolejnych 20 impulsach zegara: **1, 2, 3, 4, 5, 6, 7, 0, 1, 2, 3, 4, 5, 6, 7, 0, 1, 2, 3, 4**. Ciąg jest zgodny z oczekiwanym, a licznik zlicza modulo 8. Pełna tabela jest w `wyniki_symulacji.md`.

Na wykresie widać, że Q0 zmienia się na każdym zboczu narastającym C, Q1 na każdym opadającym zboczu Q0, a Q2 na każdym opadającym zboczu Q1. Częstotliwość maleje o połowę na każdym stopniu.

## Wnioski

- Licznik asynchroniczny modulo $2^n$ buduje się z n dwójek liczących połączonych szeregowo. Nie wymaga żadnej dodatkowej logiki, bo naturalne przepełnienie 111 → 000 daje zliczanie modulo 8.
- Kierunek liczenia zależy od tego, które wyjście taktuje następny stopień. Przy przerzutnikach wyzwalanych zboczem narastającym $\overline{Q}$ daje liczenie w górę, a $Q$ liczenie w dół.
- W symulacji przerzutniki przełączają się bez opóźnień. W rzeczywistym układzie każdy stopień dodaje swój czas propagacji $t_p$. Na przykład przy przejściu 3 → 4 (011 → 100) licznik chwilowo przechodzi przez stany 010 i 000. Najwyższy bit ustala się po czasie ok. $n\cdot t_p$, co ogranicza maksymalną częstotliwość zliczania. Dlatego tam, gdzie liczy się poprawność wyjść w każdej chwili, stosuje się liczniki synchroniczne.
- Inaczej niż w liczniku mod 6 z instrukcji nie ma tu krótkiego stanu niedozwolonego wywołanego zerowaniem bramką NAND, bo licznik mod 8 nie używa zerowania.
