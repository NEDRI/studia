# Zadanie 9 – prosty panel operatorski (menu w pętli)
from pymodbus.client import ModbusTcpClient

SERVER_IP = "127.0.0.1"
DEV = 1
T_ALARM = 70          # komunikat ALARM
T_STOP = 80           # automatyczne zatrzymanie silnika (dla chętnych)

MENU = """
1 - Odczytaj stan urządzenia
2 - Ustaw prędkość
3 - Uruchom silnik
4 - Zatrzymaj silnik
5 - Odczytaj temperaturę
0 - Zakończ"""


def czytaj(client):
    """Zwraca (prędkość, produkty, temperatura, silnik, alarm) albo None przy błędzie."""
    hr = client.read_holding_registers(address=0, count=3, device_id=DEV)
    co = client.read_coils(address=0, count=2, device_id=DEV)
    if hr.isError() or co.isError():
        print("Błąd odczytu z urządzenia.")
        return None
    return (*hr.registers, *co.bits[:2])


def kontrola_temperatury(client, temp):
    if temp > T_STOP:
        client.write_coil(address=0, value=False, device_id=DEV)
        silnik = client.read_coils(address=0, count=1, device_id=DEV).bits[0]
        print(f"!!! ALARM: {temp} °C > {T_STOP} °C – silnik zatrzymany automatycznie "
              f"(odczyt: {'START' if silnik else 'STOP'})")
    elif temp > T_ALARM:
        print(f"!!! ALARM: temperatura {temp} °C przekracza {T_ALARM} °C")


client = ModbusTcpClient(SERVER_IP, port=5020)
if not client.connect():
    raise SystemExit("Nie udało się połączyć z serwerem.")

while True:
    print(MENU)
    wybor = input("Wybór: ").strip()

    try:
        if wybor == "0":
            break

        elif wybor == "1":
            stan = czytaj(client)
            if stan:
                speed, products, temp, motor, alarm = stan
                print(f"Prędkość {speed} mm/s | produkty {products} szt. | temperatura {temp} °C | "
                      f"silnik {'START' if motor else 'STOP'} | alarm {'TAK' if alarm else 'nie'}")
                kontrola_temperatury(client, temp)

        elif wybor == "2":
            tekst = input("Nowa prędkość [mm/s]: ").strip()
            if not tekst.isdigit() or int(tekst) > 65535:
                print("Prędkość musi być liczbą całkowitą 0–65535.")
                continue
            client.write_register(address=0, value=int(tekst), device_id=DEV)
            potw = client.read_holding_registers(address=0, count=1, device_id=DEV).registers[0]
            print("Potwierdzenie odczytem: prędkość =", potw, "mm/s")

        elif wybor in ("3", "4"):
            client.write_coil(address=0, value=(wybor == "3"), device_id=DEV)
            potw = client.read_coils(address=0, count=1, device_id=DEV).bits[0]
            print("Potwierdzenie odczytem: silnik", "START" if potw else "STOP")

        elif wybor == "5":
            temp = client.read_holding_registers(address=2, count=1, device_id=DEV).registers[0]
            print("Temperatura silnika:", temp, "°C")
            kontrola_temperatury(client, temp)

        else:
            print("Niepoprawna opcja – wybierz 0–5.")

    except Exception as error:          # np. utrata połączenia – panel działa dalej
        print("Błąd komunikacji:", error)
        client.connect()

client.close()
print("Koniec pracy panelu.")
