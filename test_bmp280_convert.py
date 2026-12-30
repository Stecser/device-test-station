import pytest

from bmp280_convert import raw20, parse_calib_t, parse_calib_p, compensate_t, t_fine, compensate_p


@pytest.mark.parametrize(
    "value, expected",
    [
        ([0x7D, 0xD2, 0x00], 0x7DD20),
        ([0x54, 0x35, 0x00], 0x54350),
        ([0x80, 0x00, 0x00], 0x80000),
        ([0x80, 0xFF, 0x09], 0x80FF0),
    ],
)
def test_raw20(value, expected):
    assert raw20(*value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (bytes([0xCB, 0x6A, 0xEF, 0x64, 0x32, 0x00]), (0x6ACB, 0x64EF, 0x0032)),
        (bytes([0xCB, 0x6A, 0xFF, 0xFF, 0xFF, 0xFF]), (27339, -1, -1)),
    ],
)
def test_parse_calib_t(value, expected):
    assert parse_calib_t(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (bytes([0xFF] * 18), (0xFFFF, -1, -1, -1, -1, -1, -1, -1, -1)),
        (
            bytes(
                [
                    0xFF,
                    0xFE,
                    0xFD,
                    0xFC,
                    0xFB,
                    0xFA,
                    0xF9,
                    0xF8,
                    0xF7,
                    0xF6,
                    0xF5,
                    0xF4,
                    0xF3,
                    0xF2,
                    0xF1,
                    0xF0,
                    0xF1,
                    0xF2,
                ]
            ),
            (
                0xFEFF,
                0xFCFD - 0x10000,
                0xFAFB - 0x10000,
                0xF8F9 - 0x10000,
                0xF6F7 - 0x10000,
                0xF4F5 - 0x10000,
                0xF2F3 - 0x10000,
                0xF0F1 - 0x10000,
                0xF2F1 - 0x10000,
            ),
        ),
    ],
)
def test_parse_calib_p(value, expected):
    assert parse_calib_p(value) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (519888, pytest.approx(25.08, abs=0.01)),
    ],
)
def test_compensate_t(value, expected, calib_t):
    assert compensate_t(value, calib_t) == expected


@pytest.mark.parametrize(
    "value, expected",
    [
        (519888, pytest.approx(128422, abs=1)),
    ],
)
def test_t_fine(value, expected, calib_t):
    assert t_fine(value, calib_t) == expected


@pytest.mark.parametrize(
    "adc_P, adc_T, expected",
    [(415148, 519888, pytest.approx(100653.27, abs=0.01))],
)
def test_compensate_p(adc_P, adc_T, expected, calib_t, calib_p):
    assert compensate_p(adc_P, t_fine(adc_T, calib_t), calib_p) == expected
