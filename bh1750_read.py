"""Read ambient light from a BH1750 sensor over I2C (Raspberry Pi, bus 1).

Protocol (BH1750 datasheet):
  1. Master writes one command byte: 0x10 = continuous high-resolution mode (1 lx step).
  2. Sensor needs up to ~180 ms for the first measurement.
  3. Master reads 2 bytes: high byte first (big-endian).
  4. lux = raw / 1.2
"""

import time

from smbus2 import SMBus, i2c_msg
from bh1750_convert import raw_to_lux

BUS_NUMBER = 1  # /dev/i2c-1 = GPIO2 (SDA, pin 3) + GPIO3 (SCL, pin 5)
ADDRESS = 0x23  # 7-bit address, as shown by `i2cdetect -y 1`
CONT_HIGH_RES = 0x10  # command: measure continuously, 1 lx resolution


def read_lux(bus: SMBus) -> float:
    msg = i2c_msg.read(ADDRESS, 2)  # plain read of 2 bytes, no register byte
    bus.i2c_rdwr(msg)
    return raw_to_lux(bytes(msg))


def main() -> None:
    with SMBus(BUS_NUMBER) as bus:
        bus.write_byte(ADDRESS, CONT_HIGH_RES)
        time.sleep(0.2)  # wait for the first measurement
        for _ in range(10):
            print(f"{read_lux(bus):8.1f} lx")
            time.sleep(0.5)


if __name__ == "__main__":
    main()
