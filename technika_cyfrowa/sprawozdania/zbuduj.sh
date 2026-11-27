#!/bin/sh
# Buduje sprawozdania (.docx i .pdf) z plików ODPOWIEDZI.md. Uruchamiać z folderu technika_cyfrowa.
set -e
K="python3 ../inne/md_do_sprawozdania.py"
P="Technika cyfrowa – laboratorium"
$K ODPOWIEDZI_zad3_zad4.md sprawozdania Sprawozdanie_zad3_zad4_algebra_Boolea --pomin "Pliki" "Jak działa model" \
   --zamien "Wnioski (propozycje do sprawozdania)" "Wnioski" \
   --tytul "Analiza i projektowanie układów logicznych z wykorzystaniem algebry Boole'a (zadania 3 i 4)" --przedmiot "$P"
$K cw04_licznik_asynchroniczny/ODPOWIEDZI.md sprawozdania Sprawozdanie_cw04_licznik_asynchroniczny --pomin "Pliki" \
   --tytul "Ćw. 4 – Licznik asynchroniczny modulo 8" --przedmiot "$P"
$K cw05_licznik_synchroniczny/ODPOWIEDZI.md sprawozdania Sprawozdanie_cw05_licznik_synchroniczny --pomin "Pliki" \
   --tytul "Ćw. 5 – Licznik synchroniczny z przerzutników JK" --przedmiot "$P"
$K cw06_uklad_555/ODPOWIEDZI.md sprawozdania Sprawozdanie_cw06_uklad_555 --pomin "Pliki" \
   --tytul "Ćw. 6 – Badanie układu czasowego 555" --przedmiot "$P"
