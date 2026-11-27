# Przykłady 2–4 – serwer napędu z kilkoma Holding Registers i Coils
#
# Mapa pamięci:
#   HR0 = prędkość silnika [obr/min]
#   HR1 = temperatura [°C]
#   HR2 = licznik produkcji [szt.]
#   HR3 = ciśnienie [kPa]            (modyfikacja 3)
#   Coil 0 = silnik START/STOP       (modyfikacja 5: wartość początkowa True)
#   Coil 1 = alarm
#   Coil 2 = tryb automatyczny       (modyfikacja 6)
import sys

from pymodbus.datastore import (
    ModbusDeviceContext,
    ModbusSequentialDataBlock,
    ModbusServerContext,
)
from pymodbus.server import StartTcpServer

ip = "127.0.0.1"
port = 5020

# Modyfikacja 4: "python server_2.py zamiana" zamienia miejscami prędkość i temperaturę.
if len(sys.argv) > 1 and sys.argv[1] == "zamiana":
    hr = [25, 1200, 100, 75]
else:
    hr = [1200, 25, 100, 75]

device = ModbusDeviceContext(
    co=ModbusSequentialDataBlock(1, [True, False, True] + [False] * 17),
    di=ModbusSequentialDataBlock(1, [False] * 20),
    hr=ModbusSequentialDataBlock(1, hr + [0] * 16),
    ir=ModbusSequentialDataBlock(1, [0] * 20),
)
context = ModbusServerContext(devices={1: device}, single=False)

print(f"Serwer Modbus TCP: {ip}:{port}, HR0..HR3 = {hr}")
StartTcpServer(context=context, address=(ip, port))
