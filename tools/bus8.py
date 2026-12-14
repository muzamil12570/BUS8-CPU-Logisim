"""BUS-8 ISA, microcode (control ROM), assembler and cycle-accurate reference simulator.

This file is the single source of truth: the Logisim ROM contents, the RAM images and the
expected traces are all generated from it.
"""

# ---- 17 control signals, bit i of the control word = SIGNALS[i] (same order as the proposal)
SIGNALS = ["PC_OUT", "PC_IN", "PC_INC", "ADDR_IN", "RAM_OUT", "RAM_IN", "IR_IN",
           "A_IN", "A_OUT", "B_IN", "ALU_OUT", "ALU_SUB", "ALU_AND", "FLAG_IN",
           "DISP_IN", "T_RESET", "HALT"]
BIT = {name: i for i, name in enumerate(SIGNALS)}

def cw(*names):
    v = 0
    for n in names:
        v |= 1 << BIT[n]
    return v

# ---- ISA: opcode -> (mnemonic, has_operand)
ISA = {
    0x0: ("NOP", False), 0x1: ("LDA", True), 0x2: ("LDB", True), 0x3: ("STA", True),
    0x4: ("LDI", True),  0x5: ("ADD", False), 0x6: ("SUB", False), 0x7: ("AND", False),
    0x8: ("JMP", True),  0x9: ("JZ", True),  0xA: ("JC", True),  0xB: ("JS", True),
    0xC: ("OUT", False), 0xF: ("HALT", False),
}
OPC = {m: op for op, (m, _) in ISA.items()}

FETCH = [cw("PC_OUT", "ADDR_IN"),                 # T0: MAR <- PC
         cw("RAM_OUT", "IR_IN", "PC_INC")]        # T1: IR <- M[MAR], PC <- PC+1
OPERAND_ADDR = cw("PC_OUT", "ADDR_IN")            # T2 of two-byte instr: MAR <- PC

# microcode steps after fetch (T2, T3, T4 ...)
MICRO = {
    "NOP":  [cw("T_RESET")],
    "LDA":  [OPERAND_ADDR, cw("RAM_OUT", "ADDR_IN", "PC_INC"), cw("RAM_OUT", "A_IN", "T_RESET")],
    "LDB":  [OPERAND_ADDR, cw("RAM_OUT", "ADDR_IN", "PC_INC"), cw("RAM_OUT", "B_IN", "T_RESET")],
    "STA":  [OPERAND_ADDR, cw("RAM_OUT", "ADDR_IN", "PC_INC"), cw("A_OUT", "RAM_IN", "T_RESET")],
    "LDI":  [OPERAND_ADDR, cw("RAM_OUT", "A_IN", "PC_INC", "T_RESET")],
    "ADD":  [cw("ALU_OUT", "A_IN", "FLAG_IN", "T_RESET")],
    "SUB":  [cw("ALU_OUT", "ALU_SUB", "A_IN", "FLAG_IN", "T_RESET")],
    "AND":  [cw("ALU_OUT", "ALU_AND", "A_IN", "FLAG_IN", "T_RESET")],
    # jumps: the ROM always asks for PC_IN; the jump logic turns it into PC <- PC+1
    # (skip the operand byte) when the selected flag is 0.
    "JMP":  [OPERAND_ADDR, cw("RAM_OUT", "PC_IN", "T_RESET")],
    "JZ":   [OPERAND_ADDR, cw("RAM_OUT", "PC_IN", "T_RESET")],
    "JC":   [OPERAND_ADDR, cw("RAM_OUT", "PC_IN", "T_RESET")],
    "JS":   [OPERAND_ADDR, cw("RAM_OUT", "PC_IN", "T_RESET")],
    "OUT":  [cw("A_OUT", "DISP_IN", "T_RESET")],
    "HALT": [cw("HALT")],
}

def rom_contents():
    """128 words: address = opcode*8 + T. Reserved opcodes D,E behave as NOP."""
    rom = [0] * 128
    for op in range(16):
        name = ISA.get(op, ("NOP", False))[0]
        steps = FETCH + MICRO[name]
        for t, word in enumerate(steps):
            rom[op * 8 + t] = word
    return rom

# ---- assembler ---------------------------------------------------------------------------
def assemble(lines, data=None):
    mem = [0] * 256
    addr = 0
    listing = []
    for line in lines:
        code = line.split(";")[0].strip()
        if not code:
            continue
        if ":" in code:
            lbl, code = code.split(":", 1)
            assert int(lbl, 16) == addr, (lbl, addr)
            code = code.strip()
        parts = code.replace(",", " ").split()
        m = parts[0].upper()
        op = OPC[m]
        mem[addr] = op << 4
        bytes_ = [mem[addr]]
        if ISA[op][1]:
            mem[addr + 1] = int(parts[1], 0) & 0xFF
            bytes_.append(mem[addr + 1])
        listing.append((addr, bytes_, line.strip()))
        addr += len(bytes_)
    for a, v in (data or {}).items():
        mem[a] = v & 0xFF
    return mem, listing

