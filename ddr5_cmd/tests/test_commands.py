import pytest

from ddr5_cmd import Command, decode, describe, encode, is_valid
from ddr5_cmd.commands import DecodeError
from ddr5_cmd.truth_table import COMMAND_SPECS


def bit(value: int, idx: int) -> int:
    return (value >> idx) & 1


def param_mask(command: Command, param: str) -> int:
    mask = 0
    spec = COMMAND_SPECS[command]
    for bitspec in [spec.c1_bits, spec.c2_bits or {}]:
        for token in bitspec.values():
            if isinstance(token, tuple) and token[0] == param:
                mask |= 1 << token[1]
    return mask


COMMAND_CASES = {
    Command.ACT: [
        {"row": 0x0, "bank": 0, "bg": 0, "cid": 0},
        {"row": 0x1FFFF, "bank": 3, "bg": 7, "cid": 15},
        {"row": 0x12345, "bank": 1, "bg": 2, "cid": 3},
        {"row": 0x1, "bank": 2, "bg": 6, "cid": 8},
        {"row": 0x15555, "bank": 3, "bg": 1, "cid": 5},
    ],
    Command.MRW: [
        {"mra": 0, "op": 0x00, "cw": 0},
        {"mra": 1, "op": 0x5B, "cw": 1},
        {"mra": 2, "op": 0xAA, "cw": 0},
        {"mra": 4, "op": 0xFF, "cw": 1},
        {"mra": 7, "op": 0x13, "cw": 0},
    ],
    Command.MRR: [
        {"mra": 0, "cw": 0},
        {"mra": 1, "cw": 1},
        {"mra": 2, "cw": 0},
        {"mra": 4, "cw": 1},
        {"mra": 7, "cw": 0},
    ],
    Command.WR: [
        {"column": 0x000, "bank": 0, "bg": 0, "cid": 0, "bl16": 0, "wr_partial": 0},
        {"column": 0x7FF, "bank": 3, "bg": 7, "cid": 15, "bl16": 1, "wr_partial": 1},
        {"column": 0x155, "bank": 1, "bg": 2, "cid": 9, "bl16": 0, "wr_partial": 1},
        {"column": 0x2AA, "bank": 2, "bg": 5, "cid": 6, "bl16": 1, "wr_partial": 0},
        {"column": 0x100, "bank": 3, "bg": 1, "cid": 2, "bl16": 0, "wr_partial": 0},
    ],
    Command.WRA: [
        {"column": 0x000, "bank": 0, "bg": 0, "cid": 0, "bl16": 0, "wr_partial": 0},
        {"column": 0x7FF, "bank": 3, "bg": 7, "cid": 15, "bl16": 1, "wr_partial": 1},
        {"column": 0x041, "bank": 1, "bg": 2, "cid": 3, "bl16": 0, "wr_partial": 0},
        {"column": 0x3AA, "bank": 2, "bg": 4, "cid": 12, "bl16": 1, "wr_partial": 1},
        {"column": 0x210, "bank": 3, "bg": 6, "cid": 9, "bl16": 0, "wr_partial": 1},
    ],
    Command.RD: [
        {"column": 0x000, "bank": 0, "bg": 0, "cid": 0, "bl16": 0},
        {"column": 0x7FF, "bank": 3, "bg": 7, "cid": 15, "bl16": 1},
        {"column": 0x123, "bank": 1, "bg": 2, "cid": 3, "bl16": 0},
        {"column": 0x2AB, "bank": 2, "bg": 4, "cid": 10, "bl16": 1},
        {"column": 0x410, "bank": 3, "bg": 1, "cid": 6, "bl16": 0},
    ],
    Command.RDA: [
        {"column": 0x000, "bank": 0, "bg": 0, "cid": 0, "bl16": 0},
        {"column": 0x7FF, "bank": 3, "bg": 7, "cid": 15, "bl16": 1},
        {"column": 0x1A3, "bank": 1, "bg": 2, "cid": 4, "bl16": 0},
        {"column": 0x356, "bank": 2, "bg": 6, "cid": 8, "bl16": 1},
        {"column": 0x220, "bank": 3, "bg": 3, "cid": 11, "bl16": 0},
    ],
    Command.WRP: [
        {"column": 0x000, "bank": 0, "bg": 0, "cid": 0},
        {"column": 0x7FF, "bank": 3, "bg": 7, "cid": 15},
        {"column": 0x040, "bank": 1, "bg": 2, "cid": 3},
        {"column": 0x355, "bank": 2, "bg": 4, "cid": 8},
        {"column": 0x200, "bank": 3, "bg": 1, "cid": 9},
    ],
    Command.WRPA: [
        {"column": 0x000, "bank": 0, "bg": 0, "cid": 0},
        {"column": 0x7FF, "bank": 3, "bg": 7, "cid": 15},
        {"column": 0x099, "bank": 1, "bg": 2, "cid": 5},
        {"column": 0x3A0, "bank": 2, "bg": 4, "cid": 11},
        {"column": 0x280, "bank": 3, "bg": 6, "cid": 13},
    ],
    Command.REFab: [
        {"cid": 0},
        {"cid": 1},
        {"cid": 5, "c1_dc": {8: 1}},
        {"cid": 10, "c1_dc": {6: 1}},
        {"cid": 15, "c1_dc": {7: 1, 8: 1}},
    ],
    Command.RFMab: [
        {"cid": 0},
        {"cid": 1},
        {"cid": 5, "c1_dc": {6: 1}},
        {"cid": 10, "c1_dc": {7: 1}},
        {"cid": 15, "c1_dc": {8: 1}},
    ],
    Command.REFsb: [
        {"bank": 0, "cid": 0},
        {"bank": 1, "cid": 3},
        {"bank": 2, "cid": 5, "c1_dc": {8: 1}},
        {"bank": 3, "cid": 10, "c1_dc": {8: 0}},
        {"bank": 1, "cid": 15, "c1_dc": {8: 1}},
    ],
    Command.RFMsb: [
        {"bank": 0, "cid": 0},
        {"bank": 1, "cid": 3},
        {"bank": 2, "cid": 5, "c1_dc": {8: 1}},
        {"bank": 3, "cid": 10, "c1_dc": {8: 0}},
        {"bank": 1, "cid": 15, "c1_dc": {8: 1}},
    ],
    Command.PREab: [
        {"cid": 0},
        {"cid": 1},
        {"cid": 5, "c1_dc": {6: 1}},
        {"cid": 10, "c1_dc": {7: 1}},
        {"cid": 15, "c1_dc": {9: 1}},
    ],
    Command.PREsb: [
        {"bank": 0, "cid": 0},
        {"bank": 1, "cid": 3},
        {"bank": 2, "cid": 5, "c1_dc": {8: 1}},
        {"bank": 3, "cid": 10, "c1_dc": {9: 1}},
        {"bank": 1, "cid": 15, "c1_dc": {8: 1, 9: 1}},
    ],
    Command.PREpb: [
        {"bank": 0, "bg": 0, "cid": 0},
        {"bank": 1, "bg": 3, "cid": 3},
        {"bank": 2, "bg": 5, "cid": 7},
        {"bank": 3, "bg": 7, "cid": 10},
        {"bank": 1, "bg": 1, "cid": 15},
    ],
    Command.SRE: [
        {"c1_dc": {5: 0, 6: 0, 7: 0}},
        {"c1_dc": {5: 1, 6: 0, 7: 1}},
        {"c1_dc": {8: 1, 11: 1}},
        {"c1_dc": {12: 1, 13: 1}},
        {"c1_dc": {5: 1, 8: 1, 12: 1}},
    ],
    Command.SREF: [
        {"c1_dc": {5: 0, 6: 0, 7: 0}},
        {"c1_dc": {5: 1, 6: 0, 7: 1}},
        {"c1_dc": {8: 1, 11: 1}},
        {"c1_dc": {12: 1, 13: 1}},
        {"c1_dc": {5: 1, 8: 1, 12: 1}},
    ],
    Command.PDE: [
        {"c1_dc": {5: 0, 6: 0, 7: 0}},
        {"c1_dc": {5: 1, 6: 0, 7: 1}},
        {"c1_dc": {8: 1, 9: 1}},
        {"c1_dc": {12: 1, 13: 1}},
        {"c1_dc": {5: 1, 8: 1, 12: 1}},
    ],
    Command.PDX: [
        {"c1_dc": {5: 0, 6: 0, 7: 0}},
        {"c1_dc": {5: 1, 6: 0, 7: 1}},
        {"c1_dc": {8: 1, 9: 1}},
        {"c1_dc": {10: 1, 11: 1}},
        {"c1_dc": {12: 1, 13: 1}},
    ],
    Command.MPC: [
        {"op": 0x00},
        {"op": 0x01},
        {"op": 0x35},
        {"op": 0x7A},
        {"op": 0xFF},
    ],
    Command.NOP: [
        {"c1_dc": {5: 0, 6: 0, 7: 0}},
        {"c1_dc": {5: 1, 6: 0, 7: 1}},
        {"c1_dc": {8: 1, 9: 1}},
        {"c1_dc": {10: 1, 11: 1}},
        {"c1_dc": {12: 1, 13: 1}},
    ],
    Command.VrefCA: [
        {"op": 0x00},
        {"op": 0x01},
        {"op": 0x15},
        {"op": 0x4A},
        {"op": 0x7F},
    ],
    Command.VrefCS: [
        {"op": 0x00},
        {"op": 0x01},
        {"op": 0x15},
        {"op": 0x4A},
        {"op": 0x7F},
    ],
    Command.DES: [
        {"c1_dc": {0: 0}},
        {"c1_dc": {0: 1, 5: 1}},
        {"c1_dc": {3: 1, 7: 0, 13: 1}},
        {"c1_dc": {10: 1}},
        {"c1_dc": {1: 1, 2: 1, 4: 0, 12: 1}},
    ],
}


