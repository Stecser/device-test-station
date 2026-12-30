from smbus2 import SMBus, i2c_msg
import time
from aht20_convert import AHT20Reading, is_busy, parse_aht20

ADDR = 0x38
MAX_RETRIES = 5
BUS_NUMBER = 1  # /dev/i2c-1 = GPIO2 (SDA, pin 3) + GPIO3 (SCL, pin 5)


def read_aht20(bus: SMBus) -> AHT20Reading:
    bus.write_i2c_block_data(ADDR, 0xAC, [0x33, 0x00])  # sends 0xAC 0x33 0x00 - "measure"
    for _ in range(0, MAX_RETRIES):
        time.sleep(0.08)
        msg = i2c_msg.read(ADDR, 7)  # "give me 7 bytes", no register
        bus.i2c_rdwr(msg)  # perform the transaction
        data = bytes(msg)
        if not is_busy(data[0]):
            return parse_aht20(data)
    raise TimeoutError(f"Sensor didn't answer after {MAX_RETRIES} requests")


def main() -> None:
    with SMBus(BUS_NUMBER) as bus:
        (humidity, temperature) = read_aht20(bus)
    print(f"{humidity:.2f}%RH")
    print(f"{temperature:.2f}C")


if __name__ == "__main__":
    main()
