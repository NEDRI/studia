# Ćw. 5 – Licznik synchroniczny z przerzutników JK

Zadanie: zaprojektować i zasymulować licznik synchroniczny z przerzutników JK, który działa według grafu z instrukcji:

```
13 → 5 → 7 → 9 → 11 → 13 → …
000  001  010  011  100        (kody stanów z grafu, Q2 Q1 Q0)
```

## Pliki

| Plik | Zawartość |
|---|---|
| `Licznik_sync_JK.slx` | model Simulink (format **R2025a**) |
| `buduj_licznik_jk.m` | skrypt, który buduje model, symuluje go, sprawdza ciąg stanów i rysuje schematy |
| `wyniki_symulacji.md` | stany odczytane z symulacji, takt po takcie |
| `schematy/model.png` | schemat układu |
| `schematy/przebiegi.png` | wykres czasowy CLK, Q0, Q1, Q2 i liczby Y |

Uruchomienie: Run w Simulinku (Stop Time 12 s). Lampki/Display **Y3…Y0** pokazują bity wyjścia, a **Liczba Y** pokazuje wartość dziesiętną. Sprawdzenie automatyczne: w MATLAB-ie w tym folderze wpisać `buduj_licznik_jk`. Skrypt buduje model od nowa, symuluje go i przerywa się błędem, jeśli ciąg nie zgadza się z grafem.

## Cel ćwiczenia

Poznanie zasad projektowania układu sekwencyjnego (licznika synchronicznego) i jego realizacja w Matlab/Simulink.

## Wstęp teoretyczny (skrót)

Układ sekwencyjny ma pamięć (przerzutniki). Jego wyjścia zależą od wejść i od stanu wewnętrznego. W liczniku **synchronicznym** wszystkie przerzutniki dostają ten sam zegar i zmieniają stan jednocześnie. Nowy stan zależy od wejść J, K, które oblicza układ kombinacyjny z aktualnego stanu. Nie ma propagacji przeniesienia od przerzutnika do przerzutnika, więc nie powstają chwilowe stany fałszywe jak w liczniku asynchronicznym.

Przerzutnik JK: J = K = 0 – pamiętanie, J = 1, K = 0 – ustawienie (1), J = 0, K = 1 – zerowanie (0), J = K = 1 – zmiana na przeciwny.

## Tok projektowania

### 1. Liczba przerzutników

Graf ma 5 stanów: $2^2 < 5 \le 2^3$, więc potrzebne są **3 przerzutniki** (Q2, Q1, Q0). Stany 101, 110, 111 są nieużywane i w minimalizacji traktujemy je jako „x” (dowolne).

### 2. Tabela wzbudzeń przerzutnika JK

| Q(t) → Q(t+1) | J | K |
|---|---|---|
| 0 → 0 | 0 | x |
| 0 → 1 | 1 | x |
| 1 → 0 | x | 1 |
| 1 → 1 | x | 0 |

### 3. Nazwy (kody) stanów – tabela kodów

| Stan (wyjście) | Q2 Q1 Q0 | Y3 Y2 Y1 Y0 |
|---|---|---|
| S0 = 13 | 000 | 1101 |
| S1 = 5 | 001 | 0101 |
| S2 = 7 | 010 | 0111 |
| S3 = 9 | 011 | 1001 |
| S4 = 11 | 100 | 1011 |

Kody stanów są podane w grafie. Przerzutniki liczą więc 0, 1, 2, 3, 4, 0, … (modulo 5), a układ wyjściowy zamienia numer stanu na liczbę z grafu.

### 4. Tabela przejść i wzbudzeń

| Stan | Q2 Q1 Q0 | Q2 Q1 Q0 (t+1) | J2 K2 | J1 K1 | J0 K0 |
|---|---|---|---|---|---|
| 13 | 0 0 0 | 0 0 1 | 0 x | 0 x | 1 x |
| 5 | 0 0 1 | 0 1 0 | 0 x | 1 x | x 1 |
| 7 | 0 1 0 | 0 1 1 | 0 x | x 0 | 1 x |
| 9 | 0 1 1 | 1 0 0 | 1 x | x 1 | x 1 |
| 11 | 1 0 0 | 0 0 0 | x 1 | 0 x | 0 x |
| – | 1 0 1 | x x x | x x | x x | x x |
| – | 1 1 0 | x x x | x x | x x | x x |
| – | 1 1 1 | x x x | x x | x x | x x |

### 5. Funkcje wzbudzeń (siatki Karnaugha)

Wiersze: Q2, kolumny: Q1Q0 w kodzie Graya (00, 01, 11, 10).

**J0**

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 1 | x | x | 1 |
| 1 | 0 | x | x | x |

$J_0 = \overline{Q_2}$

**K0**

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | x | 1 | 1 | x |
| 1 | x | x | x | x |

$K_0 = 1$

**J1**

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 0 | 1 | x | x |
| 1 | 0 | x | x | x |

$J_1 = Q_0$

**K1**

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | x | x | 1 | 0 |
| 1 | x | x | x | x |

$K_1 = Q_0$

