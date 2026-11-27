# Wyniki symulacji – licznik synchroniczny JK (13 → 5 → 7 → 9 → 11)

Model `Licznik_sync_JK.slx`, zegar 1 Hz, przerzutniki przełączają się na zboczu opadającym (t = 1, 2, 3, … s).

| Takt | t [s] | Q2 | Q1 | Q0 | Y3 | Y2 | Y1 | Y0 | Y (dziesiętnie) |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0.25 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 13 |
| 1 | 1.25 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 5 |
| 2 | 2.25 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 7 |
| 3 | 3.25 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 9 |
| 4 | 4.25 | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 11 |
| 5 | 5.25 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 13 |
| 6 | 6.25 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 5 |
| 7 | 7.25 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 7 |
| 8 | 8.25 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 9 |
| 9 | 9.25 | 1 | 0 | 0 | 1 | 0 | 1 | 1 | 11 |
| 10 | 10.25 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 13 |
| 11 | 11.25 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 5 |

**Wynik kontroli: ciąg wyjść 13, 5, 7, 9, 11, 13, … zgodny z grafem**

## Stany nieużywane (obliczone z funkcji wzbudzeń)

| Stan początkowy | Kolejne stany |
|---|---|
| 101 (5) | 101 → 010 |
| 110 (6) | 110 → 010 |
| 111 (7) | 111 → 000 |

Każdy stan nieużywany przechodzi w jednym takcie do stanu z cyklu – licznik jest samostartujący.
