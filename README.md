# Systems Programming Lab - SIC/XE Assembler & Loader

A Python simulation of a **Two-Pass Assembler** and **Absolute Loader** for the SIC/XE educational architecture. 
The project is built incrementally, with separate module files for each lab week and a fully integrated final handler.

---

## 📁 Project Structure

| File / Folder | Description |
| :--- | :--- |
| `sic_xe_system_handler.py` | **Main entry point** (Week 8). Runs the full pipeline: Pass 1 → Pass 2 → Object Program → Loader → Memory Dump. Reads `test_program.txt`. |
| `test_program.txt` | The source assembly program used by the integrated handler. |
| `absolute_loader.py` | Week 7: Loads `program.obj` into simulated memory and dumps the result. |
| `object_program_generator.py` | Week 6: Generates H/T/E object records from a code stream. |
| `pass2_assembler.py` | Week 4–5: Pass 2 assembler with SIC/XE addressing (Immediate, Indirect, Indexed, PC-Relative, Base-Relative, Format 4). Uses a hardcoded SYMTAB for testing. |
| `locctr_simulator.py` | Week 1–2: Simulates the Location Counter (LOCCTR) for a given source file. |
| `symtab_builder.py` | Week 3: Builds the Symbol Table (SYMTAB) from `input_program.txt`. |
| `optab_lookup.py` | Week 1: Standalone Opcode Table (OPTAB) lookup tool. |
| `input_program.txt` | Sample source program used by the early standalone modules (not used by the final handler). |

---

## 🚀 How to Run

### 1. Run the Full Integrated Pipeline (Recommended)

```bash
python sic_xe_system_handler.py