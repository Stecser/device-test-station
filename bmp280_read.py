import time
from smbus2 import SMBus

from bmp280_check import check_bmp280
from bmp280_convert import (
    CalibP,
    CalibT,
    raw20,
    parse_calib_t,
    compensate_t,
    t_fine,
    parse_calib_p,
    compensate_p,
)

ADDR = 0x77
BUS_NUMBER = 1  # /dev/i2c-1 = GPIO2 (SDA, pin 3) + GPIO3 (SCL, pin 5)


def read_bmp280(bus: SMBus) -> tuple[float, float]:
    check_bmp280(bus, ADDR)
    bus.write_byte_data(ADDR, 0xF4, 0x27)
    time.sleep(0.01)
    calibrationdata = bus.read_i2c_block_data(ADDR, 0x88, 24)
    rawdata = bus.read_i2c_block_data(ADDR, 0xF7, 6)
    parsedtcalibrationdata = parse_calib_t(bytes(calibrationdata[:6]))
    parsedpcalibrationdata = parse_calib_p(bytes(calibrationdata[6:]))
    tempparams = (raw20(*rawdata[3:]), CalibT(*parsedtcalibrationdata))
    temperature = compensate_t(*tempparams)
    pressure = compensate_p(
        raw20(*rawdata[:3]), t_fine(*tempparams), CalibP(*parsedpcalibrationdata)
    )
    return (temperature, pressure / 100)


def main() -> None:
    with SMBus(BUS_NUMBER) as bus:
        (temperature, pressure) = read_bmp280(bus)
    print(f"{temperature:.2f}C")
    print(f"{pressure:.2f}hPa")


if __name__ == "__main__":
    main()
