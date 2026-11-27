# Sprawozdanie L3 – Modbus TCP

## Cel ćwiczenia

Celem ćwiczenia było uruchomienie komunikacji Modbus TCP w Pythonie (PyModbus 3.16.2), poznanie czterech obszarów danych Modbus (Coils, Discrete Inputs, Holding Registers, Input Registers) oraz zbudowanie własnego modelu urządzenia – przenośnika – z klientem do odczytu, zapisu, cyklicznego logowania i sterowania z panelu operatorskiego.

Wszystkie programy uruchomiono na localhost (127.0.0.1, port 5020), co instrukcja dopuszcza przy blokowaniu ruchu w sieci. Do pracy w parach serwer przenośnika przyjmuje adres `0.0.0.0` jako argument, a w klientach wystarczy zmienić `SERVER_IP`.

## Przykład 1 – minimalny serwer i klient

Serwer udostępnia jedno urządzenie (`device_id = 1`) z blokami danych po 20 elementów. Klient czyta jeden rejestr HR0.

```python
# server_1.py (fragment)
device = ModbusDeviceContext(
    co=ModbusSequentialDataBlock(1, [False] * 20),
    di=ModbusSequentialDataBlock(1, [False] * 20),
    hr=ModbusSequentialDataBlock(1, [1500] + [0] * 19),   # modyfikacja 1: 1200 -> 1500
    ir=ModbusSequentialDataBlock(1, [0] * 20),
)
context = ModbusServerContext(devices={1: device}, single=False)
StartTcpServer(context=context, address=("127.0.0.1", 5020))

# client_1.py (fragment)
client = ModbusTcpClient("127.0.0.1", port=5020)
if client.connect():
    result = client.read_holding_registers(address=0, count=1, device_id=1)
    if not result.isError():
        print("HR0 =", result.registers[0])
```

| Sytuacja | Wynik klienta |
|---|---|
| Serwer z HR0 = 1200 (wersja z instrukcji) | `HR0 = 1200` |
| Modyfikacja 1: HR0 = 1500 | `HR0 = 1500` |
| Klient bez uruchomionego serwera | `Nie udało się połączyć z serwerem.` |
| Modyfikacja 2: serwer na porcie 5030, klient na 5020 | `Connection to (127.0.0.1, 5020) failed: [Errno 111] Connection refused` |
| Klient poprawiony na port 5030 | `HR0 = 1500` |

Bez serwera `client.connect()` zwraca `False`, więc program kończy się komunikatem zamiast wyjątkiem. Po zmianie portu w samym serwerze klient łączy się z portem, na którym nikt nie nasłuchuje – system odrzuca połączenie (tak samo jak w TCP z Lab2). Adres IP wskazuje komputer, a dopiero port wskazuje usługę Modbus.

## Przykład 2 – kilka Holding Registers

Mapa pamięci: HR0 = prędkość [obr/min], HR1 = temperatura [°C], HR2 = licznik [szt.], HR3 = ciśnienie [kPa] (modyfikacja 3).

```python
# serwer
hr=ModbusSequentialDataBlock(1, [1200, 25, 100, 75] + [0] * 16)

# klient
result = client.read_holding_registers(address=0, count=4, device_id=1)
if not result.isError():
    speed, temperature, counter, pressure = result.registers
    print("Prędkość:", speed, "obr/min")
    print("Temperatura:", temperature, "°C")
    print("Licznik:", counter, "szt.")
    print("Ciśnienie:", pressure, "kPa")
```

| Wariant serwera | Odczyt klienta |
|---|---|
| Mapa poprawna `[1200, 25, 100, 75]` | Prędkość: 1200 obr/min, Temperatura: 25 °C, Licznik: 100 szt., Ciśnienie: 75 kPa |
| Modyfikacja 4: zamienione HR0 i HR1 `[25, 1200, 100, 75]` | Prędkość: 25 obr/min, Temperatura: 1200 °C, Licznik: 100 szt., Ciśnienie: 75 kPa |

Po zamianie transmisja jest poprawna – klient dostaje dokładnie te liczby, które są w rejestrach. Wynik jest jednak logicznie błędny, bo Modbus przesyła tylko numery rejestrów i 16-bitowe liczby, a ich znaczenie wynika z mapy pamięci. Jeżeli serwer i klient używają innej mapy, temperatura 1200 °C jest „poprawną” odpowiedzią na złe pytanie. Dlatego mapa pamięci musi być opisana w dokumentacji urządzenia i zgodna po obu stronach.