ALL_CASES = [
    (f"{cmd.value}_{index}", cmd, params)
    for cmd, command_cases in COMMAND_CASES.items()
    for index, params in enumerate(command_cases)
]


@pytest.mark.parametrize("_name,command,params", ALL_CASES, ids=[item[0] for item in ALL_CASES])
def test_encode_decode_round_trip(_name: str, command: Command, params: dict) -> None:
    cs_n, c1, c2 = encode(command, **params)
    assert is_valid(cs_n, c1, c2)

    if command == Command.PDX:
        decoded_default, _ = decode(cs_n, c1, c2)
        assert decoded_default == Command.NOP
        decoded, decoded_params = decode(cs_n, c1, c2, context="pdx")
        assert decoded == Command.PDX
    else:
        decoded, decoded_params = decode(cs_n, c1, c2)
        assert decoded == command

    for name, value in params.items():
        if name in {"c1_dc", "c2_dc"}:
            continue
        mask = param_mask(command if command != Command.PDX else Command.NOP, name)
        if mask:
            assert decoded_params[name] == (value & mask)


@pytest.mark.parametrize("command", [cmd for cmd in Command if cmd != Command.DES])
def test_misencoding_not_decoded_as_same_command(command: Command) -> None:
    params = COMMAND_CASES[command][0]
    cs_n, c1, c2 = encode(command, **params)
    spec = COMMAND_SPECS[command if command != Command.PDX else Command.NOP]

    wrong_cs_n = cs_n
    wrong_c1 = c1
    wrong_c2 = c2

    flipped = False
    for bit, token in spec.c1_bits.items():
        if isinstance(token, int):
            wrong_c1 ^= 1 << bit
            flipped = True
            break
    if not flipped and spec.c2_bits:
        for bit, token in spec.c2_bits.items():
            if isinstance(token, int):
                wrong_c2 = (wrong_c2 or 0) ^ (1 << bit)
                flipped = True
                break

    assert flipped

    if command == Command.PDX:
        with pytest.raises(DecodeError):
            decode(wrong_cs_n, wrong_c1, wrong_c2, context="pdx")
    else:
        try:
            decoded, _ = decode(wrong_cs_n, wrong_c1, wrong_c2)
            assert decoded != command
        except DecodeError:
            assert True


