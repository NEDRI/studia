#!/bin/sh
# Buduje sprawozdanie L3 (.docx i .pdf) z Markdowna. Uruchamiać z folderu protokoly_komunikacyjne.
# Sprawozdanie L1–L2 (.odt) jest edytowane ręcznie w LibreOffice.
set -e
python3 ../inne/md_do_sprawozdania.py Lab3_modbus_tcp/sprawozdanie.md sprawozdania Sprawozdanie_L3_Modbus_TCP \
   --tytul "L3 – Modbus TCP" --przedmiot "Przemysłowe urządzenia i protokoły komunikacyjne – laboratorium"
