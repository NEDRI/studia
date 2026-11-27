# Zadanie 6 – klient modelu przenośnika: odczyt wszystkich wartości, zmiana prędkości i START/STOP
from pymodbus.client import ModbusTcpClient

SERVER_IP = "127.0.0.1"       # przy pracy w parach: IP komputera z serwerem
DEV = 1


def pokaz_stan(client):
    hr = client.read_holding_registers(address=0, count=3, device_id=DEV)
    co = client.read_coils(address=0, count=2, device_id=DEV)
    if hr.isError() or co.isError():
        print("Błąd odczytu:", hr if hr.isError() else co)
        return
    speed, products, temp = hr.registers
    motor, alarm = co.bits[:2]
    print("-" * 36)
    print(f"Prędkość przenośnika : {speed} mm/s")
    print(f"Liczba produktów     : {products} szt.")
    print(f"Temperatura silnika  : {temp} °C")
    print(f"Silnik               : {'START' if motor else 'STOP'}")
    print(f"Alarm                : {'TAK' if alarm else 'nie'}")
    print("-" * 36)


client = ModbusTcpClient(SERVER_IP, port=5020)
if not client.connect():
    raise SystemExit("Nie udało się połączyć z serwerem.")

pokaz_stan(client)

tekst = input("Nowa prędkość [mm/s] (Enter = bez zmian): ").strip()
if tekst:
    if tekst.isdigit() and int(tekst) <= 65535:
        client.write_register(address=0, value=int(tekst), device_id=DEV)
    else:
        print("Niepoprawna prędkość – pomijam.")

tekst = input("Silnik: s = START, p = STOP (Enter = bez zmian): ").strip().lower()
if tekst in ("s", "p"):
    client.write_coil(address=0, value=(tekst == "s"), device_id=DEV)

print("Stan po zmianach:")
pokaz_stan(client)
client.close()
