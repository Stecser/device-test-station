from typing import NamedTuple

AHT20_DATA_LEN = 7


class AHT20Reading(NamedTuple):
    humidity: float
    temperature: float


def is_busy(status: int) -> bool:
    return bool(status & 0x80)


def parse_aht20(data: bytes) -> AHT20Reading:
    datalen = len(data)
    if datalen != AHT20_DATA_LEN:
        raise RuntimeError(f"Expected data length {AHT20_DATA_LEN}, was {datalen}")
    raw_h = (data[1] << 12) | (data[2] << 4) | (data[3] >> 4)
    raw_t = ((data[3] & 0x0F) << 16) | (data[4] << 8) | data[5]
    humidity = raw_h / 2**20 * 100  # raw -> %RH
    temperature = raw_t / 2**20 * 200 - 50  # raw -> °C
    return AHT20Reading(humidity, temperature)
