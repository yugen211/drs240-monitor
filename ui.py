# ui.py

import os

def clear_screen():
    """Очищает терминал."""
    os.system('clear' if os.name == 'posix' else 'cls')

def print_header():
    """Выводит заголовок панели."""
    print("=" * 50)
    print("   MEAN WELL DRS-240 MONITOR")
    print("=" * 50)

def print_dashboard(data):
    """Отображает основные параметры в структурированном виде."""
    clear_screen()
    print_header()

    print(f"\n[ POWER SOURCE ]")
    print(f"  Input Source : {data['source']}")
    print(f"  AC Voltage   : {data['vin']:.1f} V")

    print(f"\n[ OUTPUT LOAD ]")
    print(f"  DC Voltage   : {data['vout']:.2f} V")
    print(f"  DC Current   : {data['iout']:.2f} A")

    print(f"\n[ BATTERY STATUS ]")
    print(f"  Battery Volt : {data['vbat']:.2f} V")
    print(f"  Battery Curr : {data['ibat']:+.2f} A")
    print(f"  State        : {data['bat_state']}")

    print(f"\n[ SYSTEM INFO ]")
    print(f"  Temperature  : {data['temp']:.1f} °C")

    print(f"\n[ FAULT STATUS ]")
    if "OK" in data['faults']:
        print(f"  Status       : NORMAL")
    else:
        for err in data['faults']:
            print(f"  WARNING      : {err}")

    print("\n" + "-" * 50)
    print(" Press Ctrl+C to exit")