def test_des_is_unique_and_not_confused() -> None:
    for value in [0x0000, 0x1234, 0x3FFF, 0x2AAA, 0x1555]:
        decoded, params = decode(1, value, value)
        assert decoded == Command.DES
        assert params == {}


def test_wr_vs_rd_distinguished_by_c1_pattern() -> None:
    _, wr_c1, wr_c2 = encode(Command.WR, column=0x155, bank=1, bg=3, cid=2, bl16=0, wr_partial=0)
    _, rd_c1, rd_c2 = encode(Command.RD, column=0x155, bank=1, bg=3, cid=2, bl16=0)

    assert bit(wr_c1, 4) == 0
    assert bit(rd_c1, 4) == 1
    assert decode(0, wr_c1, wr_c2)[0] == Command.WR
    assert decode(0, rd_c1, rd_c2)[0] == Command.RD


def test_preab_vs_presb_distinguished_by_ca10() -> None:
    _, preab_c1, _ = encode(Command.PREab, cid=9)
    _, presb_c1, _ = encode(Command.PREsb, cid=9, bank=2)

    assert bit(preab_c1, 10) == 0
    assert bit(presb_c1, 10) == 1
    assert decode(0, preab_c1)[0] == Command.PREab
    assert decode(0, presb_c1)[0] == Command.PREsb


