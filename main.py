# main.py

import json
import time
from datetime import datetime

from modbus_client import DRSModbusClient
from drs_parser import DRSParser
from ui import print_dashboard

# Адреса регистров
REG_VIN   = 0x0050
REG_VOUT  = 0x0060
REG_IOUT  = 0x0061
REG_TEMP  = 0x0062
REG_FAULT = 0x0040
REG_VBAT  = 0x00D3
REG_IBAT  = 0x00D4

# Имя JSON-файла для сохранения текущего состояния
DRS_JSON_FILE = "drs_data.json"

def save_json(data, filename):
    """Сохраняет словарь data в JSON-файл."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Ошибка сохранения JSON: {e}")

def main():
    client = DRSModbusClient()
    parser = DRSParser()

    try:
        print("Connecting to DRS via Modbus TCP...")
        client.connect()
        print("Connected successfully.\n")
        time.sleep(0.5)

        while True:
            # Чтение аналоговых регистров (FC 04)
            vin_raw   = client.read_input_registers(REG_VIN, 1)
            vout_raw  = client.read_input_registers(REG_VOUT, 1)
            iout_raw  = client.read_input_registers(REG_IOUT, 1)
            temp_raw  = client.read_input_registers(REG_TEMP, 1)
            vbat_raw  = client.read_input_registers(REG_VBAT, 1)
            ibat_raw  = client.read_input_registers(REG_IBAT, 1)

            # Чтение статусного регистра (FC 03)
            fault_raw = client.read_holding_registers(REG_FAULT, 1)

            # Парсинг с защитой от None
            vin   = parser.parse_value(vin_raw[0], 'VIN')   if vin_raw   else 0.0
            vout  = parser.parse_value(vout_raw[0], 'VOUT') if vout_raw  else 0.0
            iout  = parser.parse_value(iout_raw[0], 'IOUT') if iout_raw  else 0.0
            temp  = parser.parse_value(temp_raw[0], 'TEMP') if temp_raw  else 0.0
            vbat  = parser.parse_value(vbat_raw[0], 'VBAT') if vbat_raw  else 0.0
            ibat  = parser.parse_value(ibat_raw[0], 'IBAT') if ibat_raw  else 0.0

            fault_val = fault_raw[0] if fault_raw else None
            source_data = parser.get_power_source_status(fault_val)
            faults = parser.decode_fault_status(fault_val)
            bat_state = parser.get_battery_state(ibat)

            # Формирование сводки для экрана и JSON
            data = {
                'vin':   vin,
                'vout':  vout,
                'iout':  iout,
                'vbat':  vbat,
                'ibat':  ibat,
                'temp':  temp,
                'source': source_data['source'],
                'bat_state': bat_state,
                'faults': faults
            }

            # Вывод на экран
            print_dashboard(data)

            # Добавляем временную метку и сохраняем в JSON
            data['timestamp'] = datetime.now().isoformat()
            save_json(data, DRS_JSON_FILE)

            time.sleep(2)

    except KeyboardInterrupt:
        print("\nProgram stopped by user.")
    except Exception as e:
        print(f"\nCritical error: {e}")
    finally:
        client.disconnect()
        print("Connection closed.")

if __name__ == "__main__":
    main()