**J2**

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 |
| 1 | x | x | x | x |

$J_2 = Q_1 Q_0$

**K2**

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | x | x | x | x |
| 1 | 1 | x | x | x |

$K_2 = 1$

**Wynik:**

$$J_0 = \overline{Q_2},\quad K_0 = 1,\qquad J_1 = K_1 = Q_0,\qquad J_2 = Q_1Q_0,\quad K_2 = 1$$

Potrzebna jest tylko jedna bramka AND, a $\overline{Q_2}$ bierzemy z wyjścia $\overline{Q}$ przerzutnika JK2.

### 6–7. Funkcje wyjść Y3…Y0

**Y3** (13 = **1**101, 5 = **0**101, 7 = **0**111, 9 = **1**001, 11 = **1**011)

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 1 | 0 | 1 | 0 |
| 1 | 1 | x | x | x |

$Y_3 = Q_1Q_0 + \overline{Q_1}\,\overline{Q_0} = \overline{Q_1 \oplus Q_0}$ (XNOR)

**Y2** (13 = 1**1**01, 5 = 0**1**01, 7 = 0**1**11, 9 = 1**0**01, 11 = 1**0**11)

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | x | x | x |

$Y_2 = \overline{Q_2}\,\overline{Q_1} + \overline{Q_2}\,\overline{Q_0} = \overline{Q_2}\cdot\overline{Q_1Q_0} = \overline{Q_2 + Q_1Q_0}$ (NOR z wejściem Q1·Q0)

**Y1** (13 = 11**0**1, 5 = 01**0**1, 7 = 01**1**1, 9 = 10**0**1, 11 = 10**1**1)

| Q2 \ Q1Q0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 |
| 1 | 1 | x | x | x |

$Y_1 = Q_2 + Q_1\overline{Q_0}$

**Y0** – wszystkie liczby z grafu są nieparzyste, więc $Y_0 = 1$ (stała, jak w przykładowym modelu z instrukcji).

### Sprawdzenie stanów nieużywanych (samostartowość)

Podstawiamy stany 101, 110, 111 do funkcji wzbudzeń:

| Stan | J2K2 | J1K1 | J0K0 | Następny stan |
|---|---|---|---|---|
| 101 | 0 1 → 0 | 1 1 → zmiana: 1 | 0 1 → 0 | **010** (= 7) |
| 110 | 0 1 → 0 | 0 0 → bez zmian: 1 | 0 1 → 0 | **010** (= 7) |
| 111 | 1 1 → zmiana: 0 | 1 1 → zmiana: 0 | 0 1 → 0 | **000** (= 13) |

Z każdego stanu nieużywanego licznik w jednym takcie wraca do cyklu, więc jest **samostartujący**.

### 8. Realizacja w Simulinku

![Schemat](schematy/model.png)

- Przerzutniki: `Simulink Extras / Flip Flops / J-K Flip-Flop` (stan początkowy Q = 0, czyli start od 13). Reagują na **zbocze opadające** zegara.
- Zegar: Pulse Generator 1 Hz, wypełnienie 50 %, zamieniony na `boolean`. Stałe 1 mają `Output data type = boolean`, jak każe instrukcja.
- Wszystkie trzy przerzutniki mają wspólny zegar, bo licznik jest synchroniczny.
- Wzbudzenia: J0 ← $\overline{Q}$ z JK2, K0 = 1; J1 = K1 ← Q0; J2 ← AND(Q1, Q0), K2 = 1.
- Wyjścia: XNOR (Y3), AND + NOR (Y2), AND z $\overline{Q_0}$ + OR (Y1), stała 1 (Y0). Bity idą do bloków Display, a przez wagi 8-4-2-1 do Display z liczbą dziesiętną.

### Wyniki symulacji

![Przebiegi](schematy/przebiegi.png)

Pełna tabela takt po takcie jest w `wyniki_symulacji.md`. Ciąg wyjść z symulacji: **13, 5, 7, 9, 11, 13, 5, 7, 9, 11, 13, 5**, czyli zgodny z grafem.

## Wnioski

- Licznik o 5 stanach wymaga 3 przerzutników. Trzy niewykorzystane kombinacje (101, 110, 111) jako „x” w siatkach Karnaugha znacznie upraszczają funkcje wzbudzeń: potrzebna jest jedna bramka AND i dwie stałe.
- Kody stanów z grafu (000…100) tworzą zwykły licznik modulo 5. Za liczby 13, 5, 7, 9, 11 odpowiada wyłącznie układ wyjściowy. Projekt rozdziela się więc na dwie niezależne części: licznik i dekoder wyjść.
- Licznik jest samostartujący: po zakłóceniu, które wprowadzi stan spoza cyklu, wraca do cyklu w jednym takcie.
- Wszystkie przerzutniki przełączają się jednocześnie na tym samym zboczu zegara. Inaczej niż w liczniku asynchronicznym nie powstają krótkie stany pośrednie, więc wyjścia można bezpiecznie podłączyć do dalszej logiki.
- Symulacja w Simulinku potwierdziła poprawność projektu: ciąg stanów jest zgodny z grafem.