## Przykład 3 – rejestry i Coils

Dodano dane binarne: Coil 0 = silnik START/STOP, Coil 1 = alarm, Coil 2 = tryb automatyczny (modyfikacja 6). W modyfikacji 5 Coil 0 ustawiono po stronie serwera na `True`.

```python
# serwer
co=ModbusSequentialDataBlock(1, [True, False, True] + [False] * 17)

# klient
result_coils = client.read_coils(address=0, count=3, device_id=1)
if not result_coils.isError():
    motor, alarm, auto = result_coils.bits[:3]
    print("Silnik:", "ON" if motor else "OFF")
    print("Alarm:", "ON" if alarm else "OFF")
    print("Tryb:", "AUTOMATYCZNY" if auto else "RĘCZNY")
```

Wynik: `Silnik: ON`, `Alarm: OFF`, `Tryb: AUTOMATYCZNY`. Cewki odczytuje się z `result.bits`, a nie z `result.registers`. Odczyt zwraca bity w paczkach po 8, dlatego bierzemy tylko pierwsze trzy elementy.

## Przykład 4 – zapis danych przez klienta

Klient zapisuje nową prędkość do HR0 i uruchamia silnik (Coil 0 = True). W modyfikacji 7 prędkość podaje użytkownik przez `input()`. Program sprawdza, czy to liczba całkowita z zakresu rejestru (0–65535), i potwierdza zapis ponownym odczytem.

```python
try:
    new_speed = int(input("Podaj nową prędkość [obr/min]: "))
except ValueError:
    new_speed = None
    print("To nie jest liczba całkowita – pomijam zapis prędkości.")

if new_speed is not None and 0 <= new_speed <= 65535:
    write_result = client.write_register(address=0, value=new_speed, device_id=1)

coil_result = client.write_coil(address=0, value=True, device_id=1)
check = client.read_holding_registers(address=0, count=1, device_id=1)
```

| Wejście użytkownika | Wynik |
|---|---|
| `1500` | `Zapis HR0: OK`, `Zapis Coil 0 (START): OK`, `Po zapisie: HR0 = 1500 , silnik = ON` |
| `abc` | `To nie jest liczba całkowita – pomijam zapis prędkości.` – program działa dalej |

Rejestr Holding Register ma 16 bitów bez znaku, więc nie da się w nim zapisać liczby ujemnej ani większej niż 65535 bez dodatkowego kodowania.

## Zadanie 6 – model przenośnika

Serwer `przenosnik_serwer.py` udostępnia mapę z instrukcji. Dodatkowo działa w nim prosta symulacja procesu: co 1 s osobny klient Modbus (jak sterownik w obiekcie) czyta stan i zapisuje nową temperaturę, liczbę produktów i alarm.

| Adres | Znaczenie | Wartość początkowa |
|---|---|---|
| HR0 | prędkość przenośnika [mm/s] | 200 |
| HR1 | liczba produktów [szt.] | 0 |
| HR2 | temperatura silnika [°C] | 25 |
| Coil 0 | START/STOP | STOP |
| Coil 1 | alarm (temperatura > 70 °C) | nie |

Symulacja: gdy silnik pracuje, temperatura rośnie co sekundę o 1 + prędkość/200 °C, a licznik o prędkość/100 sztuk. Po zatrzymaniu silnik stygnie o 1 °C/s do 25 °C.

```python
def symulacja():
    sim = ModbusTcpClient("127.0.0.1", port=5020)
    sim.connect()
    while True:
        time.sleep(1)
        hr = sim.read_holding_registers(address=0, count=3, device_id=1)
        co = sim.read_coils(address=0, count=1, device_id=1)
        speed, products, temp = hr.registers
        if co.bits[0]:                       # silnik pracuje
            temp += 1 + speed // 200
            products += max(1, speed // 100)
        elif temp > T_OTOCZENIA:             # silnik stygnie
            temp -= 1
        sim.write_register(address=1, value=min(products, 65535), device_id=1)
        sim.write_register(address=2, value=temp, device_id=1)
        sim.write_coil(address=1, value=temp > 70, device_id=1)
```

Klient `zad6_klient.py` czyta wszystkie wartości jednym żądaniem na obszar, pyta o nową prędkość i START/STOP, a potem pokazuje stan po zmianach. Wynik dla wejścia `400` i `s`:

