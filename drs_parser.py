# drs_parser.py

class DRSParser:
    """
    Парсер данных DRS: преобразование сырых значений в физические величины,
    декодирование статусных регистров.
    """
    FACTORS = {
        'VOUT': 0.01,
        'IOUT': 0.01,
        'VIN':  0.1,
        'VBAT': 0.01,
        'IBAT': 0.01,
        'TEMP': 0.1
    }

    @staticmethod
    def parse_value(raw_value, factor_key):
        """Переводит "сырое" значение регистра в физическую величину."""
        if raw_value is None:
            return 0.0
        factor = DRSParser.FACTORS.get(factor_key, 0.01)
        return raw_value * factor

    @staticmethod
    def get_power_source_status(fault_status_raw):
        """
        Определяет источник питания по биту 5 (AC_FAIL) регистра FAULT_STATUS.
        Возвращает словарь с ключами 'source' и 'ac_present'.
        """
        status_info = {"source": "Unknown", "ac_present": False}
        if fault_status_raw is None:
            return status_info

        low_byte = fault_status_raw & 0xFF
        ac_fail_bit = bool(low_byte & 0x20)
        if not ac_fail_bit:
            status_info.update(ac_present=True, source="AC Mains (220V)")
        else:
            status_info.update(ac_present=False, source="Battery Backup")
        return status_info

    @staticmethod
    def decode_fault_status(raw_value):
        """
        Декодирует биты младшего байта FAULT_STATUS (0x0040).
        Возвращает список активных ошибок или ["OK"].
        """
        if raw_value is None:
            return ["No Data"]

        lb = raw_value & 0xFF
        errors = []
        if lb & 0x01: errors.append("Fan Fail")
        if lb & 0x02: errors.append("Over Temp (OTP)")
        if lb & 0x04: errors.append("Over Voltage (OVP)")
        if lb & 0x08: errors.append("Over Load (OLP)")
        if lb & 0x10: errors.append("Short Circuit")
        if lb & 0x20: errors.append("AC Fail")
        if lb & 0x40: errors.append("DC Off")
        if lb & 0x80: errors.append("High Ambient Temp")

        return errors if errors else ["OK"]

    @staticmethod
    def get_battery_state(ibat_value):
        """Определяет состояние АКБ по току (заряд / разряд / покой)."""
        if ibat_value > 0.1:
            return "CHARGING"
        elif ibat_value < -0.1:
            return "DISCHARGING"
        else:
            return "FLOAT / IDLE"