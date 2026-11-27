# Zadania 6–9 – serwer Modbus TCP: model przenośnika z prostą symulacją procesu
#
# Mapa urządzenia (device_id = 1):
#   HR0    -> prędkość przenośnika [mm/s]
#   HR1    -> liczba produktów [szt.]
#   HR2    -> temperatura silnika [°C]
#   Coil 0 -> START/STOP
#   Coil 1 -> alarm (temperatura > 70 °C)
#
# Uruchomienie:  python przenosnik_serwer.py            (localhost)
#                python przenosnik_serwer.py 0.0.0.0    (praca w parach)
#
# Symulacja procesu działa jak osobny "sterownik": co 1 s łączy się z serwerem
# zwykłym klientem Modbus, czyta stan i zapisuje nową temperaturę i licznik.
import sys
import threading
import time

from pymodbus.client import ModbusTcpClient
from pymodbus.datastore import (
    ModbusDeviceContext,
    ModbusSequentialDataBlock,
    ModbusServerContext,
)
from pymodbus.server import StartTcpServer

ip = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
port = 5020
T_OTOCZENIA = 25

device = ModbusDeviceContext(
    co=ModbusSequentialDataBlock(1, [False, False] + [False] * 18),
    di=ModbusSequentialDataBlock(1, [False] * 20),
    hr=ModbusSequentialDataBlock(1, [200, 0, T_OTOCZENIA] + [0] * 17),
    ir=ModbusSequentialDataBlock(1, [0] * 20),
)
context = ModbusServerContext(devices={1: device}, single=False)


def symulacja():
    """Pracujący silnik grzeje się tym szybciej, im większa prędkość; zatrzymany stygnie."""
    time.sleep(1)
    sim = ModbusTcpClient("127.0.0.1" if ip == "0.0.0.0" else ip, port=port)
    sim.connect()
    while True:
        time.sleep(1)
        hr = sim.read_holding_registers(address=0, count=3, device_id=1)
        co = sim.read_coils(address=0, count=1, device_id=1)
        if hr.isError() or co.isError():
            continue
        speed, products, temp = hr.registers
        if co.bits[0]:                                   # silnik pracuje
            temp += 1 + speed // 200
            products += max(1, speed // 100)
        elif temp > T_OTOCZENIA:                         # silnik stygnie
            temp -= 1
        sim.write_register(address=1, value=min(products, 65535), device_id=1)
        sim.write_register(address=2, value=temp, device_id=1)
        sim.write_coil(address=1, value=temp > 70, device_id=1)


threading.Thread(target=symulacja, daemon=True).start()
print(f"Serwer przenośnika Modbus TCP: {ip}:{port}")
StartTcpServer(context=context, address=(ip, port))