```
------------------------------------
Prędkość przenośnika : 200 mm/s
Liczba produktów     : 0 szt.
Temperatura silnika  : 25 °C
Silnik               : STOP
Alarm                : nie
------------------------------------
Nowa prędkość [mm/s] (Enter = bez zmian): 400
Silnik: s = START, p = STOP (Enter = bez zmian): s
Stan po zmianach:
Prędkość przenośnika : 400 mm/s
Silnik               : START
```

## Zadanie 7 – cykliczny odczyt i logowanie

Klient `zad7_logger.py` co 1 s czyta HR0 i HR2, wypisuje czas pomiaru i dopisuje wiersz do pliku `pomiary.csv` (moduł `csv`, wariant dla chętnych).

```python
with open("pomiary.csv", "w", newline="", encoding="utf-8") as f:
    zapis = csv.writer(f)
    zapis.writerow(["czas", "temperatura_C", "predkosc_mm_s"])
    while True:
        hr = client.read_holding_registers(address=0, count=3, device_id=1)
        czas = datetime.now().strftime("%H:%M:%S")
        if not hr.isError():
            speed, _, temp = hr.registers
            print(f"{czas}   TEMP={temp}   SPEED={speed}")
            zapis.writerow([czas, temp, speed])
            f.flush()
        time.sleep(1)
```

Wynik przy pracującym silniku i prędkości 400 mm/s (wydruk i zawartość pliku CSV są takie same):

| czas | temperatura [°C] | prędkość [mm/s] |
|---|---|---|
| 12:20:46 | 25 | 400 |
| 12:20:47 | 28 | 400 |
| 12:20:48 | 31 | 400 |
| 12:20:49 | 34 | 400 |
| 12:20:50 | 37 | 400 |
| 12:20:51 | 40 | 400 |

Temperatura rośnie o 3 °C na sekundę, zgodnie z symulacją (1 + 400/200). `f.flush()` po każdym wierszu sprawia, że dane są w pliku nawet po przerwaniu programu klawiszami Ctrl+C.

## Zadanie 8 – wielu klientów

Jeden serwer przenośnika i trzech klientów uruchomionych jednocześnie (`zad8_klienci.py`): monitor co 1 s czyta temperaturę, drugi klient co 2 s zapisuje inną prędkość, trzeci co 3 s przełącza silnik.

| czas | monitor | zapis prędkości | sterowanie silnikiem |
|---|---|---|---|
| 12:20:52 | TEMP=43, SPEED=999, START | SPEED = 300 | START |
| 12:20:53 | TEMP=45, SPEED=300, START | | |
| 12:20:54 | TEMP=47, SPEED=400, START | SPEED = 400 | |
| 12:20:55 | TEMP=50, SPEED=400, STOP | | STOP |
| 12:20:56 | TEMP=49, SPEED=500, STOP | SPEED = 500 | |
| 12:20:57 | TEMP=48, SPEED=500, STOP | | |
| 12:20:58 | TEMP=47, SPEED=250, START | SPEED = 250 | START |

**Czy wszyscy klienci widzą tę samą pamięć?** Tak. Monitor po sekundzie widzi każdą prędkość zapisaną przez drugiego klienta i każdą zmianę silnika zrobioną przez trzeciego. Temperatura rośnie, gdy silnik pracuje, i spada po STOP. Serwer ma jeden obraz pamięci urządzenia, wspólny dla wszystkich połączeń.

**Dwa zapisy prawie jednocześnie.** Dwóch klientów zapisywało do HR0 wartości 111 i 999 w tej samej chwili (start obu wątków synchronizowany barierą), 20 razy. Po zapisie HR0 wynosiło 999 w 16 próbach i 111 w 4 próbach. Zostaje wartość z żądania, które dotarło do serwera później. Modbus nie ma blokad ani wykrywania konfliktów, więc wynik zależy od przypadkowej kolejności i drugi operator nawet nie wie, że jego nastawa została nadpisana.

**Jak ograniczyć ryzyko konfliktów:**

- jedno źródło nastaw: zapisuje tylko jeden klient (np. SCADA), pozostałe tylko czytają,
- tryb lokalny/zdalny albo flaga „kto steruje” w osobnej cewce lub rejestrze, sprawdzana przed zapisem,
- potwierdzanie każdego zapisu odczytem (jak w zadaniu 9),
- logika bezpieczeństwa (np. zatrzymanie przy przegrzaniu) w samym sterowniku, a nie w klientach.

## Zadanie 9 – panel operatorski

