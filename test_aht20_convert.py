import pytest

from aht20_convert import AHT20Reading, is_busy, parse_aht20, AHT20_DATA_LEN


@pytest.mark.parametrize(
    "value, expected",
    [
        (0x18, False),
        (0x98, True),
    ],
)
def test_is_busy(value, expected):
    assert is_busy(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (
            [0x1C, 0x73, 0x33, 0x35, 0xD7, 0x0A, 0x00],
            AHT20Reading(pytest.approx(44.99998092651367), pytest.approx(22.999954223632812)),
        ),
    ],
)
def test_parse_aht20(value, expected):
    assert parse_aht20(value) == expected


@pytest.mark.parametrize(
    "value",
    [[], [0x00], [0x67, 0x67, 0x67, 0x67, 0x67, 0x67, 0x67, 0x67]],
)
def test_parse_aht20_runtimeerror(value):
    with pytest.raises(
        RuntimeError, match=f"Expected data length {AHT20_DATA_LEN}, was {len(value)}"
    ):
        parse_aht20(value)
