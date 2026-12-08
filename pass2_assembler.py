def main():

    OPTAB = {
        "ADD": "18",
        "SUB": "1C",
        "LDA": "00",
        "STA": "0C",
        "COMP": "28",
        "JSUB": "48",
        "CLEAR": "B4",
        "TIXR": "B8",
        "STCH": "54",
    }

    SYMTAB = {
        "COPY": "1000",
        "FIRST": "1000",
        "ALPHA": "1003",
        "BETA": "1006",
        "GAMMA": "100A",
        "DELTA": "100D",
        "FIVE": "100F",
        "BUFFER": "1034",
    }

    BASE = None

    try:
        with open("input_program.txt", "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        print("Error: input_program.txt not found!")
        return

    LOCCTR = 0

    for line in lines:
        if not line.strip() or line.strip().startswith("."):
            continue

        if line[0] in [" ", "\t"]:
            parts = line.split()
            label = ""
            opcode = parts[0] if len(parts) > 0 else ""
            operand = parts[1] if len(parts) > 1 else ""
        else:
            parts = line.split()
            label = parts[0] if len(parts) > 0 else ""
            opcode = parts[1] if len(parts) > 1 else ""
            operand = parts[2] if len(parts) > 2 else ""

        object_code = ""

        if opcode == "START":
            LOCCTR = int(operand, 16)
            continue

        if opcode == "BASE":
            BASE = int(SYMTAB[operand], 16) if operand in SYMTAB else None
            continue

        if opcode in ["RESW", "RESB"]:
            if opcode == "RESW":
                LOCCTR += int(operand) * 3
            else:
                LOCCTR += int(operand) * 1
            continue

        elif opcode == "WORD":
            LOCCTR += 3
            continue

        elif opcode == "BYTE":
            if operand.startswith("C'") and operand.endswith("'"):
                LOCCTR += len(operand[2:-1])
            elif operand.startswith("X'") and operand.endswith("'"):
                LOCCTR += len(operand[2:-1]) // 2
            continue

        elif opcode == "END":
            continue

        else:
            is_format4 = opcode.startswith("+")
            mnemonic = opcode[1:] if is_format4 else opcode
            e = 1 if is_format4 else 0
            instr_len = 4 if is_format4 else 3

            sym = operand
            x = 0
            if sym.upper().endswith(",X"):
                x = 1
                sym = sym[:-2]

            if sym.startswith("#"):
                n, i = 0, 1
                addressing = "Immediate"
                sym = sym[1:]
            elif sym.startswith("@"):
                n, i = 1, 0
                addressing = "Indirect"
                sym = sym[1:]
            else:
                n, i = 1, 1
                addressing = "Simple/Direct"

            if x:
                addressing += " + Indexed"
            addr_desc = f"{addressing} (n={n}, i={i}" + (f", x={x}" if x else "") + ")"

            LOCCTR += instr_len
            object_code = ""
            mode_desc = ""

            if mnemonic in OPTAB:
                base_byte = int(OPTAB[mnemonic], 16)
                op_byte = (base_byte & 0xFC) | (n << 1) | i

                if n == 0 and i == 1 and sym.lstrip("-").isdigit():
                    disp = int(sym) & 0xFFF
                    p, b = 0, 0
                    mode_desc = f"Absolute Constant (disp = {disp:03X})"

                elif sym not in SYMTAB:
                    mode_desc = f"*** ERROR: Undefined Symbol [{sym}]"
                    disp = None

                else:
                    target = int(SYMTAB[sym], 16)

                    if is_format4:
                        disp = target
                        p, b = 0, 0
                        mode_desc = f"Format 4 Absolute (Target={target:04X})"
                    else:
                        pc = LOCCTR
                        pc_disp = target - pc
                        if -2048 <= pc_disp <= 2047:
                            disp = pc_disp & 0xFFF
                            p, b = 1, 0
                            mode_desc = f"PC-Relative (Target={target:04X}, PC={pc:04X}, disp={disp:03X})"
                        elif BASE is not None and 0 <= (target - BASE) <= 4095:
                            disp = target - BASE
                            p, b = 0, 1
                            mode_desc = f"Base-Relative (Target={target:04X}, Base={BASE:04X}, disp={disp:03X})"
                        else:
                            mode_desc = (
                                f"*** ERROR: Displacement out of range for [{sym}]"
                            )
                            disp = None

                if disp is not None:
                    xbpe = (x << 3) | (b << 2) | (p << 1) | e
                    width = 5 if is_format4 else 3
                    object_code = f"{op_byte:02X}{xbpe:X}{disp & ((1 << (width*4)) - 1):0{width}X}"

            else:
                mode_desc = f"*** ERROR: Invalid Mnemonic opcode [{opcode}]"

            print(f"Line: {label:<8}{opcode:<6}{operand}")
            print(f"Addressing: {addr_desc}")
            print(f"Mode: {mode_desc}")
            if object_code:
                print(f"Generated Object Code: {object_code}")
            print("-" * 43)


if __name__ == "__main__":
    main()
