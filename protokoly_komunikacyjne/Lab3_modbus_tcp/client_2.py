# Przykłady 2–4 – odczyt rejestrów i cewek oraz zapis przez klienta
from pymodbus.client import ModbusTcpClient

client = ModbusTcpClient("127.0.0.1", port=5020)
if not client.connect():
    raise SystemExit("Nie udało się połączyć z serwerem.")

# --- Przykład 2: kilka Holding Registers (z modyfikacją 3: HR3 = ciśnienie)
result = client.read_holding_registers(address=0, count=4, device_id=1)
if not result.isError():
    speed, temperature, counter, pressure = result.registers
    print("Prędkość:", speed, "obr/min")
    print("Temperatura:", temperature, "°C")
    print("Licznik:", counter, "szt.")
    print("Ciśnienie:", pressure, "kPa")
else:
    print("Błąd odczytu rejestrów:", result)

# --- Przykład 3: Coils (z modyfikacją 6: Coil 2 = tryb automatyczny)
result_coils = client.read_coils(address=0, count=3, device_id=1)
if not result_coils.isError():
    motor, alarm, auto = result_coils.bits[:3]
    print("Silnik:", "ON" if motor else "OFF")
    print("Alarm:", "ON" if alarm else "OFF")
    print("Tryb:", "AUTOMATYCZNY" if auto else "RĘCZNY")
else:
    print("Błąd odczytu cewek:", result_coils)

# --- Przykład 4: zapis (z modyfikacją 7: prędkość podaje użytkownik)
try:
    new_speed = int(input("Podaj nową prędkość [obr/min]: "))
except ValueError:
    new_speed = None
    print("To nie jest liczba całkowita – pomijam zapis prędkości.")

if new_speed is not None:
    if 0 <= new_speed <= 65535:          # rejestr Modbus ma 16 bitów bez znaku
        write_result = client.write_register(address=0, value=new_speed, device_id=1)
        print("Zapis HR0:", "błąd" if write_result.isError() else "OK")
    else:
        print("Wartość poza zakresem rejestru 0–65535.")

coil_result = client.write_coil(address=0, value=True, device_id=1)
print("Zapis Coil 0 (START):", "błąd" if coil_result.isError() else "OK")

# potwierdzenie przez ponowny odczyt
check = client.read_holding_registers(address=0, count=1, device_id=1)
coil = client.read_coils(address=0, count=1, device_id=1)
print("Po zapisie: HR0 =", check.registers[0], ", silnik =", "ON" if coil.bits[0] else "OFF")

client.close()
