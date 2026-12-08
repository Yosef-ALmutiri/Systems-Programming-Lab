MEMORY = ["XX"] * 0x4000  # 16 KB, same as sic_xe_system_handler.py


def process_header(line):
    prog_name = line[1:7].strip()
    start_addr = line[7:13]
    length = line[13:19]
    print(f"Processing Line: {line} -> Validated.")
    return prog_name, start_addr, length


def process_text(line):
    target_addr_hex = line[1:7]
    current_addr = int(target_addr_hex, 16)
    length_bytes = int(line[7:9], 16)
    object_code = line[9:]

    print(f"Processing Line: {line} -> Loading {length_bytes} bytes...")

    for i in range(0, len(object_code), 2):
        byte = object_code[i : i + 2]
        MEMORY[current_addr] = byte
        current_addr += 1


def process_end(line):
    exec_addr = line[1:7]
    print(f"Loading complete. Execution jumps to address: {exec_addr}")
    return exec_addr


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
    print("*** ABSOLUTE LOADER LOG ***")

    try:
        with open("program.obj", "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        print("Error: program.obj not found!")
        return

    start_address = 0

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if line[0] == "H":
            _, start_hex, _ = process_header(line)
            start_address = int(start_hex, 16)

        elif line[0] == "T":
            process_text(line)

        elif line[0] == "E":
            process_end(line)
            break

    display_memory_dump(start_address, start_address + 0x20)


if __name__ == "__main__":
    main()