PROGRAMS = {
    "prog1_add": dict(
        title="Program 1: add 25 + 17, display and store the sum",
        src=["00: LDA 0x80 ; A = 25", "02: LDB 0x81 ; B = 17", "04: ADD      ; A = 42",
             "05: OUT      ; display 42", "06: STA 0x82 ; M[0x82] = 42", "08: HALT"],
        data={0x80: 25, 0x81: 17},
        expect=dict(display=[42], cycles=24, A=42, mem={0x82: 42})),
    "prog2_countdown": dict(
        title="Program 2: count down 5..1 with SUB, JZ and JMP",
        src=["00: LDI 5    ; counter", "02: LDB 0x80 ; B = 1", "04: OUT      ; LOOP: show A",
             "05: SUB      ; A = A - B", "06: JZ 0x0A  ; leave when A = 0", "08: JMP 0x04 ; repeat",
             "0A: HALT     ; DONE"],
        data={0x80: 1},
        expect=dict(display=[5, 4, 3, 2, 1], cycles=78, A=0, Z=1)),
    "prog3_flags": dict(
        title="Program 3: Carry and Sign flags with JC and JS",
        src=["00: LDI 200  ; A = 200", "02: LDB 0x80 ; B = 100", "04: ADD      ; A = 44, C = 1",
             "05: JC 0x08  ; must jump", "07: HALT     ; trap", "08: SUB      ; A = 200, S = 1",
             "09: JS 0x0C  ; must jump", "0B: HALT     ; trap", "0C: OUT      ; display 200",
             "0D: HALT"],
        data={0x80: 100},
        expect=dict(display=[200], cycles=29, A=200, S=1)),
}

def hex_image(mem):
    """Logisim 'v3.0 hex words addressed' image (right-click RAM -> Load Image...)"""
    lines = ["v3.0 hex words addressed"]
    for base in range(0, 256, 16):
        lines.append(f"{base:02x}: " + " ".join(f"{b:02x}" for b in mem[base:base + 16]))
    return "\n".join(lines) + "\n"

# ---- cycle-accurate reference model of the hardware ------------------------------------
def simulate(mem, max_cycles=2000):
    rom = rom_contents()
    mem = list(mem)
    s = dict(PC=0, MAR=0, IR=0, A=0, B=0, OUT=0, C=0, Z=0, S=0, T=0, HALTED=0, CYC=0, INS=0)
    trace, display = [], []
    while not s["HALTED"] and s["CYC"] < max_cycles:
        word = rom[((s["IR"] >> 4) << 3) | s["T"]]
        sig = {n: (word >> i) & 1 for i, n in enumerate(SIGNALS)}
        # ALU (combinational)
        a, b = s["A"], s["B"]
        if sig["ALU_AND"]:
            res, c = a & b, 0
        elif sig["ALU_SUB"]:
            res, c = (a - b) & 0xFF, int(a < b)          # C = borrow
        else:
            res, c = (a + b) & 0xFF, int(a + b > 0xFF)   # C = carry out
        # bus: exactly one driver allowed
        drivers = [(n, v) for n, v in (("PC_OUT", s["PC"]), ("RAM_OUT", mem[s["MAR"]]),
                   ("A_OUT", a), ("ALU_OUT", res)) if sig[n]]
        assert len(drivers) <= 1, f"bus conflict {drivers} at cycle {s['CYC']}"
        bus = drivers[0][1] if drivers else None
        # jump logic
        cond = (s["IR"] >> 4) & 3
        taken = [1, s["Z"], s["C"], s["S"]][cond]
        pc_load = sig["PC_IN"] & taken
        pc_count = sig["PC_INC"] | (sig["PC_IN"] & (1 - taken))
        trace.append(dict(cyc=s["CYC"], T=s["T"], PC=s["PC"], MAR=s["MAR"], IR=s["IR"], A=a, B=b,
                          OUT=s["OUT"], C=s["C"], Z=s["Z"], S=s["S"], bus=bus, word=word))
        # rising clock edge: everything latches at once
        n = dict(s)
        if pc_load: n["PC"] = bus
        elif pc_count: n["PC"] = (s["PC"] + 1) & 0xFF
        if sig["ADDR_IN"]: n["MAR"] = bus
        if sig["IR_IN"]: n["IR"] = bus; n["INS"] += 1
        if sig["A_IN"]: n["A"] = bus
        if sig["B_IN"]: n["B"] = bus
        if sig["DISP_IN"]: n["OUT"] = bus; display.append(bus)
        if sig["RAM_IN"]: mem[s["MAR"]] = bus
        if sig["FLAG_IN"]: n["C"], n["Z"], n["S"] = c, int(res == 0), res >> 7
        if sig["T_RESET"]: n["T"] = 0
        elif not sig["HALT"]: n["T"] = (s["T"] + 1) & 7
        if sig["HALT"]: n["HALTED"] = 1
        n["CYC"] += 1
        s = n
    return s, mem, trace, display

if __name__ == "__main__":
    ok = True
    for name, p in PROGRAMS.items():
        mem, _ = assemble(p["src"], p["data"])
        s, m, trace, disp = simulate(mem)
        e = p["expect"]
        checks = [("display", disp == e["display"]), ("cycles", s["CYC"] == e["cycles"]),
                  ("A", s["A"] == e["A"])]
        for k in ("Z", "S"):
            if k in e: checks.append((k, s[k] == e[k]))
        for a, v in e.get("mem", {}).items(): checks.append((f"M[{a:#x}]", m[a] == v))
        good = all(c for _, c in checks)
        ok &= good
        print(f"{name}: display={disp} cycles={s['CYC']} instr={s['INS']} CPI={s['CYC']/s['INS']:.2f} "
              f"A={s['A']} C={s['C']} Z={s['Z']} S={s['S']} -> {'PASS' if good else 'FAIL ' + str(checks)}")
    print("ALL PASS" if ok else "SOME FAILED")
