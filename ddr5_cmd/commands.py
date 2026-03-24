from __future__ import annotations

from typing import Dict, Optional, Tuple

from .truth_table import COMMAND_SPECS, DECODE_ORDER, BitToken, Command, CommandSpec

CA_WIDTH = 14
CA_MASK = (1 << CA_WIDTH) - 1


class DecodeError(ValueError):
    pass


def _bit(value: int, idx: int) -> int:
    return (value >> idx) & 1


def _set_bit(value: int, idx: int, bit: int) -> int:
    if bit:
        return value | (1 << idx)
    return value & ~(1 << idx)


def _token_bit(token: BitToken, params: Dict[str, int]) -> Optional[int]:
    if token is None:
        return None
    if isinstance(token, int):
        return token
    name, bit_idx = token
    raw = int(params.get(name, 0))
    return (raw >> bit_idx) & 1


def _encode_cycle(bitspec: Dict[int, BitToken], params: Dict[str, int], dc_overrides: Optional[Dict[int, int]] = None) -> int:
    result = 0
    for bit in range(CA_WIDTH):
        token = bitspec[bit]
        token_bit = _token_bit(token, params)
        if token_bit is not None:
            result = _set_bit(result, bit, token_bit)
    if dc_overrides:
        for bit, bit_value in dc_overrides.items():
            if bit < 0 or bit >= CA_WIDTH:
                raise ValueError(f"Invalid CA bit index: {bit}")
            if bitspec[bit] is not None:
                raise ValueError(f"CA{bit} is not don't-care for this command")
            result = _set_bit(result, bit, int(bit_value) & 1)
    return result & CA_MASK


def encode(
    command_type: Command,
    **params: int,
) -> Tuple[int, int, Optional[int]]:
    if not isinstance(command_type, Command):
        command_type = Command(command_type)

    spec = COMMAND_SPECS[command_type]
    c1_dc = params.pop("c1_dc", None)
    c2_dc = params.pop("c2_dc", None)

    cs_n = 1 if spec.c1_cs == "H" else 0
    c1 = _encode_cycle(spec.c1_bits, params, c1_dc)
    c2 = None
    if spec.c2_bits is not None:
        c2 = _encode_cycle(spec.c2_bits, params, c2_dc)

    return cs_n, c1, c2


def _matches_cycle(bitspec: Dict[int, BitToken], value: int) -> bool:
    for bit in range(CA_WIDTH):
        token = bitspec[bit]
        if isinstance(token, int) and _bit(value, bit) != token:
            return False
    return True


def _extract_params(spec: CommandSpec, c1_ca: int, c2_ca: Optional[int]) -> Dict[str, int]:
    params: Dict[str, int] = {}

    def ingest(bitspec: Dict[int, BitToken], value: int) -> None:
        for bit in range(CA_WIDTH):
            token = bitspec[bit]
            if not isinstance(token, tuple):
                continue
            name, bit_idx = token
            if name not in params:
                params[name] = 0
            params[name] = _set_bit(params[name], bit_idx, _bit(value, bit))

    ingest(spec.c1_bits, c1_ca)
    if spec.c2_bits is not None and c2_ca is not None:
        ingest(spec.c2_bits, c2_ca)
    return params


def decode(
    cs_n: int,
    c1_ca: int,
    c2_ca: Optional[int] = None,
    *,
    context: Optional[str] = None,
) -> Tuple[Command, Dict[str, int]]:
    if cs_n not in (0, 1):
        raise DecodeError("cs_n must be 0 or 1")

    c1_ca &= CA_MASK
    if c2_ca is not None:
        c2_ca &= CA_MASK

    if cs_n == 1:
        return Command.DES, {}

    for command in DECODE_ORDER:
        spec = COMMAND_SPECS[command]
        if spec.c1_cs != "L":
            continue
        if not _matches_cycle(spec.c1_bits, c1_ca):
            continue
        if spec.c2_bits is not None:
            if c2_ca is None or not _matches_cycle(spec.c2_bits, c2_ca):
                continue
        params = _extract_params(spec, c1_ca, c2_ca)
        if command == Command.NOP and context == "pdx":
            return Command.PDX, params
        return command, params

    raise DecodeError("No matching DDR5 command")


def is_valid(cs_n: int, c1_ca: int, c2_ca: Optional[int] = None) -> bool:
    try:
        decode(cs_n, c1_ca, c2_ca)
        return True
    except DecodeError:
        return False


def describe(command_type: Command) -> str:
    if not isinstance(command_type, Command):
        command_type = Command(command_type)
    spec = COMMAND_SPECS[command_type]
    cycles = "single-cycle" if spec.c2_bits is None else "two-cycle"
    return f"{spec.name.value}: {spec.full_name} ({cycles}, CS_n={spec.c1_cs} in C1)"
