# Zadanie 8 – kilku klientów jednocześnie korzysta z jednego serwera
#
#   python zad8_klienci.py monitor     – co 1 s wyświetla temperaturę
#   python zad8_klienci.py predkosc    – co 2 s zapisuje inną prędkość
#   python zad8_klienci.py silnik      – co 3 s przełącza START/STOP
#   python zad8_klienci.py wyscig      – dwóch klientów zapisuje HR0 prawie jednocześnie
import sys
import threading
import time

from pymodbus.client import ModbusTcpClient

SERVER_IP = "127.0.0.1"
rola = sys.argv[1] if len(sys.argv) > 1 else "monitor"


def nowy_klient():
    c = ModbusTcpClient(SERVER_IP, port=5020)
    if not c.connect():
        raise SystemExit("Nie udało się połączyć z serwerem.")
    return c


if rola == "monitor":
    c = nowy_klient()
    while True:
        hr = c.read_holding_registers(address=0, count=3, device_id=1)
        co = c.read_coils(address=0, count=1, device_id=1)
        print(time.strftime("%H:%M:%S"), f"TEMP={hr.registers[2]}  SPEED={hr.registers[0]}",
              "START" if co.bits[0] else "STOP")
        time.sleep(1)

elif rola == "predkosc":
    c = nowy_klient()
    for v in [300, 400, 500, 250] * 100:
        c.write_register(address=0, value=v, device_id=1)
        print(time.strftime("%H:%M:%S"), "zapisano SPEED =", v)
        time.sleep(2)

elif rola == "silnik":
    c = nowy_klient()
    stan = True
    while True:
        c.write_coil(address=0, value=stan, device_id=1)
        print(time.strftime("%H:%M:%S"), "silnik", "START" if stan else "STOP")
        stan = not stan
        time.sleep(3)

elif rola == "wyscig":
    # Dwóch operatorów zapisuje różne prędkości w tej samej chwili, 20 razy.
    wyniki = {}
    for proba in range(20):
        start = threading.Barrier(2)

        def operator(wartosc):
            c = nowy_klient()
            start.wait()                                  # oba zapisy startują razem
            c.write_register(address=0, value=wartosc, device_id=1)
            c.close()

        w = [threading.Thread(target=operator, args=(v,)) for v in (111, 999)]
        for t in w: t.start()
        for t in w: t.join()
        c = nowy_klient()
        koniec = c.read_holding_registers(address=0, count=1, device_id=1).registers[0]
        c.close()
        wyniki[koniec] = wyniki.get(koniec, 0) + 1
    print("Wartość HR0 po 20 próbach równoczesnego zapisu (wartość: ile razy):", wyniki)
