MAX_RECORD_BYTES = 30


def create_header_record(prog_name, start_address, total_length):
    return f"H{prog_name:<6}{start_address:06X}{total_length:06X}"


def create_end_record(exec_address):
    return f"E{exec_address:06X}"


def build_text_records(object_code_stream):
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

    for address, obj_code in object_code_stream:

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


def write_object_program(
    prog_name,
    start_address,
    exec_address,
    object_code_stream,
    out_path="program.obj",
    total_length_override=None,
):

    last_address = start_address
    for address, obj_code in object_code_stream:
        if obj_code:
            last_address = address + len(obj_code) // 2
    total_length = (
        total_length_override
        if total_length_override is not None
        else last_address - start_address
    )

    header = create_header_record(prog_name, start_address, total_length)
    text_records = build_text_records(object_code_stream)
    end = create_end_record(exec_address)

    with open(out_path, "w") as output_file:
        output_file.write(header + "\n")
        for record in text_records:
            output_file.write(record + "\n")
        output_file.write(end + "\n")

    return header, text_records, end


def main():
    prog_name = "COPY"
    start_address = 0x1000
    exec_address = 0x1000

    object_code_stream = [
        (0x1000, "00100F"),
        (0x1003, ""),
        (0x1006, ""),
        (0x100A, "000005"),
        (0x100D, "454F46"),
    ]

    header, text_records, end = write_object_program(
        prog_name,
        start_address,
        exec_address,
        object_code_stream,
        total_length_override=0x1015 - start_address,  # program ends at 0x1015
    )

    print(header)
    for record in text_records:
        print(record)
    print(end)


if __name__ == "__main__":
    main()