Klient `zad9_panel.py` działa w pętli z menu 0–5. Po każdym zapisie potwierdza wartość ponownym odczytem. Niepoprawny wybór albo zła liczba nie kończą programu, a błąd komunikacji jest przechwytywany i panel łączy się ponownie. Powyżej 70 °C wyświetla ALARM, a powyżej 80 °C (wariant dla chętnych) sam zatrzymuje silnik zapisem `False` do Coil 0.

```python
def kontrola_temperatury(client, temp):
    if temp > T_STOP:                    # 80 °C
        client.write_coil(address=0, value=False, device_id=DEV)
        silnik = client.read_coils(address=0, count=1, device_id=DEV).bits[0]
        print(f"!!! ALARM: {temp} °C > {T_STOP} °C – silnik zatrzymany automatycznie "
              f"(odczyt: {'START' if silnik else 'STOP'})")
    elif temp > T_ALARM:                 # 70 °C
        print(f"!!! ALARM: temperatura {temp} °C przekracza {T_ALARM} °C")

while True:
    print(MENU)
    wybor = input("Wybór: ").strip()
    if wybor == "0":
        break
    elif wybor == "2":
        tekst = input("Nowa prędkość [mm/s]: ").strip()
        if not tekst.isdigit() or int(tekst) > 65535:
            print("Prędkość musi być liczbą całkowitą 0–65535.")
            continue
        client.write_register(address=0, value=int(tekst), device_id=DEV)
        potw = client.read_holding_registers(address=0, count=1, device_id=DEV).registers[0]
        print("Potwierdzenie odczytem: prędkość =", potw, "mm/s")
    # ... opcje 1, 3, 4, 5 analogicznie
    else:
        print("Niepoprawna opcja – wybierz 0–5.")
```

Przebieg testu (operator wybierał kolejno 1, 7, 2 z wartością `abc`, 2 z wartością `1000`, 3, po 9 s opcję 5, po kolejnych 3 s opcję 1 i 0):

```
Wybór: 1  -> Prędkość 200 mm/s | produkty 0 szt. | temperatura 25 °C | silnik STOP | alarm nie
Wybór: 7  -> Niepoprawna opcja – wybierz 0–5.
Wybór: 2  -> Nowa prędkość [mm/s]: abc -> Prędkość musi być liczbą całkowitą 0–65535.
Wybór: 2  -> Nowa prędkość [mm/s]: 1000 -> Potwierdzenie odczytem: prędkość = 1000 mm/s
Wybór: 3  -> Potwierdzenie odczytem: silnik START
Wybór: 5  -> Temperatura silnika: 73 °C
             !!! ALARM: temperatura 73 °C przekracza 70 °C
Wybór: 1  -> Prędkość 1000 mm/s | produkty 110 szt. | temperatura 91 °C | silnik START | alarm TAK
             !!! ALARM: 91 °C > 80 °C – silnik zatrzymany automatycznie (odczyt: STOP)
Wybór: 0  -> Koniec pracy panelu.
```

Przy prędkości 1000 mm/s temperatura rośnie o 6 °C/s, więc po kilkunastu sekundach przekroczyła oba progi. Panel sprawdza temperaturę tylko wtedy, gdy operator ją odczyta, dlatego zatrzymanie nastąpiło przy 91 °C, a nie dokładnie przy 80 °C. W prawdziwej instalacji takie zabezpieczenie powinno działać cyklicznie w sterowniku, niezależnie od panelu.

## Wnioski

- Modbus TCP korzysta z tego samego transportu TCP co programy z Lab2, ale dodaje uzgodniony model danych: cztery obszary pamięci, numery adresów i funkcje odczytu i zapisu. Znaczenie adresów nadaje dopiero mapa pamięci, co pokazała zamiana HR0 i HR1 – transmisja była poprawna, a wynik bezsensowny.
- Klient musi znać trzy rzeczy: IP i port serwera, `device_id` urządzenia oraz mapę rejestrów. Błąd w pierwszej daje brak połączenia, a błąd w mapie daje „poprawne” liczby o złym znaczeniu.
- Wszyscy klienci widzą tę samą pamięć urządzenia, ale protokół nie chroni przed konfliktami zapisu: przy równoczesnych zapisach zostaje wartość, która przyszła później. O tym, kto steruje, trzeba zdecydować w projekcie systemu.
- Każdą wartość przed użyciem trzeba sprawdzić (`isError()`), a zapis potwierdzić ponownym odczytem. Rejestr ma 16 bitów bez znaku, więc dane wejściowe trzeba ograniczać do zakresu 0–65535.
