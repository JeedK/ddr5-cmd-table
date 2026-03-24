from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional, Tuple, Union

BitToken = Union[int, None, Tuple[str, int]]


class Command(str, Enum):
    ACT = "ACT"
    MRW = "MRW"
    MRR = "MRR"
    WR = "WR"
    WRA = "WRA"
    RD = "RD"
    RDA = "RDA"
    WRP = "WRP"
    WRPA = "WRPA"
    REFab = "REFab"
    RFMab = "RFMab"
    REFsb = "REFsb"
    RFMsb = "RFMsb"
    PREab = "PREab"
    PREsb = "PREsb"
    PREpb = "PREpb"
    SRE = "SRE"
    SREF = "SREF"
    PDE = "PDE"
    PDX = "PDX"
    MPC = "MPC"
    NOP = "NOP"
    VrefCA = "VrefCA"
    VrefCS = "VrefCS"
    DES = "DES"


@dataclass(frozen=True)
class CommandSpec:
    name: Command
    full_name: str
    c1_cs: str
    c1_bits: Dict[int, BitToken]
    c2_bits: Optional[Dict[int, BitToken]] = None


def p(name: str, bit: int = 0) -> Tuple[str, int]:
    return (name, bit)


def _bits(*values: BitToken) -> Dict[int, BitToken]:
    return {idx: value for idx, value in enumerate(values)}


