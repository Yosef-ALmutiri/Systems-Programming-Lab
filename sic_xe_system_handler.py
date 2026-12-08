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
    "JEQ": "30",
    "JGT": "34",
    "JLT": "38",
    "J": "3C",
    "LDX": "04",
    "STX": "10",
    "TIX": "2C",
}

MAX_RECORD_BYTES = 30
MEMORY = ["XX"] * 0x4000


def parse_line(line):
    if not line.strip() or line.strip().startswith("."):
        return None
    if line[0] in (" ", "\t"):
        parts = line.split()
        label = ""
        opcode = parts[0] if len(parts) > 0 else ""
        operand = parts[1] if len(parts) > 1 else ""
    else:
        parts = line.split()
        label = parts[0] if len(parts) > 0 else ""
        opcode = parts[1] if len(parts) > 1 else ""
        operand = parts[2] if len(parts) > 2 else ""
    return label, opcode, operand


def instr_size(opcode, operand):
    mnemonic = opcode.lstrip("+")
    if mnemonic in OPTAB:
        return 4 if opcode.startswith("+") else 3
    if opcode == "WORD":
        return 3
    if opcode == "RESW":
        return int(operand) * 3
    if opcode == "RESB":
        return int(operand)
    if opcode == "BYTE":
        if operand.startswith("C'") and operand.endswith("'"):
            return len(operand[2:-1])
        if operand.startswith("X'") and operand.endswith("'"):
            return len(operand[2:-1]) // 2
    return 0


def run_pass1(lines):
    SYMTAB = {}
    LOCCTR = 0
    for line in lines:
        parsed = parse_line(line)
        if not parsed:
            continue
        label, opcode, operand = parsed

        if opcode == "START":
            LOCCTR = int(operand, 16)
            continue
        if opcode == "END":
            break

        if label:
            if label in SYMTAB:
                print(f"*** ERROR: Duplicate Symbol [{label}]")
            else:
                SYMTAB[label] = LOCCTR

        LOCCTR += instr_size(opcode, operand)

    return SYMTAB


def print_symtab(SYMTAB):
    print("=" * 42)
    print(f"{'GENERATED SYMBOL TABLE':^42}")
    print("=" * 42)
    print(f"{'Symbol Name':<17} {'Assigned Address (Hex)'}")
    print("-" * 42)
    for sym, addr in SYMTAB.items():
        print(f"{sym:<17} {addr:04X}")
    print("=" * 42)
    print()


def run_pass2(lines, SYMTAB):
    stream = []
    LOCCTR = 0
    start_address = 0
    exec_address = 0
    BASE = None

    for line in lines:
        parsed = parse_line(line)
        if not parsed:
            continue
        label, opcode, operand = parsed

        if opcode == "START":
            LOCCTR = int(operand, 16)
            start_address = LOCCTR
            continue

        if opcode == "BASE":
            BASE = SYMTAB.get(operand)
            continue

        if opcode in ("RESW", "RESB"):
            stream.append((LOCCTR, ""))
            LOCCTR += instr_size(opcode, operand)
            continue

        if opcode == "WORD":
            stream.append((LOCCTR, f"{int(operand):06X}"))
            LOCCTR += 3
            continue

        if opcode == "BYTE":
            if operand.startswith("C'") and operand.endswith("'"):
                code = "".join(f"{ord(c):02X}" for c in operand[2:-1])
                stream.append((LOCCTR, code))
                LOCCTR += len(operand[2:-1])
            elif operand.startswith("X'") and operand.endswith("'"):
                code = operand[2:-1]
                stream.append((LOCCTR, code))
                LOCCTR += len(code) // 2
            continue

        if opcode == "END":
            exec_address = SYMTAB.get(operand, start_address)
            continue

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
            sym = sym[1:]
        elif sym.startswith("@"):
            n, i = 1, 0
            sym = sym[1:]
        else:
            n, i = 1, 1

        address = LOCCTR
        LOCCTR += instr_len
        object_code = ""

        if mnemonic in OPTAB:
            base_byte = int(OPTAB[mnemonic], 16)
            op_byte = (base_byte & 0xFC) | (n << 1) | i
            disp = None
            p, b = 0, 0

            if n == 0 and i == 1 and sym.lstrip("-").isdigit():
                disp = int(sym) & 0xFFF

            elif sym in SYMTAB:
                target = SYMTAB[sym]
                if is_format4:
                    disp = target
                else:
                    pc = LOCCTR
                    pc_disp = target - pc
                    if -2048 <= pc_disp <= 2047:
                        disp = pc_disp & 0xFFF
                        p, b = 1, 0
                    elif BASE is not None and 0 <= (target - BASE) <= 4095:
                        disp = target - BASE
                        p, b = 0, 1
                    else:
                        print(f"*** ERROR: Displacement out of range for [{sym}]")
            else:
                print(f"*** ERROR: Undefined Symbol [{sym}]")

            if disp is not None:
                xbpe = (x << 3) | (b << 2) | (p << 1) | e
                width = 5 if is_format4 else 3
                object_code = (
                    f"{op_byte:02X}{xbpe:X}{disp & ((1 << (width*4)) - 1):0{width}X}"
                )
        else:
            print(f"*** ERROR: Invalid Mnemonic opcode [{opcode}]")

        stream.append((address, object_code))

    return stream, start_address, exec_address, LOCCTR


