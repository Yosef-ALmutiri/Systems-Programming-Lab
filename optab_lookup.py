
OPTAB = {
    "ADD": {"opcode": "18", "format": "3/4"},
    "SUB": {"opcode": "1C", "format": "3/4"},
    "LDA": {"opcode": "00", "format": "3/4"},
    "STA": {"opcode": "0C", "format": "3/4"},
    "COMP": {"opcode": "28", "format": "3/4"},
    "JSUB": {"opcode": "48", "format": "3/4"},
    "CLEAR": {"opcode": "B4", "format": "2"},
    "TIXR": {"opcode": "B8", "format": "2"}
}


def lookup_mnemonic(mnemonic):
    clean_mnemonic = mnemonic.strip().upper()
    if clean_mnemonic.startswith('+'):
        clean_mnemonic = clean_mnemonic[1:]
    

    if clean_mnemonic in OPTAB:
        opcode = OPTAB[clean_mnemonic]["opcode"]
        fmt = OPTAB[clean_mnemonic]["format"]
        print(f"Success: Mnemonic '{mnemonic}' -> Opcode: {opcode}, Format: {fmt}")
        return opcode, fmt
    else:

        print(f"Error: Invalid Mnemonic opcode [{mnemonic}]")
        return None


if __name__ == "__main__":
    print("--- SIC/XE OPTAB Lookup Simulation ---")
    lookup_mnemonic("LDA")     
    lookup_mnemonic("+JSUB")   
    lookup_mnemonic("CLEAR")  
    lookup_mnemonic("XYZ")    