COMMAND_SPECS: Dict[Command, CommandSpec] = {
    Command.ACT: CommandSpec(
        name=Command.ACT,
        full_name="Activate",
        c1_cs="L",
        c1_bits=_bits(
            0,
            0,
            p("row", 0),
            p("row", 1),
            p("row", 2),
            p("row", 3),
            p("bank", 0),
            p("bank", 1),
            p("bg", 0),
            p("bg", 1),
            p("bg", 2),
            p("cid", 0),
            p("cid", 1),
            p("cid", 2),
        ),
        c2_bits=_bits(
            p("row", 4),
            p("row", 5),
            p("row", 6),
            p("row", 7),
            p("row", 8),
            p("row", 9),
            p("row", 10),
            p("row", 11),
            p("row", 12),
            p("row", 13),
            p("row", 14),
            p("row", 15),
            p("row", 16),
            p("cid", 3),
        ),
    ),
    Command.MRW: CommandSpec(
        name=Command.MRW,
        full_name="Mode Register Write",
        c1_cs="L",
        c1_bits=_bits(1, 0, 1, 0, 0, p("mra", 0), p("mra", 1), p("mra", 2), p("mra", 3), p("mra", 4), p("mra", 5), p("mra", 6), p("mra", 7), None),
        c2_bits=_bits(p("op", 0), p("op", 1), p("op", 2), p("op", 3), p("op", 4), p("op", 5), p("op", 6), p("op", 7), None, None, p("cw", 0), None, None, None),
    ),
    Command.MRR: CommandSpec(
        name=Command.MRR,
        full_name="Mode Register Read",
        c1_cs="L",
        c1_bits=_bits(1, 0, 1, 0, 1, p("mra", 0), p("mra", 1), p("mra", 2), p("mra", 3), p("mra", 4), p("mra", 5), p("mra", 6), p("mra", 7), None),
        c2_bits=_bits(0, 0, None, None, None, None, None, None, None, None, p("cw", 0), None, None, None),
    ),
    Command.WR: CommandSpec(
        name=Command.WR,
        full_name="Write",
        c1_cs="L",
        c1_bits=_bits(1, 0, 1, 1, 0, p("bl16", 0), p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
        c2_bits=_bits(None, p("column", 3), p("column", 4), p("column", 5), p("column", 6), p("column", 7), p("column", 8), p("column", 9), p("column", 10), None, 1, p("wr_partial", 0), None, p("cid", 3)),
    ),
    Command.WRA: CommandSpec(
        name=Command.WRA,
        full_name="Write with Auto Precharge",
        c1_cs="L",
        c1_bits=_bits(1, 0, 1, 1, 0, p("bl16", 0), p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
        c2_bits=_bits(None, p("column", 3), p("column", 4), p("column", 5), p("column", 6), p("column", 7), p("column", 8), p("column", 9), p("column", 10), 0, 0, p("wr_partial", 0), None, p("cid", 3)),
    ),
    Command.RD: CommandSpec(
        name=Command.RD,
        full_name="Read",
        c1_cs="L",
        c1_bits=_bits(1, 0, 1, 1, 1, p("bl16", 0), p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
        c2_bits=_bits(p("column", 2), p("column", 3), p("column", 4), p("column", 5), p("column", 6), p("column", 7), p("column", 8), p("column", 9), p("column", 10), None, 1, None, None, p("cid", 3)),
    ),
    Command.RDA: CommandSpec(
        name=Command.RDA,
        full_name="Read with Auto Precharge",
        c1_cs="L",
        c1_bits=_bits(1, 0, 1, 1, 1, p("bl16", 0), p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
        c2_bits=_bits(p("column", 2), p("column", 3), p("column", 4), p("column", 5), p("column", 6), p("column", 7), p("column", 8), p("column", 9), p("column", 10), 0, 0, None, None, p("cid", 3)),
    ),
    Command.WRP: CommandSpec(
        name=Command.WRP,
        full_name="Write Pattern",
        c1_cs="L",
        c1_bits=_bits(1, 0, 0, 1, 0, 1, p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
        c2_bits=_bits(None, p("column", 3), p("column", 4), p("column", 5), p("column", 6), p("column", 7), p("column", 8), p("column", 9), p("column", 10), None, 1, 1, None, p("cid", 3)),
    ),
    Command.WRPA: CommandSpec(
        name=Command.WRPA,
        full_name="Write Pattern with Auto Precharge",
        c1_cs="L",
        c1_bits=_bits(1, 0, 0, 1, 0, 1, p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
        c2_bits=_bits(None, p("column", 3), p("column", 4), p("column", 5), p("column", 6), p("column", 7), p("column", 8), p("column", 9), p("column", 10), 0, 0, 1, None, p("cid", 3)),
    ),
    Command.REFab: CommandSpec(
        name=Command.REFab,
        full_name="Refresh All Banks",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 0, 1, p("cid", 3), None, None, None, 1, 0, p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.RFMab: CommandSpec(
        name=Command.RFMab,
        full_name="Refresh Management All Banks",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 0, 1, 0, None, None, None, 0, 0, p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.REFsb: CommandSpec(
        name=Command.REFsb,
        full_name="Refresh Same Bank",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 0, 1, p("cid", 3), p("bank", 0), p("bank", 1), None, 1, 1, p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.RFMsb: CommandSpec(
        name=Command.RFMsb,
        full_name="Refresh Management Same Bank",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 0, 1, 0, p("bank", 0), p("bank", 1), None, 0, 1, p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.PREab: CommandSpec(
        name=Command.PREab,
        full_name="Precharge All Banks",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 1, 0, p("cid", 3), None, None, None, None, 0, p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.PREsb: CommandSpec(
        name=Command.PREsb,
        full_name="Precharge Same Bank",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 1, 0, p("cid", 3), p("bank", 0), p("bank", 1), None, None, 1, p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.PREpb: CommandSpec(
        name=Command.PREpb,
        full_name="Precharge Per Bank",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 1, 1, 0, p("bank", 0), p("bank", 1), p("bg", 0), p("bg", 1), p("bg", 2), p("cid", 0), p("cid", 1), p("cid", 2)),
    ),
    Command.SRE: CommandSpec(
        name=Command.SRE,
        full_name="Self Refresh Entry",
        c1_cs="L",
        c1_bits=_bits(1, 1, 1, 0, 1, None, None, None, None, 1, 0, None, None, None),
    ),
    Command.SREF: CommandSpec(
        name=Command.SREF,
        full_name="Self Refresh Entry with Frequency Change",
        c1_cs="L",
        c1_bits=_bits(1, 1, 1, 0, 1, None, None, None, None, 0, 0, None, None, None),
    ),
    Command.PDE: CommandSpec(
        name=Command.PDE,
        full_name="Power Down Entry",
        c1_cs="L",
        c1_bits=_bits(1, 1, 1, 0, 1, None, None, None, None, None, 1, 0, None, None),
    ),
    Command.PDX: CommandSpec(
        name=Command.PDX,
        full_name="Power Down Exit",
        c1_cs="L",
        c1_bits=_bits(1, 1, 1, 1, 1, None, None, None, None, None, None, None, None, None),
    ),
    Command.MPC: CommandSpec(
        name=Command.MPC,
        full_name="Multipurpose Command",
        c1_cs="L",
        c1_bits=_bits(1, 1, 1, 1, 0, p("op", 0), p("op", 1), p("op", 2), p("op", 3), p("op", 4), p("op", 5), p("op", 6), p("op", 7), None),
    ),
    Command.NOP: CommandSpec(
        name=Command.NOP,
        full_name="No Operation",
        c1_cs="L",
        c1_bits=_bits(1, 1, 1, 1, 1, None, None, None, None, None, None, None, None, None),
    ),
    Command.VrefCA: CommandSpec(
        name=Command.VrefCA,
        full_name="VrefCA Command",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 0, 0, p("op", 0), p("op", 1), p("op", 2), p("op", 3), p("op", 4), p("op", 5), p("op", 6), 0, None),
    ),
    Command.VrefCS: CommandSpec(
        name=Command.VrefCS,
        full_name="VrefCS Command",
        c1_cs="L",
        c1_bits=_bits(1, 1, 0, 0, 0, p("op", 0), p("op", 1), p("op", 2), p("op", 3), p("op", 4), p("op", 5), p("op", 6), 1, None),
    ),
    Command.DES: CommandSpec(
        name=Command.DES,
        full_name="Deselect",
        c1_cs="H",
        c1_bits=_bits(None, None, None, None, None, None, None, None, None, None, None, None, None, None),
    ),
}


DECODE_ORDER = [
    Command.ACT,
    Command.MRW,
    Command.MRR,
    Command.WRA,
    Command.WR,
    Command.RDA,
    Command.RD,
    Command.WRPA,
    Command.WRP,
    Command.RFMab,
    Command.REFab,
    Command.RFMsb,
    Command.REFsb,
    Command.PREpb,
    Command.PREsb,
    Command.PREab,
    Command.SREF,
    Command.SRE,
    Command.PDE,
    Command.MPC,
    Command.VrefCA,
    Command.VrefCS,
    Command.NOP,
]
