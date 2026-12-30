# Device Test Station

A server on a Raspberry Pi reads temperature, pressure and humidity sensors.
A client on a PC requests the readings over TCP.

In progress: one command on the PC that checks all readings and reports PASS or FAIL.

## Run the tests

    python -m pip install pytest
    python -m pytest

## Limit checks

A reading gets PASS if `low <= value <= high`, so both limits are allowed.
It gets FAIL if it is outside the limits or if the sensor sent no reading.
