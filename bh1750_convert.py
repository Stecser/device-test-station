def raw_to_lux(raw_bytes: bytes) -> float:
    length = len(raw_bytes)
    if length != 2:
        raise ValueError(f"raw_to_lux() raw_bytes length must be 2, was {length}")
    raw = int.from_bytes(raw_bytes, "big")
    return raw / 1.2
