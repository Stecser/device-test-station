def check_bmp280(bus, addr=0x77):
    chip_id = bus.read_byte_data(addr, 0xD0)
    if chip_id != 0x58:
        raise RuntimeError(f"unexpected chip id {hex(chip_id)} at {hex(addr)}")
