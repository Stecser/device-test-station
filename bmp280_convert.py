import struct
from typing import NamedTuple


class CalibP(NamedTuple):
    dig_P1: int
    dig_P2: int
    dig_P3: int
    dig_P4: int
    dig_P5: int
    dig_P6: int
    dig_P7: int
    dig_P8: int
    dig_P9: int


class CalibT(NamedTuple):
    dig_T1: int
    dig_T2: int
    dig_T3: int


def raw20(msb: int, lsb: int, xlsb: int) -> int:
    raw = (msb << 12) | (lsb << 4) | (xlsb >> 4)
    return raw


def parse_calib_t(data: bytes) -> CalibT:
    return CalibT(*struct.unpack("<Hhh", data))


def parse_calib_p(data: bytes) -> CalibP:
    return CalibP(*struct.unpack("<H8h", data))


def t_fine(adc_T: int, c: CalibT) -> float:
    var1 = (adc_T / 16384.0 - c.dig_T1 / 1024.0) * c.dig_T2
    var2 = (adc_T / 131072.0 - c.dig_T1 / 8192.0) ** 2 * c.dig_T3
    return var1 + var2


def compensate_t(adc_T: int, c: CalibT) -> float:
    return t_fine(adc_T, c) / 5120.0


def compensate_p(adc_P: int, t_fine: float, c: CalibP) -> float:
    var1 = t_fine / 2.0 - 64000.0
    var2 = var1 * var1 * c.dig_P6 / 32768.0
    var2 = var2 + var1 * c.dig_P5 * 2.0
    var2 = var2 / 4.0 + c.dig_P4 * 65536.0
    var1 = (c.dig_P3 * var1 * var1 / 524288.0 + c.dig_P2 * var1) / 524288.0
    var1 = (1.0 + var1 / 32768.0) * c.dig_P1
    if var1 == 0:
        return 0.0  # avoid division by zero (datasheet does the same)
    p = 1048576.0 - adc_P
    p = (p - var2 / 4096.0) * 6250.0 / var1
    var1 = c.dig_P9 * p * p / 2147483648.0
    var2 = p * c.dig_P8 / 32768.0
    return p + (var1 + var2 + c.dig_P7) / 16.0
