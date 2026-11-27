# Przykład 1 – minimalny serwer Modbus TCP (modyfikacja 1: HR0 = 1500)
from pymodbus.datastore import (
    ModbusDeviceContext,
    ModbusSequentialDataBlock,
    ModbusServerContext,
)
from pymodbus.server import StartTcpServer

ip = "127.0.0.1"
port = 5020          # modyfikacja 2: zmiana na 5030 bez zmiany klienta -> klient się nie połączy

# Jedno urządzenie Modbus, HR0 ma wartość początkową 1500 (w instrukcji 1200).
device = ModbusDeviceContext(
    co=ModbusSequentialDataBlock(1, [False] * 20),
    di=ModbusSequentialDataBlock(1, [False] * 20),
    hr=ModbusSequentialDataBlock(1, [1500] + [0] * 19),
    ir=ModbusSequentialDataBlock(1, [0] * 20),
)

# Urządzenie dostępne pod device_id = 1.
context = ModbusServerContext(devices={1: device}, single=False)

print(f"Serwer Modbus TCP: {ip}:{port}")
StartTcpServer(context=context, address=(ip, port))
