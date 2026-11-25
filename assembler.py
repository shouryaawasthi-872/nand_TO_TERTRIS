"""
Hack assembler: .asm -> .hack
Student : Shourya Awasthi
Roll No : 2501350073
K       : 73  (last two digits of roll number)

Usage: python assembler.py Prog.asm

Extra feature (K mod 3 = 1):
    For any invalid instruction, print a clear error message with the line
    number (e.g. "Line 7: invalid instruction") instead of crashing.
    Assembly continues so that all errors are reported in one run.
"""

import sys

# ---------------------------------------------------------------------------
# Binary tables
# ---------------------------------------------------------------------------

# Computation codes for A-based expressions
COMP = {
    '0': '0101010', '1': '0111111', '-1': '0111010',
    'D': '0001100', 'A': '0110000', '!D': '0001101', '!A': '0110001',
    '-D': '0001111', '-A': '0110011', 'D+1': '0011111', 'A+1': '0110111',
    'D-1': '0001110', 'A-1': '0110010', 'D+A': '0000010', 'D-A': '0010011',
    'A-D': '0000111', 'D&A': '0000000', 'D|A': '0010101',
}

# Generate M-based computation codes from A-based codes
for k, v in list(COMP.items()):
    if 'A' in k:
        COMP[k.replace('A', 'M')] = '1' + v[1:]

# Add commutative / alternative spellings
for a, b in [('A+D', 'D+A'), ('M+D', 'D+M'), ('A&D', 'D&A'),
             ('M&D', 'D&M'), ('A|D', 'D|A'), ('M|D', 'D|M')]:
    COMP[a] = COMP[b]

# Jump codes
JUMP = {
    '': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
    'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'
}

# Predefined symbols
SYMBOLS = {
    'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
    'SCREEN': 16384, 'KBD': 24576
}
for i in range(16):
    SYMBOLS['R' + str(i)] = i


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def dest_bits(d):
    """Return 3-bit destination field (A, D, M)."""
    return ('1' if 'A' in d else '0') + \
           ('1' if 'D' in d else '0') + \
           ('1' if 'M' in d else '0')


def clean(line):
    """Strip inline comments and all whitespace."""
    line = line.split('//')[0]
    return ''.join(line.split())


# ---------------------------------------------------------------------------
# Assembler
# ---------------------------------------------------------------------------

def assemble(lines):
    """
    Two-pass assembly.

    Returns (binary_lines, saved_symbols, errors) where errors is a list of
    strings like "Line N: invalid instruction".
    """
    symbols = dict(SYMBOLS)
    program = []          # (original_line_number, cleaned_text)
    saved_symbols = {}
    errors = []

    # --- Pass 1: collect labels -------------------------------------------
    rom_addr = 0
    for lineno, raw in enumerate(lines, start=1):
        line = clean(raw)

        if not line:
            continue

        if line.startswith('(') and line.endswith(')'):
            name = line[1:-1]
            symbols[name] = rom_addr
            saved_symbols[name] = rom_addr
        else:
            program.append((lineno, line))
            rom_addr += 1

    # --- Pass 2: emit binary -----------------------------------------------
    output = []
    next_var = 16

    for lineno, line in program:
        # A-instruction
        if line.startswith('@'):
            value = line[1:]
            if value.isdigit():
                n = int(value)
            else:
                if value not in symbols:
                    symbols[value] = next_var
                    saved_symbols[value] = next_var
                    next_var += 1
                n = symbols[value]
            output.append(format(n, '016b'))

        # C-instruction
        else:
            dest, jump = '', ''
            comp = line

            if '=' in comp:
                dest, comp = comp.split('=', 1)
            if ';' in comp:
                comp, jump = comp.split(';', 1)

            # Validate comp and jump fields
            if comp not in COMP:
                errors.append(f"Line {lineno}: invalid instruction '{line}'")
                output.append('0' * 16)   # placeholder so line count stays correct
                continue

            if jump not in JUMP:
                errors.append(f"Line {lineno}: invalid jump '{jump}'")
                output.append('0' * 16)
                continue

            output.append('111' + COMP[comp] + dest_bits(dest) + JUMP[jump])

    return output, saved_symbols, errors


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith('.asm'):
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)

    path = sys.argv[1]

    with open(path) as f:
        lines = f.read().splitlines()

    result, saved_symbols, errors = assemble(lines)

    # --- Extra feature (K mod 3 = 1): report errors with line numbers ------
    if errors:
        for msg in errors:
            print(msg, file=sys.stderr)
        # Still write what we have so the caller can inspect partial output
        # but signal failure via exit code 1.

    out_path = path[:-4] + '.hack'
    with open(out_path, 'w') as f:
        f.write('\n'.join(result) + '\n')

    # Always save a symbol table for reference
    with open('symbols.txt', 'w') as f:
        f.write("Symbol\tAddress\n")
        f.write("----------------\n")
        for name, address in saved_symbols.items():
            f.write(f"{name}\t{address}\n")

    print(f"Wrote {len(result)} instructions to {out_path}")
    print("Symbol addresses saved in symbols.txt")

    if errors:
        sys.exit(1)


if __name__ == '__main__':
    main()
