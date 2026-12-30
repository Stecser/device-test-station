import pytest

from bmp280_convert import CalibP, CalibT


@pytest.fixture
def calib_t():
    return CalibT(27504, 26435, -1000)


@pytest.fixture
def calib_p():
    return CalibP(36477, -10685, 3024, 2855, 140, -7, 15500, -14600, 6000)
