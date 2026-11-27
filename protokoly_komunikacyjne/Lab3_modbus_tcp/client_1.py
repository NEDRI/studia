# Przykład 1 – minimalny klient Modbus TCP
from pymodbus.client import ModbusTcpClient

PORT = 5020          # po zmianie portu serwera na 5030 trzeba poprawić także tutaj

client = ModbusTcpClient("127.0.0.1", port=PORT)

if client.connect():
    result = client.read_holding_registers(address=0, count=1, device_id=1)

    if not result.isError():
        print("HR0 =", result.registers[0])
    else:
        print("Błąd odczytu:", result)

    client.close()
else:
    print("Nie udało się połączyć z serwerem.")
