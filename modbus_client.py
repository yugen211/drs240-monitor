from pymodbus.client import ModbusTcpClient
import config

class DRSModbusClient:
    def __init__(self):
        self.client = ModbusTcpClient(
            host=config.NETWORK_BRIDGE_HOST,
            port=config.NETWORK_BRIDGE_PORT,
            timeout=config.TIMEOUT
        )
        self.address = config.DEVICE_ADDRESS

    def connect(self):
        if not self.client.connect():
            raise ConnectionError(
                f"Не удалось подключиться к {config.NETWORK_BRIDGE_HOST}:{config.NETWORK_BRIDGE_PORT}"
            )
        return True

    def disconnect(self):
        if self.client.is_socket_open():
            self.client.close()

    def read_input_registers(self, address, count=1):
        try:
            result = self.client.read_input_registers(
                address=address,
                count=count,
                device_id=self.address
            )
            if result.isError():
                return None
            return result.registers
        except Exception as e:
            print(f"Ошибка чтения Input Registers: {e}")
            return None

    def read_holding_registers(self, address, count=1):
        try:
            result = self.client.read_holding_registers(
                address=address,
                count=count,
                device_id=self.address
            )
            if result.isError():
                return None
            return result.registers
        except Exception as e:
            print(f"Ошибка чтения Holding Registers: {e}")
            return None