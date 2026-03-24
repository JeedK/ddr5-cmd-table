# ddr5_cmd

`ddr5_cmd` is a Python package for encoding/decoding DDR5 SDRAM command truth-table patterns using a 14-bit CA bus representation.

## Install

```bash
pip install -e .
```

## Quick start

```python
from ddr5_cmd import Command, decode, encode, is_valid

# Two-cycle command
cs_n, c1, c2 = encode(Command.ACT, row=0x1234, bank=1, bg=0, cid=0)
assert cs_n == 0

cmd, params = decode(cs_n, c1, c2)
assert cmd == Command.ACT
assert params["row"] == 0x1234

# Mode register write
cs_n, c1, c2 = encode(Command.MRW, mra=6, op=0b01011011, cw=1)
assert is_valid(cs_n, c1, c2)

# DES (single-cycle CS_n high)
cmd, params = decode(cs_n=1, c1_ca=0x2AAA)
assert cmd == Command.DES
assert params == {}
```

## API

- `encode(command_type, **params) -> (cs_n, c1_ca, c2_ca_or_none)`
- `decode(cs_n, c1_ca, c2_ca=None, *, context=None) -> (command_type, params)`
- `is_valid(cs_n, c1_ca, c2_ca=None) -> bool`
- `describe(command_type) -> str`

### Notes

- `CA` is encoded as a 14-bit integer where bit `N` is `CA[N]`.
- Two-cycle commands return `c2_ca`; single-cycle commands return `None` for `c2_ca`.
- For commands with don't-care bits, `encode` accepts optional `c1_dc={bit: 0|1}` and `c2_dc={bit: 0|1}` overrides.
- `PDX` shares the same pattern as `NOP`; use `decode(..., context="pdx")` to force `PDX`.