def create_header_record(prog_name, start_address, total_length):
    return f"H{prog_name:<6}{start_address:06X}{total_length:06X}"


def create_end_record(exec_address):
    return f"E{exec_address:06X}"


def build_text_records(stream):
    records = []
    buffer_code = ""
    record_start = None
    record_bytes = 0

    def close_record():
        nonlocal buffer_code, record_start, record_bytes
        if buffer_code:
            records.append(f"T{record_start:06X}{record_bytes:02X}{buffer_code}")
        buffer_code = ""
        record_start = None
        record_bytes = 0

    for address, obj_code in stream:
        if obj_code == "":
            close_record()
            continue
        code_len = len(obj_code) // 2
        if record_bytes + code_len > MAX_RECORD_BYTES:
            close_record()
        if not buffer_code:
            record_start = address
        buffer_code += obj_code
        record_bytes += code_len

    close_record()
    return records


def write_object_program(prog_name, start_address, exec_address, stream, end_locctr):
    total_length = end_locctr - start_address
    header = create_header_record(prog_name, start_address, total_length)
    text_records = build_text_records(stream)
    end = create_end_record(exec_address)

    with open("program.obj", "w") as f:
        f.write(header + "\n")
        for r in text_records:
            f.write(r + "\n")
        f.write(end + "\n")

    print("Generated Object Program (program.obj):")
    print(header)
    for r in text_records:
        print(r)
    print(end)
    print()


def load_program():
    print("*** ABSOLUTE LOADER LOG ***")
    start_address = 0

    with open("program.obj", "r") as f:
        lines = f.readlines()

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line[0] == "H":
            start_hex = line[7:13]
            start_address = int(start_hex, 16)
            print(f"Processing Line: {line} -> Validated.")

        elif line[0] == "T":
            target_addr = int(line[1:7], 16)
            length_bytes = int(line[7:9], 16)
            code = line[9:]
            print(f"Processing Line: {line} -> Loading {length_bytes} bytes...")
            for i in range(0, len(code), 2):
                MEMORY[target_addr] = code[i : i + 2]
                target_addr += 1

        elif line[0] == "E":
            exec_addr = line[1:7]
            print(f"Loading complete. Execution jumps to address: {exec_addr}")
            break

    return start_address


def display_memory_dump(start_range, end_range):
    print()
    print("=" * 60)
    print(f"{'MEMORY DUMP':^60}")
    print("=" * 60)
    print(f"{'Address':<9} 00 01 02 03 04 05 06 07  08 09 0A 0B 0C 0D 0E 0F")
    print("-" * 60)
    for addr in range(start_range, end_range, 16):
        row = MEMORY[addr : addr + 16]
        left = " ".join(row[0:8])
        right = " ".join(row[8:16])
        print(f"{addr:06X}    {left}  {right}")
    print("=" * 60)


def main():
    try:
        with open("test_program.txt", "r") as f:
            lines = f.readlines()
    except FileNotFoundError:
        print("Error: test_program.txt not found!")
        return

    print(">>> PASS 1: Building SYMTAB")
    SYMTAB = run_pass1(lines)
    print_symtab(SYMTAB)

    print(">>> PASS 2: Generating Object Code (SIC/XE addressing)")
    stream, start_address, exec_address, end_locctr = run_pass2(lines, SYMTAB)

    print(">>> OBJECT PROGRAM GENERATION")
    write_object_program("PROG", start_address, exec_address, stream, end_locctr)

    print(">>> ABSOLUTE LOADER")
    load_start = load_program()
    display_memory_dump(load_start, load_start + 0x30)


if __name__ == "__main__":
    main()