def test_refab_vs_refsb_distinguished_by_ca10() -> None:
    _, refab_c1, _ = encode(Command.REFab, cid=9)
    _, refsb_c1, _ = encode(Command.REFsb, cid=9, bank=2)

    assert bit(refab_c1, 10) == 0
    assert bit(refsb_c1, 10) == 1
    assert decode(0, refab_c1)[0] == Command.REFab
    assert decode(0, refsb_c1)[0] == Command.REFsb


def test_sre_vs_sref_distinguished_by_ca9() -> None:
    _, sre_c1, _ = encode(Command.SRE)
    _, sref_c1, _ = encode(Command.SREF)

    assert bit(sre_c1, 9) == 1
    assert bit(sref_c1, 9) == 0
    assert decode(0, sre_c1)[0] == Command.SRE
    assert decode(0, sref_c1)[0] == Command.SREF


def test_wrp_vs_wr_distinguished_by_ca2() -> None:
    _, wrp_c1, wrp_c2 = encode(Command.WRP, column=0x155, bank=1, bg=1, cid=1)
    _, wr_c1, wr_c2 = encode(Command.WR, column=0x155, bank=1, bg=1, cid=1, bl16=0, wr_partial=0)

    assert bit(wrp_c1, 2) == 0
    assert bit(wr_c1, 2) == 1
    assert decode(0, wrp_c1, wrp_c2)[0] == Command.WRP
    assert decode(0, wr_c1, wr_c2)[0] == Command.WR


def test_mrr_has_fixed_c2_readback_prefix() -> None:
    for mra in [0, 1, 2, 3, 4]:
        _, _, c2 = encode(Command.MRR, mra=mra, cw=mra & 1)
        assert c2 is not None
        assert bit(c2, 0) == 0
        assert bit(c2, 1) == 0


def test_wra_and_wrpa_and_rda_have_auto_precharge_bits_low() -> None:
    _, _, c2_wra = encode(Command.WRA, column=0x2AA, bank=2, bg=3, cid=4, bl16=1, wr_partial=1)
    _, _, c2_wrpa = encode(Command.WRPA, column=0x2AA, bank=2, bg=3, cid=4)
    _, _, c2_rda = encode(Command.RDA, column=0x2AA, bank=2, bg=3, cid=4, bl16=1)

    assert c2_wra is not None and bit(c2_wra, 10) == 0 and bit(c2_wra, 9) == 0
    assert c2_wrpa is not None and bit(c2_wrpa, 10) == 0 and bit(c2_wrpa, 9) == 0
    assert c2_rda is not None and bit(c2_rda, 10) == 0 and bit(c2_rda, 9) == 0


def test_wrp_c2_ca11_is_high() -> None:
    for column in [0x0, 0x12, 0x2A, 0x155, 0x3FF]:
        _, _, c2 = encode(Command.WRP, column=column, bank=1, bg=2, cid=3)
        assert c2 is not None
        assert bit(c2, 11) == 1


def test_rd_c2_ca0_tracks_column_bit2() -> None:
    for column in [0x00, 0x04, 0x08, 0x0C, 0x1C]:
        _, _, c2 = encode(Command.RD, column=column, bank=0, bg=0, cid=0, bl16=0)
        assert c2 is not None
        assert bit(c2, 0) == bit(column, 2)


def test_missing_c2_invalid_for_two_cycle_commands() -> None:
    two_cycle = [Command.ACT, Command.MRW, Command.MRR, Command.WR, Command.WRA, Command.RD, Command.RDA, Command.WRP, Command.WRPA]
    for command in two_cycle:
        cs_n, c1, _ = encode(command, **COMMAND_CASES[command][0])
        assert not is_valid(cs_n, c1, None)


def test_describe_returns_human_readable_text() -> None:
    text = describe(Command.ACT)
    assert "ACT" in text
    assert "Activate" in text
    assert "two-cycle" in text
