import pytest

from bmp280_check import check_bmp280


class FakeBus:
    def __init__(self, chip_id: int):
        self.chip_id = chip_id

    def read_byte_data(self, addr: int, reg: int) -> int:
        return self.chip_id


def test_check_bmp280():
    chipid = 0x58
    fakebus = FakeBus(chipid)
    assert check_bmp280(fakebus) is None


def test_check_bmp280_runtimeerror():
    chipid = 0x60
    fakebus = FakeBus(chipid)
    with pytest.raises(RuntimeError, match=f"unexpected chip id {hex(chipid)}"):
        check_bmp280(fakebus)
