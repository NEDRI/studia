# Zadanie 7 – cykliczny odczyt temperatury i prędkości co 1 s z zapisem do pliku CSV
#
# Uruchomienie: python zad7_logger.py [liczba_pomiarów]   (bez argumentu: do Ctrl+C)
import csv
import sys
import time
from datetime import datetime

from pymodbus.client import ModbusTcpClient

SERVER_IP = "127.0.0.1"
PLIK = "pomiary.csv"
ile = int(sys.argv[1]) if len(sys.argv) > 1 else None

client = ModbusTcpClient(SERVER_IP, port=5020)
if not client.connect():
    raise SystemExit("Nie udało się połączyć z serwerem.")

with open(PLIK, "w", newline="", encoding="utf-8") as f:
    zapis = csv.writer(f)
    zapis.writerow(["czas", "temperatura_C", "predkosc_mm_s"])
    n = 0
    try:
        while ile is None or n < ile:
            hr = client.read_holding_registers(address=0, count=3, device_id=1)
            czas = datetime.now().strftime("%H:%M:%S")
            if hr.isError():
                print(czas, "  błąd odczytu:", hr)
            else:
                speed, _, temp = hr.registers
                print(f"{czas}   TEMP={temp}   SPEED={speed}")
                zapis.writerow([czas, temp, speed])
                f.flush()
            n += 1
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nZakończono pomiary")

client.close()
print("Dane zapisane w", PLIK)
