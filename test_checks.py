import pytest
from checks import check_limit, Limit, CheckResult

LIMIT = Limit("bmp_t", 19.0, 28.0)


@pytest.mark.parametrize(
    "params, expected",
    [
        (
            (
                {"bmp_t": 23.45},
                LIMIT,
            ),
            CheckResult("bmp_t", True, 23.45, 19.0, 28.0),
        ),
        (
            (
                {"bmp_t": 30.99},
                LIMIT,
            ),
            CheckResult("bmp_t", False, 30.99, 19.0, 28.0),
        ),
        (
            (
                {"bmp_t": -23.45},
                LIMIT,
            ),
            CheckResult("bmp_t", False, -23.45, 19.0, 28.0),
        ),
        (
            (
                {"bmp_t": 0.0},
                LIMIT,
            ),
            CheckResult("bmp_t", False, 0.0, 19.0, 28.0),
        ),
        (
            ({"bmp_p": 997.52}, LIMIT),
            CheckResult("bmp_t", False, None, 19.0, 28.0),
        ),
        (
            (
                {"bmp_t": 19.0},
                LIMIT,
            ),
            CheckResult("bmp_t", True, 19.00, 19.0, 28.0),
        ),
        (
            (
                {"bmp_t": 28.0},
                LIMIT,
            ),
            CheckResult("bmp_t", True, 28.00, 19.0, 28.0),
        ),
    ],
)
def test_check_limit(params, expected):
    assert check_limit(*params) == expected
