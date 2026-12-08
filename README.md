# Systems Programming Lab — SIC/XE Assembler & Loader

A Python simulation of a **Two-Pass Assembler** and an **Absolute Loader** for the SIC/XE educational architecture.
The project was built incrementally: one module per lab week, then a final handler that runs the whole pipeline.

```
Source program ──► Pass 1 (SYMTAB) ──► Pass 2 (object code) ──► Object program (H/T/E) ──► Absolute Loader ──► Memory dump
```

## Project Structure

| File | Lab Week | Description |
| :--- | :---: | :--- |
| `sic_xe_system_handler.py` | 8 | **Main entry point.** Runs the full pipeline: Pass 1 → Pass 2 → Object Program → Loader → Memory Dump. Reads `test_program.txt`. |
| `absolute_loader.py` | 7 | Loads `program.obj` into simulated memory and prints a memory dump. |
| `object_program_generator.py` | 6 | Generates Header / Text / End records from a stream of object codes. |
| `pass2_assembler.py` | 4–5 | Pass 2 with SIC/XE addressing modes: Immediate, Indirect, Indexed, PC-Relative, Base-Relative and Format 4. Uses a fixed SYMTAB for testing. |
| `symtab_builder.py` | 3 | Builds the Symbol Table (SYMTAB) from `input_program.txt`. |
| `locctr_simulator.py` | 1–2 | Simulates the Location Counter (LOCCTR) for `input_program.txt`. |
| `optab_lookup.py` | 1 | Standalone Opcode Table (OPTAB) lookup. |
| `test_program.txt` | — | Source program used by the final handler. |
| `input_program.txt` | — | Small source program used by the early modules. |
| `program.obj` | — | Object program written by the handler (and by `object_program_generator.py`) and read by the loader. |

## How to Run
Requires **Python 3** only (no external libraries).

```bash
git clone https://github.com/Yosef-ALmutiri/Systems-Programming-Lab.git
cd Systems-Programming-Lab
python sic_xe_system_handler.py
```

Each weekly module can also be run on its own, for example `python symtab_builder.py`.

> **Note:** `object_program_generator.py` and `sic_xe_system_handler.py` both overwrite `program.obj`. The loader always loads whichever was generated last.

## Example Output
Running the handler on `test_program.txt`:

```
>>> PASS 1: Building SYMTAB
Symbol Name       Assigned Address (Hex)
FIRST             2000
NUM1              2010
NUM2              2013
RESULT            2016
BUFFER            2019
SUBR              201E

>>> OBJECT PROGRAM GENERATION
HPROG  002000000021
T002000160100050EA0102B20073320044B10201E00000A000014
E002000

>>> ABSOLUTE LOADER
Address   00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F
002000    01 00 05 0E A0 10 2B 20  07 33 20 04 4B 10 20 1E
002010    00 00 0A 00 00 14 XX XX  XX XX XX XX XX XX XX XX
```

## Supported Features
- **Directives:** `START`, `END`, `BASE`, `WORD`, `BYTE` (`C'..'` and `X'..'`), `RESW`, `RESB`
- **Addressing modes:** Simple, Immediate (`#`), Indirect (`@`), Indexed (`,X`), PC-Relative, Base-Relative
- **Instruction formats:** Format 3 and Format 4 (`+`)
- **Error detection:** duplicate symbols, undefined symbols, invalid opcodes, displacement out of range

## Limitations
- Format 2 instructions (`CLEAR`, `TIXR`) are listed in OPTAB but assembled with the Format 3 size; the test programs do not use them.
- Only a subset of the SIC/XE instruction set is included in OPTAB.

## Author
**Yosef Almutiri** — [GitHub](https://github.com/Yosef-ALmutiri)
