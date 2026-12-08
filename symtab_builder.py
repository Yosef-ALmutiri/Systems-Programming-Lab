
def main():

    SYMTAB = {}

    try:
        with open("input_program.txt", "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        print("Error: input_program.txt file not found!")
        return

    LOCCTR = 0

    for line in lines:
        if not line.strip() or line.strip().startswith('.'):
            continue

        if line[0] == ' ' or line[0] == '\t':
            parts = line.split()
            label = ""
            opcode = parts[0] if len(parts) > 0 else ""
            operand = parts[1] if len(parts) > 1 else ""
        else:
            parts = line.split()
            label = parts[0] if len(parts) > 0 else ""
            opcode = parts[1] if len(parts) > 1 else ""
            operand = parts[2] if len(parts) > 2 else ""

        if opcode == "START":
            LOCCTR = int(operand, 16)
            if label:
                SYMTAB[label] = hex(LOCCTR)[2:].upper().zfill(4)
            continue

        current_address = LOCCTR
        hex_address = hex(current_address)[2:].upper().zfill(4)

        if label:
            if label in SYMTAB:
                print(f"*** ERROR: Duplicate Symbol {label} found at address {hex_address}.")
            else:
                SYMTAB[label] = hex_address

        if opcode == "RESW":
            LOCCTR += int(operand) * 3
        elif opcode == "RESB":
            LOCCTR += int(operand) * 1
        elif opcode == "WORD":
            LOCCTR += 3
        elif opcode == "BYTE":
            if operand.startswith("C'") and operand.endswith("'"):
                chars = operand[2:-1]
                LOCCTR += len(chars)
            elif operand.startswith("X'") and operand.endswith("'"):
                LOCCTR += len(operand[2:-1]) // 2
        elif opcode == "END":
            break
        else:
            LOCCTR += 4 if opcode.startswith("+") else 3

    print("==========================================")
    print("          GENERATED SYMBOL TABLE          ")
    print("==========================================")
    print(f"{'Symbol Name':<17} {'Assigned Address (Hex)'}")
    print("------------------------------------------")
    for sym, addr in SYMTAB.items():
        print(f"{sym:<17} {addr}")
    print("==========================================")

if __name__ == "__main__":
    main()
