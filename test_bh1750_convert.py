import pytest

from bh1750_convert import raw_to_lux


@pytest.mark.parametrize("value", [b"\xff\xff" + b"\xff\xff", b"\x00", b""])
def test_raw_to_lux_valueerror(value):
    with pytest.raises(ValueError, match="length must be 2"):
        raw_to_lux(value)


@pytest.mark.parametrize(
    "value, expected",
    [
        (b"\x00\x00", 0),
        (b"\x00\xdc", pytest.approx(183.333, abs=0.001)),
        (b"\xff\xff", 54612.5),
    ],
)
def test_raw_to_lux(value, expected):
    assert raw_to_lux(value) == expected
